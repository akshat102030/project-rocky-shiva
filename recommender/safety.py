import logging
from pathlib import Path
from typing import List, Dict

logger = logging.getLogger(__name__)


class ChemicalSafetyException(Exception):
    """Exception raised when a chemical is not safe for the given rock type."""
    pass


class ChemicalSafetyGate:
    """
    Implements a hard-coded safety gate for stone restoration chemicals.

    Validates if a given chemical is safe for a specified rock type and provides warnings.

    Rules:
      - Marble: All acids are forbidden (including hydrochloric acid, acetic acid, vinegar, citric acid).
      - Sandstone: Strong acids and strong alkalis are forbidden.
      - Granite: Prolonged exposure to high concentrations of chemicals is restricted.
    """

    # Common acids (with synonyms)
    _ACID_SYNONYMS: Dict[str, List[str]] = {
        "hydrochloric acid": ["hcl", "hydrochloric acid", "muriatic acid"],
        "acetic acid": ["acetic acid", "vinegar", "ethanoic acid"],
        "citric acid": ["citric acid"],
        "sulfuric acid": ["sulfuric acid", "h2so4", "oil of vitriol"],
        "nitric acid": ["nitric acid", "hno3"],
        "phosphoric acid": ["phosphoric acid", "h3po4"],
        "formic acid": ["formic acid"],
        "hydrofluoric acid": ["hydrofluoric acid", "hf"],
        "oxalic acid": ["oxalic acid"],
        "lactic acid": ["lactic acid"],
        "carbonic acid": ["carbonic acid"]
    }

    # Strong alkalis (with synonyms)
    _ALKALI_SYNONYMS: Dict[str, List[str]] = {
        "sodium hydroxide": ["sodium hydroxide", "naoh", "caustic soda", "lye"],
        "potassium hydroxide": ["potassium hydroxide", "koh", "caustic potash"],
        "ammonium hydroxide": ["ammonium hydroxide", "nh4oh"],
        "calcium hydroxide": ["calcium hydroxide", "ca(oh)2", "slaked lime"]
    }

    # Set of all acid and alkali canonical names
    _ALL_ACIDS = set(_ACID_SYNONYMS.keys())
    _ALL_ACID_SYNONYMS = set([syn.lower() for synonyms in _ACID_SYNONYMS.values() for syn in synonyms])

    _STRONG_ACIDS = {
        "hydrochloric acid",
        "sulfuric acid",
        "nitric acid",
        "hydrofluoric acid",
        "phosphoric acid"
    }
    
    # Strong acid synonyms - computed from _ACID_SYNONYMS
    # Using explicit list to avoid class variable reference issues
    _STRONG_ACID_SYNONYMS = {
        "hcl", "hydrochloric acid", "muriatic acid",
        "sulfuric acid", "h2so4", "oil of vitriol",
        "nitric acid", "hno3",
        "hydrofluoric acid", "hf",
        "phosphoric acid", "h3po4"
    }

    _STRONG_ALKALIS = set(_ALKALI_SYNONYMS.keys())
    _STRONG_ALKALI_SYNONYMS = set([syn.lower() for synonyms in _ALKALI_SYNONYMS.values() for syn in synonyms])

    # Canonical chemical name normalization map
    _CHEMICAL_SYNONYM_MAP: Dict[str, str] = {
        **{syn.lower(): acid for acid, names in _ACID_SYNONYMS.items() for syn in names},
        **{syn.lower(): alkali for alkali, names in _ALKALI_SYNONYMS.items() for syn in names}
    }

    # Human-friendly warnings per rule
    _WARNINGS = {
        "marble_acid":
            "Acids cause etching, pitting, and irreversible dulling of marble surfaces. Do not use acids (e.g., hydrochloric acid, acetic acid, vinegar, citric acid) on marble.",
        "sandstone_strong_acid":
            "Strong acids can dissolve and damage the silica and cementing materials in sandstone.",
        "sandstone_strong_alkali":
            "Strong alkalis can break down binding agents in sandstone, causing crumbling.",
        "granite_prolonged_exposure":
            "Avoid prolonged exposure to high concentrations of chemicals on granite to prevent surface weakening or discoloration. Rinse promptly.",
    }

    def __init__(self):
        """
        ChemicalSafetyGate uses hard-coded rules: all logic is deterministic and auditable.
        """
        pass

    def _normalize(self, chemical_name: str) -> str:
        # Lowercase, trim, and normalize chemical name using synonyms mapping for best match.
        name = chemical_name.strip().lower()
        if name in self._CHEMICAL_SYNONYM_MAP:
            canonical = self._CHEMICAL_SYNONYM_MAP[name]
            logger.debug(f"Resolved synonym '{chemical_name}' to canonical '{canonical}'.")
            return canonical
        # Fallback: return as lowered string
        logger.debug(f"No synonym resolution for '{chemical_name}', using as '{name}'.")
        return name

    def validate(self, rock_type: str, chemical_name: str) -> bool:
        """
        Validate if the chemical is safe for the given rock type.

        Args:
            rock_type (str): The type of stone (e.g., marble, granite, sandstone).
            chemical_name (str): The chemical to check (any synonym or formula).

        Returns:
            bool: True if safe, otherwise raises ChemicalSafetyException.

        Raises:
            ChemicalSafetyException: If an unsafe combination is detected.
        """
        rock = rock_type.strip().lower()
        chemical_canonical = self._normalize(chemical_name)
        chemical_synonym = chemical_name.strip().lower()

        logger.info(f"Validating use of '{chemical_name}' ({chemical_canonical}) on '{rock_type}'.")

        # ----- MARBLE -----
        if rock == "marble":
            if (
                chemical_canonical in self._ALL_ACIDS
                or chemical_synonym in self._ALL_ACID_SYNONYMS
            ):
                msg = self._WARNINGS["marble_acid"]
                logger.error(f"Unsafe: {msg}")
                raise ChemicalSafetyException(msg)
            return True

        # ----- SANDSTONE -----
        elif rock == "sandstone":
            if (
                chemical_canonical in self._STRONG_ACIDS
                or chemical_synonym in self._STRONG_ACID_SYNONYMS
            ):
                msg = self._WARNINGS["sandstone_strong_acid"]
                logger.error(f"Unsafe: {msg}")
                raise ChemicalSafetyException(msg)
            if (
                chemical_canonical in self._STRONG_ALKALIS
                or chemical_synonym in self._STRONG_ALKALI_SYNONYMS
            ):
                msg = self._WARNINGS["sandstone_strong_alkali"]
                logger.error(f"Unsafe: {msg}")
                raise ChemicalSafetyException(msg)
            return True

        # ----- GRANITE -----
        elif rock == "granite":
            # No absolute, but warn for high concentrations/prolonged
            logger.warning(self._WARNINGS["granite_prolonged_exposure"])
            return True

        # ----- UNSUPPORTED ROCK TYPE -----
        else:
            msg = f"Unknown or unsupported rock type '{rock_type}'. Allowed: marble, sandstone, granite."
            logger.error(msg)
            raise ChemicalSafetyException(msg)

    def get_warnings(self, rock_type: str, chemical_name: str) -> List[str]:
        """
        Get all warnings related to this chemical & rock combination.

        Args:
            rock_type (str): The type of stone.
            chemical_name (str): The chemical to check.

        Returns:
            List[str]: List of warning strings.
        """
        warnings = []
        rock = rock_type.strip().lower()
        chemical_canonical = self._normalize(chemical_name)
        chemical_synonym = chemical_name.strip().lower()

        logger.info(f"Getting warnings for '{chemical_name}' ({chemical_canonical}) on '{rock_type}'.")

        if rock == "marble":
            if chemical_canonical in self._ALL_ACIDS or chemical_synonym in self._ALL_ACID_SYNONYMS:
                warnings.append(self._WARNINGS["marble_acid"])

        elif rock == "sandstone":
            if chemical_canonical in self._STRONG_ACIDS or chemical_synonym in self._STRONG_ACID_SYNONYMS:
                warnings.append(self._WARNINGS["sandstone_strong_acid"])
            if chemical_canonical in self._STRONG_ALKALIS or chemical_synonym in self._STRONG_ALKALI_SYNONYMS:
                warnings.append(self._WARNINGS["sandstone_strong_alkali"])

        elif rock == "granite":
            warnings.append(self._WARNINGS["granite_prolonged_exposure"])

        else:
            warnings.append(f"Unknown or unsupported rock type '{rock_type}'.")

        return warnings

