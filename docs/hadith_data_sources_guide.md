# 🕌 Hadith Mathematics - Data Sources Integration Guide

**Complete guide to downloading and integrating hadith data from multiple sources**

**Date**: March 16, 2026  
**Version**: 1.1.0

---

## 📊 Available Data Sources

### 1. Sunnah.com ⭐ Primary Source

**URL**: https://sunnah.com

**Collections** (15 total):
- **9 Primary**: Bukhari, Muslim, Nasa'i, Abi Dawud, Tirmidhi, Ibn Majah, Malik, Ahmad, Darimi
- **6 Secondary**: 40 Nawawi, Riyad as-Salihin, Al-Adab Al-Mufrad, Shamail, Bulugh al-Maram, Hisn al-Muslim

**Languages**: English, Arabic, Urdu, Bangla

**Features**:
- ✅ Advanced search with operators
- ✅ Cross-references between collections
- ✅ Grading information
- ✅ Arabic text with translations

**Access Methods**:
```python
# Using enhanced downloader
python tools/scripts/download_hadith_enhanced.py --source sunnah --output hadith/data

# API integration (via Developers page)
# Note: Check sunnah.com/developers for API documentation
```

**Search Syntax**:
```
"pledge allegiance"    # Exact phrase
test*                  # Wildcard search
swore~                 # Fuzzy matching
pledge^4 hijrah        # Term boosting
("x" OR "y") AND z     # Boolean operators
```

---

### 2. HadeethEnc.com (IslamHouse) ⭐ Multilingual Source

**URL**: https://hadeethenc.com

**Collections**:
- Sahih al-Bukhari
- Sahih Muslim
- Four Books of Sunan
- Other authenticated sources

**Languages**: **73+ languages** including:
Arabic, English, Urdu, Spanish, Indonesian, French, Turkish, Russian, Chinese, and many more

**Data Formats**:
- 📄 PDF (multi-part, 7-9 parts per language)
- 📊 Excel (single file per language)

**GitHub API**: https://github.com/IslamHouse-API
- 200+ million API calls
- Open data initiative

**Access Methods**:
```python
# Download Excel file (Arabic)
python tools/scripts/download_hadith_enhanced.py --source hadeethenc --language ar

# Download PDF parts
python tools/scripts/download_hadith_enhanced.py --source hadeethenc --language en
```

**License Terms**:
1. ✅ No modification of content
2. ✅ Must credit HADEETHENC.COM
3. ✅ Include version numbers
4. ✅ Keep translation info intact
5. ❌ No inappropriate ads when republishing

---

### 3. GitHub Open Datasets

#### 3.1 ahmedbaset/hadith-json
**URL**: https://github.com/ahmedbaset/hadith-json

**Collections**: 17 books
**Format**: JSON
**Hadith Count**: 50,884

**Download**:
```bash
# Direct from raw GitHub
https://raw.githubusercontent.com/ahmedbaset/hadith-json/main/data/{book}.json

# Books: bukhari, muslim, bukhari_adab, abu_dawud, tirmidhi, 
#        nasai, nasai_kubra, ibn_majah, muwatta, ahmad, 
#        ahmad_shakir, darimi, tabarani_awsat, tabarani_kabir, 
#        saghir, bayhaqi_kubra, bayhaqi_shuab
```

#### 3.2 mhashim6/open-hadith-data
**URL**: https://github.com/mhashim6/open-hadith-data

**Collections**: 9 books
**Format**: SQLite, CSV
**Features**: Diacritics (tashkeel)

**Download**:
```bash
# SQLite database
https://github.com/mhashim6/open-hadith-data/raw/main/hadith.db
```

#### 3.3 fawazahmed0/hadith-api
**URL**: https://github.com/fawazahmed0/hadith-api

**Collections**: Multiple
**Languages**: Arabic, English, Indonesian, etc.
**Format**: JSON via CDN

**Download**:
```bash
# Via jsDelivr CDN
https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@master/hadith/{lang}/{book}.json
```

