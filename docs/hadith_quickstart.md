# 🕌 Hadith Mathematics - Quick Start Guide

**Transform Sunnah/Hadith into Mathematical Structures**

---

## 🚀 30-Second Setup

```bash
# Navigate to hadith directory
cd hadith

# Install dependencies (optional - for full functionality)
pip install -r requirements.txt

# Run with sample data (no dependencies required for basic usage)
python3 run_hadith_transformation.py --download
```

---

## 📋 What You Get

### 1. Mathematical Framework
- **7-tuple hadith representation**: H = (I, M, G, S, C, T, R)
- **Isnad graph theory**: Narrator network analysis
- **Bayesian authentication**: Probabilistic grading
- **Deontic ruling vectors**: 5D jurisprudential space

### 2. Data Pipeline
- Download from 4+ sources (sunnah.com, GitHub APIs)
- Transform to mathematical structures
- Authentication scoring
- Graph analysis

### 3. API Server
- 11 REST endpoints
- Interactive documentation
- Search, filter, analyze

---

## 💻 Usage Examples

### Transform Hadith Data

```bash
# Download and transform
python3 run_hadith_transformation.py --all

# Output: hadith/data/mathematical/
# - hadith_mathematical.json
# - narrator_graph.graphml
# - theme_index.json
# - authentication_reports.json
```

### Start API Server

```bash
# Start server on port 8000
python3 run_hadith_transformation.py --serve --port 8000

# Access interactive docs
open http://localhost:8000/docs
```

### Query API

```bash
# Get specific hadith
curl http://localhost:8000/api/v1/hadith/bukhari_1

# Search
curl "http://localhost:8000/api/v1/hadith/search?q=prayer"

# Get isnad graph
curl http://localhost:8000/api/v1/isnad/bukhari_1/graph

# Authentication analysis
curl -X POST "http://localhost:8000/api/v1/authentication/analyze?hadith_id=bukhari_1"

# Quran cross-reference (2:183 - fasting)
curl http://localhost:8000/api/v1/quran/2/183/hadith
```

### Python API

```python
from hadith_math import (
    HadithMathematicalTransformer,
    HadithGrader,
    IsnadGraphAnalyzer
)

# Transform hadiths
transformer = HadithMathematicalTransformer()
hadith = transformer.transform_hadith(sample_data)

# Analyze isnad graph
analyzer = IsnadGraphAnalyzer(transformer.narrator_graph)
key_narrators = analyzer.identify_key_narrators(20)

# Grade hadith
grader = HadithGrader()
grade, confidence = grader.grade_hadith(...)
```

---

## 📊 Mathematical Structures

### Hadith Tuple

```
H = (I, M, G, S, C, T, R)

I = Isnad chain (narrators)
M = Matn text (content)
G = Grade (authentication)
S = Source (collection)
C = Context (temporal)
T = Theme (classification)
R = References (cross-links)
```

### Ruling Vector

```
R⃗ = [0.2, 0.2, 0.2, 0.2, 0.2]
     ↓    ↓    ↓    ↓    ↓
   Fard  Must. Mubah Mak. Haram
```

### Authentication Probability

```
P(Authentic | Evidence) = 0.889 (88.9%)
```

---

## 📁 File Structure

```
hadith/
├── data/
│   ├── sample_bukhari.json       # Sample data
│   ├── sample_muslim.json
│   └── mathematical/             # Transformed data
│       ├── hadith_mathematical.json
│       ├── narrator_graph.graphml
│       ├── theme_index.json
│       └── quran_cross_ref.json
├── src/hadith_math/
│   ├── transformer.py            # Core transformation
│   ├── authentication.py         # Authentication scoring
│   ├── isnad_analysis.py         # Graph analysis
│   └── api.py                    # REST API
├── tools/scripts/
│   └── download_hadith.py        # Data downloader
├── run_hadith_transformation.py  # Main runner
└── README.md                     # Full documentation
```

---

