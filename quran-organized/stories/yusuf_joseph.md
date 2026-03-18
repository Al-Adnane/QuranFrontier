# The Story of Prophet Yusuf (Joseph) - Complete Narrative

**Surah**: 12 (Surah Yusuf)  
**Verses**: 111 (complete surah)  
**Revelation**: Meccan  
**Theme**: Patience in adversity, divine wisdom, forgiveness

**Arabic Name**: يوسف  
**Surah Name in Arabic**: سورة يوسف

---

## Narrative Structure

### Prologue (Verses 1-3)
- **Q12:1-3** - Introduction to the narrative
- **Arabic Text (Q12:1)**: الر ۚ تِلْكَ آيَاتُ الْكِتَابِ الْمُبِينِ

### Part 1: The Dream (Verses 4-6)
- **Q12:4** - Young Yusuf sees a vision of 11 stars, sun, and moon prostrating
- **Arabic Text**: إِذْ قَالَ يُوسُفُ لِأَبِيهِ يَا أَبَتِ إِنِّي رَأَيْتُ أَحَدَ عَشَرَ كَوْكَبًا وَالشَّمْسَ وَالْقَمَرَ رَأَيْتُهُمْ لِي سَاجِدِينَ
- **Q12:5-6** - Father Yaqub's warning and interpretation

### Part 2: The Brothers' Plot (Verses 7-18)
- **Q12:7-10** - Brothers plot against Yusuf
- **Q12:11-14** - Request to take Yusuf out
- **Q12:15-17** - Throwing him in the well
- **Q12:18** - Returning with false story

### Part 3: Egypt - The Aziz's House (Verses 19-35)
- **Q12:19-22** - Taken to Egypt, sold to Aziz
- **Q12:23-29** - Trial with Aziz's wife
- **Q12:30-35** - Women's gathering and temptation

### Part 4: The Prison (Verses 36-53)
- **Q12:36-42** - Two prisoners, dream interpretation
- **Q12:43-49** - King's dream
- **Q12:50-53** - Release from prison

### Part 5: Rise to Power (Verses 54-68)
- **Q12:54-56** - Yusuf appointed over storehouses
- **Q12:57-68** - Brothers come to Egypt, first meeting

### Part 6: Reunion (Verses 69-93)
- **Q12:69-79** - Keeping Benjamin
- **Q12:80-93** - Return of brothers, revelation of identity

### Part 7: Family Reunited (Verses 94-101)
- **Q12:94-96** - Shirt thrown on Yaqub's face, sight restored
- **Q12:97-100** - Family comes to Egypt, prostration fulfilled
- **Q101** - Yusuf's prayer

### Epilogue (Verses 102-111)
- **Q12:102-104** - Message of the story
- **Q12:105-111** - Lessons and signs

---

## Verse Index

| Section | Verses | Reference in normalized_quran.json |
|---------|--------|-----------------------------------|
| Prologue | 1-3 | verse_id: "12_1" to "12_3" |
| The Dream | 4-6 | verse_id: "12_4" to "12_6" |
| Brothers' Plot | 7-18 | verse_id: "12_7" to "12_18" |
| Egypt - Aziz's House | 19-35 | verse_id: "12_19" to "12_35" |
| The Prison | 36-53 | verse_id: "12_36" to "12_53" |
| Rise to Power | 54-68 | verse_id: "12_54" to "12_68" |
| Reunion | 69-93 | verse_id: "12_69" to "12_93" |
| Family Reunited | 94-101 | verse_id: "12_94" to "12_101" |
| Epilogue | 102-111 | verse_id: "12_102" to "12_111" |

---

## Key Themes

1. **Sabr (Patience)** - Beautiful patience in face of betrayal
2. **Tawakkul (Trust in Allah)** - Reliance on divine plan
3. **Ihsan (Excellence)** - Excellence even in prison
4. **Maghfirah (Forgiveness)** - Forgiving those who wronged
5. **Hikmah (Wisdom)** - Divine wisdom in apparent calamity

---

## Access Verses Programmatically

```python
import json

# Load consolidated Quran data with Arabic text
with open('../consolidated_data/verse_consolidated.json', 'r', encoding='utf-8') as f:
    quran = json.load(f)

# Get all Yusuf verses (Surah 12)
yusuf_verses = []
for verse in quran:
    if verse['surah'] == 12:
        yusuf_verses.append(verse)

print(f"Total verses in Surah Yusuf: {len(yusuf_verses)}")

# Get specific verse (e.g., Q12:4 - The Dream)
for verse in yusuf_verses:
    if verse['verse'] == 4:
        print(f"Q12:{verse['verse']}")
        print(f"Arabic: {verse['text_ar']}")
        break
```

---

## Cross-References

### Related Topics
- [[Patience]] - See: `../topics/patience_sabr.md`
- [[Forgiveness]] - See: `../topics/forgiveness_maghfirah.md`
- [[Dreams]] - See: `../topics/dreams_interpretation.md`
- [[Family]] - See: `../topics/family_relations.md`
- [[Trust in Allah]] - See: `../topics/trust_in_allah_tawakkul.md`

### Related Stories
- [[Yaqub (Jacob)]] - See: `ibrahim_abraham.md` (grandfather)
- [[Musa (Moses)]] - See: `musa_moses.md` (similar Egypt narrative)
- [[Other Prophets]] - See: `other_prophets.md`

---

## Lessons from the Story

1. **Apparent evil may contain hidden good** - The well led to kingship
2. **Patience brings reward** - "Beautiful patience" was rewarded
3. **Temptation can be resisted** - Yusuf chose prison over sin
4. **Skills should be used for good** - Dream interpretation for service
5. **Forgiveness is superior to revenge** - Forgave his brothers
6. **Family bonds are sacred** - Reunited with father and brothers

---

**Next Story**: [[Musa (Moses)]] - See: `musa_moses.md`  
**Previous**: [[Stories Index]] - See: `README.md`
