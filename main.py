#!/usr/bin/env python3
import sys
import json
import logging
from pathlib import Path
from typing import Any, Dict

from rag.knowledge_retriever import KnowledgeRetriever
from recommender.safety import ChemicalSafetyGate
from recommender.restoration_recommender import RestorationRecommender

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main() -> None:
    """
    Main application entry point for the Old Rock Restoration AI.
    Executes the pipeline: loads image, runs vision module,
    retrieves restoration knowledge, enforces chemical safety,
    and outputs recommendations.
    """
    logger = logging.getLogger(__name__)

    # Accept image path from CLI argument or use default
    if len(sys.argv) > 1:
        image_path = Path(sys.argv[1])
    else:
        image_path = Path("sample_rock.jpg")
        logger.info("No image path provided via CLI. Using default: %s", image_path)

    if not image_path.exists():
        logger.error("Image file does not exist: %s", image_path)
        return

    # Instantiate pipeline modules
    try:
        # These classes are assumed to be implemented elsewhere
        retriever = KnowledgeRetriever()
        chemical_safety = ChemicalSafetyGate()
        recommender = RestorationRecommender(retriever, chemical_safety)

        # --- Vision Module ---
        # TODO: Replace MOCK with actual vision pipeline
        logger.info("Running vision module on image: %s", image_path)
        vision_result: Dict[str, Any] = {
            "rock_type": "limestone",
            "damage_type": "weathering",
            "surface_area_cm2": 350.0,
            "severity": 0.5  # Float between 0-1
        }
        logger.info("Vision module output: %s", vision_result)

        # --- Recommendation Pipeline ---
        logger.info("Generating restoration recommendation...")
        recommendation = recommender.recommend(vision_result)

        # Output result
        print(json.dumps(recommendation, indent=2))

    except Exception as e:
        logger.exception("Unhandled exception occurred in restoration pipeline: %s", e)

if __name__ == "__main__":
    main()
