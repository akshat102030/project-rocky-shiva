# Updated Usage Guide

## New Features

### 1. Manual Rock Type Input
You can now specify the rock type manually - no need to guess from the image!

### 2. Enhanced Chemical Recommendations
The system now provides:
- **Chemical Name**: Specific chemical recommended
- **Concentration**: Exact percentage (e.g., "1-3%", "2%")
- **Quantity**: Amount needed in ml (calculated based on surface area)
- **Application Time**: Duration in minutes
- **Step-by-step Procedure**: Detailed instructions

### 3. AI-Enhanced Knowledge (Optional)
The system can use AI APIs (OpenAI/Anthropic) to enhance recommendations with more detailed insights.

## Usage

### Basic Usage with Manual Rock Type

```bash
python analyze_rock.py <image_path> "<query>" --rock-type <type>
```

**Examples:**

```bash
# Marble restoration
python analyze_rock.py data/images/image.png "has acid stains, how to clean?" --rock-type marble

# Granite restoration
python analyze_rock.py data/images/image.png "surface stains and cracks" --rock-type granite

# Sandstone restoration
python analyze_rock.py data/images/image.png "weathering and erosion" --rock-type sandstone
```

### Without Rock Type (will try to detect)

```bash
python analyze_rock.py data/images/image.png "what is the problem and how to restore?"
```

## Output Format

The system now provides clear, structured output:

```
--- RESTORATION RECOMMENDATIONS ---

🧪 RECOMMENDED CHEMICAL: Hydrogen Peroxide
📊 CONCENTRATION: 1-3%
💧 QUANTITY NEEDED: 100 ml
⏱️  APPLICATION TIME: 5-10 minutes
📐 SURFACE AREA: 3333.33 cm²
📈 CONFIDENCE: 85.00%

⚠️  SAFETY WARNINGS:
  • No acids under any circumstances
  • Use soft cloths only

📋 STEP-BY-STEP PROCEDURE:
  1. Dry clean surface
  2. Apply diluted hydrogen peroxide
  3. Gently wipe
  4. Rinse immediately
```

## AI Enhancement (Optional)

To enable AI enhancement:

1. **Install AI package:**
   ```bash
   pip install openai
   # OR
   pip install anthropic
   ```

2. **Set API key:**
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   # OR
   export ANTHROPIC_API_KEY="your-api-key-here"
   ```

3. **Run analysis** (AI will automatically enhance if API key is set):
   ```bash
   python analyze_rock.py image.png "query" --rock-type marble
   ```

The AI enhancement provides:
- More detailed chemical recommendations
- Better quantity calculations
- Enhanced procedure steps
- Additional safety notes

## What You Get

1. **Chemical Name**: Exact chemical to use (e.g., "Hydrogen Peroxide", "Distilled Water + Neutral Soap")
2. **Concentration**: Specific percentage range (e.g., "1-3%", "Neutral pH ~7")
3. **Quantity**: Calculated amount in ml based on surface area
4. **Application Time**: Duration for treatment
5. **Procedure**: Step-by-step instructions
6. **Safety Warnings**: Important safety information
7. **Confidence Score**: How confident the system is in the recommendation

## Examples

### Example 1: Marble with Stains
```bash
python analyze_rock.py marble.jpg "has surface stains and discoloration" --rock-type marble
```

**Output will include:**
- Chemical: Hydrogen Peroxide
- Concentration: 1-3%
- Quantity: Calculated based on surface area
- Procedure: Specific steps for marble cleaning

### Example 2: Granite Restoration
```bash
python analyze_rock.py granite.png "needs restoration, has cracks" --rock-type granite
```

**Output will include:**
- Appropriate chemicals for granite
- Safe concentrations
- Step-by-step restoration procedure

## Notes

- **Rock Type**: Always specify `--rock-type` for best results
- **Surface Area**: Automatically estimated from image, or you can specify in query
- **AI Enhancement**: Works automatically if API key is set, falls back to rule-based if not
- **Safety**: All recommendations are validated against safety rules

