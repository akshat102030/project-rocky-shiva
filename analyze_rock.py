#!/usr/bin/env python3
"""
Rock Analysis Pipeline: Image + Query Analysis
Takes an image and a query, analyzes both, and provides restoration recommendations.
"""

import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

from rag.knowledge_retriever import KnowledgeRetriever
from recommender.safety import ChemicalSafetyGate
from recommender.restoration_recommender import RestorationRecommender
from vision.image_processor import ImageProcessor
import os

# Try to import AI enhancer, but make it optional
try:
    from ai_knowledge_enhancer import AIKnowledgeEnhancer
    AI_ENHANCER_AVAILABLE = True
except ImportError:
    AI_ENHANCER_AVAILABLE = False
    AIKnowledgeEnhancer = None

# Try to import PDF generator
try:
    from pdf_generator import ConservationPlanPDF
    PDF_GENERATOR_AVAILABLE = True
except ImportError:
    PDF_GENERATOR_AVAILABLE = False
    ConservationPlanPDF = None

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if not AI_ENHANCER_AVAILABLE:
    logger.info("AI knowledge enhancer not available. Install openai or anthropic package to enable.")


class RockAnalysisPipeline:
    """Complete pipeline for analyzing rock images with queries."""
    
    def __init__(self):
        """Initialize all components."""
        logger.info("Initializing Rock Analysis Pipeline...")
        self.knowledge_retriever = KnowledgeRetriever()
        self.image_processor = ImageProcessor()
        self.chemical_safety = ChemicalSafetyGate()
        self.recommender = RestorationRecommender(
            self.knowledge_retriever,
            self.chemical_safety
        )
        # Initialize AI enhancer (optional, will work without API key)
        # Defaults to Grok API (free) if GROK_API_KEY is set
        if AI_ENHANCER_AVAILABLE:
            try:
                # Auto-detect provider from environment variables
                provider = "grok"  # Default to Grok (free)
                if os.getenv("OPENAI_API_KEY") and not os.getenv("GROK_API_KEY"):
                    provider = "openai"
                elif os.getenv("ANTHROPIC_API_KEY") and not os.getenv("GROK_API_KEY"):
                    provider = "anthropic"
                
                self.ai_enhancer = AIKnowledgeEnhancer(provider=provider)
                if self.ai_enhancer.enabled:
                    logger.info(f"AI enhancement enabled using {provider.upper()} API")
            except Exception as e:
                logger.warning(f"AI enhancer initialization failed: {e}. Continuing without AI enhancement.")
                self.ai_enhancer = None
        else:
            self.ai_enhancer = None
        logger.info("Pipeline initialized successfully")
    
    def analyze(self, image_path: Path, query: str, rock_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze rock image with query and provide recommendations.
        
        Args:
            image_path: Path to the rock image
            query: Text query describing the problem/question
            rock_type: Manual rock type specification (marble, granite, sandstone)
        
        Returns:
            Dictionary with complete analysis and recommendations
        """
        logger.info(f"Starting analysis for image: {image_path}, query: {query}, rock_type: {rock_type}")
        
        result = {
            "success": False,
            "image_path": str(image_path),
            "query": query,
            "vision_analysis": None,
            "knowledge_search": None,
            "recommendations": None,
            "errors": []
        }
        
        # Step 1: Analyze the image
        try:
            vision_result = self.image_processor.analyze_image_complete(image_path, query)
            result["vision_analysis"] = vision_result
            
            if not vision_result.get("success"):
                result["errors"].append("Image analysis failed")
                return result
            
            # Use manual rock type if provided, otherwise use vision result
            manual_rock_type = rock_type  # Store the manual input
            if rock_type:
                logger.info(f"Using manual rock type: {rock_type}")
                # Update vision_result to use manual rock type for consistency
                vision_result["rock_type"] = rock_type
            else:
                rock_type = vision_result.get("rock_type", "unknown")
                if rock_type == "unknown":
                    logger.warning("Rock type is unknown. Please specify manually for better recommendations.")
            
            damage_type = vision_result.get("damage_type", "general_deterioration")
            severity = vision_result.get("severity", 0.5)
            surface_area_cm2 = vision_result.get("surface_area_cm2", 500.0)
            
            # Store the final rock type in result for PDF generation
            result["rock_type"] = rock_type
            
            logger.info(f"Analysis: rock_type={rock_type}, damage_type={damage_type}, "
                       f"severity={severity}, area={surface_area_cm2}cm²")
            
        except Exception as e:
            logger.error(f"Error in vision analysis: {e}", exc_info=True)
            result["errors"].append(f"Vision analysis error: {str(e)}")
            return result
        
        # Step 2: Search knowledge base with query
        try:
            # If rock type is specified, filter results strictly by rock type
            if rock_type and rock_type != "unknown":
                # Search with rock type in query for better relevance
                enhanced_query = f"{rock_type} {query}"
                # Get more results to ensure we have enough after filtering
                search_results = self.knowledge_retriever.search(enhanced_query, top_k=20)
                
                # Strictly filter to only include matching rock type
                filtered_results = [
                    res for res in search_results 
                    if res.get("rock_type", "").lower().strip() == rock_type.lower().strip()
                ]
                
                # Use filtered results only
                if filtered_results:
                    search_results = filtered_results[:5]
                    logger.info(f"Filtered to {len(search_results)} results matching rock type: {rock_type} (from {len(search_results)} total)")
                else:
                    # If no exact matches, try searching without rock type in query
                    logger.warning(f"No exact matches for rock type '{rock_type}' with enhanced query, trying base query")
                    base_results = self.knowledge_retriever.search(query, top_k=20)
                    filtered_results = [
                        res for res in base_results 
                        if res.get("rock_type", "").lower().strip() == rock_type.lower().strip()
                    ]
                    if filtered_results:
                        search_results = filtered_results[:5]
                        logger.info(f"Found {len(search_results)} results matching rock type: {rock_type} from base query")
                    else:
                        logger.warning(f"No results found for rock type '{rock_type}'. Showing empty results.")
                        search_results = []
            else:
                search_results = self.knowledge_retriever.search(query, top_k=5)
            
            result["knowledge_search"] = {
                "query": query,
                "rock_type_filter": rock_type if rock_type and rock_type != "unknown" else None,
                "results_count": len(search_results),
                "results": search_results
            }
            logger.info(f"Found {len(search_results)} knowledge results")
        except Exception as e:
            logger.error(f"Error in knowledge search: {e}", exc_info=True)
            result["errors"].append(f"Knowledge search error: {str(e)}")
            # Continue even if search fails
        
        # Step 3: Generate recommendations
        try:
            # Prepare vision result for recommender
            if rock_type != "unknown":
                vision_result_for_recommender = {
                    "rock_type": rock_type,
                    "damage_type": damage_type,
                    "surface_area_cm2": surface_area_cm2,
                    "severity": severity
                }
                
                try:
                    recommendation = self.recommender.recommend(vision_result_for_recommender)
                    
                    # Enhance with AI if available - get comprehensive chemicals list
                    ai_chemicals_list = []
                    if self.ai_enhancer and self.ai_enhancer.enabled and search_results:
                        logger.info("Getting comprehensive chemicals list from AI...")
                        ai_chemicals_list = self.ai_enhancer.get_comprehensive_chemicals_list(
                            rock_type=rock_type,
                            damage_type=damage_type,
                            knowledge_chunks=search_results,
                            query=query,
                            surface_area_cm2=surface_area_cm2
                        )
                        
                        # Also enhance recommendations
                        ai_enhancement = self.ai_enhancer.enhance_recommendations(
                            rock_type=rock_type,
                            damage_type=damage_type,
                            knowledge_chunks=search_results,
                            query=query
                        )
                        if ai_enhancement.get("ai_enhanced"):
                            recommendation["ai_enhancement"] = ai_enhancement
                            if ai_enhancement.get("chemical_name"):
                                recommendation["chemical"] = ai_enhancement["chemical_name"]
                            if ai_enhancement.get("concentration"):
                                recommendation["concentration"] = ai_enhancement["concentration"]
                            if ai_enhancement.get("quantity_ml"):
                                recommendation["quantity"] = ai_enhancement["quantity_ml"]
                            if ai_enhancement.get("application_time_min"):
                                recommendation["application_time"] = ai_enhancement["application_time_min"]
                            if ai_enhancement.get("procedure_steps"):
                                recommendation["procedure_steps"] = ai_enhancement["procedure_steps"]
                    
                    # Store AI chemicals list in result
                    result["ai_chemicals_list"] = ai_chemicals_list
                    
                    result["recommendations"] = recommendation
                    logger.info("Recommendations generated successfully")
                except Exception as rec_error:
                    # If recommendation fails (e.g., safety violation), still return what we have
                    logger.warning(f"Recommendation generation failed: {rec_error}")
                    result["recommendations"] = {
                        "error": str(rec_error),
                        "rock_type": rock_type,
                        "damage_type": damage_type,
                        "knowledge_results": search_results[:3] if 'search_results' in locals() else []
                    }
            else:
                # If rock type unknown, provide search-based recommendations
                result["recommendations"] = {
                    "rock_type": "unknown",
                    "note": "Rock type could not be determined from image. Please specify in query.",
                    "knowledge_results": search_results[:3] if 'search_results' in locals() else [],
                    "suggested_actions": [
                        "Review the knowledge search results above",
                        "Specify rock type in your query for better recommendations",
                        "Consult with a restoration expert"
                    ]
                }
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}", exc_info=True)
            result["errors"].append(f"Recommendation error: {str(e)}")
        
        result["success"] = len(result["errors"]) == 0
        return result
    
    def format_output(self, result: Dict[str, Any]) -> str:
        """
        Format the analysis result as a readable string.
        
        Args:
            result: Analysis result dictionary
        
        Returns:
            Formatted string output
        """
        output_lines = []
        output_lines.append("=" * 80)
        output_lines.append("ROCK RESTORATION ANALYSIS REPORT")
        output_lines.append("=" * 80)
        output_lines.append("")
        
        # Image and Query
        output_lines.append(f"Image: {result.get('image_path', 'N/A')}")
        output_lines.append(f"Query: {result.get('query', 'N/A')}")
        output_lines.append("")
        
        # Vision Analysis
        vision = result.get("vision_analysis", {})
        if vision:
            output_lines.append("--- VISION ANALYSIS ---")
            output_lines.append(f"Rock Type: {vision.get('rock_type', 'Unknown')}")
            output_lines.append(f"Damage Type: {vision.get('damage_type', 'Unknown')}")
            output_lines.append(f"All Damage Types: {', '.join(vision.get('all_damage_types', []))}")
            output_lines.append(f"Severity: {vision.get('severity', 0):.2f} (0.0 = minor, 1.0 = severe)")
            output_lines.append(f"Estimated Surface Area: {vision.get('surface_area_cm2', 0):.2f} cm²")
            output_lines.append("")
        
        # Knowledge Search Results
        knowledge = result.get("knowledge_search", {})
        if knowledge and knowledge.get("results"):
            output_lines.append("--- RELEVANT KNOWLEDGE ---")
            rock_type_filter = knowledge.get("rock_type_filter")
            if rock_type_filter:
                output_lines.append(f"📌 Filtered for rock type: {rock_type_filter.upper()}")
                output_lines.append("")
            for i, res in enumerate(knowledge["results"][:3], 1):
                output_lines.append(f"\nResult {i} (Score: {res.get('similarity_score', 0):.4f}):")
                output_lines.append(f"  Rock Type: {res.get('rock_type', 'N/A')}")
                output_lines.append(f"  Section: {res.get('section_title', 'N/A')}")
                output_lines.append(f"  Source: {res.get('source_file', 'N/A')}")
                text = res.get('matched_text', '')[:300]
                output_lines.append(f"  Text: {text}...")
            output_lines.append("")
        
        # Recommendations
        recommendations = result.get("recommendations", {})
        if recommendations:
            output_lines.append("--- RESTORATION RECOMMENDATIONS ---")
            if "error" in recommendations:
                output_lines.append(f"⚠️  Error: {recommendations['error']}")
            else:
                # Chemical Information (Priority Display)
                chemical = recommendations.get("chemical") or recommendations.get("chemical_name")
                if chemical:
                    output_lines.append(f"\n🧪 RECOMMENDED CHEMICAL: {chemical}")
                
                # Concentration
                concentration = recommendations.get("concentration") or recommendations.get("recommended_concentration")
                if concentration:
                    output_lines.append(f"📊 CONCENTRATION: {concentration}")
                
                # Quantity
                quantity = recommendations.get("quantity") or recommendations.get("quantity_ml")
                if quantity:
                    output_lines.append(f"💧 QUANTITY NEEDED: {quantity} ml")
                
                # Application Time
                app_time = recommendations.get("application_time") or recommendations.get("application_time_min")
                if app_time:
                    output_lines.append(f"⏱️  APPLICATION TIME: {app_time} minutes")
                
                # Surface Area
                if vision and vision.get("surface_area_cm2"):
                    output_lines.append(f"📐 SURFACE AREA: {vision.get('surface_area_cm2'):.2f} cm²")
                
                # Confidence
                confidence = recommendations.get("confidence_score") or recommendations.get("confidence")
                if confidence:
                    if isinstance(confidence, (int, float)):
                        output_lines.append(f"📈 CONFIDENCE: {confidence:.2%}")
                    else:
                        output_lines.append(f"📈 CONFIDENCE: {confidence}")
                
                # AI Enhancement indicator
                if recommendations.get("ai_enhancement", {}).get("ai_enhanced"):
                    output_lines.append("\n✨ AI-Enhanced Recommendations")
                
                # Safety Warnings
                safety_warnings = recommendations.get("safety_notes") or recommendations.get("safety_warnings") or []
                if safety_warnings:
                    output_lines.append("\n⚠️  SAFETY WARNINGS:")
                    for warning in safety_warnings:
                        output_lines.append(f"  • {warning}")
                
                # Procedure Steps
                procedure = recommendations.get("procedure_steps") or []
                if procedure:
                    output_lines.append("\n📋 STEP-BY-STEP PROCEDURE:")
                    for i, step in enumerate(procedure, 1):
                        output_lines.append(f"  {i}. {step}")
                
                # Additional Notes from AI
                if recommendations.get("ai_enhancement", {}).get("additional_notes"):
                    output_lines.append("\n📝 ADDITIONAL NOTES:")
                    output_lines.append(f"  {recommendations['ai_enhancement']['additional_notes']}")
            
            output_lines.append("")
        
        # Errors
        if result.get("errors"):
            output_lines.append("--- ERRORS ---")
            for error in result["errors"]:
                output_lines.append(f"⚠️  {error}")
            output_lines.append("")
        
        output_lines.append("=" * 80)
        return "\n".join(output_lines)


def main():
    """Main entry point for image + query analysis."""
    if len(sys.argv) < 3:
        print("Usage: python analyze_rock.py <image_path> <query> [--rock-type <type>]")
        print("\nArguments:")
        print("  image_path    Path to the rock image")
        print("  query         Your question about the rock problem")
        print("  --rock-type   Optional: Specify rock type (marble, granite, sandstone)")
        print("\nExamples:")
        print('  python analyze_rock.py rock_image.jpg "marble has acid stains, how to clean?" --rock-type marble')
        print('  python analyze_rock.py damaged_granite.png "surface stains and cracks" --rock-type granite')
        print('  python analyze_rock.py rock.jpg "how to restore this?" --rock-type sandstone')
        sys.exit(1)
    
    image_path = Path(sys.argv[1])
    rock_type = None
    
    # Parse arguments
    args = sys.argv[2:]
    if "--rock-type" in args:
        idx = args.index("--rock-type")
        if idx + 1 < len(args):
            rock_type = args[idx + 1].lower()
            # Remove rock-type and its value from args
            args = args[:idx] + args[idx+2:]
    
    query = " ".join(args)
    
    if not image_path.exists():
        logger.error(f"Image file not found: {image_path}")
        print(f"Error: Image file not found: {image_path}")
        sys.exit(1)
    
    # Initialize pipeline
    try:
        pipeline = RockAnalysisPipeline()
    except Exception as e:
        logger.error(f"Failed to initialize pipeline: {e}", exc_info=True)
        print(f"Error: Failed to initialize pipeline: {e}")
        print("\nMake sure you have:")
        print("  1. Installed dependencies: pip install -r requirements.txt")
        print("  2. Built the index: python rag/build_index.py")
        sys.exit(1)
    
    # Run analysis
    try:
        result = pipeline.analyze(image_path, query, rock_type=rock_type)
        
        # Output formatted result
        formatted = pipeline.format_output(result)
        print(formatted)
        
        # Save JSON output
        output_file = image_path.stem + "_analysis.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        logger.info(f"Full results saved to: {output_file}")
        
        # Generate PDF conservation plan
        if PDF_GENERATOR_AVAILABLE:
            try:
                pdf_generator = ConservationPlanPDF()
                pdf_path = Path(image_path.stem + "_conservation_plan.pdf")
                pdf_generator.generate_conservation_plan(
                    output_path=pdf_path,
                    analysis_result=result,
                    ai_chemicals_list=result.get("ai_chemicals_list")
                )
                print(f"\n✅ Conservation Plan PDF generated: {pdf_path}")
                print(f"   📄 Download: {pdf_path.absolute()}")
            except ImportError as pdf_error:
                logger.error(f"PDF generation failed - missing dependency: {pdf_error}")
                print(f"\n⚠️  PDF generation failed: {pdf_error}")
                print("   Install reportlab: pip install reportlab")
            except Exception as pdf_error:
                logger.error(f"PDF generation failed: {pdf_error}", exc_info=True)
                print(f"\n⚠️  PDF generation failed: {pdf_error}")
        else:
            print("\n💡 Install reportlab to generate PDF: pip install reportlab")
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}", exc_info=True)
        print(f"Error: Analysis failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

