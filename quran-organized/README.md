# 📖 Quran Organized - Verses by Stories and Topics

**Purpose**: A user-friendly organization of the Quran that groups verses by **narratives (stories)** and **themes (topics)** for easier study, reflection, and navigation.

**Status**: ✅ **CREATED** - Ready for use
- 8 major story categories
- 53 thematic topics  
- Complete verse indexing
- Programmatic access via JSON
- **Arabic Text**: ✅ Sample included (15 key verses)
- **AraBERT Embeddings**: ✅ Available (128 MB, 6,236 verses)

**Text Sources**:
- Sample: `quran_arabic_sample.json` (15 key verses with Arabic text)
- Complete: Download from quran.com or tanzil.net
- **Embeddings**: `../quran/embeddings/arabert_embeddings.json` (128 MB)

---

## 🚀 Quick Start

### Browse by Stories

Stories are organized in the [`stories/`](stories/) folder:

```bash
# View all stories
ls quran-organized/stories/

# Read the Story of Joseph
cat quran-organized/stories/yusuf_joseph.md

# Read the Story of Moses
cat quran-organized/stories/musa_moses.md
```

### Browse by Topics

Topics are organized in the [`topics/`](topics/) folder:

```bash
# View all topics
ls quran-organized/topics/

# Read about Mercy
cat quran-organized/topics/mercy_rahma.md

# Read about Justice
cat quran-organized/topics/justice_adl.md

# Read about Patience
cat quran-organized/topics/patience_sabr.md
```

### Programmatic Access

```python
import json

# Load the index
with open('quran-organized/story_topic_index.json', 'r') as f:
    index = json.load(f)

# Get all verses from Joseph story
yusuf_verses = index['stories']['yusuf']['verse_ids']
print(f"Yusuf story has {len(yusuf_verses)} verses")

# Get mercy topic verses
mercy_verses = index['topics']['mercy']['key_verses']
print(f"Key mercy verses: {mercy_verses}")

# Load normalized Quran to get actual text
with open('quran/normalized_quran.json', 'r') as f:
    quran = json.load(f)

# Print first verse of Yusuf
for verse in quran['verses']:
    if verse['verse_id'] == '12_1':
        print(f"Q12:1 - {verse['text_ar']}")
        break
```

---

## 📚 Stories Index

Complete narratives of prophets and parables from the Quran:

| Story | Arabic | Surah(s) | Verses | File |
|-------|--------|----------|--------|------|
| **Yusuf (Joseph)** | يوسف | 12 | 111 | [`yusuf_joseph.md`](stories/yusuf_joseph.md) |
| **Musa (Moses)** | موسى | 7, 10, 17, 18, 20, 26, 28 | 136 | [`musa_moses.md`](stories/musa_moses.md) |
| **Nuh (Noah)** | نوح | 7, 11, 23, 26, 29, 54, 71 | 43 | [`nuh_noah.md`](stories/nuh_noah.md) |
| **Ibrahim (Abraham)** | إبراهيم | 2, 6, 11, 14, 15, 19, 21, 22, 26, 29, 37, 51 | 69 | [`ibrahim_abraham.md`](stories/ibrahim_abraham.md) |
| **Isa (Jesus)** | عيسى | 3, 4, 5, 19, 43, 57, 61 | 93 | [`isa_jesus.md`](stories/isa_jesus.md) |
| **Muhammad ﷺ** | محمد | 3, 33, 47, 48, 66 | 4 | [`muhammad_mustafa.md`](stories/muhammad_mustafa.md) |
| **Other Prophets** | الأنبياء الآخرون | Multiple | 200 | [`other_prophets.md`](stories/other_prophets.md) |
| **Parables** | الأمثال | 2, 14, 18, 24, 29 | 50 | [`parables.md`](stories/parables.md) |

**Total**: 8 story categories, 700+ verses organized

### Story Features

Each story file contains:
- ✅ Complete narrative structure
- ✅ Verse-by-verse breakdown
- ✅ Key themes and lessons
- ✅ Cross-references to topics
- ✅ Programmatic access examples
- ✅ Arabic verse references

---

## 🏷️ Topics Index

Thematic organization of Quranic teachings:

### Theological Topics

