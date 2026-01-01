import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)


class RestorationRecommender:
    """
    Recommends suitable chemical restoration procedures for stone surfaces
    based on vision system outputs, RAG knowledge, and chemical safety constraints.
    """

    def __init__(self, knowledge_retriever, safety_gate):
        """
        Args:
            knowledge_retriever: RAG knowledge retriever (supports .search(query, top_k))
            safety_gate: ChemicalSafetyGate instance for validating chemical safety
        """
        self.knowledge_retriever = knowledge_retriever
        self.safety_gate = safety_gate

    def recommend(self, vision_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a restoration recommendation based on input from a vision system.

        Args:
            vision_result (dict): A dictionary with at least keys:
                - 'rock_type'
                - 'damage_type'
                - 'surface_area_cm2'
                - 'severity' (float, 0–1)

        Returns:
            dict: Structured recommendation including chemical, dosage, safety notes etc.

        Raises:
            ChemicalSafetyException: if the recommended chemical is unsafe for the rock.
            ValueError: if required fields are missing from input.
        """
        logger.info("Received vision result: %s", vision_result)

        # 1. Extract required fields
        try:
            rock_type = vision_result['rock_type'].strip()
            damage_type = vision_result['damage_type'].strip()
            surface_area_cm2 = float(vision_result['surface_area_cm2'])
            severity = float(vision_result['severity'])
        except KeyError as e:
            logger.error(f"Missing required field: {e}")
            raise ValueError(f"Missing field in vision_result: {e}")
        except Exception as e:
            logger.error(f"Invalid field format: {e}")
            raise ValueError(f"Invalid field in vision_result: {e}")

        logger.debug(f"Extracted: rock_type={rock_type}, damage_type={damage_type}, "
                     f"surface_area_cm2={surface_area_cm2}, severity={severity}")

        # 2. Build retrieval query
        query = f"{rock_type} {damage_type} restoration"
        logger.info(f"Retrieval query: '{query}'")

        # 3. Retrieve knowledge
        knowledge_chunks = self.knowledge_retriever.search(query, top_k=3)
        logger.info(f"Retrieved {len(knowledge_chunks)} knowledge chunk(s).")

        if not knowledge_chunks:
            logger.warning("No relevant knowledge found; returning conservative low-confidence response.")
            return self._low_confidence_response(
                rock_type, damage_type, surface_area_cm2, severity, notes="No relevant information found."
            )

        # 4. Extraction logic – rule-based parsing from chunks
        rec = self._extract_recommendation_fields(knowledge_chunks)

        if rec['chemical'] is None:
            logger.warning("Could not extract chemical; returning conservative low-confidence response.")
            return self._low_confidence_response(
                rock_type, damage_type, surface_area_cm2, severity, notes="Could not extract chemical from knowledge."
            )

        chemical = rec['chemical']
        conc_range = rec['concentration_range']
        dosage_rule = rec['dosage_rule']
        application_time = rec['application_time']  # may be None

        logger.info(f"Extracted: chemical={chemical}, conc_range={conc_range}, "
                    f"dosage_rule={dosage_rule}, application_time={application_time}")

        # 5. Safety gate - hard block if not safe
        if not self.safety_gate.validate(rock_type, chemical):
            logger.error(f"Chemical {chemical} is unsafe for {rock_type}.")
            raise Exception(f"Chemical {chemical} is unsafe for {rock_type}.")

        # 6. Compute recommended concentration & quantity
        recommended_conc, confidence = self._select_concentration(severity, conc_range)
        quantity, qty_conf = self._estimate_quantity(surface_area_cm2, dosage_rule)
        overall_confidence = min(confidence, qty_conf)

        # 7. Safety notes
        warnings = self.safety_gate.get_warnings(rock_type, chemical)
        safety_notes = warnings if warnings else []

        # 8. Assemble results
        result = {
            "rock_type": rock_type,
            "damage": damage_type,
            "chemical": chemical,
            "concentration": recommended_conc,
            "quantity": quantity,
            "application_time": application_time,
            "safety_notes": safety_notes,
            "confidence_score": overall_confidence
        }
        logger.info(f"Recommendation constructed: {result}")
        return result

    def _extract_recommendation_fields(self, knowledge_chunks: List[Dict[str, Any]]) -> Dict[str, Optional[Any]]:
        """
        Attempt to extract chemical, concentration range, dosage rule, and application time
        from one or more knowledge base chunks. Rule-based (no LLM).

        Returns:
            dict with keys: chemical, concentration_range, dosage_rule, application_time
        """
        # Priority: first chunk with a plausible match is used
        fields = {
            "chemical": None,
            "concentration_range": None,
            "dosage_rule": None,
            "application_time": None
        }
        for chunk in knowledge_chunks:
            text = chunk.get("matched_text", "")
            if not text:
                continue

            # --- Rule-based extraction examples ---

            # (1) Extract chemical name (looks for a chemical phrase).
            fields["chemical"] = self._extract_chemical_name(text)
            # (2) Concentration range: e.g. "1–3%", "max 5%", "dilute to 2%"
            fields["concentration_range"] = self._extract_concentration_range(text)
            # (3) Dosage rule: look for "Apply X ml per Y cm2" or similar
            fields["dosage_rule"] = self._extract_dosage_rule(text)
            # (4) Application time
            fields["application_time"] = self._extract_application_time(text)

            # Consider complete if chemical is found (as it's mandatory).
            if fields["chemical"]:
                break

        return fields

    def _extract_chemical_name(self, text: str) -> Optional[str]:
        """
        Extract chemical names from text using multiple strategies.
        Looks for patterns like "Recommended Chemical:", common chemicals, etc.
        """
        import re
        
        # Strategy 1: Look for "Recommended Chemical:" pattern
        pattern1 = re.compile(r'Recommended Chemical[:\s]+([^\n]+)', re.IGNORECASE)
        match = pattern1.search(text)
        if match:
            chemical = match.group(1).strip()
            # Clean up (remove extra text, slashes, etc.)
            chemical = re.split(r'[/\n]', chemical)[0].strip()
            if chemical:
                logger.debug(f"Chemical extracted from 'Recommended Chemical:' pattern: '{chemical}'")
                return chemical
        
        # Strategy 2: Look for "Chemical:" pattern
        pattern2 = re.compile(r'Chemical[:\s]+([^\n]+)', re.IGNORECASE)
        match = pattern2.search(text)
        if match:
            chemical = match.group(1).strip()
            chemical = re.split(r'[/\n]', chemical)[0].strip()
            if chemical:
                logger.debug(f"Chemical extracted from 'Chemical:' pattern: '{chemical}'")
                return chemical
        
        # Strategy 3: Common restoration chemicals (not in safety gate)
        common_chemicals = [
            "hydrogen peroxide", "biocide", "ammonium carbonate", "distilled water",
            "neutral soap", "poultice", "clay", "ammonium solution", "sodium bicarbonate",
            "calcium carbonate", "ethylenediaminetetraacetic acid", "edta"
        ]
        text_lower = text.lower()
        for chem in common_chemicals:
            if chem in text_lower:
                logger.debug(f"Common chemical '{chem}' detected in text.")
                return chem.title() if chem.islower() else chem
        
        # Strategy 4: Use canonical names from safety gate
        chemical_names = list(getattr(self.safety_gate, "_CHEMICAL_SYNONYM_MAP", {}).values())
        seen = set()
        for name in chemical_names:
            if name.lower() in seen:
                continue
            seen.add(name.lower())
            if name.lower() in text_lower:
                logger.debug(f"Chemical '{name}' detected in text.")
                return name
        
        # Strategy 5: Look for words ending with "acid", "hydroxide", "peroxide", "carbonate"
        for word in text.split():
            lw = word.lower().strip(",.()")
            if any(lw.endswith(suffix) for suffix in ["acid", "hydroxide", "peroxide", "carbonate", "bicarbonate"]):
                logger.debug(f"Heuristic chemical '{word}' detected in text.")
                return word
        
        return None

    def _extract_concentration_range(self, text: str) -> Optional[str]:
        """
        Extract concentration range (e.g., '1–3%') from text.
        """
        import re
        pattern = re.compile(r'(\b\d{1,3}\s*(?:–|-|to)\s*\d{1,3}\s*%|\b\d{1,3}(?:\.\d+)?\s*%)')
        match = pattern.search(text)
        if match:
            logger.debug(f"Concentration range found: {match.group(0)}")
            return match.group(0).replace("–", "-").replace(" to ", "-").strip()
        return None  # Could add fallback heuristics

    def _extract_dosage_rule(self, text: str) -> Optional[str]:
        """
        Extract a dosage rule (e.g., 'Apply 5 ml per 100 cm2') from text.
        """
        import re
        pattern = re.compile(r'(Apply|use|dosage:)\s*(\d+\.?\d*)\s*(ml|mL|L|liters?)\s+(per|\/)\s+(\d+\.?\d*)\s*(cm2|cm²)', re.IGNORECASE)
        match = pattern.search(text)
        if match:
            logger.debug(f"Dosage rule found: '{match.group(0)}'")
            return match.group(0)
        # Fallback: search for just numbers and "per cm"
        fallback = re.compile(r'(\d+\.?\d*)\s*(ml|mL|L|liters?)\s+(per|\/)\s+(\d+\.?\d*)\s*(cm2|cm²)', re.IGNORECASE)
        match = fallback.search(text)
        if match:
            logger.debug(f"Dosage fallback rule found: '{match.group(0)}'")
            return match.group(0)
        return None

    def _extract_application_time(self, text: str) -> Optional[str]:
        """
        Extract application time (e.g., 'Leave for 10 minutes') from text, if found.
        """
        import re
        pattern = re.compile(r'(leave|wait|let sit|allow to remain for)\s+(\d+)\s*(minutes?|hours?)', re.IGNORECASE)
        match = pattern.search(text)
        if match:
            logger.debug(f"Application time found: '{match.group(0)}'")
            return match.group(0)
        return None

    def _select_concentration(self, severity: float, conc_range: Optional[str]) -> (Optional[str], float):
        """
        Choose a suitable concentration within allowed range based on severity [0–1].
        Returns (concentration, confidence_score)
        """
        if not conc_range:
            return None, 0.3

        # Attempt to parse bounds: e.g. "1-3%" or "max 5%"
        import re
        # Handle "x-y%" or "max z%"
        bounds = re.findall(r'(\d{1,3}(?:\.\d+)?)', conc_range)
        if not bounds:
            return conc_range, 0.7  # Could not parse, just return as-is
        try:
            if 'max' in conc_range:
                low = 0.0
                high = float(bounds[0])
            elif len(bounds) >= 2:
                low, high = float(bounds[0]), float(bounds[1])
            else:
                low, high = float(bounds[0]), float(bounds[0])
            # Linearly interpolate concentration with severity (conservative cap at high)
            conc_value = low + (high - low) * min(max(severity, 0.0), 1.0)
            conc_value = min(conc_value, high)
            conc_out = f"{conc_value:.2f}%"
            logger.debug(f"Interpolated concentration: {conc_out} for severity {severity}")
            return conc_out, 0.8
        except Exception as e:
            logger.warning(f"Failed to parse concentration range '{conc_range}': {e}")
            return conc_range, 0.5

    def _estimate_quantity(self, surface_area_cm2: float, dosage_rule: Optional[str]) -> (Optional[str], float):
        """
        Compute quantity estimate from surface area and dosage rule, if possible.
        Returns (string, confidence [0-1])
        """
        if not dosage_rule:
            return None, 0.2

        import re
        # Rule: "X ml per Y cm2"
        match = re.search(r'(\d+\.?\d*)\s*(ml|mL|L|liters?)\s+(per|\/)\s+(\d+\.?\d*)\s*(cm2|cm²)', dosage_rule, re.IGNORECASE)
        if match:
            amount_val = float(match.group(1))
            amount_unit = match.group(2)
            area_per = float(match.group(4))
            # Convert to ml if possible
            if amount_unit.lower() in ('l', 'liter', 'liters'):
                amount_val *= 1000
                amount_unit = "ml"
            qty = (surface_area_cm2 / area_per) * amount_val
            qty = max(qty, amount_val)  # do not recommend less than single dose
            qty_out = f"{qty:.1f} ml"
            logger.debug(f"Estimated quantity: {qty_out} for {surface_area_cm2} cm2 with rule '{dosage_rule}'")
            return qty_out, 0.8
        else:
            return None, 0.3

    def _low_confidence_response(self, rock_type, damage_type, surface_area_cm2, severity, notes="") -> Dict[str, Any]:
        """
        Conservative fallback recommendation.
        """
        return {
            "rock_type": rock_type,
            "damage": damage_type,
            "chemical": None,
            "concentration": None,
            "quantity": None,
            "application_time": None,
            "safety_notes": [notes] if notes else [],
            "confidence_score": 0.1
        }

