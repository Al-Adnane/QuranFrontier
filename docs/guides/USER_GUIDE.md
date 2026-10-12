# 📖 Hadith Mathematics - User Guide

**Version**: 1.0  
**Date**: March 16, 2026  
**Audience**: Researchers, Scholars, Developers

---

## 1. GETTING STARTED

### **1.1 System Requirements**

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| **OS** | macOS/Linux/Windows | macOS/Linux |
| **Python** | 3.10+ | 3.14+ |
| **RAM** | 8 GB | 16 GB |
| **Disk** | 10 GB free | 50 GB free |
| **CPU** | 4 cores | 8+ cores |

---

### **1.2 Installation**

```bash
# Clone or navigate to project
cd /Users/mac/Desktop/QuranFrontier/hadith

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Verify installation
python3 -c "from hadith_math import HadithMathematicalTransformer; print('✓ Installation successful')"
```

---

### **1.3 Quick Start**

```bash
# Run complete pipeline
python3 run_hadith_transformation.py --all

# Start API server
python3 run_hadith_transformation.py --serve --port 8000

# Access dashboard
open http://localhost:8000/docs
```

---

## 2. CORE CONCEPTS

### **2.1 What is Hadith Mathematics?**

Hadith Mathematics applies rigorous mathematical formalization to hadith scholarship:

- **17 mathematical models** from 15+ fields
- **Bayesian authentication** instead of binary grading
- **Graph theory** for narrator networks
- **Information theory** for textual analysis
- **Machine learning** for pattern recognition

---

### **2.2 Key Components**

| Component | Purpose | Location |
|-----------|---------|----------|
| **Transformer** | Converts hadiths to math format | `src/hadith_math/transformer.py` |
| **Authentication** | Bayesian authentication | `src/hadith_math/authentication.py` |
| **Isnad Analysis** | Graph analysis | `src/hadith_math/isnad_analysis.py` |
| **API** | REST API | `src/hadith_math/api.py` |
| **Scripts** | Processing pipelines | `tools/scripts/` |
| **Data** | Results & models | `data/` |

---

## 3. USAGE GUIDE

### **3.1 Basic Usage**

**Transform Hadith Data**:
```bash
python3 run_hadith_transformation.py --transform \
  --input-dir data/raw \
  --output-dir data/mathematical
```

**Download Hadith Data**:
```bash
python3 tools/scripts/download_hadith_enhanced.py --source all
```

**Extract Mathematical Knowledge**:
```bash
python3 tools/scripts/comprehensive_math_extraction.py
```

**Run Advanced Models**:
```bash
python3 tools/scripts/complete_advanced_integration.py
```

**Verify Models**:
```bash
python3 tools/scripts/verify_mathematical_models.py
```

---

### **3.2 API Usage**

**Start API Server**:
```bash
python3 src/hadith_math/api.py --port 8000
```

**API Examples**:

```bash
# Get hadith by ID
curl http://localhost:8000/api/v1/hadith/bukhari_1

# Search hadiths
curl "http://localhost:8000/api/v1/hadith/search?q=prayer&grade=Sahih"

# Get isnad graph
curl http://localhost:8000/api/v1/isnad/bukhari_1/graph

# Get authentication analysis
curl -X POST "http://localhost:8000/api/v1/authentication/analyze?hadith_id=bukhari_1"

# Get statistics
curl http://localhost:8000/api/v1/statistics/corpus
```

**Python API Client**:
```python
import requests

# Get hadith
response = requests.get('http://localhost:8000/api/v1/hadith/bukhari_1')
hadith = response.json()

# Search
params = {'q': 'prayer', 'grade': 'Sahih'}
response = requests.get('http://localhost:8000/api/v1/hadith/search', params=params)
results = response.json()
```

---

### **3.3 Python API**

**Transform Hadith**:
```python
from hadith_math import HadithMathematicalTransformer

# Initialize
transformer = HadithMathematicalTransformer()

# Transform single hadith
hadith_data = {
    "id": "bukhari_1",
    "collection": "Sahih al-Bukhari",
    "arabic": "...",
    "english": "...",
    "isnad": [...],
    "grade": "Sahih"
}

hadith = transformer.transform_hadith(hadith_data)
print(f"Grade: {hadith.grade}")
print(f"Authenticity: {hadith.authenticity_prob}")
```

**Analyze Isnad**:
```python
from hadith_math import IsnadGraphAnalyzer

# Initialize
analyzer = IsnadGraphAnalyzer(transformer.narrator_graph)

# Find key narrators
key_narrators = analyzer.identify_key_narrators(top_n=20)

# Get bottlenecks
bottlenecks = analyzer.find_bottlenecks()
```

**Authenticate Hadith**:
```python
from hadith_math import HadithGrader

# Initialize
grader = HadithGrader()

# Grade hadith
grade, confidence = grader.grade_hadith(
    collection="Sahih al-Bukhari",
    chain_strength=0.95,
    chains=[...],
    matn_text="..."
)

print(f"Grade: {grade}")
print(f"Confidence: {confidence}")
```

---

## 4. DATA STRUCTURES

### **4.1 Hadith 7-Tuple**

