# Python Version Requirements

## Python 3 Required

This project requires **Python 3.9 or higher**.

## Verification

### Check Python Version
```bash
python3 --version
# Should show: Python 3.9.x or higher
```

### Using Python 3 Explicitly

All scripts include `#!/usr/bin/env python3` shebang for direct execution.

To run scripts explicitly with Python 3:

```bash
# Method 1: Use python3 command
python3 analyze_rock.py image.jpg "query"

# Method 2: Use python3 -m
python3 -m rag.build_index

# Method 3: Direct execution (if executable)
./analyze_rock.py image.jpg "query"
```

## Python 3 Features Used

- Type hints with `typing` module
- `Union` types (Python 3.5+)
- `Optional` types (Python 3.5+)
- `tuple[int, int]` syntax (Python 3.9+)
- `list[str]` syntax (Python 3.9+)
- `pathlib.Path` (Python 3.4+)
- f-strings (Python 3.6+)
- Dataclasses (Python 3.7+)

## Installation with Python 3

```bash
# Create virtual environment with Python 3
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

## Troubleshooting

### "python" command points to Python 2
**Solution:** Use `python3` explicitly or set up an alias:
```bash
alias python=python3
```

### Import errors
**Solution:** Ensure you're using Python 3:
```bash
python3 -c "import sys; print(sys.version)"
```

### Virtual environment issues
**Solution:** Create venv with Python 3:
```bash
python3 -m venv venv
```