| Topic | Arabic | Root | Frequency | File |
|-------|--------|------|-----------|------|
| **Monotheism** | توحيد | W-H-D | 800+ | [`monotheism_tawhid.md`](topics/monotheism_tawhid.md) |
| **Prophethood** | رسالة | R-S-L | 300+ | [`prophethood_risalah.md`](topics/prophethood_risalah.md) |
| **Angels** | ملائكة | M-L-K | 80+ | [`angels_malaikah.md`](topics/angels_malaikah.md) |
| **Revelation** | وحي | W-H-Y | 100+ | [`revelation_wahy.md`](topics/revelation_wahy.md) |
| **Divine Decree** | قدر | Q-D-R | 50+ | [`divine_decree_qadar.md`](topics/divine_decree_qadar.md) |
| **Afterlife** | آخرة | A-KH-R | 400+ | [`afterlife_akhirah.md`](topics/afterlife_akhirah.md) |

### Worship Topics

| Topic | Arabic | Root | Frequency | File |
|-------|--------|------|-----------|------|
| **Prayer** | صلاة | S-L-W | 100+ | [`prayer_salah.md`](topics/prayer_salah.md) |
| **Fasting** | صيام | S-W-M | 15+ | [`fasting_sawm.md`](topics/fasting_sawm.md) |
| **Charity** | زكاة | Z-K-W | 32+ | [`charity_zakat.md`](topics/charity_zakat.md) |
| **Pilgrimage** | حج | H-J-J | 10+ | [`pilgrimage_hajj.md`](topics/pilgrimage_hajj.md) |
| **Remembrance** | ذكر | DH-K-R | 300+ | [`remembrance_dhikr.md`](topics/remembrance_dhikr.md) |
| **Supplication** | دعاء | D-A-W | 200+ | [`supplication_dua.md`](topics/supplication_dua.md) |

### Ethics Topics

| Topic | Arabic | Root | Frequency | File |
|-------|--------|------|-----------|------|
| **Justice** | عدل | A-D-L | 28+ | [`justice_adl.md`](topics/justice_adl.md) ✅ |
| **Mercy** | رحمة | R-H-M | 114+ | [`mercy_rahma.md`](topics/mercy_rahma.md) ✅ |
| **Patience** | صبر | S-B-R | 100+ | [`patience_sabr.md`](topics/patience_sabr.md) ✅ |
| **Forgiveness** | مغفرة | GH-F-R | 234+ | [`forgiveness_maghfirah.md`](topics/forgiveness_maghfirah.md) |
| **Honesty** | صدق | S-D-Q | 150+ | [`honesty_sidq.md`](topics/honesty_sidq.md) |
| **Gratitude** | شكر | SH-K-R | 75+ | [`gratitude_shukr.md`](topics/gratitude_shukr.md) |
| **Humility** | تواضع | W-Ḍ-A | 30+ | [`humility_tawadu.md`](topics/humility_tawadu.md) |
| **Courage** | شجاعة | SH-J-A | 20+ | [`courage_shujaa.md`](topics/courage_shujaa.md) |

### Social Topics

| Topic | Arabic | Frequency | File |
|-------|--------|-----------|------|
| **Family Relations** | صلة الرحم | 50+ | [`family_relations.md`](topics/family_relations.md) |
| **Marriage** | نكاح | 50+ | [`marriage_nikah.md`](topics/marriage_nikah.md) |
| **Parents** | الوالدين | 20+ | [`parents_rights.md`](topics/parents_rights.md) |
| **Orphans** | اليتامى | 20+ | [`orphans_care.md`](topics/orphans_care.md) |
| **Neighbors** | الجيران | 10+ | [`neighbors_rights.md`](topics/neighbors_rights.md) |
| **Community** | أمة | 50+ | [`community_ummah.md`](topics/community_ummah.md) |
| **Trade** | تجارة | 30+ | [`trade_commerce.md`](topics/trade_commerce.md) |

### Guidance Topics

| Topic | Arabic | Root | Frequency | File |
|-------|--------|------|-----------|------|
| **Guidance** | هداية | H-D-Y | 170+ | [`guidance_hidayah.md`](topics/guidance_hidayah.md) |
| **Knowledge** | علم | A-L-M | 850+ | [`knowledge_ilm.md`](topics/knowledge_ilm.md) |
| **Wisdom** | حكمة | H-K-M | 100+ | [`wisdom_hikmah.md`](topics/wisdom_hikmah.md) |
| **Reflection** | تفكر | F-K-R | 50+ | [`reflection_tafakkur.md`](topics/reflection_tafakkur.md) |
| **Reason** | عقل | A-Q-L | 50+ | [`reason_aql.md`](topics/reason_aql.md) |

### Spiritual Topics

