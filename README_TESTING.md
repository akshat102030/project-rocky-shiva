# Testing Guide

## Prerequisites

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Build the FAISS index:**
   ```bash
   python rag/build_index.py
   ```
   This will:
   - Read all markdown files from `data/knowledge/`
   - Split them into chunks
   - Generate embeddings using sentence-transformers
   - Create `rag/index.faiss` and `rag/index_metadata.json`

## Testing Retrieval

### Simple Test
```bash
python test_retrieval.py
```

This will test the example query:
```python
retriever = KnowledgeRetriever()
results = retriever.search("marble acid cleaning")
```

### Expected Results:
- ✅ Marble acid warning appears
- ✅ High similarity score (>0.5)
- ✅ Correct metadata (rock_type, source_file, section_title, matched_text)

### Manual Testing
You can also test directly in Python:
```python
from rag.knowledge_retriever import KnowledgeRetriever

retriever = KnowledgeRetriever()
results = retriever.search("marble acid cleaning")

for result in results:
    print(f"Rock Type: {result['rock_type']}")
    print(f"Section: {result['section_title']}")
    print(f"Score: {result['similarity_score']:.4f}")
    print(f"Text: {result['matched_text'][:200]}...")
    print()
```

## Running the Main Application

```bash
python main.py [image_path]
```

Note: The main application currently uses mock vision results. Replace the mock data with actual vision pipeline output when ready.

## Troubleshooting

### Index files not found
- Make sure you've run `python rag/build_index.py` first
- Check that `rag/index.faiss` and `rag/index_metadata.json` exist

### Import errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Make sure you're running from the project root directory

### Low similarity scores
- This is normal for some queries
- Try more specific queries related to the knowledge base content
- Check that the knowledge base files have content

