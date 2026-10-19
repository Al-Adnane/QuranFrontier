# Quranic Word Modules - Architecture Document

## Executive Summary

This system implements **individual module modeling** for all **77,430 words** in the Quran across **6,236 verses**. Instead of treating the Quran as a corpus of verses, we model each unique word (~15,000) as its own Python module with complete linguistic, semantic, and contextual data.

## Design Philosophy

### Why Module-Per-Word?

Traditional NLP approaches treat words as tokens in a corpus. This system treats each word as a **first-class entity** with:

- **Identity**: Each word has its own Python module
- **Memory**: Complete occurrence history across all verses
- **Relationships**: Co-occurrence with other words
- **Analysis**: Morphological, semantic, and tafsir data
- **Embeddings**: Multiple vector representations

### Multi-Agent Architecture

We use multiple specialized agents working in parallel:

```
┌─────────────────────────────────────────────────────────────┐
│                    COORDINATOR                              │
│              (Orchestrates all agents)                      │
└────────┬────────┬────────┬────────┬─────────────────────────┘
         │        │        │        │
    ┌────▼───┐ ┌──▼───┐ ┌──▼───┐ ┌──▼────┐
    │Morph   │ │Seman-│ │Tafsir│ │Relat- │
    │Agent   │ │tic   │ │Agent │ │ionship│
    │        │ │Agent │ │      │ │Agent  │
    └────────┘ └──────┘ └──────┘ └───────┘
    - Roots    - Embed-  - Cross   - Co-occur
    - Patterns - dings   - refs    - rences
    - POS      - Simil-  - Inter-  - Graphs
               - arity   - pret
```

## System Components

### 1. Word Extractor (`core/extractor.py`)

**Purpose**: Extract all words from Quran corpus

**Input**: `corpus/normalized_quran_searchable.json` (6,236 verses)
**Output**: ~77,430 word occurrences → ~15,000 unique words

**Process**:
1. Load Quran corpus
2. Normalize Arabic text (remove diacritics, normalize alef)
3. Tokenize verses into words
4. Track occurrences with context
5. Deduplicate

**Key Features**:
- Arabic text normalization
- Context preservation (before/after words)
- Verse position tracking
- Statistics generation

### 2. Morphological Analyzer (`core/morphological.py`)

**Purpose**: Analyze Arabic word structure

**Features**:
- Root extraction (الجذر الثلاثي)
- Pattern identification (الوزن)
- POS tagging
- Morphological features (gender, number, case)

**Algorithm**:
1. Check common Quranic roots dictionary
2. Apply heuristic pattern matching
3. Remove prefixes/suffixes
4. Identify weak letters

**Example**:
```
Input: "الرحمن"
Root: "رحم"
Pattern: "فعلان"
POS: noun
Gender: masculine
```

### 3. Module Generator (`core/module_generator.py`)

**Purpose**: Generate individual Python modules for each word

**Output**: ~15,000 Python files

**Module Structure**:
```python
# modules/الله.py
WORD = "الله"
ROOT = "اله"
PATTERN = "فعل"
POS = "noun_proper"
OCCURRENCE_COUNT = 2698
VERSE_OCCURRENCES = {"1:1": 1, "1:2": 0, ...}
CONTEXTS = {...}
EMBEDDINGS = {...}
COOCCURRENCES = {...}

def get_word_info(): ...
def get_verses(): ...
def get_similar_words(): ...
```

### 4. Multi-Agent Coordinator (`agents/coordinator.py`)

**Purpose**: Orchestrate parallel processing

**Agents**:

| Agent | Function | Output |
|-------|----------|--------|
| Morphological | Root/pattern extraction | MorphologicalAnalysis |
| Semantic | Embedding generation | 768-dim vectors |
| Tafsir | Cross-reference tafsirs | Tafsir references |
| Relationship | Build co-occurrence | Word graphs |

**Parallelization**:
- Uses `ThreadPoolExecutor` for I/O bound tasks
- Uses `ProcessPoolExecutor` for CPU bound tasks
- Configurable worker count (default: CPU count)
- Checkpointing for long-running tasks

### 5. API Server (`api/server.py`)

**Purpose**: REST API for word module access

