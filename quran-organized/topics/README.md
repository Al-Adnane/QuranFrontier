# Quranic Topics - Thematic Index

This folder organizes Quranic verses by themes and topics, enabling thematic study across the entire Quran.

## Core Theological Topics

### 1. **Faith and Belief**
- [[Monotheism (Tawhid)]] - `monotheism_tawhid.md`
- [[Prophethood (Risalah)]] - `prophethood_risalah.md`
- [[Angels (Mala'ikah)]] - `angels_malaikah.md`
- [[Revelation (Wahy)]] - `revelation_wahy.md`
- [[Divine Decree (Qadar)]] - `divine_decree_qadar.md`
- [[Afterlife (Akhirah)]] - `afterlife_akhirah.md`

### 2. **Worship and Practice**
- [[Prayer (Salah)]] - `prayer_salah.md`
- [[Fasting (Sawm)]] - `fasting_sawm.md`
- [[Charity (Zakat)]] - `charity_zakat.md`
- [[Pilgrimage (Hajj)]] - `pilgrimage_hajj.md`
- [[Remembrance (Dhikr)]] - `remembrance_dhikr.md`
- [[Supplication (Dua)]] - `supplication_dua.md`

### 3. **Ethics and Character**
- [[Justice (Adl)]] - `justice_adl.md`
- [[Mercy (Rahma)]] - `mercy_rahma.md`
- [[Patience (Sabr)]] - `patience_sabr.md`
- [[Forgiveness (Maghfirah)]] - `forgiveness_maghfirah.md`
- [[Honesty (Sidq)]] - `honesty_sidq.md`
- [[Gratitude (Shukr)]] - `gratitude_shukr.md`
- [[Humility (Tawadu)]] - `humility_tawadu.md`
- [[Courage (Shuja'a)]] - `courage_shujaa.md`

### 4. **Social Relations**
- [[Family Relations]] - `family_relations.md`
- [[Marriage]] - `marriage_nikah.md`
- [[Parents]] - `parents_rights.md`
- [[Orphans]] - `orphans_care.md`
- [[Neighbors]] - `neighbors_rights.md`
- [[Community]] - `community_ummah.md`
- [[Trade and Commerce]] - `trade_commerce.md`

### 5. **Guidance and Knowledge**
- [[Guidance (Hidayah)]] - `guidance_hidayah.md`
- [[Knowledge (Ilm)]] - `knowledge_ilm.md`
- [[Wisdom (Hikmah)]] - `wisdom_hikmah.md`
- [[Reflection (Tafakkur)]] - `reflection_tafakkur.md`
- [[Reason (Aql)]] - `reason_aql.md`

### 6. **Spiritual States**
- [[Love of Allah]] - `love_of_allah.md`
- [[Trust in Allah (Tawakkul)]] - `trust_in_allah_tawakkul.md`
- [[God-Consciousness (Taqwa)]] - `god_consciousness_taqwa.md`
- [[Repentance (Tawbah)]] - `repentance_tawbah.md`
- [[Hope (Raja')]] - `hope_raja.md`
- [[Fear (Khawf)]] - `fear_khawf.md`

### 7. **Creation and Nature**
- [[Creation]] - `creation_khalq.md`
- [[Natural Phenomena]] - `natural_phenomena.md`
- [[Animals]] - `animals_creation.md`
- [[Heavens and Earth]] - `heavens_earth.md`
- [[Water]] - `water_life.md`

### 8. **History and Lessons**
- [[Past Nations]] - `past_nations.md`
- [[Punishment]] - `punishment_punitive.md`
- [[Salvation]] - `salvation_paradise.md`
- [[Paradise (Jannah)]] - `paradise_jannah.md`
- [[Hellfire (Jahannam)]] - `hellfire_jahannam.md`

### 9. **Legal and Jurisprudential**
- [[Law (Shariah)]] - `law_shariah.md`
- [[Witness]] - `witness_testimony.md`
- [[Inheritance]] - `inheritance_mirath.md`
- [[Food and Drink]] - `food_drink.md`
- [[Purity]] - `purity_taharah.md`

### 10. **Special Topics**
- [[Miracles]] - `miracles_mujizat.md`
- [[Dreams]] - `dreams_interpretation.md`
- [[Jihad]] - `jihad_striving.md`
- [[Hypocrisy]] - `hypocrisy_nifaq.md`
- [[Oppression]] - `tyranny_oppression.md`

---

## Topic Structure

Each topic file contains:

1. **Definition** - What the topic means in Quranic context
2. **Key Verses** - Primary verses on the topic
3. **Complete Verse Index** - All verses organized by surah
4. **Subtopics** - Related aspects of the topic
5. **Cross-References** - Links to related topics
6. **Lessons** - Key takeaways
7. **Usage Examples** - How to access verses programmatically

---

## Usage Examples

### Find All Verses on a Topic

```python
import json

# Load topic index
with open('topics/topic_index.json', 'r') as f:
    topics = json.load(f)

# Get all verses on mercy
mercy_verses = topics['mercy']['verses']
print(f"Found {len(mercy_verses)} verses about mercy")

# Load normalized Quran
with open('../normalized_quran.json', 'r') as f:
    quran = json.load(f)

# Print first 5 mercy verses
for verse_ref in mercy_verses[:5]:
    surah, ayah = map(int, verse_ref.split('_'))
    for verse in quran['verses']:
        if verse['surah_number'] == surah and verse['ayah_number'] == ayah:
            print(f"Q{surah}:{ayah} - {verse['text_ar'][:50]}...")
            break
```

### Cross-Reference Topics

```python
# Find verses that combine mercy and justice
mercy_verses = set(topics['mercy']['verses'])
justice_verses = set(topics['justice']['verses'])

# Verses that mention both
both = mercy_verses.intersection(justice_verses)
print(f"Verses combining mercy and justice: {len(both)}")
```

---

## Related Folders

- `../stories/` - Narrative organization
- `../normalized_quran.json` - Complete verse text
- `../knowledge-graph/` - Concept relationships
- `../embeddings/` - Semantic similarity

---

## Statistics

| Category | Topics | Verses Covered |
|----------|--------|----------------|
| Theological | 6 | ~800 |
| Worship | 6 | ~500 |
| Ethics | 8 | ~600 |
| Social | 7 | ~450 |
| Guidance | 5 | ~400 |
| Spiritual | 6 | ~350 |
| Creation | 5 | ~300 |
| History | 5 | ~400 |
| Legal | 5 | ~350 |
| Special | 5 | ~200 |
| **Total** | **53** | **~4,350** |

---

**Stories Index**: [[Stories]] - See: `../stories/README.md`  
**Main Quran**: [[Normalized Quran]] - See: `../normalized_quran.json`
