#!/usr/bin/env python3
"""
AI Knowledge Enhancer using Grok (xAI), OpenAI, or Anthropic API
Enhances knowledge retrieval with AI-generated insights and recommendations.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class AIKnowledgeEnhancer:
    """Enhances knowledge retrieval with AI API for better recommendations."""
    
    def __init__(self, api_key: Optional[str] = None, provider: str = "grok"):
        """
        Initialize AI Knowledge Enhancer.
        
        Args:
            api_key: API key for the AI service (or set GROK_API_KEY env var)
            provider: "grok" (default), "openai", or "anthropic"
        """
        self.provider = provider.lower()
        # Check for Grok API key first (free option), then others
        self.api_key = api_key or os.getenv("GROK_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
        
        # Auto-detect provider from API key if not specified
        if not api_key and not self.provider:
            if os.getenv("GROK_API_KEY"):
                self.provider = "grok"
            elif os.getenv("OPENAI_API_KEY"):
                self.provider = "openai"
            elif os.getenv("ANTHROPIC_API_KEY"):
                self.provider = "anthropic"
        
        if not self.api_key:
            logger.warning("No API key found. AI enhancement will be disabled.")
            logger.info("Set GROK_API_KEY (free), OPENAI_API_KEY, or ANTHROPIC_API_KEY environment variable to enable.")
            self.enabled = False
        else:
            self.enabled = True
            self._setup_client()
    
    def _setup_client(self):
        """Setup the AI client based on provider."""
        try:
            if self.provider == "grok":
                try:
                    # Grok uses OpenAI-compatible API
                    import openai
                    self.client = openai.OpenAI(
                        api_key=self.api_key,
                        base_url="https://api.x.ai/v1"
                    )
                    logger.info("Grok (xAI) client initialized - using free API")
                except ImportError:
                    logger.error("openai package not installed. Install with: pip install openai")
                    self.enabled = False
            elif self.provider == "openai":
                try:
                    import openai
                    self.client = openai.OpenAI(api_key=self.api_key)
                    logger.info("OpenAI client initialized")
                except ImportError:
                    logger.error("openai package not installed. Install with: pip install openai")
                    self.enabled = False
            elif self.provider == "anthropic":
                try:
                    import anthropic
                    self.client = anthropic.Anthropic(api_key=self.api_key)
                    logger.info("Anthropic client initialized")
                except ImportError:
                    logger.error("anthropic package not installed. Install with: pip install anthropic")
                    self.enabled = False
            else:
                logger.error(f"Unknown provider: {self.provider}. Use 'grok', 'openai', or 'anthropic'")
                self.enabled = False
        except Exception as e:
            logger.error(f"Failed to setup AI client: {e}")
            self.enabled = False
    
    def get_comprehensive_chemicals_list(
        self,
        rock_type: str,
        damage_type: str,
        knowledge_chunks: List[Dict[str, Any]],
        query: str,
        surface_area_cm2: float = 500.0
    ) -> List[Dict[str, Any]]:
        """
        Get comprehensive list of all chemicals needed for restoration.
        
        Args:
            rock_type: Type of rock
            damage_type: Type of damage
            knowledge_chunks: Retrieved knowledge chunks
            query: User's query
            surface_area_cm2: Surface area in cm²
        
        Returns:
            List of chemical dictionaries with all details
        """
        if not self.enabled:
            return []
        
        try:
            context = "\n\n".join([
                f"Source: {chunk.get('source_file', 'unknown')}\n"
                f"Section: {chunk.get('section_title', 'unknown')}\n"
                f"Content: {chunk.get('matched_text', '')[:500]}"
                for chunk in knowledge_chunks[:5]
            ])
            
            prompt = f"""You are an expert stone restoration specialist. Based on the knowledge base and the problem description, provide a COMPREHENSIVE list of ALL chemicals and materials needed for restoration.

Rock Type: {rock_type}
Damage Type: {damage_type}
Surface Area: {surface_area_cm2} cm²
User Query: {query}

Knowledge Base Context:
{context}

