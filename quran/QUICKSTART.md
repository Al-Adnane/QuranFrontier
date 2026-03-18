# 🚀 Quran Folder - Quick Start Guide

**Get started in 5 minutes**

---

## Prerequisites

- Python 3.9+
- pip package manager
- 2GB free disk space

---

## Installation (2 minutes)

### Step 1: Clone Repository

```bash
cd /Users/mac/Desktop/quranfrontier/quran
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Verify Installation

```bash
python -c "import json; print('✓ Installation successful')"
```

---

## Quick Examples (3 minutes)

### Example 1: Load Quran

```python
import json

with open('normalized_quran.json', 'r') as f:
    quran = json.load(f)

# Access Al-Fatiha:1
verse = quran['surahs'][0]['ayahs'][0]
print(f"{verse['surah']}:{verse['ayah']} - {verse['text']}")
```

### Example 2: Semantic Search

```bash
# Run semantic search example
cd examples
python semantic_search_example.py mercy --top-k 10
```

### Example 3: Run Tests

```bash
cd algorithms/tests
python -m pytest test_semantic_field_extractor.py -v
```

---

## Next Steps

### Try the Tutorials

1. **Semantic Search** - `notebooks/01_semantic_search.ipynb`
2. **Knowledge Graph** - `notebooks/02_knowledge_graph_queries.ipynb`
3. **Algorithm Usage** - `notebooks/03_algorithm_usage.ipynb`

### Explore the Documentation

- **Algorithms** - `algorithms/README.md`
- **Embeddings** - `embeddings/README.md`
- **Knowledge Graph** - `knowledge-graph/README.md`
- **Verification** - `verification/README.md`

### Run with Docker

```bash
docker-compose up -d
```

---

## Need Help?

- **Documentation:** See `README.md`
- **Examples:** See `examples/` directory
- **Tutorials:** See `notebooks/` directory
- **Issues:** Create an issue on GitHub

---

*Quick Start Guide - March 17, 2026*
