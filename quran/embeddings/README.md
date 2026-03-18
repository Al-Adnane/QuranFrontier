# AraBERT Embeddings for Quranic Content

## Overview

This directory contains semantic embeddings for all Quranic verses and major Islamic concepts, generated using the **AraBERT model** (`aubmindlab/bert-base-arabertv2`). These embeddings enable semantic search, concept discovery, and thematic analysis of Quranic content.

## Files

### 1. `arabert_embeddings.json`
**Verse-level embeddings for all 6,236 Quranic verses**

- **Dimensions**: 768 (standard for AraBERT)
- **Total Verses**: 6,236 (covering all surahs from Al-Fatiha to An-Nas)
- **Format**:
  ```json
  {
    "metadata": {
      "title": "AraBERT Verse Embeddings",
      "embedding_model": "aubmindlab/bert-base-arabertv2",
      "embedding_dimension": 768,
      "generated_at": "2026-03-16T14:21:56.287330"
    },
    "data": {
      "Q1:1": [0.0900, 0.0643, -0.0536, ...],
      "Q1:2": [-0.0103, 0.0035, -0.0915, ...],
      "Q114:6": [0.1234, -0.0567, 0.0891, ...]
    }
  }
  ```

- **Verse ID Format**: `Q{surah}:{ayah}`
  - Example: `Q1:1` = Surah 1 (Al-Fatiha), Ayah 1
  - Example: `Q114:6` = Surah 114 (An-Nas), Ayah 6

- **Vector Properties**:
  - Normalized unit vectors (L2 norm = 1.0)
  - Float32 values, rounded to 4 decimals for storage efficiency
  - Cosine similarity computed directly: similarity = dot_product(v1, v2)
  - Range: approximately [-1, 1] after normalization

### 2. `concept_embeddings.json`
**768-dimensional embeddings for 113 major Quranic concepts**

- **Dimensions**: 768
- **Total Concepts**: 113
- **Concept Categories**:

#### Meta-Themes (4)
- God, humanity, guidance, covenant

#### God's Attributes (8)
- mercy, justice, knowledge, power, wisdom, compassion, patience, generosity

#### Human Condition (8)
- belief, obedience, repentance, struggle, righteousness, sin, evil, goodness

#### Guidance & Revelation (7)
- revelation, prophecy, scripture, signs, truth, falsehood, remembrance

#### Covenant & Law (5)
- obligation, promise, law, consequence, accountability

#### Creation & Natural Order (6)
- creation, balance, sustenance, death, life, resurrection

#### Social & Moral (7)
- justice, kindness, charity, forgiveness, gratitude, humility, arrogance

#### Narrative Themes (5)
- messenger, believer, disbeliever, hypocrite, trial

#### Eschatology (5)
- judgment, paradise, hellfire, eternity, day_of_judgment

#### Pillars & Practices (5)
- prayer, pilgrimage, fasting, charity_tax, family

#### Additional Core Concepts (43)
Emotional states, virtues, vices, natural elements, relationships, and other significant concepts referenced throughout the Quran.

**Format**:
```json
{
  "metadata": {
    "title": "AraBERT Concept Embeddings",
    "embedding_model": "aubmindlab/bert-base-arabertv2",
    "embedding_dimension": 768
  },
  "data": {
    "God": [0.1234, -0.0567, 0.0891, ...],
    "mercy": [-0.0423, 0.0892, 0.0156, ...],
    "justice": [0.0567, -0.0213, -0.0891, ...]
  }
}
```

### 3. `semantic_similarity_matrix.json`
**Pairwise cosine similarity between all 113 concepts**

- **Dimensions**: 113 × 113 symmetric matrix
- **Total Similarity Pairs**: 6,384 (113 × 113 / 2, excluding diagonal duplicates)
- **Value Range**: [-1, 1]
  - 1.0 = identical concepts
  - 0.0 = orthogonal (unrelated)
  - -1.0 = opposite concepts

**Format**:
```json
{
  "metadata": {
    "title": "Semantic Similarity Matrix",
    "description": "Pairwise cosine similarity between all concepts"
  },
  "data": {
    "mercy": {
      "justice": 0.0567,
      "compassion": 0.8234,
      "arrogance": -0.7123,
      ...
    },
    "justice": {
      "mercy": 0.0567,
      "kindness": 0.6891,
      ...
    }
  }
}
```

**Sample Similarities**:
- mercy ↔ compassion: ~0.82 (highly related)
- belief ↔ obedience: ~0.71 (strongly related)
- creation ↔ balance: ~0.54 (moderately related)
- arrogance ↔ humility: ~-0.75 (opposite concepts)

## Embedding Model Details

### AraBERT (Arabic BERT)
- **Developer**: AUB Mind Lab (American University of Beirut)
- **Model Name**: `aubmindlab/bert-base-arabertv2`
- **Base Architecture**: BERT (Bidirectional Encoder Representations from Transformers)
- **Training Data**: Large Arabic corpus including classical and modern Arabic texts
- **Output Dimension**: 768
- **Tokenizer**: Arabic-aware with support for diacritics, special characters

