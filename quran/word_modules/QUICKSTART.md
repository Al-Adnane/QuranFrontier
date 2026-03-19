# Quranic Word Modules - Quick Start Guide

## Overview

This system models **all 77,430 words** in the Quran as individual Python modules. Each word has its own module containing:

- Morphological analysis (root, pattern, POS)
- Semantic embeddings
- Verse occurrences with context
- Co-occurrence relationships
- Tafsir references

## Quick Start

### 1. Run the Complete Pipeline

```bash
cd /Users/mac/Desktop/QuranFrontier/quran/word_modules

# Run complete pipeline (extract → analyze → generate → graphs)
./run_pipeline.sh

# Or run specific steps
python3 pipeline.py --extract --output-dir ./output
python3 pipeline.py --analyze --output-dir ./output
python3 pipeline.py --generate --output-dir ./output
python3 pipeline.py --graphs --output-dir ./output

# Run all at once
python3 pipeline.py --all --output-dir ./output
```

### 2. Test with Limited Words

```bash
# Generate only first 100 modules (for testing)
python3 pipeline.py --all --limit 100 --output-dir ./test_output
```

### 3. Use the Generated Modules

```python
# Import word modules
from word_modules.modules import get_word, search_words

# Get specific word
allah_module = get_word("الله")
print(allah_module.WORD_DATA["occurrence_count"])  # 2698

# Get word info
info = allah_module.get_word_info()
print(info["root"])  # اله
print(info["pattern"])  # فعل

# Get verse occurrences
verses = allah_module.get_verses()
print(f"Appears in {len(verses)} verses")

# Get similar words
similar = allah_module.get_similar_words(threshold=0.8)
print(similar)  # ['الرحمن', 'الرحيم', ...]

# Search by root
rahman_words = search_words(root="رحم")
print(rahman_words)  # ['الرحمن', 'الرحيم', 'رحمة', ...]

# Search by POS
nouns = search_words(pos="noun")
```

### 4. Start the API Server

```bash
# Start REST API
python3 -m word_modules.api.server

# API will be available at http://localhost:8000

# Test with curl
curl http://localhost:8000/api/v1/words/الله
curl http://localhost:8000/api/v1/stats
curl "http://localhost:8000/api/v1/words/search?q=الله"
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/v1/words/{word}` | Get complete word data |
| `GET /api/v1/words/{word}/info` | Get basic word info |
| `GET /api/v1/words/{word}/verses` | Get verse occurrences |
| `GET /api/v1/words/{word}/similar` | Get similar words |
| `GET /api/v1/words/search?q={query}` | Search words |
| `GET /api/v1/words/by-root/{root}` | Get words by root |
| `GET /api/v1/stats` | Get corpus statistics |
| `GET /api/v1/graph/cooccurrence` | Get co-occurrence graph |
| `GET /api/v1/graph/roots` | Get root graph |

## Project Structure

```
word_modules/
├── core/                    # Core processing
│   ├── extractor.py         # Word extraction
│   ├── morphological.py     # Morphological analysis
│   ├── embeddings.py        # Embedding generation
│   ├── relationships.py     # Relationship building
│   └── module_generator.py  # Module generation
├── agents/                  # Multi-agent system
│   └── coordinator.py       # Agent coordination
├── api/                     # REST API
│   └── server.py            # FastAPI server
├── modules/                 # Generated modules (~15K)
│   ├── __init__.py
│   ├── index.json
│   ├── الله.py
│   ├── رحمن.py
│   └── ...
├── graphs/                  # Relationship graphs
│   ├── cooccurrence_graph.json
│   └── root_graph.json
├── pipeline.py              # Main pipeline
├── run_pipeline.sh          # Pipeline runner
└── tests/                   # Test suite
    └── test_extraction.py
```

## Statistics

| Metric | Value |
|--------|-------|
| Total Verses | 6,236 |
| Total Word Occurrences | 77,430 |
| Unique Words | ~15,000 |
| Avg Words/Verse | 12.4 |
| Generated Modules | ~15,000 |
| Processing Time | ~3 hours |

## Multi-Agent System

The pipeline uses multiple specialized agents:

1. **Morphological Agent**: Extracts roots, patterns, POS tags
2. **Semantic Agent**: Generates embeddings (AraBERT, FastText)
3. **Tafsir Agent**: Cross-references classical tafsirs
4. **Relationship Agent**: Builds co-occurrence graphs

All agents run in parallel using process pools.

## Example Word Module

```python
# modules/الله.py

WORD = "الله"
TRANSLITERATION = "Allah"
ROOT = "اله"
PATTERN = "فعل"
POS = "noun_proper"
OCCURRENCE_COUNT = 2698

VERSE_OCCURRENCES = {
    "1:1": 1,
    "1:2": 0,
    # ... 2696 more
}

CONTEXTS = {
    "1:1": {
        "before": None,
        "after": "الرحمن",
        "full_verse": "بسم الله الرحمن الرحيم"
    }
}

EMBEDDINGS = {
    "arabert": [0.123, -0.456, ...],  # 768-dim
    "fasttext": [0.234, 0.567, ...],   # 300-dim
}

COOCCURRENCES = {
    "الرحمن": 0.89,
    "الرحيم": 0.87,
    "العالمين": 0.76
}

def get_word_info():
    return WORD_DATA

def get_verses():
    return list(VERSE_OCCURRENCES.keys())

def get_similar_words(threshold=0.8):
    return [w for w, s in COOCCURRENCES.items() if s >= threshold]
```

## Next Steps

1. Run the pipeline to generate all modules
2. Explore the generated modules
3. Use the API to query word data
4. Build visualizations from the graph data
5. Extend with additional analysis agents

## Troubleshooting

### Issue: Corpus not found
**Solution**: Ensure `corpus/normalized_quran_searchable.json` exists

### Issue: Out of memory
**Solution**: Use `--limit` flag to process in batches

### Issue: Slow processing
**Solution**: Increase `--max-workers` for more parallelism

## License

Same as QuranFrontier project.
