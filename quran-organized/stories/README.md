# Quranic Stories - Narrative Index

This folder organizes Quranic verses by their narrative structures, focusing on the major prophetic stories and parables mentioned in the Quran.

## Major Stories

### 1. **Story of Prophet Yusuf (Joseph)** - Surah Yusuf
- **File**: `yusuf_joseph.md`
- **Surah**: 12 (complete)
- **Verses**: 111
- **Theme**: Patience, betrayal, forgiveness, divine plan

### 2. **Story of Prophet Musa (Moses)**
- **File**: `musa_moses.md`
- **Surahs**: Multiple references across 20+ surahs
- **Key Passages**: 
  - Surah Al-Qasas (28): Birth to prophethood
  - Surah Ta-Ha (20): Mission to Pharaoh
  - Surah Ash-Shu'ara (26): Exodus narrative
- **Theme**: Liberation, confrontation with tyranny, divine guidance

### 3. **Story of Prophet Nuh (Noah)**
- **File**: `nuh_noah.md`
- **Surahs**: Surah Nuh (71), multiple references
- **Theme**: Perseverance, warning, salvation through faith

### 4. **Story of Prophet Ibrahim (Abraham)**
- **File**: `ibrahim_abraham.md`
- **Surahs**: Multiple references across 15+ surahs
- **Key Events**: 
  - Building the Kaaba
  - Testing with sacrifice
  - Argument with Nimrod
- **Theme**: Monotheism, submission, friendship with Allah

### 5. **Story of Prophet Isa (Jesus)**
- **File**: `isa_jesus.md`
- **Surahs**: Multiple references, especially Maryam (19), Al-Imran (3)
- **Theme**: Miraculous birth, prophethood, ascension

### 6. **Story of Prophet Muhammad ﷺ**
- **File**: `muhammad_mustafa.md`
- **Surahs**: References throughout Quran
- **Key Events**: 
  - First revelation
  - Migration (Hijrah)
  - Battles (Badr, Uhud, Khandaq)
- **Theme**: Final prophethood, mercy to mankind

### 7. **Other Prophetic Stories**
- **File**: `other_prophets.md`
- **Prophets Include**:
  - Adam (First human)
  - Idris (Enoch)
  - Hud
  - Salih
  - Lut (Lot)
  - Yunus (Jonah)
  - Sulayman (Solomon)
  - Dawud (David)
  - And others (peace be upon all)

### 8. **Parables and Allegories**
- **File**: `parables.md`
- **Includes**:
  - People of the Cave (Ashab al-Kahf)
  - Two Gardens parable
  - Light verse analogy
  - Spider's house analogy
  - And more

## Navigation

Each story file contains:
- Complete verse references
- Narrative structure
- Key themes and lessons
- Cross-references to related topics

## Usage

To access verses programmatically:
```python
import json

# Load the organized index
with open('stories/story_index.json', 'r') as f:
    stories = json.load(f)

# Get all verses from Joseph story
yusuf_verses = stories['yusuf']['verses']
print(f"Yusuf story has {len(yusuf_verses)} verses")
```

## Related Folders

- `../topics/` - Thematic organization
- `../normalized_quran.json` - Complete verse text
- `../knowledge-graph/` - Relationship mappings