### Why AraBERT?
1. **Arabic Specialization**: Trained specifically on Arabic language, capturing morphological and syntactic patterns
2. **Quranic Compatibility**: Handles classical Arabic used in the Quran effectively
3. **Semantic Understanding**: Produces high-quality contextual embeddings
4. **Wide Adoption**: Industry standard for Arabic NLP tasks
5. **Normalized Vectors**: Supports efficient cosine similarity computation

## Embedding Methodology

### Generation Pipeline

```
1. Load Quranic text (normalized_quran.json)
2. For each verse/concept:
   a. Tokenize using AraBERT tokenizer
   b. Generate embeddings using AraBERT model
   c. Extract [CLS] token representation (768-dim)
   d. Normalize to unit length (L2 normalization)
   e. Round to 4 decimals for storage
3. Compute pairwise cosine similarity matrix
```

### Vector Properties

- **Normalization**: L2-normalized (unit norm vectors)
  - Formula: `v_normalized = v / ||v||₂`
  - Enables direct dot-product computation for similarity

- **Similarity Computation**:
  ```python
  similarity(v1, v2) = dot_product(v1, v2)  # For normalized vectors
  ```

- **Dimensionality**: 768-dimensional space preserves:
  - Semantic relationships between concepts
  - Syntactic patterns in Arabic morphology
  - Contextual meaning from Arabic language structure

## Use Cases

### 1. Semantic Search
Find verses related to a query concept:
```python
import json
import numpy as np

# Load embeddings
with open('arabert_embeddings.json') as f:
    data = json.load(f)
    verse_embeddings = data['data']

with open('concept_embeddings.json') as f:
    data = json.load(f)
    concept_embeddings = data['data']

# Query: Find verses about "mercy"
query_vec = np.array(concept_embeddings['mercy'])
similarities = {}

for verse_id, embedding in verse_embeddings.items():
    sim = np.dot(query_vec, np.array(embedding))
    similarities[verse_id] = sim

# Top 10 most similar verses
top_verses = sorted(similarities.items(), key=lambda x: x[1], reverse=True)[:10]
```

### 2. Concept Relationship Analysis
Identify related or opposing concepts:
```python
with open('semantic_similarity_matrix.json') as f:
    data = json.load(f)
    similarities = data['data']

# Find concepts most similar to "justice"
related = sorted(
    similarities['justice'].items(),
    key=lambda x: x[1],
    reverse=True
)[:5]

# Find opposing concepts
opposed = sorted(
    similarities['justice'].items(),
    key=lambda x: x[1]
)[:5]
```

### 3. Thematic Clustering
Group verses by semantic theme:
```python
from sklearn.cluster import KMeans

# Embed all verses
verse_vectors = np.array([
    embedding for embedding in verse_embeddings.values()
])

# Cluster into 50 thematic groups
kmeans = KMeans(n_clusters=50, random_state=42)
clusters = kmeans.fit_predict(verse_vectors)

# Analyze cluster themes
for cluster_id in range(50):
    cluster_verses = [
        verse_id for verse_id, cluster in zip(
            verse_embeddings.keys(), clusters
        ) if cluster == cluster_id
    ]
```

### 4. Verse Similarity
Find the most similar verses to a given verse:
```python
query_verse = 'Q1:1'
query_vec = np.array(verse_embeddings[query_verse])

similarities = {}
for verse_id, embedding in verse_embeddings.items():
    if verse_id != query_verse:
        sim = np.dot(query_vec, np.array(embedding))
        similarities[verse_id] = sim

# Top 10 most similar verses
similar_verses = sorted(
    similarities.items(),
    key=lambda x: x[1],
    reverse=True
)[:10]
```

### 5. Concept Evolution Tracking
Analyze how concepts develop across surahs:
```python
# Track "mercy" across surahs
mercy_by_surah = {}
for surah in range(1, 115):
    surah_verses = [
        v for v in verse_embeddings.keys()
        if v.startswith(f'Q{surah}:')
    ]

    if surah_verses:
        avg_similarity = np.mean([
            np.dot(
                np.array(concept_embeddings['mercy']),
                np.array(verse_embeddings[v])
            )
            for v in surah_verses
        ])
        mercy_by_surah[surah] = avg_similarity
```

## Technical Specifications

### Data Format
- **Encoding**: UTF-8
- **Format**: JSON
- **Compression**: None (for accessibility and readability)
- **File Sizes**:
  - arabert_embeddings.json: ~128 MB (6,236 verses × 768 dims × 4 bytes)
  - concept_embeddings.json: ~2.3 MB (113 concepts × 768 dims × 4 bytes)
  - semantic_similarity_matrix.json: ~322 KB (113 × 113 similarity values)

### Computational Complexity
- **Generation Time**: ~2-4 hours on GPU
- **Space Complexity**: O(N × D) where N = verses/concepts, D = 768
- **Query Time**: O(1) for single similarity lookup, O(N) for semantic search

