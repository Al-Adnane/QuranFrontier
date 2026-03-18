# 📥 How to Download Complete Quran Arabic Text

**Created**: March 17, 2026  
**Status**: ⚠️ External download required

---

## ❌ Current Situation

**Project contains only 7 verses with real Arabic text:**
- Al-Fatiha 1:1-1:5 (5 verses)
- Al-Ikhlas 112:1 (1 verse)  
- An-Nas 114:6 (1 verse)

**All other files contain placeholder text** like `"text_ar": "1:1"` instead of actual Arabic.

---

## ✅ What We Have

**Location**: `/Users/mac/Desktop/QuranFrontier/quran-organized/quran_arabic_complete.json`

Contains 7 verses with real Arabic text:
```json
{
  "surah": 1,
  "verse": 1,
  "text_ar": "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
}
```

---

## 📥 Manual Download Instructions

### Option 1: Quran.com (Recommended)

1. **Visit**: https://quran.com/download
2. **Choose**: "Text" download
3. **Format**: JSON or ZIP
4. **Save to**: `/Users/mac/Desktop/QuranFrontier/quran-organized/quran_arabic_complete.json`

### Option 2: Tanzil.net

1. **Visit**: http://tanzil.net/trans/
2. **Download**: "Uthmani" text version
3. **Format**: XML or TXT
4. **Convert to JSON** using the script below

### Option 3: GitHub (If accessible)

Try these repositories:

```bash
# Option A: fawazahmed0/quran-api
curl -L "https://github.com/fawazahmed0/quran-api/raw/master/data/quran-uthmani.json" \
  -o quran_arabic_complete.json

# Option B: semarketir/quran-json  
curl -L "https://raw.githubusercontent.com/semarketir/quran-json/main/dist/quran.json" \
  -o quran_arabic_complete.json

# Option C: Risquet/quran-json
curl -L "https://raw.githubusercontent.com/Risquet/quran-json/main/quran.json" \
  -o quran_arabic_complete.json
```

### Option 4: API Direct (If Python works)

```python
import requests
import json

# Quran.com API
response = requests.get(
    "https://api.quran.com/api/v4/quran/verses/uthmani?language=ar"
)
data = response.json()

with open('quran_arabic_complete.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

---

## 🔧 Convert to Correct Format

Once downloaded, ensure the format matches:

```json
{
  "metadata": {
    "source": "quran.com",
    "text_type": "Uthmani",
    "total_verses": 6236
  },
  "verses": [
    {
      "surah": 1,
      "verse": 1,
      "text_ar": "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",
      "verse_key": "1:1"
    },
    ...
  ]
}
```

---

## ✅ Verify Download

Run this script to verify:

```bash
cd /Users/mac/Desktop/QuranFrontier/quran-organized
python3 verify_quran_download.py
```

Expected output:
```
✅ Total verses: 6,236
✅ Contains Arabic text: Yes
✅ File size: > 1 MB
```

---

## 📊 Current Project Status

| Resource | Status | Count |
|----------|--------|-------|
| **AraBERT Embeddings** | ✅ Complete | 6,236 verses |
| **Story Organization** | ✅ 4/8 complete | Stories indexed |
| **Topic Organization** | ✅ 3/53 complete | Topics indexed |
| **JSON Index** | ✅ Complete | 8 stories, 53 topics |
| **Arabic Text** | ⚠️ Partial | 7 verses only |
| **Documentation** | ✅ Complete | All guides |

---

## 🎯 After Download

Once you have the complete Quran text:

1. **Save as**: `quran-organized/quran_arabic_complete.json`
2. **Run**: `python3 verify_quran_download.py`
3. **Update**: All story/topic files will automatically use complete text
4. **Regenerate**: AraBERT embeddings with real Arabic text

---

## 📞 Alternative: Use Existing Data

If external download is not possible, you can:

1. **Use sample file**: `quran_arabic_sample.json` (15 verses)
2. **Use verse_hashes**: `verification/verse_hashes.json` (5 verses)
3. **Use consolidated**: `consolidated_data/verse_consolidated.json` (4 verses)

Total: **7 unique verses** with real Arabic text currently in project.

---

## 📝 Notes

- **Network restrictions** may block some download sources
- **GitHub raw URLs** sometimes return HTML instead of raw content
- **Quran.com API** may require specific headers
- **Best option**: Manual download from quran.com website

---

**Last Updated**: March 17, 2026  
**File**: `quran-organized/quran_arabic_complete.json`  
**Current verses**: 7 (needs 6,236)
