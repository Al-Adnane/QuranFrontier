# 📖 HADITH - All Hadith Sciences

**Purpose:** Comprehensive repository of all sciences related to Hadith authentication, transmission, content analysis, and integration with Quranic principles.

**Mission**: Create a mathematically rigorous, computationally analyzable representation of Hadith literature that preserves 1,300 years of Islamic scholarly tradition while enabling modern computational analysis.

## 📁 Folder Structure

```
hadith/
├── sciences/                    # Hadith sciences & scholarship
│   ├── isnad-science/          # Chain of transmission analysis (Ilm al-Isnad)
│   ├── narrator-studies/       # Biographical evaluation (Ilm al-Rijal)
│   ├── text-criticism/         # Textual analysis (Diraya)
│   ├── authentication-methods/ # Grading systems (Sahih, Hasan, Da'if, etc.)
│   ├── collections/            # Major hadith collections (Sihah, Sunan, Musnad)
│   └── semantics/              # Meaning extraction from hadith
│
├── algorithms/                  # Computational formalizations
│   ├── 01_isnad_authentication_algorithm.md
│   ├── 02_narrator_reliability_algorithm.md
│   └── [other algorithmic specs]
│
├── embeddings/                  # Vector representations
│   ├── hadith_embeddings.json
│   ├── narrator_vectors.json
│   └── semantic_spaces.json
│
├── knowledge-graph/             # Neo4j relationships
│   ├── chain_relationships.cypher
│   ├── narrator_networks.json
│   └── thematic_connections.json
│
├── verification/                # Validation frameworks
│   ├── chain_authenticity.md
│   ├── narrator_grading.md
│   ├── content_verification.md
│   └── scholarly_consensus.md
│
├── corpus/
│   ├── Classical_Hadith_Database.txt
│   └── [hadith collections]
│
├── data/                        # Downloaded and transformed data
│   ├── raw/                    # Original hadith collections
│   └── mathematical/           # Mathematical representations
│
├── src/hadith_math/            # Core transformation engines
│   ├── transformer.py
│   ├── authentication.py
│   ├── isnad_analysis.py
│   └── api.py
│
├── scripts/                    # Processing scripts
├── run_hadith_transformation.py
├── requirements.txt
└── README.md
```

---

## 🔬 Hadith Sciences Covered