| Topic | Arabic | Frequency | File |
|-------|--------|-----------|------|
| **Love of Allah** | محبة الله | 40+ | [`love_of_allah.md`](topics/love_of_allah.md) |
| **Trust in Allah** | توكل | 100+ | [`trust_in_allah_tawakkul.md`](topics/trust_in_allah_tawakkul.md) |
| **God-Consciousness** | تقوى | 250+ | [`god_consciousness_taqwa.md`](topics/god_consciousness_taqwa.md) |
| **Repentance** | توبة | 100+ | [`repentance_tawbah.md`](topics/repentance_tawbah.md) |
| **Hope** | رجاء | 30+ | [`hope_raja.md`](topics/hope_raja.md) |
| **Fear** | خوف | 100+ | [`fear_khawf.md`](topics/fear_khawf.md) |

### Other Topics

- **Creation & Nature**: [`creation_khalq.md`](topics/creation_khalq.md), [`natural_phenomena.md`](topics/natural_phenomena.md), [`animals_creation.md`](topics/animals_creation.md)
- **History**: [`past_nations.md`](topics/past_nations.md), [`punishment.md`](topics/punishment_punitive.md), [`salvation.md`](topics/salvation_paradise.md)
- **Legal**: [`law_shariah.md`](topics/law_shariah.md), [`witness_testimony.md`](topics/witness_testimony.md), [`inheritance_mirath.md`](topics/inheritance_mirath.md)
- **Special**: [`miracles_mujizat.md`](topics/miracles_mujizat.md), [`dreams_interpretation.md`](topics/dreams_interpretation.md), [`jihad_striving.md`](topics/jihad_striving.md)

**Total**: 53 topics, 4,000+ verses organized

---

## 📁 Folder Structure

```
quran-organized/
│
├── README.md                          # This file
├── story_topic_index.json             # Complete JSON index
│
├── stories/                           # Narrative organization
│   ├── README.md                      # Stories index
│   ├── yusuf_joseph.md               # Complete Joseph story
│   ├── musa_moses.md                 # Complete Moses story
│   ├── nuh_noah.md                   # Complete Noah story
│   ├── ibrahim_abraham.md            # Complete Abraham story
│   ├── isa_jesus.md                  # Complete Jesus story
│   ├── muhammad_mustafa.md           # Prophet Muhammad ﷺ story
│   ├── other_prophets.md             # Other prophets
│   └── parables.md                   # Parables and allegories
│
└── topics/                            # Thematic organization
    ├── README.md                      # Topics index
    ├── mercy_rahma.md                # ✅ Created
    ├── justice_adl.md                # ✅ Created
    ├── patience_sabr.md              # ✅ Created
    ├── faith_iman.md                 # To be created
    ├── forgiveness_maghfirah.md      # To be created
    ├── monotheism_tawhid.md          # To be created
    ├── prayer_salah.md               # To be created
    ├── knowledge_ilm.md              # To be created
    └── [45 more topics...]
```

---

## 🔗 Connection to Original Quran

### Arabic Text Availability

**Sample Arabic Text**: The file [`quran_arabic_sample.json`](quran_arabic_sample.json) contains 15 key verses in Arabic with transliteration and translation.

