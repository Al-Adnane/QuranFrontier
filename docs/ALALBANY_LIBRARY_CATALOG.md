# 📚 Al-Albany Library Collection - Catalog

**Source**: Archive.org  
**Downloaded**: March 16, 2026  
**Total Size**: 1.5 GB  
**Total Books**: 204 PDFs  
**Language**: Arabic (primary)  
**Location**: `hadith/data/books/alalbany_library/`

---

## 📖 Collection Overview

This is **Sheikh Nasiruddin al-Albany's Library** - a comprehensive collection of classical Islamic hadith scholarship books. Al-Albany (1914-1999) was one of the most important hadith scholars of the 20th century.

### Collection Statistics

| Metric | Value |
|--------|-------|
| **Total Files** | 204 PDFs |
| **Total Size** | 1.5 GB |
| **Average Size** | ~7.5 MB per book |
| **Largest Book** | K0611.pdf (24 MB) |
| **Language** | Arabic |
| **Format** | Scanned PDFs (image-based) |
| **Time Period** | Classical to Modern |

---

## 📂 File Organization

Books are organized by catalog number (K###):

```
hadith/data/books/alalbany_library/
├── K0009.pdf - K0099.pdf   (Early catalog)
├── K0100.pdf - K0199.pdf   (100s)
├── K0200.pdf - K0299.pdf   (200s)
├── K0300.pdf - K0399.pdf   (300s)
├── K0400.pdf - K0499.pdf   (400s)
├── K0500.pdf - K0599.pdf   (500s)
└── K0600.pdf - K0649.pdf   (600s)
```

---

## 📖 Sample Books (By File Size)

| File | Size | Likely Content |
|------|------|----------------|
| K0611.pdf | 24 MB | Major hadith collection |
| K0024.pdf | 25 MB | Multi-volume work |
| k0558.pdf | 30 MB | Large scholarly work |
| K0057.pdf | 19 MB | Classical text |
| K0301.pdf | 15 MB | Hadith commentary |
| K0056.pdf | 16 MB | Fiqh work |
| K0521.pdf | 12 MB | Scholarly treatise |
| K0523.pdf | 12 MB | Hadith analysis |

---

## 🔍 Expected Content Categories

Based on al-Albany's library, this collection likely includes:

### 1. **Primary Hadith Collections**
- Sahih al-Bukhari
- Sahih Muslim
- Sunan Abu Dawud
- Jami' al-Tirmidhi
- Sunan al-Nasa'i
- Sunan Ibn Majah
- Muwatta Malik
- Musnad Ahmad

### 2. **Hadith Sciences (Mustalah al-Hadith)**
- Works by Ibn al-Salah
- Al-Dhahabi's works
- Ibn Hajar's works
- Al-Suyuti's works

### 3. **Narrator Criticism (Jarh wa Ta'dil)**
- Tahdhib al-Tahdhib (Ibn Hajar)
- Mizan al-I'tidal (Al-Dhahabi)
- Al-Jarh wa al-Ta'dil (Ibn Abi Hatim)

### 4. **Hadith Commentaries**
- Fath al-Bari (Ibn Hajar's Bukhari commentary)
- Sharh Sahih Muslim (Al-Nawawi)
- 'Awn al-Ma'bud (Abi Dawud commentary)

### 5. **Al-Albany's Own Works**
- Silsilat al-Ahadith al-Sahihah
- Silsilat al-Ahadith al-Da'ifah
- Sahih al-Jami' al-Saghir
- Da'if al-Jami' al-Saghir

### 6. **Fiqh (Jurisprudence)**
- Usul al-Fiqh works
- Comparative fiqh
- Madhhab-specific texts

---

## 🔧 How to Use This Collection

### 1. Browse by Catalog Number

```bash
# List all books
ls -lh hadith/data/books/alalbany_library/

# Find books by size (largest first)
ls -lhS hadith/data/books/alalbany_library/

# Find specific catalog range
ls hadith/data/books/alalbany_library/K0[1-3]*.pdf
```

### 2. Search Text (OCR Required)

These are scanned PDFs. To search text:

```bash
# Install OCR tool
brew install tesseract  # macOS
# or
sudo apt install tesseract-ocr  # Linux

# Extract text from PDF
pdftotext book.pdf output.txt

# Or use OCR
pdftoppm -png book.pdf page
tesseract page-1.png output
```

### 3. Read with PDF Viewer

```bash
# macOS
open hadith/data/books/alalbany_library/K0385.pdf

# Linux
evince hadith/data/books/alalbany_library/K0385.pdf

# Or use Adobe Acrobat, Foxit, etc.
```

---

## 📚 Integration with Mathematical Formalization

### For Hadith Analysis:

1. **Extract Hadith Texts**
   - Use OCR to convert scanned pages to text
   - Parse hadith matn and isnad
   - Add to mathematical transformation pipeline

2. **Authentication Data**
   - Extract al-Albany's gradings
   - Compare with other sources
   - Validate Bayesian authentication model

3. **Narrator Networks**
   - Extract isnad chains from classical books
   - Build comprehensive narrator graph
   - Analyze transmission patterns

### Next Steps:

```python
# Example: Process al-Albany library
from hadith_math.transformer import HadithMathematicalTransformer

transformer = HadithMathematicalTransformer()

# For each PDF in al-Albany library:
# 1. Extract text (OCR)
# 2. Parse hadiths
# 3. Transform to mathematical format
# 4. Add to corpus
```

---

## 🎯 Priority Books to Examine

### For Hadith Authentication Research:

1. **Al-Albany's Grading Works** (likely K05xx-K06xx range)
   - Silsilat al-Ahadith al-Sahihah
   - Silsilat al-Ahadith al-Da'ifah
   - Sahih/Da'if al-Jami'

2. **Classical Mustalah Works** (likely K00xx-K099 range)
   - Ibn al-Salah's Muqaddimah
   - Al-Dhahabi's works
   - Ibn Hajar's works

3. **Major Commentaries** (likely K01xx-K04xx range)
   - Fath al-Bari
   - Sharh Sahih Muslim
   - Other major commentaries

---

## 📊 Collection Breakdown by Size

| Size Range | Count | Likely Type |
|------------|-------|-------------|
| > 20 MB | ~5 books | Major multi-volume works |
| 15-20 MB | ~10 books | Large commentaries |
| 10-15 MB | ~25 books | Standard scholarly works |
| 5-10 MB | ~100 books | Typical hadith books |
| < 5 MB | ~64 books | Shorter treatises |

---

## 🔗 Archive.org Source

**Original Collection**: https://archive.org/details/Alalbany-Library

**Metadata**:
- Uploader: Al-Albany Library project
- Date: 2026
- Language: Arabic
- Topic: Islamic Studies, Hadith Sciences

---

## ✅ Action Items

### Immediate (This Week):
- [ ] Identify specific titles in collection
- [ ] Extract text from priority books (OCR)
- [ ] Catalog al-Albany's own works
- [ ] Find authentication grading books

### Short-term (1 Month):
- [ ] Process 10-20 key books through mathematical pipeline
- [ ] Extract narrator chains
- [ ] Compare with existing authentication data
- [ ] Update validation matrix

### Long-term (3 Months):
- [ ] Process entire collection
- [ ] Build comprehensive narrator database
- [ ] Create cross-reference index
- [ ] Publish research findings

---

## 📧 Scholar Collaboration

This collection is valuable for:
- **Hadith authentication research**
- **Narrator network analysis**
- **Classical scholarship studies**
- **Comparative hadith analysis**

**Contact scholars** who might be interested:
- Jonathan A.C. Brown (Georgetown)
- Hadith studies departments
- Islamic manuscript libraries

---

**Collection Status**: ✅ Downloaded and Extracted  
**Location**: `hadith/data/books/alalbany_library/`  
**Next Step**: OCR and text extraction for mathematical analysis  
**Date**: March 16, 2026

---

## 🎯 Key Takeaway

You now have **204 classical Arabic hadith scholarship books** from al-Albany's library! This is a **treasure trove** for:

1. **Classical hadith texts** - Primary sources
2. **Authentication works** - Al-Albany's gradings
3. **Narrator biographies** - Jarh wa ta'dil literature
4. **Commentaries** - Classical scholarship

**Next**: Extract text via OCR and integrate into mathematical formalization pipeline!
