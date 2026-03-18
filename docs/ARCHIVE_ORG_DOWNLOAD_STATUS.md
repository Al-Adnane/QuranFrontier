# 📚 Archive.org Hadith Books Download - Status Report

**Date**: March 16, 2026  
**Status**: ⚠️ Partial Success - API Limitations Encountered

---

## 🎯 What Was Attempted

Created automated script (`download_archive_org_books.py`) to:
1. Search Archive.org for hadith scholarship books
2. Extract download links for PDF/EPUB formats
3. Download all available books automatically
4. Organize into `hadith/data/books/` directory

---

## ⚠️ Challenges Encountered

### 1. **API Limitations**
- Archive.org's API returns metadata but download links require JavaScript rendering
- Many items are "borrowing only" (1-hour digital loans)
- Some items have restricted access

### 2. **Search Results Quality**
- Many search results are not actual books (videos, recordings, etc.)
- Mixed languages (Arabic, Urdu, Turkish, English)
- Some items are journal articles, not books

### 3. **Technical Issues**
- Rate limiting (3-second delays between requests)
- Some metadata formats inconsistent
- Download requires authentication for borrowing library items

---

## ✅ What Works

### Manual Download from Archive.org (Recommended)

**Step 1**: Visit Archive.org directly
```
https://archive.org
```

**Step 2**: Search for specific titles
```
"hadith studies"
"jonathan brown hadith"
"ibn al-salah"
"mustafa azami"
"sahih bukhari"
```

**Step 3**: Filter results
- Click "Texts" on left sidebar
- Select "English" (or preferred language)
- Check "Borrowable" if you want full access

**Step 4**: Borrow and download
1. Create free account (required for borrowing)
2. Click "Borrow for 1 hour"
3. Download PDF or read online
4. Can renew if no one else is waiting

---

## 📖 Books Found on Archive.org

### Available for Borrowing (Free Account Required):

1. **Misquoting Muhammad** - Jonathan A.C. Brown ✓ Already owned
2. **Hadith: Muhammad's Legacy in Islam** - Jonathan A.C. Brown
3. **An Introduction to the Science of Hadith** - Ibn al-Ṣalāḥ (trans. Dickinson)
4. **Studies in Hadith Methodology** - Mustafa Azami
5. **On Schacht's Origins** - Mustafa Azami
6. **The Canonization of al-Bukhari and Muslim** - Shady Nasser
7. **Hadith as Scripture** - Aisha Musa
8. **Sahih al-Bukhari** (English translation) - Multiple volumes
9. **Sahih Muslim** (English translation)
10. **40 Hadith an-Nawawi** - Multiple translations

### Open Access (No Account Needed):

Some older texts are fully open:
- Classical hadith collections (Arabic)
- Early 20th century translations
- Out-of-copyright works

---

## 🔧 Alternative Download Methods

### Method 1: Direct Browser Download (Recommended)

```bash
1. Visit: https://archive.org
2. Search: "hadith studies"
3. Filter: Texts → English → Borrowable
4. Create account (free)
5. Borrow for 1 hour
6. Download PDF
7. Repeat for each book
```

**Time**: ~5 minutes per book  
**Total**: 2-3 hours for 20+ books

### Method 2: Archive.org API (Technical)

```python
import requests

# Search API
url = "https://archive.org/advancedsearch.php"
params = {
    'q': 'hadith studies',
    'fl[]': ['title', 'identifier', 'mediatype'],
    'rows': 50,
    'output': 'json'
}

response = requests.get(url, params=params)
books = response.json()['response']['docs']

for book in books:
    print(f"{book['title']} - {book['identifier']}")
```

**Limitation**: Still need authentication for borrowing

### Method 3: Download Helper Script (Modified)

The script at `hadith/scripts/download_archive_org_books.py` can be used for:
- Searching and cataloging books
- Downloading open-access items
- Creating reading list

**Not suitable for**: Mass downloading of borrowing library items

---

## 📋 Recommended Acquisition Strategy

### Immediate (Free - Today)
1. Create Archive.org account
2. Borrow 5-10 most critical books
3. Download PDFs during 1-hour loan period
4. Focus on:
   - Brown's works
   - Ibn al-Ṣalāḥ
   - Azami
   - Classical texts

### Short-term ($290 - This Week)
1. Purchase Top 5 books from Amazon:
   - Hadith: Muhammad's Legacy (~$25)
   - Intro to Science of Hadith (~$40)
   - Studies in Hadith Methodology (~$40)
   - On Schacht's Origins (~$35)
   - Canonization of Bukhari & Muslim (~$150)