**Endpoints**:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/words/{word}` | GET | Get word data |
| `/api/v1/words/search` | GET | Search words |
| `/api/v1/words/{word}/similar` | GET | Similar words |
| `/api/v1/words/by-root/{root}` | GET | Words by root |
| `/api/v1/graph/cooccurrence` | GET | Co-occurrence graph |
| `/api/v1/stats` | GET | Corpus statistics |

## Data Flow

```
┌────────────────────────────────────────────────────────────┐
│  INPUT: Quran Corpus (6,236 verses, 77,430 words)         │
└──────────────────────┬─────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────┐
│  STEP 1: Word Extraction                                   │
│  - Tokenize verses                                         │
│  - Normalize Arabic                                        │
│  - Track occurrences                                       │
└──────────────────────┬─────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────┐
│  STEP 2: Multi-Agent Analysis (Parallel)                   │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          │
│  │ Morph   │ │ Semantic│ │ Tafsir  │ │ Relation│          │
│  │ Agent   │ │ Agent   │ │ Agent   │ │ ship    │          │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘          │
└──────────────────────┬─────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────┐
│  STEP 3: Module Generation (~15,000 modules)               │
│  - Generate Python files                                   │
│  - Create index                                            │
│  - Build import system                                     │
└──────────────────────┬─────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────┐
│  STEP 4: Graph Building                                    │
│  - Co-occurrence graphs                                    │
│  - Root-based graphs                                       │
│  - Semantic similarity                                     │
└──────────────────────┬─────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────┐
│  OUTPUT: Word Modules + API + Graphs                       │
└────────────────────────────────────────────────────────────┘
```

## Storage Architecture

### File Structure

```
word_modules/
├── research/science/ops/artifacts/output/
│   ├── data/
│   │   ├── extracted_words.json      # Raw extraction
│   │   └── agent_results.json        # Agent outputs
│   ├── modules/                      # ~15,000 Python files
│   │   ├── __init__.py
│   │   ├── index.json
│   │   ├── الله.py
│   │   ├── الرحمن.py
│   │   └── ...
│   └── graphs/
│       ├── cooccurrence_graph.json
│       └── root_graph.json
```

### Module Index

The `index.json` provides O(1) word lookup:

```json
{
  "metadata": {
    "total_words": 15000,
    "generated_at": "2026-03-19T..."
  },
  "words": {
    "الله": {
      "word": "الله",
      "filename": "Allah.py",
      "occurrences": 2698,
      "root": "اله",
      "pos": "noun_proper"
    }
  }
}
```

## Performance Characteristics

| Metric | Value |
|--------|-------|
| Total Words | 77,430 |
| Unique Words | ~15,000 |
| Modules Generated | ~15,000 |
| Processing Time | ~3 hours |
| Parallel Workers | CPU count (default) |
| Memory Usage | ~2 GB peak |
| Disk Usage | ~800 MB |

### Optimization Strategies

1. **Batch Processing**: Process words in batches of 100
2. **Checkpointing**: Save progress every 1,000 words
3. **Caching**: Cache morphological analyses
4. **Lazy Loading**: Load modules on demand via API

## Usage Patterns

### Pattern 1: Direct Module Access

```python
from word_modules.modules import get_word

allah = get_word("الله")
print(allah.OCCURRENCE_COUNT)  # 2698
print(allah.ROOT)  # اله

verses = allah.get_verses()
# ['1:1', '1:2', '2:2', ...]
```

### Pattern 2: Root-Based Analysis

```python
from word_modules.modules import search_words

# All words from root "رحم"
rahman_words = search_words(root="رحم")
# ['الرحمن', 'الرحيم', 'رحمة', ...]

# Analyze semantic field
for word in rahman_words:
    module = get_word(word)
    print(f"{word}: {module.OCCURRENCE_COUNT} occurrences")
```

### Pattern 3: API Query

```python
import requests

# Get word data
response = requests.get("http://localhost:8000/api/v1/words/الله")
data = response.json()

# Search
response = requests.get("http://localhost:8000/api/v1/words/search?q=الرحم")
results = response.json()
```

## Extensibility

### Adding New Agents

```python
class CustomAgent:
    def process(self, word: str, word_data: Dict) -> AgentResult:
        # Custom analysis
        return AgentResult(...)

# Register with coordinator
coordinator = MultiAgentCoordinator()
coordinator.agents["custom"] = CustomAgent()
```

### Adding New Embeddings

```python
# In module generator
EMBEDDINGS = {
    "arabert": [...],
    "fasttext": [...],
    "custom": [...]  # New embedding
}
```

## Testing Strategy

1. **Unit Tests**: Individual component testing
2. **Integration Tests**: Pipeline stage testing
3. **Validation**: Compare against known Quranic statistics
4. **Performance**: Benchmark extraction and generation

## Future Enhancements

1. **Real-time Updates**: Incremental module updates
2. **Distributed Processing**: Scale across multiple machines
3. **Graph Database**: Neo4j integration for relationships
4. **Visualization**: Web-based word explorer
5. **ML Models**: Train on word relationships

## Conclusion

This architecture enables unprecedented granularity in Quranic text analysis. By treating each word as a first-class entity with its own module, we enable:

- Fine-grained linguistic analysis
- Semantic relationship mapping
- Cross-reference with tafsirs
- Machine learning on word patterns
- Interactive exploration

The multi-agent approach ensures scalability and extensibility while maintaining data integrity.