Provide a complete list of ALL chemicals, materials, and supplies needed. For each item, include:
- chemical_name (or material name)
- concentration (percentage or specification)
- quantity_ml (or quantity with unit) - calculate based on surface area
- purpose (what it's used for)
- application_method (how to apply)
- safety_notes (any safety considerations)

Return as JSON array with this structure:
[
  {{
    "chemical_name": "Chemical Name",
    "concentration": "1-3%",
    "quantity_ml": 100,
    "purpose": "Primary cleaning agent",
    "application_method": "Apply with soft brush",
    "safety_notes": "Avoid contact with eyes"
  }},
  ...
]

Include ALL chemicals mentioned in the knowledge base that are relevant. Calculate quantities based on the surface area provided."""

            if self.provider == "grok":
                response = self.client.chat.completions.create(
                    model="grok-beta",  # Grok beta model
                    messages=[
                        {"role": "system", "content": "You are an expert stone restoration specialist. Provide comprehensive, detailed chemical lists."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result_text = response.choices[0].message.content
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert stone restoration specialist. Provide comprehensive, detailed chemical lists."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result_text = response.choices[0].message.content
            elif self.provider == "anthropic":
                response = self.client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=2000,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                result_text = response.content[0].text
            
            # Parse JSON response
            try:
                result_data = json.loads(result_text)
                # Handle both array and object with array
                if isinstance(result_data, list):
                    chemicals_list = result_data
                elif isinstance(result_data, dict) and "chemicals" in result_data:
                    chemicals_list = result_data["chemicals"]
                elif isinstance(result_data, dict) and "materials" in result_data:
                    chemicals_list = result_data["materials"]
                else:
                    # Try to find any array in the response
                    chemicals_list = [v for v in result_data.values() if isinstance(v, list)]
                    if chemicals_list:
                        chemicals_list = chemicals_list[0]
                    else:
                        chemicals_list = []
                
                logger.info(f"AI generated {len(chemicals_list)} chemicals")
                return chemicals_list
                
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\[.*\]', result_text, re.DOTALL)
                if json_match:
                    chemicals_list = json.loads(json_match.group())
                    return chemicals_list
                else:
                    logger.warning("Could not parse AI response as JSON")
                    return []
            
        except Exception as e:
            error_msg = str(e)
            # Check for specific error types
            if "403" in error_msg or "PermissionDeniedError" in str(type(e).__name__):
                if "credits" in error_msg.lower() or "licenses" in error_msg.lower():
                    logger.warning("Grok API: Account needs credits/licenses. Visit https://console.x.ai/ to add credits.")
                    logger.info("Continuing without AI enhancement. System will use knowledge base only.")
                else:
                    logger.warning(f"Grok API permission denied: {error_msg[:200]}")
            else:
                logger.error(f"AI chemicals list generation failed: {e}", exc_info=True)
            return []
    
    def enhance_recommendations(
        self,
        rock_type: str,
        damage_type: str,
        knowledge_chunks: List[Dict[str, Any]],
        query: str
    ) -> Dict[str, Any]:
        """
        Use AI to enhance recommendations based on knowledge chunks.
        
        Args:
            rock_type: Type of rock (marble, granite, sandstone)
            damage_type: Type of damage
            knowledge_chunks: Retrieved knowledge chunks from RAG
            query: User's query
        
        Returns:
            Enhanced recommendations with AI insights
        """
        if not self.enabled:
            return {"ai_enhanced": False, "message": "AI enhancement disabled"}
        
        try:
            # Prepare context from knowledge chunks
            context = "\n\n".join([
                f"Source: {chunk.get('source_file', 'unknown')}\n"
                f"Section: {chunk.get('section_title', 'unknown')}\n"
                f"Content: {chunk.get('matched_text', '')[:500]}"
                for chunk in knowledge_chunks[:3]
            ])
            
            prompt = f"""You are an expert in stone restoration. Based on the following knowledge base information, provide specific restoration recommendations.

Rock Type: {rock_type}
Damage Type: {damage_type}
User Query: {query}

Knowledge Base Context:
{context}

Please provide:
1. Recommended chemical name (be specific)
2. Concentration percentage (e.g., "1-3%", "2%")
3. Quantity needed in ml (calculate based on surface area if mentioned)
4. Application time in minutes
5. Step-by-step procedure
6. Safety warnings

Format your response as JSON with these keys:
- chemical_name
- concentration
- quantity_ml
- application_time_min
- procedure_steps (list)
- safety_warnings (list)
- additional_notes

Be specific with numbers and measurements. If surface area is needed, assume a standard area of 500 cm² unless specified."""

            if self.provider == "grok":
                response = self.client.chat.completions.create(
                    model="grok-beta",
                    messages=[
                        {"role": "system", "content": "You are an expert stone restoration specialist. Provide precise, actionable recommendations."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result_text = response.choices[0].message.content
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert stone restoration specialist. Provide precise, actionable recommendations."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result_text = response.choices[0].message.content
            elif self.provider == "anthropic":
                response = self.client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=1000,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                result_text = response.content[0].text
            
            # Parse JSON response
            try:
                ai_recommendations = json.loads(result_text)
            except json.JSONDecodeError:
                # If response is not valid JSON, try to extract JSON from text
                import re
                json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
                if json_match:
                    ai_recommendations = json.loads(json_match.group())
                else:
                    logger.warning("Could not parse AI response as JSON")
                    return {"ai_enhanced": False, "error": "Invalid JSON response"}
            ai_recommendations["ai_enhanced"] = True
            logger.info("AI enhancement completed successfully")
            return ai_recommendations
            
        except Exception as e:
            error_msg = str(e)
            # Check for specific error types
            if "403" in error_msg or "PermissionDeniedError" in str(type(e).__name__):
                if "credits" in error_msg.lower() or "licenses" in error_msg.lower():
                    logger.warning("Grok API: Account needs credits/licenses. Visit https://console.x.ai/ to add credits.")
                    logger.info("Continuing without AI enhancement. System will use knowledge base only.")
                    return {"ai_enhanced": False, "error": "API account needs credits. Visit https://console.x.ai/"}
                else:
                    logger.warning(f"Grok API permission denied: {error_msg[:200]}")
            else:
                logger.error(f"AI enhancement failed: {e}", exc_info=True)
            return {"ai_enhanced": False, "error": str(e)}
    
    def extract_chemical_details(self, text: str) -> Dict[str, Any]:
        """
        Use AI to extract chemical details from unstructured text.
        
        Args:
            text: Text containing chemical information
        
        Returns:
            Dictionary with extracted chemical details
        """
        if not self.enabled:
            return {}
        
        try:
            prompt = f"""Extract chemical restoration information from this text:

{text}

Extract and return as JSON:
- chemical_name
- concentration (percentage)
- dosage_rule (e.g., "3 ml per 100 cm²")
- application_time (minutes)
- procedure_steps (list)

If information is missing, use null."""

            if self.provider == "grok":
                response = self.client.chat.completions.create(
                    model="grok-beta",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )
                result_text = response.choices[0].message.content
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )
                result_text = response.choices[0].message.content
            elif self.provider == "anthropic":
                response = self.client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=500,
                    messages=[{"role": "user", "content": prompt}]
                )
                result_text = response.content[0].text
            
            # Try to parse JSON, handle if it's wrapped in markdown
            try:
                result = json.loads(result_text)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
                if json_match:
                    result = json.loads(json_match.group())
                else:
                    logger.warning("Could not parse AI response as JSON")
                    return {}
            
            return result
            
        except Exception as e:
            error_msg = str(e)
            # Check for specific error types
            if "403" in error_msg or "PermissionDeniedError" in str(type(e).__name__):
                if "credits" in error_msg.lower() or "licenses" in error_msg.lower():
                    logger.warning("Grok API: Account needs credits/licenses. Visit https://console.x.ai/ to add credits.")
                else:
                    logger.warning(f"Grok API permission denied: {error_msg[:200]}")
            else:
                logger.error(f"AI extraction failed: {e}")
            return {}

