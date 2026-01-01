# Rock Restoration AI

An intelligent system for analyzing rock images and providing comprehensive restoration recommendations using Retrieval Augmented Generation (RAG) and AI enhancement.

## Features

- 🖼️ **Image Analysis**: Analyze rock images to identify type, damage, and severity
- 🔍 **Knowledge Retrieval**: Search comprehensive knowledge base using FAISS vector search
- 🧪 **Chemical Recommendations**: Get detailed chemical lists with concentrations and quantities
- ⚠️ **Safety Validation**: Built-in safety gate to prevent unsafe chemical combinations
- 📄 **PDF Reports**: Generate downloadable conservation plans with all procedures
- 🤖 **AI Enhancement**: Optional AI-powered recommendations using Grok, OpenAI, or Anthropic APIs

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd old-rock-restoration-ai

# Run setup script
bash setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python rag/build_index.py
```

### 2. Basic Usage

```bash
# Activate virtual environment
source venv/bin/activate

# Analyze a rock image
python analyze_rock.py data/images/image.png "what is the problem and how to restore it?" --rock-type sandstone
```

### 3. Output

The system generates:
- **Terminal output**: Formatted analysis report
- **JSON file**: `image_analysis.json` with complete results
- **PDF file**: `image_conservation_plan.pdf` with detailed conservation plan

## Requirements

- Python 3.9 or higher
- See `requirements.txt` for dependencies

## Project Structure

```
old-rock-restoration-ai/
├── analyze_rock.py          # Main analysis pipeline
├── ai_knowledge_enhancer.py # AI API integration
├── pdf_generator.py         # PDF report generation
├── config.py               # Configuration
├── rag/                     # RAG system
│   ├── knowledge_retriever.py
│   └── build_index.py
├── recommender/             # Recommendation engine
│   ├── restoration_recommender.py
│   └── safety.py
├── vision/                  # Image processing
│   └── image_processor.py
├── data/
│   ├── knowledge/          # Knowledge base (markdown)
│   └── images/             # Sample images
└── utils/                  # Utilities
    └── logger.py
```

## AI Enhancement (Optional)

### Grok API (Free - Recommended)

1. Get API key from https://console.x.ai/
2. Set environment variable:
   ```bash
   export GROK_API_KEY="your-api-key"
   ```

### OpenAI or Anthropic

```bash
export OPENAI_API_KEY="your-key"
# OR
export ANTHROPIC_API_KEY="your-key"
```

## Documentation

- [Installation Guide](INSTALL.md)
- [Usage Guide](USAGE_GUIDE.md)
- [Grok API Setup](GROK_API_SETUP.md)
- [Quick Start](QUICK_START.md)

## Example

```bash
python analyze_rock.py data/images/image.png "marble has acid stains, how to clean?" --rock-type marble
```

**Output includes:**
- Rock type identification
- Damage assessment
- Recommended chemicals with concentrations
- Step-by-step procedures
- Safety warnings
- Complete PDF conservation plan

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

[Add your license here]

## Acknowledgments

Built with:
- [FAISS](https://github.com/facebookresearch/faiss) for vector search
- [Sentence Transformers](https://www.sbert.net/) for embeddings
- [ReportLab](https://www.reportlab.com/) for PDF generation