```python
H = (I, M, G, S, C, T, R)

# Example
hadith = {
    "I": {  # Isnad
        "narrators": [...],
        "strength": 0.95
    },
    "M": {  # Matn
        "arabic": "...",
        "english": "...",
        "ruling_vector": [0.2, 0.2, 0.2, 0.2, 0.2]
    },
    "G": "Sahih",  # Grade
    "S": "Sahih al-Bukhari",  # Source
    "C": {  # Context
        "generation": 0,
        "location": "Madinah"
    },
    "T": ["Aqidah", "Adab"],  # Themes
    "R": []  # References
}
```

---

### **4.2 Output Files**

| File | Content | Size |
|------|---------|------|
| `hadith_mathematical.json` | Transformed hadiths | ~50 MB |
| `narrator_graph.graphml` | Narrator network | ~1 MB |
| `theme_index.json` | Theme classifications | ~500 KB |
| `quran_cross_ref.json` | Quran-Hadith links | ~200 KB |
| `comprehensive_extraction.json` | All extractions | ~10 MB |
| `complete_advanced_integration.json` | Model results | ~5 MB |

---

## 5. VISUALIZATION

### **5.1 Dashboard**

**Start Dashboard**:
```bash
cd hadith/visualization
python3 dashboard.py
```

**Access**: http://localhost:8050

**Features**:
- Real-time OCR progress
- Extraction statistics
- Grade distribution
- Integration metrics
- Network visualization

---

### **5.2 Network Graph**

**Generate Network Graph**:
```python
import networkx as nx
import matplotlib.pyplot as plt

# Load graph
G = nx.read_graphml('data/mathematical/narrator_graph.graphml')

# Draw
plt.figure(figsize=(12, 8))
nx.draw(G, with_labels=True, node_size=50)
plt.savefig('narrator_network.png')
```

---

## 6. TROUBLESHOOTING

### **6.1 Common Issues**

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| `FileNotFoundError` | Check file paths are absolute |
| `MemoryError` | Reduce batch size, increase RAM |
| `OCR too slow` | Already running at max speed (8-10 parallel) |
| `API not responding` | Check server is running on correct port |

---

### **6.2 Getting Help**

1. **Check Documentation**: See `README.md`, `QUICKSTART.md`
2. **Check Logs**: See `hadith/data/continuous_integration.log`
3. **Check API Docs**: http://localhost:8000/docs
4. **Review Code**: All code is well-commented

---

## 7. BEST PRACTICES

### **7.1 Data Management**

- ✅ Backup `data/` directory regularly
- ✅ Use version control for code
- ✅ Document any custom modifications
- ✅ Keep OCR output organized

### **7.2 Performance**

- ✅ Use batch processing for large datasets
- ✅ Run OCR at night (takes 2-4 hours)
- ✅ Monitor memory usage
- ✅ Close unused processes

### **7.3 Validation**

- ✅ Always verify extraction quality
- ✅ Compare with traditional scholarship
- ✅ Run verification tests regularly
- ✅ Document any discrepancies

---

## 8. ADVANCED TOPICS

### **8.1 Custom Models**

**Add Custom Model**:
```python
# Create new model class
class MyCustomModel:
    def __init__(self):
        pass
    
    def analyze(self, hadith):
        # Custom analysis
        return result

# Integrate
from hadith_math import HadithMathematicalTransformer

transformer = HadithMathematicalTransformer()
transformer.custom_model = MyCustomModel()
```

---

### **8.2 Batch Processing**

**Process Multiple Books**:
```bash
# Process all books in directory
for book in data/books/*.json; do
    python3 run_hadith_transformation.py \
      --transform \
      --input-dir "$book" \
      --output-dir data/mathematical
done
```

---

### **8.3 Export Results**

**Export to CSV**:
```python
import pandas as pd

# Load data
with open('data/extracted_knowledge/comprehensive_extraction.json') as f:
    data = json.load(f)

# Convert to dataframe
df = pd.DataFrame(data['extractions'])

# Export
df.to_csv('extractions.csv', index=False)
```

---

## 9. GLOSSARY

| Term | Definition |
|------|------------|
| **Isnad** | Chain of narration |
| **Matn** | Text content of hadith |
| **Sahih** | Authentic grade |
| **Hasan** | Good grade |
| **Da'if** | Weak grade |
| **Mawdu'** | Fabricated grade |
| **Thiqah** | Trustworthy narrator |
| **ʿAdālah** | Moral uprightness |
| **Ḍabṭ** | Precision/accuracy |
| **Bayesian** | Probability-based reasoning |

---

## 10. REFERENCES

### **Documentation**
1. `README.md` - Technical documentation
2. `QUICKSTART.md` - Quick start guide
3. `COMPLETE_MATHEMATICAL_METHODOLOGY.md` - Full methodology
4. `COMPARATIVE_ANALYSIS_FRAMEWORK.md` - Validation analysis

### **Academic Sources**
1. Ibn al-Salah. *Muqaddimah*
2. Al-Dhahabi. *Mizan al-I'tidal*
3. Brown, J.A.C. *Misquoting Muhammad* (2014)

---

**Document Status**: ✅ **Complete**  
**Version**: 1.0  
**Last Updated**: March 16, 2026
