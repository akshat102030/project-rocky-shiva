# Pre-Test Checklist

## ✅ Code Readiness Check

### 1. Dependencies
- [x] `requirements.txt` updated with required packages
  - `sentence-transformers>=2.2.0`
  - `faiss-cpu>=1.7.4`
  - `numpy>=1.24.0`

### 2. Knowledge Base
- [x] Knowledge files exist in `data/knowledge/`
  - `granite.md`
  - `marble.md`
  - `sandstone.md`

### 3. Code Structure
- [x] `KnowledgeRetriever` supports default initialization: `KnowledgeRetriever()`
- [x] `build_index.py` includes `chunk_text` in metadata
- [x] `search()` method returns expected format with all metadata fields
- [x] Path handling uses absolute paths (fixed in `build_index.py`)
- [x] `main.py` has correct imports
- [x] `main.py` uses correct field names (`damage_type` not `damage`)

### 4. Configuration
- [x] `config.py` includes RAG directory paths
- [x] Default paths work correctly

## ⚠️ Before Testing

### Step 1: Install Dependencies
```bash
cd "/Users/akshatdubey2003/Downloads/projects/Project Rocky shiva/old-rock-restoration-ai"
pip install -r requirements.txt
```

### Step 2: Build Index
```bash
python rag/build_index.py
```

This will:
- Load markdown files from `data/knowledge/`
- Create embeddings
- Save `rag/index.faiss` and `rag/index_metadata.json`

### Step 3: Verify Index Files Created
```bash
ls -lh rag/index.faiss rag/index_metadata.json
```

Both files should exist and have reasonable sizes.

## 🧪 Testing Steps

### Test 1: Simple Retrieval
```bash
python test_retrieval.py
```

Expected output:
- Query executed successfully
- Results returned with marble acid warning
- High similarity scores
- Correct metadata

### Test 2: Direct Python Test
```python
from rag.knowledge_retriever import KnowledgeRetriever

retriever = KnowledgeRetriever()
results = retriever.search("marble acid cleaning")
print(f"Found {len(results)} results")
for r in results:
    print(f"Score: {r['similarity_score']:.4f}, Rock: {r['rock_type']}")
```

## 🔍 Potential Issues & Solutions

### Issue: `FileNotFoundError` for index files
**Solution:** Run `python rag/build_index.py` first

### Issue: `ImportError: faiss is required`
**Solution:** Install dependencies: `pip install faiss-cpu sentence-transformers numpy`

### Issue: `ModuleNotFoundError: No module named 'config'`
**Solution:** Make sure you're running from the project root directory

### Issue: Low similarity scores
**Solution:** This is normal. Scores depend on query relevance. Try more specific queries.

### Issue: Empty results
**Solution:** 
- Check that knowledge base files have content
- Verify index was built successfully
- Check logs for errors

## ✅ Ready to Test!

If all checklist items are checked, you're ready to run:
```bash
python test_retrieval.py
```

