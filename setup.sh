#!/bin/bash
# Setup script for Rock Restoration AI
# Creates virtual environment and installs dependencies

set -e  # Exit on error

echo "🚀 Setting up Rock Restoration AI..."

# Navigate to project directory
cd "$(dirname "$0")"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "✅ Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Build the index
echo "🔨 Building FAISS index..."
python rag/build_index.py

echo ""
echo "✨ Setup complete!"
echo ""
echo "To use the system:"
echo "  1. Activate the virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Run analysis:"
echo "     python analyze_rock.py image.jpg \"your query\""
echo ""
echo "  3. Deactivate when done:"
echo "     deactivate"