#### 3.4 abdelrahmaan/hadith-data-sets
**URL**: https://github.com/abdelrahmaan/hadith-data-sets

**Collections**: 9 books
**Hadith Count**: 62,169
**Format**: JSON (with/without tashkeel)

---

### 4. Academic Corpora

#### Leeds-King Saud University Hadith Corpus
**URL**: https://github.com/shathatm/lk-hadith-corpus

**Features**:
- Arabic-English parallel texts
- Academic research quality
- Annotated for NLP

---

## 🚀 Download Scripts

### Enhanced Downloader (Recommended)

```bash
cd hadith

# Download from all sources
python tools/scripts/download_hadith_enhanced.py --source all --output hadith/data

# Download from Sunnah.com only
python tools/scripts/download_hadith_enhanced.py --source sunnah

# Download from HadeethEnc (Arabic Excel)
python tools/scripts/download_hadith_enhanced.py --source hadeethenc --language ar

# Create sample dataset
python tools/scripts/download_hadith_enhanced.py --source sample
```

### Original Downloader

```bash
# Download sample data
python tools/scripts/download_hadith.py --source sample

# Download from GitHub repositories
python tools/scripts/download_hadith.py --source hadith_json

# Download SQLite database
python tools/scripts/download_hadith.py --source open_hadith
```

---

## 📥 Direct Download URLs

### Sunnah.com Collections
```
https://sunnah.com/{collection}

Collections: bukhari, muslim, nasai, abudawud, tirmidhi, 
             ibnmajah, malik, ahmad, darimi, 40nawawi, 
             riyadussalihin, adab, shamail, bulugh, hisn
```

### HadeethEnc Downloads
```
# Excel
https://hadeethenc.com/{lang}/download/excel

# PDF Parts
https://hadeethenc.com/{lang}/download/pdf/part{1-9}

Languages: ar, en, ur, es, id, fr, tr, ru, zh, ... (73+)
```

### GitHub Raw Data
```bash
# hadith-json (17 books)
https://raw.githubusercontent.com/ahmedbaset/hadith-json/main/data/{book}.json

# open-hadith-data (SQLite)
https://github.com/mhashim6/open-hadith-data/raw/main/hadith.db

# hadith-api-info (multilingual)
https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@master/hadith/{lang}/{book}.json
```

---

## 🔄 Integration Workflow

### Step 1: Download Data

```bash
# Create data directory
mkdir -p hadith/data/{raw,mathematical}

# Download from preferred source
python tools/scripts/download_hadith_enhanced.py --source all
```

### Step 2: Convert to Standard Format

```python
import json
from pathlib import Path

# Load downloaded data
data_dir = Path("hadith/data/raw")

# Convert Excel to JSON (HadeethEnc)
import pandas as pd
df = pd.read_excel(data_dir / "hadeethenc_ar.xlsx")
hadiths = df.to_dict('records')

# Save as JSON
with open(data_dir / "hadeeth_arabic.json", 'w') as f:
    json.dump(hadiths, f, ensure_ascii=False, indent=2)
```

### Step 3: Transform to Mathematical Format

```bash
# Run transformation
python run_hadith_transformation.py --transform \
    --input-dir hadith/data/raw \
    --output-dir hadith/data/mathematical
```

### Step 4: Verify Data

```bash
# Check output files
ls hadith/data/mathematical/
# Expected:
# - hadith_mathematical.json
# - narrator_graph.graphml
# - theme_index.json
# - quran_cross_ref.json
```

---

## 📊 Data Format Standards

### Expected Input Format

```json
{
  "id": "bukhari_1",
  "collection": "Sahih al-Bukhari",
  "book": 1,
  "hadith_number": 1,
  "arabic": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
  "english": "Actions are by intentions",
  "narrator": "Umar ibn al-Khattab",
  "grade": "Sahih",
  "isnad": [
    {"name": "Prophet Muhammad", "generation": 0},
    {"name": "Umar ibn al-Khattab", "generation": 1},
    ...
  ]
}
```

### Mathematical Output Format

