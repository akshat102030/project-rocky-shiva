"""Image processing and analysis for rock restoration."""

from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
import logging

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from config import config
from utils.logger import setup_logger

logger = setup_logger(__name__, config.log_file, config.log_level)


class ImageProcessor:
    """Processes and analyzes images for rock restoration."""
    
    def __init__(self):
        """Initialize the image processor."""
        self.supported_formats = config.supported_formats
        self.image_size = config.image_size
    
    def validate_image(self, image_path: Path) -> bool:
        """
        Validate if the image file exists and is in a supported format.
        
        Args:
            image_path: Path to the image file
        
        Returns:
            True if valid, False otherwise
        """
        if not image_path.exists():
            logger.error(f"Image file not found: {image_path}")
            return False
        
        if image_path.suffix.lower() not in self.supported_formats:
            logger.error(
                f"Unsupported image format: {image_path.suffix}. "
                f"Supported formats: {self.supported_formats}"
            )
            return False
        
        return True
    
    def get_image_info(self, image_path: Path) -> Optional[Dict[str, Any]]:
        """
        Get basic information about an image.
        
        Args:
            image_path: Path to the image file
        
        Returns:
            Dictionary with image information or None if invalid
        """
        if not self.validate_image(image_path):
            return None
        
        try:
            stat = image_path.stat()
            return {
                "path": str(image_path),
                "name": image_path.name,
                "size_bytes": stat.st_size,
                "format": image_path.suffix.lower(),
                "exists": True
            }
        except Exception as e:
            logger.error(f"Error getting image info for {image_path}: {e}")
            return None
    
    def preprocess_image(self, image_path: Path) -> Optional[Dict[str, Any]]:
        """
        Preprocess image for analysis (placeholder for actual implementation).
        
        Args:
            image_path: Path to the image file
        
        Returns:
            Dictionary with preprocessing results
        """
        if not self.validate_image(image_path):
            return None
        
        logger.info(f"Preprocessing image: {image_path}")
        
        # Placeholder for actual image processing
        # In production, this would use libraries like PIL, OpenCV, etc.
        return {
            "status": "preprocessed",
            "image_path": str(image_path),
            "target_size": self.image_size
        }
    
    def analyze_rock_type(self, image_path: Path) -> Optional[str]:
        """
        Analyze image to determine rock type using basic heuristics.
        In production, this would use a trained ML model.
        
        Args:
            image_path: Path to the image file
        
        Returns:
            Predicted rock type or None if analysis fails
        """
        if not self.validate_image(image_path):
            return None
        
        logger.info(f"Analyzing rock type for: {image_path}")
        
        # Basic heuristic-based analysis (placeholder for ML model)
        # This is a simple implementation - in production, use a trained classifier
        try:
            if PIL_AVAILABLE:
                with Image.open(image_path) as img:
                    # Get basic image properties
                    width, height = img.size
                    mode = img.mode
                    
                    # Simple heuristic: analyze filename for hints
                    filename_lower = image_path.name.lower()
                    if 'marble' in filename_lower:
                        return 'marble'
                    elif 'granite' in filename_lower:
                        return 'granite'
                    elif 'sandstone' in filename_lower:
                        return 'sandstone'
                    
                    logger.info(f"Image analyzed: {width}x{height}, mode: {mode}")
                    # Return None to indicate manual identification needed
                    return None
            else:
                logger.warning("PIL not available, using filename-based detection")
                filename_lower = image_path.name.lower()
                if 'marble' in filename_lower:
                    return 'marble'
                elif 'granite' in filename_lower:
                    return 'granite'
                elif 'sandstone' in filename_lower:
                    return 'sandstone'
                return None
        except Exception as e:
            logger.error(f"Error analyzing image: {e}")
            return None
    
    def analyze_damage(self, image_path: Path, query: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze image to detect damage/problems and estimate severity.
        
        Args:
            image_path: Path to the image file
            query: Optional text query describing the problem
        
        Returns:
            Dictionary with damage analysis results
        """
        if not self.validate_image(image_path):
            return {
                "damage_detected": False,
                "damage_types": [],
                "severity": 0.0,
                "surface_area_cm2": 0.0,
                "notes": "Image validation failed"
            }
        
        logger.info(f"Analyzing damage for: {image_path}")
        
        # Extract damage information from query if provided
        damage_types = []
        severity = 0.5  # Default moderate severity
        
        if query:
            query_lower = query.lower()
            # Common damage types
            damage_keywords = {
                "stain": ["stain", "stained", "staining", "discoloration", "discolored"],
                "crack": ["crack", "cracked", "cracking", "fracture", "broken"],
                "weathering": ["weathering", "weathered", "erosion", "eroded", "worn"],
                "dirt": ["dirt", "dirty", "soiled", "soiling", "contamination"],
                "mold": ["mold", "mould", "fungus", "fungal", "mildew"],
                "acid": ["acid", "acidic", "corrosion", "corroded", "etching"],
                "oil": ["oil", "oily", "grease", "greasy"],
                "yellowing": ["yellow", "yellowing", "aged", "aging", "patina"]
            }
            
            for damage_type, keywords in damage_keywords.items():
                if any(keyword in query_lower for keyword in keywords):
                    damage_types.append(damage_type)
            
            # Estimate severity based on query words
            if any(word in query_lower for word in ["severe", "serious", "major", "extensive", "heavy"]):
                severity = 0.8
            elif any(word in query_lower for word in ["minor", "slight", "small", "little"]):
                severity = 0.3
            elif any(word in query_lower for word in ["moderate", "medium", "some"]):
                severity = 0.5
        
        # Estimate surface area (placeholder - would need actual image analysis)
        # Default to a reasonable estimate
        surface_area_cm2 = 500.0  # Default estimate
        
        if PIL_AVAILABLE:
            try:
                with Image.open(image_path) as img:
                    width, height = img.size
                    # Very rough estimate: assume image shows ~50cm x 50cm area
                    # This is a placeholder - real implementation would use scale detection
                    pixels_per_cm = min(width, height) / 50.0
                    surface_area_cm2 = (width / pixels_per_cm) * (height / pixels_per_cm)
                    logger.info(f"Estimated surface area: {surface_area_cm2:.2f} cm²")
            except Exception as e:
                logger.warning(f"Could not estimate surface area: {e}")
        
        return {
            "damage_detected": len(damage_types) > 0,
            "damage_types": damage_types if damage_types else ["general_deterioration"],
            "severity": severity,
            "surface_area_cm2": surface_area_cm2,
            "notes": f"Analysis based on query: {query[:100] if query else 'No query provided'}"
        }
    
    def analyze_image_complete(self, image_path: Path, query: Optional[str] = None) -> Dict[str, Any]:
        """
        Complete image analysis combining rock type and damage detection.
        
        Args:
            image_path: Path to the image file
            query: Optional text query describing the problem
        
        Returns:
            Dictionary with complete analysis results
        """
        if not self.validate_image(image_path):
            return {
                "success": False,
                "error": "Image validation failed"
            }
        
        rock_type = self.analyze_rock_type(image_path)
        damage_analysis = self.analyze_damage(image_path, query)
        
        # If rock type not detected from image, try to infer from query
        if not rock_type and query:
            query_lower = query.lower()
            if 'marble' in query_lower:
                rock_type = 'marble'
            elif 'granite' in query_lower:
                rock_type = 'granite'
            elif 'sandstone' in query_lower:
                rock_type = 'sandstone'
        
        # Use first damage type as primary, or default
        damage_type = damage_analysis["damage_types"][0] if damage_analysis["damage_types"] else "general_deterioration"
        
        return {
            "success": True,
            "rock_type": rock_type or "unknown",
            "damage_type": damage_type,
            "all_damage_types": damage_analysis["damage_types"],
            "severity": damage_analysis["severity"],
            "surface_area_cm2": damage_analysis["surface_area_cm2"],
            "image_info": self.get_image_info(image_path),
            "notes": damage_analysis["notes"]
        }

