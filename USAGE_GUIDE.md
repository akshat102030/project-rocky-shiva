# Usage Guide: Image + Query Analysis

## Overview

The system now supports analyzing rock images with queries to identify problems and provide restoration recommendations.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Build the Knowledge Index
```bash
python rag/build_index.py
```

### 3. Analyze Rock Image with Query
```bash
python analyze_rock.py <image_path> "<query>"
```

## Examples

### Example 1: Marble with Acid Stains
```bash
python analyze_rock.py marble_stained.jpg "marble has acid stains, how to clean?"
```

**Expected Output:**
- Identifies rock type: marble
- Detects damage: acid stains
- Searches knowledge base for "marble acid stains"
- Returns: Warning about acids + safe cleaning methods (hydrogen peroxide)
- Provides dosage, concentration, and procedure

### Example 2: Granite with Surface Stains
```bash
python analyze_rock.py granite_dirty.png "surface stains and dirt on granite"
```

**Expected Output:**
- Identifies rock type: granite
- Detects damage: stains, dirt
- Searches knowledge base
- Returns: Recommended cleaning chemicals and procedures

### Example 3: Unknown Rock Type
```bash
python analyze_rock.py rock_image.jpg "yellowing and weathering visible"
```

**Expected Output:**
- Attempts to identify rock type from image
- If unknown, uses query to search knowledge base
- Returns: Relevant knowledge chunks and general recommendations

## Output Format

The system provides:

1. **Vision Analysis**
   - Rock type detection
   - Damage type identification
   - Severity estimation
   - Surface area estimation

2. **Knowledge Search Results**
   - Top relevant chunks from knowledge base
   - Similarity scores
   - Source information

3. **Restoration Recommendations**
   - Recommended chemical
   - Concentration and dosage
   - Application procedure
   - Safety warnings
   - Confidence scores

4. **JSON Output**
   - Full results saved to `<image_name>_analysis.json`

## Query Tips

### Good Queries
- ✅ "marble has acid stains, how to clean?"
- ✅ "granite surface stains and cracks"
- ✅ "sandstone weathering and erosion"
- ✅ "yellowing and aging on marble surface"

### Include Information
- Rock type (if known): "marble", "granite", "sandstone"
- Problem description: "stains", "cracks", "weathering", "dirt"
- Severity: "severe", "minor", "moderate"

## How It Works

1. **Image Analysis**
   - Validates image format
   - Attempts rock type detection (filename hints + future ML)
   - Analyzes query for damage keywords
   - Estimates severity and surface area

2. **Knowledge Retrieval**
   - Searches FAISS index with your query
   - Returns top relevant chunks
   - Includes similarity scores

3. **Recommendation Generation**
   - Combines vision analysis + knowledge search
   - Extracts chemical recommendations
   - Validates safety (blocks unsafe chemicals)
   - Calculates dosage based on surface area
   - Provides step-by-step procedure

4. **Safety Validation**
   - Checks if recommended chemical is safe for rock type
   - Blocks unsafe combinations (e.g., acids on marble)
   - Provides warnings and alternatives

## Troubleshooting

### Image Not Found
```
Error: Image file not found: <path>
```
**Solution:** Check the image path is correct

### Index Not Found
```
FileNotFoundError: FAISS index not found
```
**Solution:** Run `python rag/build_index.py` first

### Low Confidence Results
- Try more specific queries
- Include rock type in query
- Check that knowledge base has relevant content

### Unknown Rock Type
- Specify rock type in query: "marble with stains"
- System will still search knowledge base
- Review knowledge search results manually

## Advanced Usage

### Programmatic Usage
```python
from analyze_rock import RockAnalysisPipeline
from pathlib import Path

pipeline = RockAnalysisPipeline()
result = pipeline.analyze(
    Path("rock_image.jpg"),
    "marble has acid stains"
)

print(pipeline.format_output(result))
```

## Next Steps

For production use, consider:
- Training ML model for rock type classification
- Implementing actual image-based damage detection
- Adding scale detection for accurate surface area
- Integrating with camera/upload interface