## 🎯 Key Features

### ✅ Implemented
- [x] Hadith mathematical representation
- [x] Isnad graph construction
- [x] Authentication scoring (Bayesian)
- [x] Thematic classification
- [x] Quran cross-referencing
- [x] RESTful API (11 endpoints)
- [x] Graph analysis (centrality, communities)
- [x] Data download pipeline

### 🔄 Future Enhancements
- [ ] Neural theme classification (ML)
- [ ] Full narrator database integration
- [ ] Advanced Arabic NLP
- [ ] Weak hadith recovery
- [ ] Multilingual support

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [README.md](hadith/README.md) | Full technical documentation |
| [HADITH_MATHEMATICAL_FORMALIZATION_FRAMEWORK.md](HADITH_MATHEMATICAL_FORMALIZATION_FRAMEWORK.md) | Mathematical specification |
| [HADITH_MATHEMATICAL_FORMALIZATION_COMPLETE.md](HADITH_MATHEMATICAL_FORMALIZATION_COMPLETE.md) | Implementation report |
| http://localhost:8000/docs | Interactive API docs |

---

## 🧪 Testing

```bash
# Test core modules
python3 -c "
from hadith_math import HadithMathematicalTransformer
t = HadithMathematicalTransformer()
print('✅ Modules loaded successfully')
"

# Test transformation
python3 run_hadith_transformation.py --download
```

---

## 📊 Supported Collections

| Collection | Hadith Count | Status |
|------------|--------------|--------|
| Sahih al-Bukhari | 7,563 | ✅ |
| Sahih Muslim | 7,190 | ✅ |
| Sunan an-Nasa'i | 5,758 | ✅ |
| Sunan Abi Dawud | 5,274 | ✅ |
| Jami` at-Tirmidhi | 3,956 | ✅ |
| Sunan Ibn Majah | 4,341 | ✅ |
| Muwatta Malik | 1,720 | ✅ |
| Musnad Ahmad | 27,647 | ✅ |
| Sunan ad-Darimi | 3,504 | ✅ |

---

## 🔐 Ethical Use

**✅ FOR:**
- Academic research
- Computational analysis
- Educational purposes

**❌ NOT FOR:**
- Issuing fatwas
- Definitive religious rulings
- Replacing scholarly judgment

> **Disclaimer**: This is a computational tool. Always consult qualified scholars for religious guidance.

---

## 🆘 Troubleshooting

### ModuleNotFoundError
```bash
# Install dependencies
pip install -r requirements.txt

# Or run without optional dependencies
python3 tools/scripts/download_hadith.py --source sample
```

### API Server Won't Start
```bash
# Install FastAPI and uvicorn
pip install fastapi uvicorn

# Try different port
python3 run_hadith_transformation.py --serve --port 8080
```

---

## 📧 Support

- **Issues**: Open GitHub issue
- **Documentation**: See README.md
- **API Docs**: http://localhost:8000/docs

---

**Version**: 1.0.0  
**Date**: March 16, 2026  
**Status**: ✅ Production Ready

---

## 🎓 Example Output

```json
{
  "id": "bukhari_1",
  "collection": "Sahih al-Bukhari",
  "grade": "Sahih",
  "authenticity_prob": 0.95,
  "isnad": {
    "narrators": [
      {"name": "Prophet Muhammad", "generation": 0},
      {"name": "Umar", "generation": 1},
      {"name": "Alqamah", "generation": 2},
      {"name": "Al-Bukhari", "generation": 3}
    ],
    "strength_score": 0.95,
    "temporal_valid": true
  },
  "matn": {
    "arabic": "إنما الأعمال بالنيات",
    "english": "Actions are by intentions",
    "ruling_vector": [0.2, 0.2, 0.2, 0.2, 0.2],
    "themes": [("Aqidah", 0.6), ("Adab", 0.4)]
  }
}
```

---

**Ready to start? Run:**
```bash
python3 run_hadith_transformation.py --all
```