### 1. **Isnad Science (Chain of Transmission)**
- Transmission line analysis (Prophet → Companions → Followers → Later scholars)
- Chain integrity verification
- Discontinuity detection (Inqita', Mursal, etc.)
- Directed acyclic graph (DAG) modeling
- Historical transmission pathways

### 2. **Narrator Studies (Ilm al-Rijal)**
- Narrator biographical profiles
- Reliability assessment (Thiqah, Layyin, Majhul, etc.)
- Time period verification (lived during same era?)
- Meeting attestation (did they actually meet?)
- Scholarly consensus grading

### 3. **Text Criticism (Diraya)**
- Textual variants across different collections
- Wording differences and their significance
- Addition and omission analysis
- Meaning shifts across variants
- Internal consistency checks

### 4. **Authentication Methods**
- Sahih (authentic) grading criteria
- Hasan (good) designation rules
- Da'if (weak) classification system
- Fabricated (Mawdu') detection
- Graded hadith verification

### 5. **Major Collections**
- **Sihah Sittah** (Six Authentic Collections) - Bukhari, Muslim, Tirmidhi, Nasai, Abu Dawud, Ibn Majah
- **Musnad Ahmad** - Comprehensive narration collection
- **Sunan** - Collections by legal domain
- **Muwatta** - Imam Malik's documented practice

### 6. **Semantic Networks**
- Thematic groupings across collections
- Concept cross-references
- Jurisprudential implications
- Theological significance
- Prophetic guidance patterns

### 7. **Integration with Quranic Principles**
- Hadith as specification of Quranic commands
- Corroborating evidence relationships
- Temporal relationships (Quranic abrogation vs. hadith)
- Complementary meanings

---

## 🤖 Computational Resources

### Algorithms
- **Isnad Authentication** - Graph-theoretic validation of hadith chains
- **Narrator Reliability** - Bayesian probability model for credibility assessment
- **Textual Variant Analysis** - Algorithmic comparison of textual forms
- **Collection Chronology** - Temporal analysis of transmission networks
- **Semantic Extraction** - Meaning networks from hadith texts

### Knowledge Representations
- Neo4j relationship graphs for transmission chains
- Vector embeddings for semantic similarity
- Narrator reliability matrices
- Thematic concept maps
- Temporal transmission networks

### Verification Systems
- Chain authenticity verification
- Narrator credibility assessment
- Textual integrity checking
- Collection consistency validation
- Scholarly consensus verification

---

## 📊 Data Statistics

| Metric | Value |
|--------|-------|
| **Total Hadiths** | 30,000+ (authenticated) |
| **Unique Narrators** | 3,000+ |
| **Major Collections** | 6+ (Sihah Sittah) |
| **Average Chain Length** | 4-8 narrators |
| **Authentication Grades** | 8+ (Sahih to Mawdu') |
| **Time Period Covered** | ~800 years (1st-8th century AH) |
| **Scholarly Schools** | 4+ major madhabs |

---

## 🔗 Integration Points

### With Quranic Sciences
- **Specification Details** - Hadith clarifying Quranic commands
- **Corroborating Evidence** - Hadiths supporting Quranic principles
- **Temporal Relationships** - Naskh between Quran and Sunnah
- **Thematic Extensions** - Hadiths expanding on Quranic concepts

### With Science Domains
- **Medicine** - Prophetic medicine (Tibb al-Nabawi) from hadiths
- **Nutrition** - Dietary practices from authentic hadiths
- **Hygiene & Wellness** - Health practices documented in hadith
- **Astronomy** - Time-keeping and calendar hadiths
- **Natural Sciences** - Scientific statements in hadith

### With Legal Reasoning
- **Jurisprudential Basis** - Hadith as evidence (Dalil) in Islamic law
- **Madhab Differences** - How schools interpret same hadith
- **Modern Applications** - Applying classical hadith to contemporary issues
- **Comparative Jurisprudence** - Hadith in different legal schools

### With Traditions
- **Comparative Authentication** - How other traditions authenticate teachings
- **Cross-Cultural Hadith** - Similar transmission methods in other faiths
- **Narrative Transmission** - Story authentication methods across traditions

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd hadith
pip install -r requirements.txt
```

### 2. Run Complete Pipeline

```bash
# Download, transform, and analyze
python run_hadith_transformation.py --all

# Start API server
python run_hadith_transformation.py --serve --port 8000
```

### 3. Access API

Open http://localhost:8000/docs for interactive API documentation.

## 📊 Mathematical Framework

### Hadith Tuple Representation

Each hadith H is formally represented as a 7-tuple:

```
H = (I, M, G, S, C, T, R)

where:
  I = Isnad (chain of narration)
  M = Matn (text content)
  G = Grade (authentication level)
  S = Source (collection identifier)
  C = Context (historical/temporal data)
  T = Theme (topical classification)
  R = References (cross-references)
```

### Isnad Graph Theory

Narrator network is a directed acyclic graph (DAG):

```
Γ = (V, E, τ, ρ)

where:
  V = {narrators}
  E = {narration relationships}
  τ: V → ℤ (temporal function)
  ρ: V → [0, 1] (reliability score)
```

### Authentication Probability

Bayesian authentication model:

```
P(Authentic | Evidence) = P(E | Authentic) × P(Authentic) / P(E)
```

### Ruling Vector

Deontic classification in 5-dimensional space:

```
R⃗ = (w₁, w₂, w₃, w₄, w₅)

where:
  w₁ = Obligation (Fard/Wajib)
  w₂ = Recommendation (Mustahabb)
  w₃ = Permissibility (Mubah)
  w₄ = Dislike (Makruh)
  w₅ = Prohibition (Haram)

with Σwᵢ = 1
```

## 🔧 Usage Examples

### Download Hadith Data

```bash
# Download sample data
python scripts/download_hadith.py --source sample

# Download from external sources
python scripts/download_hadith.py --source all --output hadith/data
```

### Transform to Mathematical Format

```bash
python -m hadith_math.transformer \
    --input hadith/data/sample_bukhari.json \
    --output hadith/data/mathematical
```

### Query API

```bash
# Get specific hadith
curl http://localhost:8000/api/v1/hadith/bukhari_1

# Search hadiths
curl "http://localhost:8000/api/v1/hadith/search?q=prayer&grade=Sahih"

# Get isnad graph
curl http://localhost:8000/api/v1/isnad/bukhari_1/graph

# Get authentication analysis
curl -X POST "http://localhost:8000/api/v1/authentication/analyze?hadith_id=bukhari_1"

# Get hadiths by theme
curl http://localhost:8000/api/v1/theme/Fiqh/hadiths

# Get Quran cross-references
curl http://localhost:8000/api/v1/quran/2/183/hadith
```

### Python API Usage

```python
from hadith_math.transformer import HadithMathematicalTransformer
from hadith_math.authentication import HadithGrader
from hadith_math.isnad_analysis import IsnadGraphAnalyzer

# Transform hadiths
transformer = HadithMathematicalTransformer()
transformer.transform_collection(hadith_data)

# Analyze isnad graph
analyzer = IsnadGraphAnalyzer(transformer.narrator_graph)
key_narrators = analyzer.identify_key_narrators(top_n=20)

# Grade hadith
grader = HadithGrader()
grade, confidence = grader.grade_hadith(
    collection="Sahih al-Bukhari",
    chain_strength=0.95,
    chains=[...],
    matn_text="..."
)
```

## 📈 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/hadith/{id}` | GET | Get specific hadith |
| `/api/v1/hadith/search` | GET | Search hadiths with filters |
| `/api/v1/isnad/{id}/graph` | GET | Get isnad chain graph |
| `/api/v1/isnad/narrator/{name}/network` | GET | Get narrator network |
| `/api/v1/authentication/analyze` | POST | Analyze authentication |
| `/api/v1/theme/{name}/hadiths` | GET | Get hadiths by theme |
| `/api/v1/themes` | GET | List all themes |
| `/api/v1/quran/{surah}/{ayah}/hadith` | GET | Get hadith for Quran verse |
| `/api/v1/statistics/corpus` | GET | Corpus statistics |
| `/api/v1/mathematics/{id}/formalization` | GET | Mathematical formalization |

## 🎯 Collections Supported

| Collection | Arabic | Status |
|------------|--------|--------|
| Sahih al-Bukhari | صحيح البخاري | ✅ Supported |
| Sahih Muslim | صحيح مسلم | ✅ Supported |
| Sunan an-Nasa'i | سنن النسائي | ✅ Supported |
| Sunan Abi Dawud | سنن أبي داود | ✅ Supported |
| Jami` at-Tirmidhi | جامع الترمذي | ✅ Supported |
| Sunan Ibn Majah | سنن ابن ماجه | ✅ Supported |
| Muwatta Malik | موطأ مالك | ✅ Supported |
| Musnad Ahmad | مسند أحمد | ✅ Supported |
| Sunan ad-Darimi | سنن الدارمي | ✅ Supported |

## 📊 Analysis Features

### Graph Analysis
- **Centrality Measures**: Degree, betweenness, closeness, PageRank
- **Community Detection**: Narrator clusters and schools
- **Bottleneck Identification**: Critical transmission points
- **Temporal Analysis**: Generation-based layering
- **Vulnerability Assessment**: Chain weakness detection

### Authentication Analysis
- **Bayesian Scoring**: Probabilistic authentication
- **Multi-Chain Reinforcement**: Corroboration analysis
- **Scholar Evaluation Aggregation**: Weighted scholarly opinions
- **Automated Grading**: ML-based classification

### Thematic Analysis
- **Multi-Label Classification**: Multiple themes per hadith
- **Hierarchical Taxonomy**: Organized theme structure
- **Cross-Collection Indexing**: Thematic aggregation

## 🔬 Mathematical Formalization

See [HADITH_MATHEMATICAL_FORMALIZATION_FRAMEWORK.md](../HADITH_MATHEMATICAL_FORMALIZATION_FRAMEWORK.md) for complete mathematical specification including:

- Formal definitions and theorems
- Algorithm specifications
- Probability models
- Graph-theoretic foundations
- Verification framework

## 🧪 Testing

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=hadith_math --cov-report=html
```

## 📝 Data Sources

This project aggregates data from multiple open sources:

1. **sunnah.com** - Primary hadith collections
2. **github.com/ahmedbaset/hadith-json** - JSON formatted hadiths
3. **github.com/mhashim6/open-hadith-data** - SQLite databases
4. **github.com/fawazahmed0/hadith-api** - Multilingual API

## 🔐 Ethical Considerations

This system is designed for **academic and research purposes**:

- ❌ **NOT** for issuing fatwas (religious rulings)
- ❌ **NOT** for definitive theological determinations
- ✅ **FOR** scholarly research and analysis
- ✅ **FOR** educational and academic study
- ✅ **FOR** computational analysis of Islamic texts

**Always consult qualified scholars for religious guidance.**

## 📚 Documentation

- [Mathematical Framework](../HADITH_MATHEMATICAL_FORMALIZATION_FRAMEWORK.md)
- [API Documentation](http://localhost:8000/docs) (after starting server)
- [Authentication Models](src/hadith_math/authentication.py)
- [Graph Analysis](src/hadith_math/isnad_analysis.py)

## 🤝 Contributing

Contributions welcome! Please see main project CONTRIBUTING.md for guidelines.

## 📄 License

This project follows the same license as the main QuranFrontier project.

## 📧 Contact

For questions or collaboration, please open an issue or contact the QuranFrontier team.

## 🙏 Acknowledgments

This work builds upon:
- Classical hadith scholarship of Al-Bukhari, Muslim, and others
- Modern hadith research by Al-Albani, Ibn Hajar, and contemporary scholars
- Open-source hadith data projects
- The broader QuranFrontier mathematical formalization initiative

---

**Version**: 1.0.0
**Date**: March 16, 2026
**Status**: Production Ready