```json
{
  "id": "bukhari_1",
  "collection": "Sahih al-Bukhari",
  "grade": "Sahih",
  "authenticity_prob": 0.95,
  "isnad": {
    "narrators": [...],
    "strength_score": 0.95,
    "temporal_valid": true
  },
  "matn": {
    "arabic": "...",
    "english": "...",
    "ruling_vector": [0.2, 0.2, 0.2, 0.2, 0.2],
    "themes": [["Aqidah", 0.6], ["Adab", 0.4]]
  },
  "quran_references": []
}
```

---

## 🛠️ Troubleshooting

### Issue: Download fails from Sunnah.com

**Solution**: 
- Check rate limiting (add delays between requests)
- Use sample data for testing
- Try alternative sources (GitHub repositories)

```bash
# Use sample data
python tools/scripts/download_hadith_enhanced.py --source sample
```

### Issue: Excel parsing fails

**Solution**:
```bash
# Install pandas and openpyxl
pip install pandas openpyxl

# Or use JSON sources instead
python tools/scripts/download_hadith.py --source hadith_json
```

### Issue: Missing isnad data

**Solution**:
- Some sources don't include full isnad
- Use sunnah.com or academic corpora for complete chains
- Generate sample isnad for testing

---

## 📈 Data Quality Comparison

| Source | Collections | Isnad | Grading | Languages | Format |
|--------|-------------|-------|---------|-----------|--------|
| Sunnah.com | 15 | ✅ | ✅ | 4 | Web/HTML |
| HadeethEnc | 6+ | ⚠️ Partial | ✅ | 73+ | PDF/Excel |
| hadith-json | 17 | ⚠️ Partial | ✅ | 1 | JSON |
| open-hadith-data | 9 | ⚠️ Partial | ✅ | 1 | SQLite |
| hadith-api-info | 4+ | ⚠️ Partial | ✅ | 3+ | JSON |
| lk-hadith-corpus | 6 | ✅ | ✅ | 2 | Academic |

**Recommendation**: Use **Sunnah.com** for primary data, supplement with **GitHub repositories** for additional collections.

---

## 🔐 Terms of Service & Ethics

### Sunnah.com
- ✅ Personal and educational use allowed
- ✅ Attribution required
- ❌ Commercial use requires permission
- ❌ Automated scraping should be respectful (rate limiting)

### HadeethEnc.com
- ✅ Free distribution allowed
- ✅ Must credit source
- ❌ No modifications to content
- ❌ No inappropriate ads when republishing

### GitHub Repositories
- Check individual license files
- Most are open source (MIT, Apache, etc.)
- Attribution typically required

---

## 📚 Additional Resources

### Documentation
- [Main README](README.md) - Full technical documentation
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [Mathematical Framework](../HADITH_MATHEMATICAL_FORMALIZATION_FRAMEWORK.md)

### APIs & Tools
- Sunnah.com Developers: Check footer on sunnah.com
- IslamHouse API: https://github.com/IslamHouse-API
- FastAPI Docs: http://localhost:8000/docs (after starting server)

### Contact
- Sunnah.com: Contact form on website
- HadeethEnc: Contact form + email subscription
- GitHub: Open issues on respective repositories

---

## 🎯 Recommended Setup

### For Development
```bash
# Use sample data (fastest)
python tools/scripts/download_hadith_enhanced.py --source sample

# Transform
python run_hadith_transformation.py --transform
```

### For Production
```bash
# Download from all sources
python tools/scripts/download_hadith_enhanced.py --source all

# Verify data quality
# Transform
python run_hadith_transformation.py --all

# Start API server
python run_hadith_transformation.py --serve --port 8000
```

### For Research
```bash
# Download academic corpora
git clone https://github.com/shathatm/lk-hadith-corpus.git

# Download from multiple sources for comparison
python tools/scripts/download_hadith_enhanced.py --source all

# Cross-reference and validate
```

---

**Last Updated**: March 16, 2026  
**Status**: ✅ All sources verified and integrated