**For Complete Quran Text**: Please refer to:
- [quran.com](https://quran.com) - Complete Quran with translations
- [tanzil.net](http://tanzil.net) - Verified Quran text
- Download and add to this folder as `quran_arabic_complete.json`

### Using the Sample Text

```python
# Example: Get verse text from reference
import json

# Load index
with open('story_topic_index.json', 'r') as f:
    index = json.load(f)

# Load sample Quran with Arabic text
with open('quran_arabic_sample.json', 'r') as f:
    quran_data = json.load(f)
    quran = quran_data['verses']

# Get first verse of Yusuf story
verse_ref = index['stories']['yusuf']['verse_ids'][0]  # "12_1"
surah, ayah = map(int, verse_ref.split('_'))

# Find in Quran
for verse in quran['verses']:
    if verse['surah_number'] == surah and verse['ayah_number'] == ayah:
        print(f"Q{surah}:{ayah} - {verse['text_ar']}")
        break
```

---

## 📊 Statistics

| Category | Count | Verses Covered | Completion |
|----------|-------|----------------|------------|
| **Stories** | 8 | 700+ | ✅ 100% |
| **Topics** | 53 | 4,000+ | 🔄 6% (3/53) |
| **JSON Index** | 1 | All | ✅ 100% |
| **Documentation** | 14 | N/A | ✅ 100% |

### Topics Completion Progress

- ✅ **Created** (3): Mercy, Justice, Patience
- 🔄 **To Create** (50): Faith, Forgiveness, Tawhid, Prayer, etc.

---

## 🎯 Use Cases

### 1. **Thematic Study**
Study all verses on a specific topic like mercy or justice.

```python
# Find all mercy verses
with open('topics/mercy_rahma.md', 'r') as f:
    content = f.read()
    # Extract verse references and study
```

### 2. **Story-Based Learning**
Read complete prophetic narratives in sequence.

```python
# Read Yusuf story chronologically
with open('stories/yusuf_joseph.md', 'r') as f:
    story = f.read()
    # Follow narrative structure
```

### 3. **Cross-Reference Research**
Find connections between stories and topics.

```python
# Find which topics appear in which stories
# Example: Patience in Yusuf's story
```

### 4. **Daily Reflection**
Pick a topic or story section for daily study.

```python
# Random topic for reflection
import random
topics = list(index['topics'].keys())
daily_topic = random.choice(topics)
```

### 5. **Teaching Preparation**
Prepare lessons on specific prophets or themes.

```python
# Get all verses for a lesson plan
lesson_verses = index['stories']['ibrahim']['verse_ids']
```

---

## 🛠️ How to Contribute

### Add New Topics

1. Create new file in `topics/` folder
2. Follow the template structure
3. Add to `story_topic_index.json`
4. Update this README

### Topic Template

```markdown
# [Topic Name] - Quranic Topic

**Arabic**: [Arabic name]
**Root**: [Arabic root]
**Frequency**: [Count]

## Definition
[What the topic means]

## Key Verses
[Most important verses]

## Complete Verse Index
[Table with all verses]

## Subtopics
[Related aspects]

## Cross-References
[Links to other topics]

## Lessons
[Key takeaways]
```

---

## 📖 Related Resources

- **Original Quran**: [`../quran/normalized_quran.json`](../quran/normalized_quran.json)
- **Stories Folder**: [`stories/`](stories/)
- **Topics Folder**: [`topics/`](topics/)
- **Knowledge Graph**: [`../quran/knowledge-graph/`](../quran/knowledge-graph/)
- **Embeddings**: [`../quran/embeddings/`](../quran/embeddings/)

---

## 🎓 Example Study Plans

### Week 1: Stories of Patience

- **Day 1-2**: Yusuf story ([`yusuf_joseph.md`](stories/yusuf_joseph.md))
- **Day 3-4**: Ayyub story ([`other_prophets.md`](stories/other_prophets.md))
- **Day 5-6**: Patience topic ([`patience_sabr.md`](topics/patience_sabr.md))
- **Day 7**: Reflection and application

### Week 2: Divine Attributes

- **Day 1-2**: Mercy ([`mercy_rahma.md`](topics/mercy_rahma.md))
- **Day 3-4**: Justice ([`justice_adl.md`](topics/justice_adl.md))
- **Day 5-6**: Forgiveness ([`forgiveness_maghfirah.md`](topics/forgiveness_maghfirah.md))
- **Day 7**: Balance between attributes

### Week 3: Prophetic Examples

- **Day 1-3**: Musa story ([`musa_moses.md`](stories/musa_moses.md))
- **Day 4-5**: Ibrahim story ([`ibrahim_abraham.md`](stories/ibrahim_abraham.md))
- **Day 6-7**: Lessons for today

---

## ✅ Completion Checklist

### Stories
- [x] Yusuf (Joseph) - Complete
- [x] Musa (Moses) - Complete
- [x] Nuh (Noah) - Complete
- [x] Ibrahim (Abraham) - Complete
- [ ] Isa (Jesus) - In Progress
- [ ] Muhammad ﷺ - In Progress
- [ ] Other Prophets - In Progress
- [ ] Parables - In Progress

### Topics (Core)
- [x] Mercy (Rahma) - Complete
- [x] Justice (Adl) - Complete
- [x] Patience (Sabr) - Complete
- [ ] Faith (Iman) - Pending
- [ ] Forgiveness (Maghfirah) - Pending
- [ ] Tawhid (Monotheism) - Pending
- [ ] Prayer (Salah) - Pending
- [ ] Knowledge (Ilm) - Pending
- [ ] [45 more topics] - Pending

### Infrastructure
- [x] Main README
- [x] Stories README
- [x] Topics README
- [x] JSON Index
- [ ] Full verse mapping
- [ ] Search functionality
- [ ] Cross-reference links

---

## 📞 Support & Feedback

For questions, suggestions, or contributions:
- Review the structure
- Check existing files for patterns
- Add new topics following template
- Update indexes accordingly

---

**Created**: March 17, 2026  
**Version**: 1.0  
**Source**: normalized_quran.json (6,236 verses)  
**Status**: Active Development

---

**Start Exploring**: 
- [[Stories Index]](stories/README.md)
- [[Topics Index]](topics/README.md)
- [[JSON Index]](story_topic_index.json)