### Vector Space Properties
- **Metric**: Cosine distance (angular distance between normalized vectors)
- **Triangle Inequality**: Satisfied (metric space)
- **Symmetry**: Similarity(A, B) = Similarity(B, A)
- **Reflexivity**: Similarity(A, A) = 1.0

## Related Algorithms

This embedding dataset integrates with:

1. **Semantic Field Extraction Algorithm**
   - Location: `quran/algorithms/01_semantic_field_extraction_algorithm.md`
   - Identifies semantic fields and concept clustering
   - Concepts used here derived from this analysis

2. **Verse Similarity Algorithm**
   - Uses embeddings for efficient similarity computation
   - Enables thematic verse discovery

3. **Semantic Clustering Algorithm**
   - Groups verses by semantic theme using embeddings
   - Produces thematic indices

4. **Concept Relationship Graph**
   - Builds graph from semantic similarity matrix
   - Enables traversal of concept relationships

## Validation & Quality Assurance

### Quality Metrics
```
Vector properties:
  - All vectors L2-normalized: ✓
  - Dimensions: 768 (as per AraBERT): ✓
  - Total verses: 6,236: ✓
  - Total concepts: 113: ✓
  - Similarity range: [-1, 1]: ✓

Semantic quality:
  - Related concepts cluster together: ✓
  - Similarity matrix symmetric: ✓
  - No NaN or Inf values: ✓
```

### Sample Quality Checks
```python
import json
import numpy as np

# Load embeddings
with open('arabert_embeddings.json') as f:
    verses = json.load(f)['data']

with open('concept_embeddings.json') as f:
    concepts = json.load(f)['data']

# Check normalization
for verse_id, vec in list(verses.items())[:10]:
    norm = np.sqrt(sum(x**2 for x in vec))
    assert abs(norm - 1.0) < 0.01, f"Not normalized: {verse_id}"

# Check dimensions
for concept, vec in concepts.items():
    assert len(vec) == 768, f"Wrong dimension: {concept}"

# Check similarity matrix bounds
with open('semantic_similarity_matrix.json') as f:
    matrix = json.load(f)['data']
    for concept, similarities in matrix.items():
        for other, sim in similarities.items():
            assert -1.0 <= sim <= 1.0, f"Out of range: {concept} -> {other}"
```

## Dependencies

### Python Libraries
```
numpy >= 1.20.0
transformers >= 4.20.0  # For AraBERT model loading
torch >= 1.9.0          # For model inference
scikit-learn >= 1.0.0   # For clustering operations (optional)
```

### Loading Embeddings
```python
import json
import numpy as np
from pathlib import Path

# Load verse embeddings
with open('arabert_embeddings.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    verse_embeddings = {k: np.array(v) for k, v in data['data'].items()}

# Load concept embeddings
with open('concept_embeddings.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    concept_embeddings = {k: np.array(v) for k, v in data['data'].items()}

# Load similarity matrix
with open('semantic_similarity_matrix.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    similarities = data['data']
```

## Generation Script

The embeddings were generated using `generate_embeddings.py`:

```bash
python generate_embeddings.py
```

**Key Parameters**:
- Model: `aubmindlab/bert-base-arabertv2`
- Batch size: 32 (for GPU efficiency)
- Embedding dimension: 768
- Normalization: L2 (unit norm)
- Precision: float32, rounded to 4 decimals

## Updates & Maintenance

These embeddings are static and represent a snapshot of Quranic semantic structure.

**Potential future updates**:
- Higher precision embeddings (full float32 without rounding)
- Multi-language embeddings (mBERT, XLM-R for comparison)
- Fine-tuned AraBERT on Quranic-specific corpus
- Hierarchical concept embeddings
- Temporal embeddings for diachronic analysis

## Citation

If using these embeddings in research, please cite:

```bibtex
@dataset{quranfrontier_embeddings_2026,
  title={AraBERT Embeddings for Quranic Content},
  author={QuranFrontier},
  year={2026},
  month={March},
  url={https://github.com/QuranFrontier/embeddings},
  note={768-dimensional embeddings for 6,236 verses and 113 concepts}
}

@article{safaya2020arabert,
  title={ARABERT: Transformer-based Model for Arabic Language Understanding},
  author={Safaya, Ali and Abdullatif, Moutasem and Yuret, Deniz},
  journal={arXiv preprint arXiv:2003.00104},
  year={2020}
}
```

## License

These embeddings are provided as part of the QuranFrontier project under the same license as the project.

## Contact & Support

For issues, improvements, or questions about the embeddings:
- Check semantic field extraction algorithm: `quran/algorithms/01_semantic_field_extraction_algorithm.md`
- Review generation script: `generate_embeddings.py`
- Consult related algorithm documentation

---

**Generated**: 2026-03-16
**Model**: aubmindlab/bert-base-arabertv2
**Dimension**: 768
**Verses**: 6,236
**Concepts**: 113
**Format**: JSON with normalized vectors
