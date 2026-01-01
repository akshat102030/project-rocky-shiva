# Installation Guide

## Quick Install (Recommended)

**For macOS users getting "externally-managed-environment" error**, use the automated setup script:

```bash
cd "/Users/akshatdubey2003/Downloads/projects/Project Rocky shiva/old-rock-restoration-ai"
./setup.sh
```

This will:
- Create a virtual environment
- Install all dependencies
- Build the FAISS index
- Set everything up automatically

## Manual Installation

If you prefer to set up manually:

### Step 1: Create Virtual Environment

```bash
cd "/Users/akshatdubey2003/Downloads/projects/Project Rocky shiva/old-rock-restoration-ai"
python3 -m venv venv
```

### Step 2: Activate Virtual Environment

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Build the Index

```bash
python rag/build_index.py
```

### Step 2: Verify Installation

Check if packages are installed:

```bash
python3 -c "import numpy; import faiss; import sentence_transformers; print('✓ All packages installed!')"
```

### Step 3: Build the Index

Before using the system, build the FAISS index:

```bash
python3 rag/build_index.py
```

This will:
- Load knowledge base files
- Generate embeddings
- Create `rag/index.faiss` and `rag/index_metadata.json`

### Step 4: Test the System

```bash
python3 test_retrieval.py
```

## Using the System After Setup

Once the virtual environment is set up:

### Activate Virtual Environment

```bash
cd "/Users/akshatdubey2003/Downloads/projects/Project Rocky shiva/old-rock-restoration-ai"
source venv/bin/activate
```

### Run Commands

```bash
# Test retrieval
python test_retrieval.py

# Analyze rock image
python analyze_rock.py image.jpg "your query"

# Run main application
python main.py
```

### Deactivate When Done

```bash
deactivate
```

## Troubleshooting

### Permission Errors

If you get permission errors, try:

```bash
pip3 install --user -r requirements.txt
```

### pip Not Found

If `pip3` is not found:

```bash
# On macOS with Homebrew
brew install python3

# Or use python3 -m pip
python3 -m pip install -r requirements.txt
```

### Package Installation Fails

If specific packages fail to install:

```bash
# Install individually
pip3 install numpy
pip3 install faiss-cpu
pip3 install sentence-transformers
pip3 install pillow
```

### FAISS Installation Issues

If `faiss-cpu` fails to install:

```bash
# Try conda (if you have it)
conda install -c conda-forge faiss-cpu

# Or try building from source (advanced)
# See: https://github.com/facebookresearch/faiss
```

## Required Packages

The system needs these packages:

- `numpy>=1.24.0` - Numerical operations
- `faiss-cpu>=1.7.4` - Vector search (or `faiss-gpu` if you have CUDA)
- `sentence-transformers>=2.2.0` - Embeddings
- `pillow>=10.0.0` - Image processing

## After Installation

Once installed, you can run:

```bash
# Analyze rock image with query
python3 analyze_rock.py image.jpg "your query here"

# Run main application
python3 main.py

# Test retrieval
python3 test_retrieval.py
```