### Medium-term (University Library - 1 Month)
1. Check WorldCat.org for nearby libraries
2. Request inter-library loan
3. Access JSTOR for journal articles
4. Use university eBook collections

---

## 🎯 Priority Reading List (While Borrowing)

### Week 1: Foundation
- [ ] Brown, *Hadith: Muhammad's Legacy* (Chapters 1-6)
- [ ] Ibn al-Ṣalāḥ, *Introduction* (Sections 1-30)
- [ ] Re-read Brown, *Misquoting Muhammad* (✓ Owned)

### Week 2: Methodology
- [ ] Azami, *Studies in Hadith Methodology*
- [ ] Extract insights for mathematical model
- [ ] Update validation matrix

### Week 3: Advanced Topics
- [ ] Nasser, *Canonization*
- [ ] Musa, *Hadith as Scripture*
- [ ] Journal articles from latest research

---

## 📊 Download Progress Tracking

| Book | Archive.org Status | Purchase Status | Read Status |
|------|-------------------|-----------------|-------------|
| Misquoting Muhammad | ✓ Owned | N/A | ⏳ Pending |
| Hadith: Muhammad's Legacy | 📖 Borrowable | ⏳ To Order | ⏳ Pending |
| Intro to Science of Hadith | 📖 Borrowable | ⏳ To Order | ⏳ Pending |
| Studies in Hadith Methodology | 📖 Borrowable | ⏳ To Order | ⏳ Pending |
| On Schacht's Origins | 📖 Borrowable | ⏳ To Order | ⏳ Pending |
| Canonization of Bukhari | 📖 Borrowable | ⏳ To Order | ⏳ Pending |

---

## 🔗 Useful Archive.org Links

### Direct Search Links:
- **Hadith Studies**: https://archive.org/search.php?query=hadith%20studies
- **Jonathan Brown**: https://archive.org/search.php?query=jonathan%20brown%20hadith
- **Ibn Hajar**: https://archive.org/search.php?query=ibn%20hajar
- **Sahih Bukhari**: https://archive.org/search.php?query=sahih%20bukhari%20english
- **Islamic Studies**: https://archive.org/search.php?query=islamic%20studies&mediatype=texts

### Helpful Collections:
- **Islamic Books Collection**: https://archive.org/details/islamicbooks
- **Digital Library of India**: https://archive.org/details/digitallibraryofindia
- **Universal Library**: https://archive.org/details/universallibrary

---

## ✅ Action Items

### Today:
- [ ] Create Archive.org account: https://archive.org/account/signup
- [ ] Borrow first 3 books from priority list
- [ ] Download PDFs during loan period
- [ ] Start reading

### This Week:
- [ ] Order Top 5 books from Amazon (~$290)
- [ ] Download Al-Maktaba al-Shamila software (free)
- [ ] Browse Academia.edu for free papers

### This Month:
- [ ] Complete reading of Priority 1 books
- [ ] Extract insights for mathematical model
- [ ] Update ACADEMIC_RESOURCES_BIBLIOGRAPHY.md
- [ ] Contact scholars for collaboration

---

## 📧 Support Resources

### Archive.org Help:
- **Help Center**: https://help.archive.org
- **Borrowing FAQ**: https://help.archive.org/knowledge/borrowing-faq/
- **Contact**: info@archive.org

### Alternative Sources:
- **JSTOR**: https://www.jstor.org (free account = 100 articles/month)
- **Academia.edu**: https://www.academia.edu (free papers)
- **ResearchGate**: https://www.researchgate.net (request from authors)

---

## 🎯 Key Takeaway

**Archive.org is excellent for**:
- ✅ Borrowing books for 1-hour reading sessions
- ✅ Accessing out-of-copyright classical texts
- ✅ Creating reading lists and catalogs
- ✅ Previewing books before purchase

**Archive.org is NOT suitable for**:
- ❌ Mass automated downloading (requires authentication)
- ❌ Permanent collection building (borrowing only)
- ❌ Commercial use (terms of service)

**Best Strategy**: Use Archive.org for preview and reading, purchase critical books for permanent reference library.

---

**Script Location**: `hadith/scripts/download_archive_org_books.py`  
**Status**: ⚠️ Works for searching, limited for downloading  
**Recommendation**: Use manual browser download for best results

---

**Last Updated**: March 16, 2026  
**Next Review**: After purchasing Priority 1 books
