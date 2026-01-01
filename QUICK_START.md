# Quick Start Guide

## Step-by-Step Setup

### 1. Navigate to Project Directory
```bash
cd "/Users/akshatdubey2003/Downloads/projects/Project Rocky shiva/old-rock-restoration-ai"
```

### 2. Activate Virtual Environment

**Important:** You must activate the virtual environment first!

```bash
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt, like:
```
(venv) akshatdubey2003@Akshats-Laptop old-rock-restoration-ai %
```

### 3. Install Dependencies

Now that you're in the virtual environment, install packages:

```bash
pip install -r requirements.txt
```

### 4. Build the Index

```bash
python rag/build_index.py
```

### 5. Test the System

```bash
python test_retrieval.py
```

## Using the System

### Always Activate Virtual Environment First

```bash
source venv/bin/activate
```

### Run Commands

```bash
# Test retrieval
python test_retrieval.py

# Analyze rock image
python analyze_rock.py image.jpg "your query here"

# Run main application
python main.py
```

### Deactivate When Done

```bash
deactivate
```

## Troubleshooting

### "command not found: pip"
**Solution:** Activate the virtual environment first:
```bash
source venv/bin/activate
```

### "No module named 'numpy'"
**Solution:** Make sure you're in the virtual environment and install dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Virtual Environment Not Created Yet
If `venv` directory doesn't exist, create it:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

