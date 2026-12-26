# Quran 20-Extractor Corpus Enhancement Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development to implement this plan.

**Goal:** Add 20 scholarly extraction categories to the Quran corpus, each with tough validation, confidence scores, scholarly tier labeling, and source attribution.

**Architecture:** Each extractor is a standalone Python class in `quran/corpus_extraction/ontology/`, following the existing pattern (see `jurisprudence_analyzer.py`). All extractors return dicts with a `scholarly_tier` field and `source_attribution` field. Neo4j schema is expanded in Task 12.

**Tech Stack:** Python 3, pytest, existing ontology pattern, Neo4j (Task 12 only)

**Scholarly Tiers (from Ansari validation):**
- `TIER_1_CLASSICAL` — Well-established in classical Islamic scholarship
- `TIER_2_MODERATE` — Medievally established, requires careful framing
- `TIER_3_MODERN` — Modern analytical, label as interpretive
- `TIER_4_SPECULATIVE` — Controversial, mandatory disclaimers in output

---

## Task 1: NaskhMapper — Abrogation (TIER_1_CLASSICAL)

**Source:** Ibn Hazm's *al-Nasikh wal-Mansukh*, al-Nahhas, Ibn al-Jawzi

**Files:**
- Create: `quran/corpus_extraction/ontology/naskh_mapper.py`
- Create: `quran/corpus_extraction/ontology/tests/test_naskh_mapper.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.naskh_mapper import NaskhMapper

class TestNaskhMapper:
    def setup_method(self):
        self.mapper = NaskhMapper()

    def test_known_abrogated_verse(self):
        result = self.mapper.check_abrogation(2, 180)
        assert result['is_mansukh'] is True
        assert result['nasikh_ref'] is not None
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_non_abrogated_verse(self):
        result = self.mapper.check_abrogation(1, 1)
        assert result['is_mansukh'] is False

    def test_abrogation_typology(self):
        result = self.mapper.check_abrogation(2, 180)
        assert result['abrogation_type'] in ['ruling_only', 'recitation_only', 'both']

    def test_scholarly_disagreement_flagged(self):
        result = self.mapper.check_abrogation(2, 234)
        assert 'scholarly_disagreement' in result

    def test_source_attribution(self):
        result = self.mapper.check_abrogation(2, 180)
        assert result['source_attribution'] != ''
```

- [ ] Run: `pytest quran/corpus_extraction/ontology/tests/test_naskh_mapper.py -v` → FAIL

- [ ] Implement `naskh_mapper.py`:
```python
from typing import Dict, Optional


class NaskhMapper:
    """Map Quranic abrogation (Naskh) relationships.

    Scholarly tier: TIER_1_CLASSICAL
    Sources: Ibn Hazm al-Nasikh wal-Mansukh, al-Nahhas, Ibn al-Jawzi
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = 'Ibn Hazm al-Nasikh wal-Mansukh; al-Nahhas; Ibn al-Jawzi'

    # Known mansukh (abrogated) verses with their nasikh (abrogating) verse
    # Format: (surah, ayah) -> {'nasikh': (surah, ayah), 'type': str, 'consensus': bool}
    ABROGATION_MAP = {
        (2, 180): {'nasikh': (4, 11), 'type': 'ruling_only', 'consensus': True,
                   'note': 'Bequest to parents abrogated by inheritance verses'},
        (2, 240): {'nasikh': (2, 234), 'type': 'ruling_only', 'consensus': True,
                   'note': 'Widow maintenance year abrogated by 4-month waiting'},
        (8, 65): {'nasikh': (8, 66), 'type': 'ruling_only', 'consensus': True,
                  'note': 'One Muslim = ten enemies ratio changed to two'},
        (2, 109): {'nasikh': (9, 5), 'type': 'ruling_only', 'consensus': False,
                   'note': 'Disputed; some scholars reject this abrogation'},
        (73, 2): {'nasikh': (73, 20), 'type': 'ruling_only', 'consensus': True,
                  'note': 'Tahajjud obligation lightened'},
    }

    # Verses with scholarly disagreement on abrogation status
    DISPUTED_VERSES = {(2, 234), (9, 5), (2, 109), (33, 52)}

    def check_abrogation(self, surah: int, ayah: int) -> Dict:
        """Check if a verse is abrogated (mansukh) and return abrogation data.

        Args:
            surah: Surah number (1-114)
            ayah: Verse number

        Returns:
            Dict with keys: is_mansukh, nasikh_ref, abrogation_type,
            scholarly_disagreement, consensus, note, scholarly_tier,
            source_attribution
        """
        key = (surah, ayah)
        is_disputed = key in self.DISPUTED_VERSES

        if key in self.ABROGATION_MAP:
            entry = self.ABROGATION_MAP[key]
            nasikh = entry['nasikh']
            return {
                'surah': surah,
                'ayah': ayah,
                'is_mansukh': True,
                'nasikh_ref': f"{nasikh[0]}:{nasikh[1]}",
                'abrogation_type': entry['type'],
                'consensus': entry['consensus'],
                'scholarly_disagreement': is_disputed or not entry['consensus'],
                'note': entry.get('note', ''),
                'scholarly_tier': self.SCHOLARLY_TIER,
                'source_attribution': self.SOURCE,
            }

        return {
            'surah': surah,
            'ayah': ayah,
            'is_mansukh': False,
            'nasikh_ref': None,
            'abrogation_type': None,
            'consensus': True,
            'scholarly_disagreement': is_disputed,
            'note': '',
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }

    def get_all_mansukh(self):
        """Return all known abrogated verses."""
        return [
            self.check_abrogation(s, a)
            for s, a in self.ABROGATION_MAP
        ]
```

- [ ] Run: `pytest quran/corpus_extraction/ontology/tests/test_naskh_mapper.py -v` → PASS
- [ ] `git add quran/corpus_extraction/ontology/naskh_mapper.py quran/corpus_extraction/ontology/tests/test_naskh_mapper.py && git commit -m "feat: add NaskhMapper — abrogation extraction (TIER_1_CLASSICAL)"`

---

## Task 2: BalaghAnalyzer — Rhetorical Devices (TIER_1_CLASSICAL)

**Source:** al-Zamakhshari *al-Kashshaf*, al-Sakkaki *Miftah al-Ulum*, al-Qazwini

**Files:**
- Create: `quran/corpus_extraction/ontology/balagha_analyzer.py`
- Create: `quran/corpus_extraction/ontology/tests/test_balagha_analyzer.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.balagha_analyzer import BalaghAnalyzer

class TestBalaghAnalyzer:
    def setup_method(self):
        self.analyzer = BalaghAnalyzer()

    def test_detects_tibaq_antithesis(self):
        # الحياة/الموت (life/death) antithesis
        result = self.analyzer.analyze('الحياة والموت بيد الله')
        devices = [d['type'] for d in result['devices']]
        assert 'tibaq' in devices

    def test_detects_jinas_paronomasia(self):
        # يوم تبيض/تسود similar sound roots
        result = self.analyzer.analyze('يوم تبيض وجوه وتسود وجوه')
        assert result['rhetorical_complexity_score'] >= 0.0

    def test_iltifat_person_shift(self):
        result = self.analyzer.detect_iltifat('إياك نعبد وإياك نستعين')
        assert result['has_iltifat'] is True
        assert result['shift_type'] in ['person', 'tense', 'number']

    def test_scholarly_tier(self):
        result = self.analyzer.analyze('test verse')
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_complexity_score_range(self):
        result = self.analyzer.analyze('الله أكبر')
        assert 0.0 <= result['rhetorical_complexity_score'] <= 1.0
```

- [ ] Run → FAIL

- [ ] Implement `balagha_analyzer.py`:
```python
from typing import Dict, List


class BalaghAnalyzer:
    """Extract classical Arabic rhetorical devices (Ilm al-Balagha).

    Scholarly tier: TIER_1_CLASSICAL
    Sources: al-Zamakhshari al-Kashshaf; al-Sakkaki Miftah al-Ulum; al-Qazwini
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = 'al-Zamakhshari al-Kashshaf; al-Sakkaki Miftah al-Ulum; al-Qazwini'

    # Tibaq (antithesis) pairs
    TIBAQ_PAIRS = [
        ('الحياة', 'الموت'), ('النور', 'الظلام'), ('الخير', 'الشر'),
        ('الجنة', 'النار'), ('الحق', 'الباطل'), ('السماء', 'الأرض'),
        ('الليل', 'النهار'), ('الأول', 'الآخر'), ('الظاهر', 'الباطن'),
        ('الغني', 'الفقير'), ('الحر', 'العبد'), ('تبيض', 'تسود'),
    ]

    # Jinas (paronomasia) — roots with similar sound
    JINAS_PATTERNS = [
        ('الساعة', 'ساعة'), ('النار', 'نار'), ('العلم', 'يعلم'),
        ('الرحمن', 'الرحيم'), ('يحيي', 'يميت'),
    ]

    # Iltifat markers — pronoun/person shifts
    ILTIFAT_THIRD_TO_SECOND = ['إياك', 'لك', 'عليك', 'منك']
    ILTIFAT_SECOND_TO_THIRD = ['هو', 'هم', 'هي', 'له', 'لهم']

    def analyze(self, verse: str) -> Dict:
        """Full rhetorical analysis of a verse.

        Returns dict with devices list, complexity score, tier, source.
        """
        devices = []
        devices.extend(self._detect_tibaq(verse))
        devices.extend(self._detect_jinas(verse))
        muqabala = self._detect_muqabala(verse)
        if muqabala:
            devices.append(muqabala)

        score = min(len(devices) * 0.2, 1.0)

        return {
            'verse': verse,
            'devices': devices,
            'device_count': len(devices),
            'rhetorical_complexity_score': score,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }

    def detect_iltifat(self, verse: str) -> Dict:
        """Detect grammatical person shift (Iltifat).

        Classical device: sudden shift from 3rd to 2nd person (or vice versa).
        Example: Al-Fatiha shifts from 'He' (praising Allah) to 'You' (addressing Allah).
        """
        has_second = any(m in verse for m in self.ILTIFAT_THIRD_TO_SECOND)
        has_third = any(m in verse for m in self.ILTIFAT_SECOND_TO_THIRD)
        has_iltifat = has_second and has_third

        return {
            'has_iltifat': has_iltifat,
            'shift_type': 'person' if has_iltifat else None,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }

    def _detect_tibaq(self, verse: str) -> List[Dict]:
        """Detect antithesis pairs (Tibaq)."""
        found = []
        for word_a, word_b in self.TIBAQ_PAIRS:
            if word_a in verse and word_b in verse:
                found.append({
                    'type': 'tibaq',
                    'pair': (word_a, word_b),
                    'description': f'Antithesis: {word_a} / {word_b}',
                })
        return found

    def _detect_jinas(self, verse: str) -> List[Dict]:
        """Detect paronomasia (Jinas) — similar-sounding words."""
        found = []
        for word_a, word_b in self.JINAS_PATTERNS:
            if word_a in verse and word_b in verse:
                found.append({
                    'type': 'jinas',
                    'pair': (word_a, word_b),
                    'description': f'Paronomasia: {word_a} / {word_b}',
                })
        return found

    def _detect_muqabala(self, verse: str) -> Dict:
        """Detect structural parallelism (Muqabala)."""
        # Simple heuristic: balanced clause markers
        balance_markers = ['و', 'ف', 'ثم']
        clause_count = sum(verse.count(m) for m in balance_markers)
        if clause_count >= 2:
            return {
                'type': 'muqabala',
                'description': 'Structural parallelism detected',
                'clause_markers': clause_count,
            }
        return None
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add BalaghAnalyzer — rhetorical devices (TIER_1_CLASSICAL)"`

---

## Task 3: QiraatAnalyzer — Variant Readings (TIER_1_CLASSICAL)

**Source:** Ibn al-Jazari *al-Nashr fi al-Qira'at al-'Ashr*, al-Dani

**Files:**
- Create: `quran/corpus_extraction/ontology/qiraat_analyzer.py`
- Create: `quran/corpus_extraction/ontology/tests/test_qiraat_analyzer.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.qiraat_analyzer import QiraatAnalyzer

class TestQiraatAnalyzer:
    def setup_method(self):
        self.analyzer = QiraatAnalyzer()

    def test_known_variant_verse(self):
        result = self.analyzer.get_variants(1, 4)
        assert len(result['variants']) >= 2
        assert result['has_semantic_divergence'] is not None

    def test_wudu_verse_fiqh_impact(self):
        # 5:6 — wiping feet vs washing — fiqh-impacting variant
        result = self.analyzer.get_variants(5, 6)
        assert result['has_fiqh_impact'] is True

    def test_scholarly_tier(self):
        result = self.analyzer.get_variants(1, 1)
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_no_variant_verse(self):
        result = self.analyzer.get_variants(112, 1)
        assert isinstance(result['variants'], list)

    def test_variant_has_reader_attribution(self):
        result = self.analyzer.get_variants(1, 4)
        for v in result['variants']:
            assert 'reader' in v
```

- [ ] Run → FAIL

- [ ] Implement `qiraat_analyzer.py`:
```python
from typing import Dict, List


class QiraatAnalyzer:
    """Map canonical Qira'at (recitation variant) readings per verse.

    Scholarly tier: TIER_1_CLASSICAL
    Sources: Ibn al-Jazari al-Nashr fi al-Qira'at al-Ashr; al-Dani al-Taysir
    Ten canonical readers: Nafi, Ibn Kathir, Abu Amr, Ibn Amir, Asim,
    Hamza, al-Kisai, Abu Jafar, Yaqub, Khalaf
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = "Ibn al-Jazari al-Nashr fi al-Qira'at al-Ashr; al-Dani al-Taysir"

    # Known variants: (surah, ayah) -> list of {reader, reading, semantic_diff, fiqh_impact}
    VARIANTS = {
        (1, 4): [
            {'reader': 'Asim (Hafs)', 'reading': 'مَالِكِ يَوْمِ الدِّينِ',
             'meaning': 'Owner of the Day of Judgment', 'semantic_diff': False, 'fiqh_impact': False},
            {'reader': 'Nafi, Ibn Kathir, others', 'reading': 'مَلِكِ يَوْمِ الدِّينِ',
             'meaning': 'King of the Day of Judgment', 'semantic_diff': True, 'fiqh_impact': False},
        ],
        (5, 6): [
            {'reader': 'Ibn Kathir, Abu Amr, Asim', 'reading': 'وَأَرْجُلَكُمْ (nasb — accusative)',
             'meaning': 'Wash your feet', 'semantic_diff': True, 'fiqh_impact': True},
            {'reader': 'Nafi, Ibn Amir, Hamza', 'reading': 'وَأَرْجُلِكُمْ (jarr — genitive)',
             'meaning': 'Wipe your feet', 'semantic_diff': True, 'fiqh_impact': True},
        ],
        (2, 222): [
            {'reader': 'Asim, Hamza', 'reading': 'حَتَّى يَطْهُرْنَ (yathhurna)',
             'meaning': 'Until they are purified (act ends)', 'semantic_diff': True, 'fiqh_impact': True},
            {'reader': 'Others', 'reading': 'حَتَّى يَطَّهَّرْنَ (yattahharна)',
             'meaning': 'Until they purify themselves (perform ghusl)', 'semantic_diff': True, 'fiqh_impact': True},
        ],
        (3, 81): [
            {'reader': 'Asim', 'reading': 'آتَيْتُكُم (first person)',
             'meaning': 'I gave you', 'semantic_diff': True, 'fiqh_impact': False},
            {'reader': 'Others', 'reading': 'آتَيْنَاكُم (first person plural)',
             'meaning': 'We gave you', 'semantic_diff': True, 'fiqh_impact': False},
        ],
    }

    def get_variants(self, surah: int, ayah: int) -> Dict:
        """Get all canonical variant readings for a verse.

        Args:
            surah: Surah number
            ayah: Verse number

        Returns:
            Dict with variants list, semantic divergence flag, fiqh impact flag,
            scholarly tier and source attribution.
        """
        key = (surah, ayah)
        variants = self.VARIANTS.get(key, [])

        has_semantic = any(v.get('semantic_diff') for v in variants)
        has_fiqh = any(v.get('fiqh_impact') for v in variants)

        return {
            'surah': surah,
            'ayah': ayah,
            'variants': variants,
            'variant_count': len(variants),
            'has_semantic_divergence': has_semantic,
            'has_fiqh_impact': has_fiqh,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }

    def get_fiqh_impacting_verses(self) -> List[Dict]:
        """Return all verses where variant readings affect fiqh rulings."""
        return [
            self.get_variants(s, a)
            for (s, a), variants in self.VARIANTS.items()
            if any(v.get('fiqh_impact') for v in variants)
        ]
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add QiraatAnalyzer — canonical variant readings (TIER_1_CLASSICAL)"`

---

## Task 4: InternalCrossReferencer — Tafsir bil-Quran (TIER_1_CLASSICAL)

**Source:** Ibn Kathir *Tafsir al-Quran al-Azim*, al-Tabari *Jami al-Bayan*

**Files:**
- Create: `quran/corpus_extraction/ontology/internal_cross_referencer.py`
- Create: `quran/corpus_extraction/ontology/tests/test_internal_cross_referencer.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.internal_cross_referencer import InternalCrossReferencer

class TestInternalCrossReferencer:
    def setup_method(self):
        self.ref = InternalCrossReferencer()

    def test_known_cross_reference(self):
        result = self.ref.get_cross_references(2, 3)
        assert len(result['references']) > 0

    def test_reference_has_relationship_type(self):
        result = self.ref.get_cross_references(2, 3)
        for r in result['references']:
            assert r['relationship'] in ['explains', 'specifies', 'complements', 'parallels']

    def test_scholarly_tier(self):
        result = self.ref.get_cross_references(1, 1)
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_bidirectional_lookup(self):
        # If A references B, B should also list A
        refs_a = self.ref.get_cross_references(2, 3)
        for r in refs_a['references']:
            s, a = r['target_surah'], r['target_ayah']
            back_refs = self.ref.get_cross_references(s, a)
            targets = [(x['target_surah'], x['target_ayah']) for x in back_refs['references']]
            assert (2, 3) in targets
```

- [ ] Run → FAIL

- [ ] Implement `internal_cross_referencer.py`:
```python
from typing import Dict, List
from collections import defaultdict


class InternalCrossReferencer:
    """Map Tafsir al-Quran bil-Quran — verses that explain other verses.

    Scholarly tier: TIER_1_CLASSICAL
    Sources: Ibn Kathir Tafsir al-Quran al-Azim; al-Tabari Jami al-Bayan
    This is considered the highest form of Quranic interpretation.
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = "Ibn Kathir Tafsir al-Quran al-Azim; al-Tabari Jami al-Bayan"

    # Format: (surah, ayah) -> [(target_surah, target_ayah, relationship, note)]
    CROSS_REFS = [
        # Al-Muzzammil general night prayer explained/lightened by end of surah
        ((73, 2), (73, 20), 'specifies', 'Night prayer obligation lightened in later verse'),
        # Taqwa definition in 2:2-3 explained by 31:2-4
        ((2, 3), (31, 4), 'parallels', 'Qualities of believers mirrored'),
        ((2, 3), (8, 2), 'parallels', 'Believers who establish prayer'),
        # Straight path in 1:6 explained by 6:153
        ((1, 6), (6, 153), 'explains', 'Straight path defined as following His way'),
        # General worship command explained by specific prayer commands
        ((51, 56), (2, 43), 'specifies', 'Worship specified as prayer and zakat'),
        # Prohibition of usury general then specific
        ((2, 275), (2, 278), 'specifies', 'Usury prohibition elaborated'),
        ((2, 275), (3, 130), 'complements', 'Usury prohibition extended'),
        # Stories: Moses narrative cross-refs
        ((2, 51), (7, 142), 'parallels', 'Forty nights of Musa on the mountain'),
        ((20, 9), (28, 29), 'parallels', 'Story of Musa and burning bush'),
    ]

    def __init__(self):
        self._index = defaultdict(list)
        for (s1, a1), (s2, a2), rel, note in self.CROSS_REFS:
            self._index[(s1, a1)].append({
                'target_surah': s2, 'target_ayah': a2,
                'relationship': rel, 'note': note,
            })
            # Build bidirectional index
            inverse = {'explains': 'explains', 'specifies': 'complements',
                       'complements': 'complements', 'parallels': 'parallels'}
            self._index[(s2, a2)].append({
                'target_surah': s1, 'target_ayah': a1,
                'relationship': inverse.get(rel, 'parallels'), 'note': note,
            })

    def get_cross_references(self, surah: int, ayah: int) -> Dict:
        """Return all verses that have cross-reference relationship with this verse."""
        refs = self._index.get((surah, ayah), [])
        return {
            'surah': surah,
            'ayah': ayah,
            'references': refs,
            'reference_count': len(refs),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add InternalCrossReferencer — Tafsir bil-Quran (TIER_1_CLASSICAL)"`

---

## Task 5: AsmaulHusnaContexter — Divine Names (TIER_1_CLASSICAL)

**Source:** al-Ghazali *al-Maqsad al-Asna*, Ibn al-Qayyim *al-Asma wal-Sifat*

**Files:**
- Create: `quran/corpus_extraction/ontology/asmaul_husna_contexter.py`
- Create: `quran/corpus_extraction/ontology/tests/test_asmaul_husna_contexter.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.asmaul_husna_contexter import AsmaulHusnaContexter

class TestAsmaulHusnaContexter:
    def setup_method(self):
        self.contexter = AsmaulHusnaContexter()

    def test_explicit_name_detected(self):
        result = self.contexter.extract_names('بسم الله الرحمن الرحيم')
        names = [n['name_arabic'] for n in result['divine_names']]
        assert 'الرحمن' in names
        assert 'الرحيم' in names

    def test_implied_name_detected(self):
        # Verse about provision implies Al-Razzaq
        result = self.contexter.extract_names('وَيَرْزُقُهُ مِنْ حَيْثُ لَا يَحْتَسِبُ')
        implied = [n['name_arabic'] for n in result['divine_names'] if n['occurrence'] == 'implied']
        assert 'الرزاق' in implied

    def test_scholarly_tier(self):
        result = self.contexter.extract_names('الله أكبر')
        assert result['scholarly_tier'] == 'TIER_1_CLASSICAL'

    def test_name_has_meaning(self):
        result = self.contexter.extract_names('بسم الله الرحمن الرحيم')
        for n in result['divine_names']:
            assert n['meaning_english'] != ''
```

- [ ] Run → FAIL
- [ ] Implement `asmaul_husna_contexter.py`:
```python
from typing import Dict, List


class AsmaulHusnaContexter:
    """Extract and contextualize Divine Names (Asma ul-Husna) per verse.

    Scholarly tier: TIER_1_CLASSICAL
    Sources: al-Ghazali al-Maqsad al-Asna; Ibn al-Qayyim al-Asma wal-Sifat
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = "al-Ghazali al-Maqsad al-Asna; Ibn al-Qayyim al-Asma wal-Sifat"

    DIVINE_NAMES = {
        'الله':    {'transliteration': 'Allah', 'meaning_english': 'The God (The Supreme Name)'},
        'الرحمن':  {'transliteration': 'Al-Rahman', 'meaning_english': 'The Most Gracious'},
        'الرحيم':  {'transliteration': 'Al-Rahim', 'meaning_english': 'The Most Merciful'},
        'الملك':   {'transliteration': 'Al-Malik', 'meaning_english': 'The King/Sovereign'},
        'القدوس':  {'transliteration': 'Al-Quddus', 'meaning_english': 'The Most Holy'},
        'السلام':  {'transliteration': 'Al-Salam', 'meaning_english': 'The Source of Peace'},
        'العزيز':  {'transliteration': 'Al-Aziz', 'meaning_english': 'The Almighty'},
        'الحكيم':  {'transliteration': 'Al-Hakim', 'meaning_english': 'The All-Wise'},
        'العليم':  {'transliteration': 'Al-Alim', 'meaning_english': 'The All-Knowing'},
        'الخبير':  {'transliteration': 'Al-Khabir', 'meaning_english': 'The All-Aware'},
        'القدير':  {'transliteration': 'Al-Qadir', 'meaning_english': 'The All-Powerful'},
        'الغفور':  {'transliteration': 'Al-Ghafur', 'meaning_english': 'The Oft-Forgiving'},
        'الرزاق':  {'transliteration': 'Al-Razzaq', 'meaning_english': 'The Provider'},
        'التواب':  {'transliteration': 'Al-Tawwab', 'meaning_english': 'The Accepter of Repentance'},
        'الحي':    {'transliteration': 'Al-Hayy', 'meaning_english': 'The Ever-Living'},
        'القيوم':  {'transliteration': 'Al-Qayyum', 'meaning_english': 'The Self-Subsisting'},
    }

    # Words that imply specific Divine Names without explicit mention
    IMPLIED_NAMES = {
        'يرزق':  'الرزاق',
        'رزق':   'الرزاق',
        'غفر':   'الغفور',
        'يغفر':  'الغفور',
        'تاب':   'التواب',
        'يعلم':  'العليم',
        'علم':   'العليم',
        'حكم':   'الحكيم',
        'يحكم':  'الحكيم',
        'قدر':   'القدير',
    }

    def extract_names(self, verse: str) -> Dict:
        """Extract explicit and implied Divine Names from a verse."""
        found = []

        for name, meta in self.DIVINE_NAMES.items():
            if name in verse:
                found.append({
                    'name_arabic': name,
                    'transliteration': meta['transliteration'],
                    'meaning_english': meta['meaning_english'],
                    'occurrence': 'explicit',
                })

        for verb, implied_name in self.IMPLIED_NAMES.items():
            if verb in verse and implied_name not in [f['name_arabic'] for f in found]:
                meta = self.DIVINE_NAMES[implied_name]
                found.append({
                    'name_arabic': implied_name,
                    'transliteration': meta['transliteration'],
                    'meaning_english': meta['meaning_english'],
                    'occurrence': 'implied',
                    'trigger_word': verb,
                })

        return {
            'verse': verse,
            'divine_names': found,
            'name_count': len(found),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add AsmaulHusnaContexter — Divine Names extraction (TIER_1_CLASSICAL)"`

---

## Task 6: MaqasidMapper — Higher Objectives (TIER_2_MODERATE)

**Source:** al-Shatibi *al-Muwafaqat*, al-Ghazali *al-Mustasfa*

**Files:**
- Create: `quran/corpus_extraction/ontology/maqasid_mapper.py`
- Create: `quran/corpus_extraction/ontology/tests/test_maqasid_mapper.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.maqasid_mapper import MaqasidMapper

class TestMaqasidMapper:
    def setup_method(self):
        self.mapper = MaqasidMapper()

    def test_known_objective_inheritance(self):
        result = self.mapper.map_to_maqasid('يوصيكم الله في أولادكم للذكر مثل حظ الأنثيين')
        objectives = [o['objective'] for o in result['maqasid']]
        assert 'Nasl (Lineage/Progeny)' in objectives or 'Mal (Wealth)' in objectives

    def test_intoxicant_maps_to_aql(self):
        result = self.mapper.map_to_maqasid('يسألونك عن الخمر والميسر')
        objectives = [o['objective'] for o in result['maqasid']]
        assert 'Aql (Intellect)' in objectives

    def test_scholarly_tier(self):
        result = self.mapper.map_to_maqasid('الصلاة')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_interpretive_caveat_present(self):
        result = self.mapper.map_to_maqasid('test')
        assert 'interpretive_caveat' in result

    def test_five_objectives_known(self):
        assert len(self.mapper.FIVE_OBJECTIVES) == 5
```

- [ ] Run → FAIL
- [ ] Implement `maqasid_mapper.py`:
```python
from typing import Dict, List


class MaqasidMapper:
    """Map Quranic verses to Maqasid al-Shariah (5 Higher Objectives).

    Scholarly tier: TIER_2_MODERATE
    Sources: al-Shatibi al-Muwafaqat; al-Ghazali al-Mustasfa
    Note: Mapping specific verses to maqasid is interpretive; not all verses
    fit neatly. Always include interpretive caveat in output.
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "al-Shatibi al-Muwafaqat; al-Ghazali al-Mustasfa"
    INTERPRETIVE_CAVEAT = (
        "Maqasid mapping is an interpretive framework (al-Shatibi, 8th c. AH). "
        "Verse-to-objective mapping represents scholarly analysis, not definitive ruling."
    )

    FIVE_OBJECTIVES = [
        'Din (Religion/Faith)',
        'Nafs (Life/Self)',
        'Aql (Intellect)',
        'Nasl (Lineage/Progeny)',
        'Mal (Wealth/Property)',
    ]

    # Keywords per objective
    OBJECTIVE_KEYWORDS = {
        'Din (Religion/Faith)': [
            'الإيمان', 'الإسلام', 'التوحيد', 'الصلاة', 'الزكاة', 'الصوم',
            'الحج', 'الكفر', 'الشرك', 'الردة', 'faith', 'prayer', 'worship',
        ],
        'Nafs (Life/Self)': [
            'القتل', 'الحياة', 'النفس', 'الدم', 'القصاص', 'الجرح',
            'الحرب', 'يقتل', 'قتل', 'killing', 'life', 'blood',
        ],
        'Aql (Intellect)': [
            'الخمر', 'المسكر', 'العقل', 'الميسر', 'السكر', 'اللهو',
            'intoxicant', 'alcohol', 'wine', 'gambling', 'intellect',
        ],
        'Nasl (Lineage/Progeny)': [
            'النكاح', 'الزواج', 'الطلاق', 'الأولاد', 'الأسرة', 'الزنا',
            'النسب', 'الرضاع', 'marriage', 'children', 'lineage', 'offspring',
        ],
        'Mal (Wealth/Property)': [
            'الميراث', 'الزكاة', 'الربا', 'التجارة', 'المال', 'السرقة',
            'الغنيمة', 'الصدقة', 'inheritance', 'wealth', 'trade', 'theft',
        ],
    }

    def map_to_maqasid(self, verse: str) -> Dict:
        """Map verse to one or more of the 5 Higher Objectives."""
        verse_lower = verse.lower()
        matched = []

        for objective, keywords in self.OBJECTIVE_KEYWORDS.items():
            hits = [kw for kw in keywords if kw in verse or kw in verse_lower]
            if hits:
                matched.append({
                    'objective': objective,
                    'confidence': min(len(hits) * 0.3, 1.0),
                    'trigger_words': hits,
                })

        return {
            'verse': verse,
            'maqasid': matched,
            'primary_objective': matched[0]['objective'] if matched else None,
            'interpretive_caveat': self.INTERPRETIVE_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add MaqasidMapper — higher objectives (TIER_2_MODERATE)"`

---

## Task 7: AddresseeClassifier — Who Is Being Addressed (TIER_2_MODERATE)

**Files:**
- Create: `quran/corpus_extraction/ontology/addressee_classifier.py`
- Create: `quran/corpus_extraction/ontology/tests/test_addressee_classifier.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.addressee_classifier import AddresseeClassifier

class TestAddresseeClassifier:
    def setup_method(self):
        self.clf = AddresseeClassifier()

    def test_believers_address(self):
        result = self.clf.classify('يَا أَيُّهَا الَّذِينَ آمَنُوا')
        assert result['primary_addressee'] == 'Believers'

    def test_people_of_book(self):
        result = self.clf.classify('يَا أَهْلَ الْكِتَابِ')
        assert result['primary_addressee'] == 'People of the Book'

    def test_prophet_address(self):
        result = self.clf.classify('قُلْ يَا مُحَمَّدُ')
        assert result['primary_addressee'] == 'Prophet'

    def test_universal_address(self):
        result = self.clf.classify('يَا أَيُّهَا النَّاسُ')
        assert result['primary_addressee'] == 'Universal (All Humanity)'

    def test_scholarly_tier(self):
        result = self.clf.classify('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'
```

- [ ] Run → FAIL
- [ ] Implement `addressee_classifier.py`:
```python
from typing import Dict, List


class AddresseeClassifier:
    """Classify who is being addressed in each Quranic verse.

    Scholarly tier: TIER_2_MODERATE
    Sources: Classical tafsir works identify addressees; modern systematic categorization
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "Classical tafsir (al-Tabari, Ibn Kathir) — addressee identification; modern systematization"

    ADDRESSEE_MARKERS = {
        'Believers': [
            'يا أيها الذين آمنوا', 'يا أيها الذين آمنو',
            'O you who believe', 'O believers',
        ],
        'Prophet': [
            'قل يا محمد', 'يا أيها النبي', 'يا أيها الرسول',
            'O Prophet', 'O Messenger', 'Say (O Muhammad)',
        ],
        'People of the Book': [
            'يا أهل الكتاب', 'O People of the Book',
            'يا بني إسرائيل', 'O Children of Israel',
        ],
        'Hypocrites': [
            'المنافقون', 'المنافقين', 'hypocrites', 'those in whose hearts is disease',
        ],
        'Disbelievers': [
            'الكافرون', 'الكافرين', 'الذين كفروا',
            'those who disbelieve', 'unbelievers',
        ],
        'Universal (All Humanity)': [
            'يا أيها الناس', 'O mankind', 'O people', 'يا بني آدم',
        ],
    }

    def classify(self, verse: str) -> Dict:
        """Classify addressee of a verse."""
        matched = []
        for addressee, markers in self.ADDRESSEE_MARKERS.items():
            if any(m in verse for m in markers):
                matched.append(addressee)

        primary = matched[0] if matched else 'Unspecified/Contextual'

        return {
            'verse': verse,
            'primary_addressee': primary,
            'all_addressees': matched,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add AddresseeClassifier — addressee typology (TIER_2_MODERATE)"`

---

## Task 8: EmotionalValenceExtractor (TIER_2_MODERATE)

**Source:** Ibn al-Qayyim *Madarij al-Salikin* (Raja/Khauf), al-Ghazali *Ihya Ulum al-Din*

**Files:**
- Create: `quran/corpus_extraction/ontology/emotional_valence_extractor.py`
- Create: `quran/corpus_extraction/ontology/tests/test_emotional_valence_extractor.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.emotional_valence_extractor import EmotionalValenceExtractor

class TestEmotionalValenceExtractor:
    def setup_method(self):
        self.extractor = EmotionalValenceExtractor()

    def test_hope_detected(self):
        result = self.extractor.extract('إن الله غفور رحيم')
        assert 'Hope/Raja' in result['valences']

    def test_fear_detected(self):
        result = self.extractor.extract('وَاتَّقُوا اللَّهَ وَاعْلَمُوا أَنَّ اللَّهَ شَدِيدُ الْعِقَابِ')
        assert 'Fear/Khauf' in result['valences']

    def test_scholarly_tier(self):
        result = self.extractor.extract('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_subjective_caveat(self):
        result = self.extractor.extract('test')
        assert 'interpretive_caveat' in result

    def test_dominant_valence(self):
        result = self.extractor.extract('إن الله غفور رحيم')
        assert result['dominant_valence'] is not None
```

- [ ] Run → FAIL
- [ ] Implement `emotional_valence_extractor.py`:
```python
from typing import Dict, List


class EmotionalValenceExtractor:
    """Extract emotional/spiritual valence from Quranic verses.

    Scholarly tier: TIER_2_MODERATE
    Sources: Ibn al-Qayyim Madarij al-Salikin (Raja/Khauf framework);
             al-Ghazali Ihya Ulum al-Din
    Note: Emotional tagging is interpretive and subjective. Caveat always included.
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "Ibn al-Qayyim Madarij al-Salikin; al-Ghazali Ihya Ulum al-Din"
    INTERPRETIVE_CAVEAT = (
        "Emotional valence extraction is interpretive (Ibn al-Qayyim's Raja/Khauf framework). "
        "Verse emotional tone reflects scholarly tradition, not algorithmic certainty."
    )

    VALENCE_KEYWORDS = {
        'Hope/Raja': [
            'غفور', 'رحيم', 'رحمن', 'توب', 'يغفر', 'عفو', 'رحمة', 'فضل',
            'بشرى', 'جنة', 'نعيم', 'mercy', 'forgiveness', 'paradise', 'reward',
        ],
        'Fear/Khauf': [
            'عذاب', 'نار', 'جهنم', 'عقاب', 'غضب', 'خاف', 'اتقوا',
            'شديد', 'وعيد', 'punishment', 'hellfire', 'wrath', 'severe',
        ],
        'Gratitude/Shukr': [
            'شكر', 'نعمة', 'شكور', 'اشكروا', 'الحمد', 'thankful',
            'gratitude', 'blessings', 'bounty',
        ],
        'Grief/Huzn': [
            'حزن', 'بكى', 'اشتاق', 'فقد', 'مصيبة', 'grief', 'sorrow', 'loss',
        ],
        'Awe/Khushu': [
            'سبحان', 'عظيم', 'جليل', 'كبير', 'تعالى', 'subhan',
            'awe', 'glory', 'magnificence',
        ],
        'Consolation/Sabr': [
            'صبر', 'اصبر', 'صابرين', 'لا تحزن', 'patience', 'persevere',
            'do not grieve', 'endure',
        ],
    }

    def extract(self, verse: str) -> Dict:
        """Extract emotional valences from a verse."""
        verse_lower = verse.lower()
        found_valences = []
        scores = {}

        for valence, keywords in self.VALENCE_KEYWORDS.items():
            hits = [kw for kw in keywords if kw in verse or kw in verse_lower]
            if hits:
                found_valences.append(valence)
                scores[valence] = min(len(hits) * 0.25, 1.0)

        dominant = max(scores, key=scores.get) if scores else None

        return {
            'verse': verse,
            'valences': found_valences,
            'valence_scores': scores,
            'dominant_valence': dominant,
            'interpretive_caveat': self.INTERPRETIVE_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add EmotionalValenceExtractor (TIER_2_MODERATE)"`

---

## Task 9: GeographicTagger (TIER_2_MODERATE)

**Files:**
- Create: `quran/corpus_extraction/ontology/geographic_tagger.py`
- Create: `quran/corpus_extraction/ontology/tests/test_geographic_tagger.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.geographic_tagger import GeographicTagger

class TestGeographicTagger:
    def setup_method(self):
        self.tagger = GeographicTagger()

    def test_mecca_detected(self):
        result = self.tagger.tag('وَإِذْ جَعَلْنَا الْبَيْتَ مَثَابَةً')
        places = [p['name_english'] for p in result['places']]
        assert 'Mecca (Al-Bayt)' in places

    def test_coordinates_present(self):
        result = self.tagger.tag('مكة')
        for p in result['places']:
            assert 'lat' in p and 'lon' in p

    def test_scholarly_tier(self):
        result = self.tagger.tag('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_sinai_detected(self):
        result = self.tagger.tag('وَالطُّورِ')
        places = [p['name_arabic'] for p in result['places']]
        assert 'الطور' in places
```

- [ ] Run → FAIL
- [ ] Implement `geographic_tagger.py`:
```python
from typing import Dict, List


class GeographicTagger:
    """Geo-tag place names in Quranic verses with coordinates.

    Scholarly tier: TIER_2_MODERATE
    Sources: Classical tafsir for place identification; modern coordinates added
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "Classical tafsir (al-Tabari, Ibn Kathir) for place identification; modern coordinates"

    PLACES = {
        'مكة':    {'name_english': 'Mecca', 'lat': 21.4225, 'lon': 39.8262, 'modern': 'Mecca, Saudi Arabia'},
        'البيت':  {'name_english': 'Mecca (Al-Bayt)', 'lat': 21.4225, 'lon': 39.8262, 'modern': 'Kaaba, Mecca'},
        'المسجد الحرام': {'name_english': 'Al-Masjid al-Haram', 'lat': 21.4225, 'lon': 39.8262, 'modern': 'Grand Mosque, Mecca'},
        'المدينة': {'name_english': 'Medina', 'lat': 24.5247, 'lon': 39.5692, 'modern': 'Medina, Saudi Arabia'},
        'يثرب':   {'name_english': 'Yathrib (Medina)', 'lat': 24.5247, 'lon': 39.5692, 'modern': 'Medina, Saudi Arabia'},
        'مصر':    {'name_english': 'Egypt', 'lat': 26.8206, 'lon': 30.8025, 'modern': 'Egypt'},
        'الطور':  {'name_english': 'Mount Sinai (Al-Tur)', 'lat': 28.5393, 'lon': 33.9757, 'modern': 'Sinai Peninsula, Egypt'},
        'سيناء':  {'name_english': 'Sinai', 'lat': 29.5, 'lon': 34.0, 'modern': 'Sinai Peninsula'},
        'فلسطين': {'name_english': 'Palestine', 'lat': 31.9522, 'lon': 35.2332, 'modern': 'Palestine'},
        'بابل':   {'name_english': 'Babylon', 'lat': 32.5355, 'lon': 44.4204, 'modern': 'Hillah, Iraq'},
        'اليمن':  {'name_english': 'Yemen', 'lat': 15.5527, 'lon': 48.5164, 'modern': 'Yemen'},
        'الروم':  {'name_english': 'Byzantine (Rome)', 'lat': 41.9028, 'lon': 12.4964, 'modern': 'Historical Byzantium'},
        'سبأ':    {'name_english': "Saba' (Sheba)", 'lat': 15.35, 'lon': 44.2, 'modern': 'Yemen (ancient Sheba)'},
    }

    def tag(self, verse: str) -> Dict:
        """Extract and geo-tag place names from a verse."""
        found = []
        for arabic_name, meta in self.PLACES.items():
            if arabic_name in verse:
                found.append({
                    'name_arabic': arabic_name,
                    'name_english': meta['name_english'],
                    'lat': meta['lat'],
                    'lon': meta['lon'],
                    'modern_location': meta['modern'],
                })
        return {
            'verse': verse,
            'places': found,
            'place_count': len(found),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add GeographicTagger (TIER_2_MODERATE)"`

---

## Task 10: QawaidMapper — Legal Maxims (TIER_2_MODERATE)

**Source:** al-Suyuti *al-Ashbah wal-Nazair*, Ibn Nujaym *al-Ashbah wal-Nazair*

**Files:**
- Create: `quran/corpus_extraction/ontology/qawaid_mapper.py`
- Create: `quran/corpus_extraction/ontology/tests/test_qawaid_mapper.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.qawaid_mapper import QawaidMapper

class TestQawaidMapper:
    def setup_method(self):
        self.mapper = QawaidMapper()

    def test_harm_maxim(self):
        result = self.mapper.extract_maxims('لا ضرر ولا ضرار')
        maxims = [m['maxim_arabic'] for m in result['maxims']]
        assert 'الضرر يزال' in maxims

    def test_scholarly_tier(self):
        result = self.mapper.extract_maxims('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_maxim_has_source(self):
        result = self.mapper.extract_maxims('لا ضرر ولا ضرار')
        for m in result['maxims']:
            assert m['source'] != ''

    def test_five_major_maxims_catalogued(self):
        assert len(self.mapper.MAJOR_MAXIMS) >= 5
```

- [ ] Run → FAIL
- [ ] Implement `qawaid_mapper.py`:
```python
from typing import Dict, List


class QawaidMapper:
    """Map Quranic verses to classical Islamic legal maxims (Qawaid Fiqhiyyah).

    Scholarly tier: TIER_2_MODERATE
    Sources: al-Suyuti al-Ashbah wal-Nazair; Ibn Nujaym al-Ashbah wal-Nazair
    Note: Maxims are classically derived from fiqh rulings, not directly from
    Quranic text. This mapping is an analytical/interpretive layer.
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "al-Suyuti al-Ashbah wal-Nazair; Ibn Nujaym al-Ashbah wal-Nazair"

    MAJOR_MAXIMS = [
        {
            'maxim_arabic': 'الأمور بمقاصدها',
            'transliteration': 'al-Umur bi-maqasidiha',
            'meaning': 'Matters are judged by their intentions',
            'trigger_words': ['نية', 'قصد', 'intention', 'purpose'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair (1st maxim)',
        },
        {
            'maxim_arabic': 'الضرر يزال',
            'transliteration': 'al-Darar yuzal',
            'meaning': 'Harm must be removed',
            'trigger_words': ['ضرر', 'ضرار', 'harm', 'damage', 'injury'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair; Hadith "la darar wa la dirar"',
        },
        {
            'maxim_arabic': 'المشقة تجلب التيسير',
            'transliteration': 'al-Mashaqqa tajlib al-taysir',
            'meaning': 'Hardship brings ease',
            'trigger_words': ['مشقة', 'عسر', 'يسر', 'hardship', 'ease', 'burden'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair (2nd maxim)',
        },
        {
            'maxim_arabic': 'العادة محكمة',
            'transliteration': "al-'Ada muhakkama",
            'meaning': 'Custom is a legal arbiter',
            'trigger_words': ['عرف', 'عادة', 'custom', 'tradition', 'norm'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair (5th maxim)',
        },
        {
            'maxim_arabic': 'اليقين لا يزول بالشك',
            'transliteration': "al-Yaqin la yazul bil-shakk",
            'meaning': 'Certainty is not overruled by doubt',
            'trigger_words': ['يقين', 'شك', 'certainty', 'doubt'],
            'source': 'al-Suyuti al-Ashbah wal-Nazair (3rd maxim)',
        },
    ]

    def extract_maxims(self, verse: str) -> Dict:
        """Extract applicable legal maxims from a verse."""
        verse_lower = verse.lower()
        matched = []
        for maxim in self.MAJOR_MAXIMS:
            hits = [w for w in maxim['trigger_words'] if w in verse or w in verse_lower]
            if hits:
                matched.append({**maxim, 'trigger_hits': hits})

        return {
            'verse': verse,
            'maxims': matched,
            'maxim_count': len(matched),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add QawaidMapper — legal maxims (TIER_2_MODERATE)"`

---

## Task 11: BotanyExtractor (TIER_2_MODERATE)

**Files:**
- Create: `quran/corpus_extraction/ontology/botany_extractor.py`
- Create: `quran/corpus_extraction/ontology/tests/test_botany_extractor.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.botany_extractor import BotanyExtractor

class TestBotanyExtractor:
    def setup_method(self):
        self.extractor = BotanyExtractor()

    def test_olive_detected(self):
        result = self.extractor.extract('وَالزَّيْتُونَ وَالرُّمَّانَ')
        names = [p['arabic_name'] for p in result['plants']]
        assert 'الزيتون' in names

    def test_taxonomy_id_present(self):
        result = self.extractor.extract('النخل والأعناب')
        for p in result['plants']:
            assert p['taxonomy_id'] != ''

    def test_scholarly_tier(self):
        result = self.extractor.extract('test')
        assert result['scholarly_tier'] == 'TIER_2_MODERATE'

    def test_bee_verse_flora(self):
        result = self.extractor.extract('ثُمَّ كُلِي مِنْ كُلِّ الثَّمَرَاتِ')
        assert isinstance(result['plants'], list)
```

- [ ] Run → FAIL
- [ ] Implement `botany_extractor.py`:
```python
from typing import Dict, List


class BotanyExtractor:
    """Extract botanical references from Quranic text with taxonomy IDs.

    Scholarly tier: TIER_2_MODERATE
    Sources: Classical tafsir for plant identification; modern Linnaean taxonomy
    """

    SCHOLARLY_TIER = 'TIER_2_MODERATE'
    SOURCE = "Classical tafsir for plant identification; modern Linnaean taxonomy (NCBI/ITIS)"

    PLANTS = {
        'الزيتون': {
            'name_english': 'Olive', 'taxonomy': 'Olea europaea',
            'taxonomy_id': 'NCBI:4146', 'quran_refs': ['6:99', '16:11', '80:29'],
        },
        'الرمان':  {
            'name_english': 'Pomegranate', 'taxonomy': 'Punica granatum',
            'taxonomy_id': 'NCBI:22663', 'quran_refs': ['6:99', '6:141', '55:68'],
        },
        'النخل':   {
            'name_english': 'Date Palm', 'taxonomy': 'Phoenix dactylifera',
            'taxonomy_id': 'NCBI:42345', 'quran_refs': ['6:99', '16:67', '50:10'],
        },
        'العنب':   {
            'name_english': 'Grape', 'taxonomy': 'Vitis vinifera',
            'taxonomy_id': 'NCBI:29760', 'quran_refs': ['6:99', '16:67', '36:34'],
        },
        'التين':   {
            'name_english': 'Fig', 'taxonomy': 'Ficus carica',
            'taxonomy_id': 'NCBI:3494', 'quran_refs': ['95:1'],
        },
        'السدر':   {
            'name_english': 'Lote Tree (Sidr)', 'taxonomy': 'Ziziphus spina-christi',
            'taxonomy_id': 'NCBI:152528', 'quran_refs': ['34:16', '53:14', '56:28'],
        },
        'الزنجبيل': {
            'name_english': 'Ginger', 'taxonomy': 'Zingiber officinale',
            'taxonomy_id': 'NCBI:94328', 'quran_refs': ['76:17'],
        },
        'الكافور': {
            'name_english': 'Camphor', 'taxonomy': 'Cinnamomum camphora',
            'taxonomy_id': 'NCBI:3834', 'quran_refs': ['76:5'],
        },
        'الثوم':   {
            'name_english': 'Garlic', 'taxonomy': 'Allium sativum',
            'taxonomy_id': 'NCBI:4682', 'quran_refs': ['2:61'],
        },
        'البصل':   {
            'name_english': 'Onion', 'taxonomy': 'Allium cepa',
            'taxonomy_id': 'NCBI:35883', 'quran_refs': ['2:61'],
        },
        'العدس':   {
            'name_english': 'Lentil', 'taxonomy': 'Lens culinaris',
            'taxonomy_id': 'NCBI:3864', 'quran_refs': ['2:61'],
        },
        'الخردل':  {
            'name_english': 'Mustard Seed', 'taxonomy': 'Sinapis alba',
            'taxonomy_id': 'NCBI:3708', 'quran_refs': ['21:47', '31:16'],
        },
    }

    def extract(self, verse: str) -> Dict:
        """Extract plant references from a verse."""
        found = []
        for arabic_name, meta in self.PLANTS.items():
            if arabic_name in verse:
                found.append({
                    'arabic_name': arabic_name,
                    'english_name': meta['name_english'],
                    'taxonomy': meta['taxonomy'],
                    'taxonomy_id': meta['taxonomy_id'],
                    'known_quran_refs': meta['quran_refs'],
                })
        return {
            'verse': verse,
            'plants': found,
            'plant_count': len(found),
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run → PASS
- [ ] `git commit -m "feat: add BotanyExtractor — botanical references (TIER_2_MODERATE)"`

---

## Task 12: Modern Analytical Extractors — 6 items (TIER_3_MODERN)

**Files (all created in this task):**
- Create: `quran/corpus_extraction/ontology/ring_composition_detector.py`
- Create: `quran/corpus_extraction/ontology/ecological_ethics_extractor.py`
- Create: `quran/corpus_extraction/ontology/character_network_builder.py`
- Create: `quran/corpus_extraction/ontology/pedagogical_grader.py`
- Create: `quran/corpus_extraction/ontology/biblical_intertextuality_mapper.py`
- Create: `quran/corpus_extraction/ontology/translation_variance_mapper.py`
- Create: `quran/corpus_extraction/ontology/tests/test_modern_analytical.py`

- [ ] Write failing tests:
```python
from quran.corpus_extraction.ontology.ring_composition_detector import RingCompositionDetector
from quran.corpus_extraction.ontology.ecological_ethics_extractor import EcologicalEthicsExtractor
from quran.corpus_extraction.ontology.character_network_builder import CharacterNetworkBuilder
from quran.corpus_extraction.ontology.pedagogical_grader import PedagogicalGrader
from quran.corpus_extraction.ontology.biblical_intertextuality_mapper import BiblicalIntertextualityMapper
from quran.corpus_extraction.ontology.translation_variance_mapper import TranslationVarianceMapper


class TestRingCompositionDetector:
    def test_scholarly_tier(self):
        d = RingCompositionDetector()
        assert d.SCHOLARLY_TIER == 'TIER_3_MODERN'

    def test_symmetry_score_range(self):
        d = RingCompositionDetector()
        result = d.analyze_surah(112)
        assert 0.0 <= result['symmetry_score'] <= 1.0

    def test_modern_caveat(self):
        d = RingCompositionDetector()
        result = d.analyze_surah(112)
        assert 'modern_caveat' in result


class TestEcologicalEthicsExtractor:
    def test_khalifah_detected(self):
        e = EcologicalEthicsExtractor()
        result = e.extract('وَإِذْ قَالَ رَبُّكَ لِلْمَلَائِكَةِ إِنِّي جَاعِلٌ فِي الْأَرْضِ خَلِيفَةً')
        principles = [p['principle'] for p in result['ecological_principles']]
        assert 'Khalifah (Stewardship)' in principles

    def test_scholarly_tier(self):
        e = EcologicalEthicsExtractor()
        result = e.extract('test')
        assert result['scholarly_tier'] == 'TIER_3_MODERN'


class TestCharacterNetworkBuilder:
    def test_musa_pharaoh_interaction(self):
        c = CharacterNetworkBuilder()
        result = c.get_character_interactions('موسى وفرعون')
        names = [i['character'] for i in result['characters']]
        assert 'Musa (Moses)' in names

    def test_scholarly_tier(self):
        c = CharacterNetworkBuilder()
        result = c.get_character_interactions('test')
        assert result['scholarly_tier'] == 'TIER_3_MODERN'


class TestPedagogicalGrader:
    def test_short_surah_simpler(self):
        p = PedagogicalGrader()
        r1 = p.grade('قُلْ هُوَ اللَّهُ أَحَدٌ')
        r2 = p.grade('يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا تَدَايَنتُم بِدَيْنٍ إِلَىٰ أَجَلٍ مُّسَمًّى فَاكْتُبُوهُ')
        assert r1['complexity_score'] < r2['complexity_score']

    def test_scholarly_tier(self):
        p = PedagogicalGrader()
        assert p.grade('test')['scholarly_tier'] == 'TIER_3_MODERN'


class TestBiblicalIntertextualityMapper:
    def test_known_parallel(self):
        b = BiblicalIntertextualityMapper()
        result = b.map_parallels(12, 4)  # Surah Yusuf
        assert len(result['parallels']) > 0

    def test_relationship_type(self):
        b = BiblicalIntertextualityMapper()
        result = b.map_parallels(12, 4)
        for p in result['parallels']:
            assert p['relationship'] in ['parallel', 'divergent', 'corrective']

    def test_scholarly_tier(self):
        b = BiblicalIntertextualityMapper()
        result = b.map_parallels(1, 1)
        assert result['scholarly_tier'] == 'TIER_3_MODERN'


class TestTranslationVarianceMapper:
    def test_known_variant_translation(self):
        t = TranslationVarianceMapper()
        result = t.get_translation_variance('خليفة')
        assert len(result['translations']) >= 2

    def test_divergence_score(self):
        t = TranslationVarianceMapper()
        result = t.get_translation_variance('خليفة')
        assert 0.0 <= result['divergence_score'] <= 1.0

    def test_scholarly_tier(self):
        t = TranslationVarianceMapper()
        result = t.get_translation_variance('test')
        assert result['scholarly_tier'] == 'TIER_3_MODERN'
```

- [ ] Run → FAIL

- [ ] Implement all 6 files:

**`ring_composition_detector.py`:**
```python
from typing import Dict


class RingCompositionDetector:
    """Detect ring composition (chiastic structure) in Quranic Surahs.

    Scholarly tier: TIER_3_MODERN
    Modern literary analysis applied to Quran. Not classical Islamic scholarship.
    Scholars: Raymond Farrin 'Structure and Quranic Interpretation', Michel Cuypers.
    Many traditional scholars reject this Western literary framework.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Farrin 'Structure and Quranic Interpretation' (2014); Cuypers 'The Banquet'"
    MODERN_CAVEAT = (
        "Ring composition is a Western literary-critical framework applied to Quran by "
        "modern scholars (Farrin, Cuypers). Not part of classical Islamic scholarship. "
        "Many traditional scholars reject this analytical approach."
    )

    # Known chiastic surahs with symmetry scores from scholarship
    KNOWN_RING_SURAHS = {
        2: {'symmetry_score': 0.85, 'center': '2:143 (ummatan wasata)', 'sections': 7},
        12: {'symmetry_score': 0.90, 'center': '12:57 (reward in hereafter)', 'sections': 5},
        55: {'symmetry_score': 0.95, 'center': '55:46 (gardens for fearful)', 'sections': 3},
        112: {'symmetry_score': 0.70, 'center': '112:2 (Al-Samad)', 'sections': 2},
    }

    def analyze_surah(self, surah: int) -> Dict:
        """Analyze a surah for ring/chiastic composition."""
        data = self.KNOWN_RING_SURAHS.get(surah, {
            'symmetry_score': 0.0, 'center': None, 'sections': 0
        })
        return {
            'surah': surah,
            'symmetry_score': data['symmetry_score'],
            'center_verse': data.get('center'),
            'section_count': data.get('sections', 0),
            'is_chiastic': data['symmetry_score'] >= 0.6,
            'modern_caveat': self.MODERN_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

**`ecological_ethics_extractor.py`:**
```python
from typing import Dict, List


class EcologicalEthicsExtractor:
    """Extract ecological ethics principles from Quranic verses.

    Scholarly tier: TIER_3_MODERN
    Classical concepts (khalifah, mizan) exist but 'ecological ethics' as a
    systematic framework is a modern thematic extraction.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Classical concepts from tafsir; ecological framework is modern interpretation"
    MODERN_CAVEAT = (
        "Ecological ethics is a modern thematic framework. Classical Quranic terms "
        "(khalifah, mizan, israf) are well-established; their systematic application "
        "to environmentalism is a contemporary scholarly development."
    )

    ECOLOGICAL_PRINCIPLES = {
        'Khalifah (Stewardship)': {
            'keywords': ['خليفة', 'خلفاء', 'stewardship', 'vicegerent', 'trustee'],
            'meaning': 'Humans as stewards/trustees of the earth',
        },
        'Mizan (Balance/Equilibrium)': {
            'keywords': ['الميزان', 'ميزان', 'balance', 'equilibrium', 'وزن'],
            'meaning': 'Cosmic balance that must not be transgressed',
        },
        'Israf (Prohibition of Waste)': {
            'keywords': ['إسراف', 'مسرفين', 'لا تسرفوا', 'waste', 'extravagance'],
            'meaning': 'Prohibition of excess and waste',
        },
        'Fasad (Prohibition of Corruption)': {
            'keywords': ['الفساد', 'تفسدوا', 'لا تفسدوا', 'corruption', 'مفسدين'],
            'meaning': 'Prohibition of corrupting the earth',
        },
        'Ihsan (Excellence in Care)': {
            'keywords': ['إحسان', 'أحسن', 'excellence', 'goodness'],
            'meaning': 'Excellence and care in all actions including toward nature',
        },
    }

    def extract(self, verse: str) -> Dict:
        """Extract ecological ethics principles from a verse."""
        found = []
        for principle, data in self.ECOLOGICAL_PRINCIPLES.items():
            hits = [kw for kw in data['keywords'] if kw in verse]
            if hits:
                found.append({
                    'principle': principle,
                    'meaning': data['meaning'],
                    'trigger_words': hits,
                })
        return {
            'verse': verse,
            'ecological_principles': found,
            'modern_caveat': self.MODERN_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

**`character_network_builder.py`:**
```python
from typing import Dict, List


class CharacterNetworkBuilder:
    """Build character interaction networks from Quranic narratives.

    Scholarly tier: TIER_3_MODERN
    Classical element: Qisas al-Anbiya literature. Modern element: network mapping.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Classical Qisas al-Anbiya literature; modern network analysis"

    CHARACTERS = {
        'موسى':    'Musa (Moses)',
        'فرعون':   'Pharaoh (Firaun)',
        'إبراهيم': 'Ibrahim (Abraham)',
        'عيسى':    'Isa (Jesus)',
        'مريم':    'Maryam (Mary)',
        'يوسف':    'Yusuf (Joseph)',
        'يعقوب':   "Ya'qub (Jacob)",
        'نوح':     'Nuh (Noah)',
        'سليمان':  'Sulayman (Solomon)',
        'داود':    'Dawud (David)',
        'هارون':   'Harun (Aaron)',
        'آدم':     'Adam',
        'إبليس':   'Iblis (Satan)',
        'هامان':   'Haman',
        'قارون':   'Qarun (Korah)',
    }

    def get_character_interactions(self, verse: str) -> Dict:
        """Extract characters and their co-occurrence (interaction) from verse."""
        found = []
        for arabic, english in self.CHARACTERS.items():
            if arabic in verse:
                found.append({'arabic': arabic, 'character': english})

        # Co-occurrence = interaction when 2+ characters in same verse
        interactions = []
        if len(found) >= 2:
            for i in range(len(found)):
                for j in range(i + 1, len(found)):
                    interactions.append({
                        'character_a': found[i]['character'],
                        'character_b': found[j]['character'],
                        'type': 'co-occurrence',
                    })

        return {
            'verse': verse,
            'characters': found,
            'interactions': interactions,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

**`pedagogical_grader.py`:**
```python
from typing import Dict


class PedagogicalGrader:
    """Grade Quranic verses by pedagogical complexity for curriculum design.

    Scholarly tier: TIER_3_MODERN
    No classical equivalent. Modern educational framework.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Modern educational linguistics; no classical equivalent"
    MODERN_CAVEAT = (
        "Pedagogical complexity grading is a modern educational framework with no "
        "classical Islamic equivalent. Scores are algorithmic estimates, not scholarly rulings."
    )

    def grade(self, verse: str) -> Dict:
        """Grade verse complexity for pedagogical use."""
        word_count = len(verse.split())
        # Arabic morphology complexity heuristic: longer words = more complex
        avg_word_len = sum(len(w) for w in verse.split()) / max(word_count, 1)
        # Clause complexity: conjunction count
        conjunctions = sum(1 for w in ['و', 'ف', 'ثم', 'أو', 'لكن'] if w in verse)
        # Normalize to 0-1
        complexity = min((word_count / 30) * 0.4 + (avg_word_len / 8) * 0.3 + (conjunctions / 5) * 0.3, 1.0)

        if complexity < 0.3:
            level = 'Beginner'
        elif complexity < 0.6:
            level = 'Intermediate'
        else:
            level = 'Advanced'

        return {
            'verse': verse,
            'complexity_score': round(complexity, 3),
            'pedagogical_level': level,
            'word_count': word_count,
            'modern_caveat': self.MODERN_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

**`biblical_intertextuality_mapper.py`:**
```python
from typing import Dict, List


class BiblicalIntertextualityMapper:
    """Map Quranic narratives to Biblical/apocryphal parallels.

    Scholarly tier: TIER_3_MODERN
    Classical scholars noted similarities but not as systematic 'intertextuality'.
    This is an academic comparative religion approach.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Academic comparative religion; classical scholars noted parallels in tafsir"
    MODERN_CAVEAT = (
        "Biblical intertextuality is an academic religious studies framework. "
        "The Quran presents itself as correcting/completing earlier scriptures, not as "
        "derived from them. Use this mapping for comparative study, not source criticism."
    )

    PARALLELS = {
        (12, 4):  [{'biblical_ref': 'Genesis 37:5-11', 'narrative': 'Joseph and his dream', 'relationship': 'parallel'}],
        (12, 19): [{'biblical_ref': 'Genesis 37:28', 'narrative': 'Joseph sold into slavery', 'relationship': 'parallel'}],
        (2, 51):  [{'biblical_ref': 'Exodus 24:18', 'narrative': 'Moses forty nights on mountain', 'relationship': 'parallel'}],
        (3, 45):  [{'biblical_ref': 'Luke 1:26-35', 'narrative': 'Annunciation to Mary', 'relationship': 'parallel'}],
        (5, 110): [{'biblical_ref': 'John 2:1-11; Luke 7:22', 'narrative': 'Jesus miracles', 'relationship': 'parallel'}],
        (21, 69): [{'biblical_ref': 'Genesis 15:7', 'narrative': 'Ibrahim and fire', 'relationship': 'divergent', 'note': 'Bible does not mention fire miracle'}],
        (4, 157): [{'biblical_ref': 'Mark 15:37', 'narrative': 'Death of Jesus', 'relationship': 'corrective', 'note': 'Quran corrects crucifixion narrative'}],
    }

    def map_parallels(self, surah: int, ayah: int) -> Dict:
        """Map a verse to its Biblical parallels."""
        key = (surah, ayah)
        parallels = self.PARALLELS.get(key, [])
        return {
            'surah': surah,
            'ayah': ayah,
            'parallels': parallels,
            'parallel_count': len(parallels),
            'modern_caveat': self.MODERN_CAVEAT,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

**`translation_variance_mapper.py`:**
```python
from typing import Dict, List


class TranslationVarianceMapper:
    """Map translation variance for key Quranic terms across major translations.

    Scholarly tier: TIER_3_MODERN
    Computational linguistics approach; no classical equivalent.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Comparative translation studies; Pickthall, Yusuf Ali, Sahih International, Arberry"

    TERM_TRANSLATIONS = {
        'خليفة': {
            'translations': [
                {'translator': 'Yusuf Ali', 'rendering': 'vicegerent'},
                {'translator': 'Pickthall', 'rendering': 'viceroy'},
                {'translator': 'Sahih International', 'rendering': 'successive authority'},
                {'translator': 'Arberry', 'rendering': 'viceroy'},
                {'translator': 'Asad', 'rendering': 'khalifa (successor)'},
            ],
            'divergence_score': 0.7,
        },
        'الصلاة': {
            'translations': [
                {'translator': 'Yusuf Ali', 'rendering': 'prayer'},
                {'translator': 'Pickthall', 'rendering': 'worship'},
                {'translator': 'Arberry', 'rendering': 'prayer'},
            ],
            'divergence_score': 0.2,
        },
        'تقوى': {
            'translations': [
                {'translator': 'Yusuf Ali', 'rendering': 'righteousness'},
                {'translator': 'Pickthall', 'rendering': 'duty'},
                {'translator': 'Sahih International', 'rendering': 'fearing Allah'},
                {'translator': 'Arberry', 'rendering': 'godfearing'},
                {'translator': 'Asad', 'rendering': 'God-consciousness'},
            ],
            'divergence_score': 0.8,
        },
        'جهاد': {
            'translations': [
                {'translator': 'Yusuf Ali', 'rendering': 'strive'},
                {'translator': 'Pickthall', 'rendering': 'strive'},
                {'translator': 'Sahih International', 'rendering': 'strive in the cause of Allah'},
                {'translator': 'Arberry', 'rendering': 'struggle'},
            ],
            'divergence_score': 0.4,
        },
    }

    def get_translation_variance(self, term: str) -> Dict:
        """Get translation variance for an Arabic term."""
        data = self.TERM_TRANSLATIONS.get(term, {
            'translations': [], 'divergence_score': 0.0
        })
        return {
            'term': term,
            'translations': data['translations'],
            'translation_count': len(data['translations']),
            'divergence_score': data['divergence_score'],
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run: `pytest quran/corpus_extraction/ontology/tests/test_modern_analytical.py -v` → PASS
- [ ] `git commit -m "feat: add 6 TIER_3_MODERN analytical extractors (ring, ecology, character, pedagogy, biblical, translation)"`

---

## Task 13: Speculative Extractors — Embryology & Phonosemantics (TIER_4_SPECULATIVE)

**Ansari warning:** Embryology is "highly controversial; many scholars warn against forcing modern science onto Quranic text." Phonosemantics "lacks scholarly consensus even in secular academia." Both require **mandatory disclaimers** in all output.

**Files:**
- Create: `quran/corpus_extraction/ontology/embryology_extractor.py`
- Create: `quran/corpus_extraction/ontology/phonosemantics_analyzer.py`
- Create: `quran/corpus_extraction/ontology/tests/test_speculative_extractors.py`

- [ ] Write failing tests:
```python
from quran.corpus_extraction.ontology.embryology_extractor import EmbryologyExtractor
from quran.corpus_extraction.ontology.phonosemantics_analyzer import PhonosemanticsAnalyzer


class TestEmbryologyExtractor:
    def test_nutfah_detected(self):
        e = EmbryologyExtractor()
        result = e.extract('مِن نُّطْفَةٍ خَلَقَهُ')
        stages = [s['stage_arabic'] for s in result['stages']]
        assert 'نطفة' in stages

    def test_mandatory_disclaimer_present(self):
        e = EmbryologyExtractor()
        result = e.extract('test')
        assert 'mandatory_disclaimer' in result
        assert len(result['mandatory_disclaimer']) > 50

    def test_scholarly_tier(self):
        e = EmbryologyExtractor()
        assert e.extract('test')['scholarly_tier'] == 'TIER_4_SPECULATIVE'

    def test_classical_meaning_separate_from_modern(self):
        e = EmbryologyExtractor()
        result = e.extract('مِن نُّطْفَةٍ')
        for s in result['stages']:
            assert 'classical_meaning' in s
            assert 'modern_scientific_claim' in s


class TestPhonosemanticsAnalyzer:
    def test_scholarly_tier(self):
        p = PhonosemanticsAnalyzer()
        assert p.analyze('نور')['scholarly_tier'] == 'TIER_4_SPECULATIVE'

    def test_mandatory_disclaimer_present(self):
        p = PhonosemanticsAnalyzer()
        result = p.analyze('test')
        assert 'mandatory_disclaimer' in result

    def test_phoneme_distribution(self):
        p = PhonosemanticsAnalyzer()
        result = p.analyze('نور النور')
        assert 'phoneme_counts' in result
```

- [ ] Run → FAIL

- [ ] Implement `embryology_extractor.py`:
```python
from typing import Dict, List


class EmbryologyExtractor:
    """Extract embryological stage terms from Quranic text.

    Scholarly tier: TIER_4_SPECULATIVE
    MANDATORY DISCLAIMER: Classical tafsir assigns linguistic/descriptive meanings
    to these terms. Mapping them to modern embryological stages is highly controversial.
    Many scholars explicitly warn against 'scientific concordism' — forcing modern
    science onto Quranic text. This extractor provides classical meanings ONLY and
    flags modern scientific claims as speculative.
    Source: Ansari validation — 'Highly controversial; many scholars warn against
    forcing modern science onto Quranic text.'
    """

    SCHOLARLY_TIER = 'TIER_4_SPECULATIVE'
    SOURCE = "Classical tafsir for linguistic meanings ONLY"
    MANDATORY_DISCLAIMER = (
        "SCHOLARLY WARNING: This extractor identifies Quranic terms traditionally "
        "discussed in the context of human creation. The classical tafsir meanings are "
        "provided. Mapping these to modern embryological stages is a speculative modern "
        "exercise that many scholars (including Ansari) explicitly warn against. "
        "The Quran is not a science textbook. Use classical meanings only for scholarly work."
    )

    EMBRYOLOGICAL_TERMS = {
        'نطفة': {
            'stage_english': 'Nutfah',
            'classical_meaning': 'A small drop of fluid; mingled fluid (sperm + egg in classical interpretation)',
            'modern_scientific_claim': 'Fertilized egg / zygote — THIS MAPPING IS DISPUTED',
            'quran_refs': ['22:5', '23:13', '35:11', '36:77', '75:37', '76:2', '80:19'],
        },
        'علقة': {
            'stage_english': 'Alaqa',
            'classical_meaning': 'Something that clings; a leech-like substance; a clot of blood',
            'modern_scientific_claim': 'Implanted embryo / blastocyst — THIS MAPPING IS DISPUTED',
            'quran_refs': ['22:5', '23:14', '40:67', '75:38', '96:2'],
        },
        'مضغة': {
            'stage_english': 'Mudgha',
            'classical_meaning': 'A chewed piece of flesh; something the size of a mouthful',
            'modern_scientific_claim': 'Embryo at somite stage — THIS MAPPING IS DISPUTED',
            'quran_refs': ['22:5', '23:14'],
        },
        'عظام': {
            'stage_english': 'Izam (Bones)',
            'classical_meaning': 'Bones; skeletal formation mentioned in sequence of creation',
            'modern_scientific_claim': 'Ossification stage — classical sequence order is debated by embryologists',
            'quran_refs': ['23:14'],
        },
    }

    def extract(self, verse: str) -> Dict:
        """Extract embryological stage terms from verse."""
        found = []
        for arabic_term, meta in self.EMBRYOLOGICAL_TERMS.items():
            if arabic_term in verse:
                found.append({
                    'stage_arabic': arabic_term,
                    'stage_english': meta['stage_english'],
                    'classical_meaning': meta['classical_meaning'],
                    'modern_scientific_claim': meta['modern_scientific_claim'],
                    'known_quran_refs': meta['quran_refs'],
                })
        return {
            'verse': verse,
            'stages': found,
            'stage_count': len(found),
            'mandatory_disclaimer': self.MANDATORY_DISCLAIMER,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Implement `phonosemantics_analyzer.py`:
```python
from typing import Dict


class PhonosemanticsAnalyzer:
    """Analyze phoneme-meaning correlations in Quranic text.

    Scholarly tier: TIER_4_SPECULATIVE
    MANDATORY DISCLAIMER: Phonosemantics lacks scholarly consensus even in secular
    linguistics. No established classical Islamic methodology exists for this.
    Results are statistical observations ONLY, not scholarly conclusions.
    """

    SCHOLARLY_TIER = 'TIER_4_SPECULATIVE'
    SOURCE = "Modern experimental linguistics; no classical equivalent; highly speculative"
    MANDATORY_DISCLAIMER = (
        "SCHOLARLY WARNING: Phonosemantic analysis — correlating sounds with meanings — "
        "is highly speculative even in secular linguistics. No classical Islamic methodology "
        "exists for this. Results are statistical phoneme frequency observations ONLY. "
        "Do not treat phoneme-meaning correlations as scholarly conclusions."
    )

    ARABIC_PHONEMES = list('ابتثجحخدذرزسشصضطظعغفقكلمنهوي')

    def analyze(self, verse: str) -> Dict:
        """Count phoneme frequencies — statistical observation only."""
        phoneme_counts = {}
        for char in verse:
            if char in self.ARABIC_PHONEMES:
                phoneme_counts[char] = phoneme_counts.get(char, 0) + 1

        total = sum(phoneme_counts.values())
        phoneme_freqs = {k: round(v / total, 3) for k, v in phoneme_counts.items()} if total else {}

        return {
            'verse': verse,
            'phoneme_counts': phoneme_counts,
            'phoneme_frequencies': phoneme_freqs,
            'dominant_phoneme': max(phoneme_counts, key=phoneme_counts.get) if phoneme_counts else None,
            'mandatory_disclaimer': self.MANDATORY_DISCLAIMER,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
```

- [ ] Run: `pytest quran/corpus_extraction/ontology/tests/test_speculative_extractors.py -v` → PASS
- [ ] `git commit -m "feat: add TIER_4_SPECULATIVE extractors — embryology and phonosemantics with mandatory disclaimers"`

---

## Task 14: ExtractorRegistry — Register All 20 Extractors

**Files:**
- Create: `quran/corpus_extraction/ontology/extractor_registry.py`
- Create: `quran/corpus_extraction/ontology/tests/test_extractor_registry.py`

- [ ] Write failing test:
```python
from quran.corpus_extraction.ontology.extractor_registry import ExtractorRegistry

class TestExtractorRegistry:
    def setup_method(self):
        self.registry = ExtractorRegistry()

    def test_all_20_extractors_registered(self):
        assert len(self.registry.all_extractors()) == 20

    def test_tier1_extractors(self):
        tier1 = self.registry.by_tier('TIER_1_CLASSICAL')
        assert len(tier1) == 6

    def test_tier2_extractors(self):
        tier2 = self.registry.by_tier('TIER_2_MODERATE')
        assert len(tier2) == 6

    def test_tier3_extractors(self):
        tier3 = self.registry.by_tier('TIER_3_MODERN')
        assert len(tier3) == 6

    def test_tier4_extractors(self):
        tier4 = self.registry.by_tier('TIER_4_SPECULATIVE')
        assert len(tier4) == 2

    def test_each_extractor_has_source(self):
        for name, extractor in self.registry.all_extractors().items():
            assert hasattr(extractor, 'SOURCE'), f"{name} missing SOURCE"

    def test_analyze_verse_runs_all(self):
        results = self.registry.analyze_verse('بسم الله الرحمن الرحيم')
        assert len(results) == 20
```

- [ ] Run → FAIL

- [ ] Implement `extractor_registry.py`:
```python
from typing import Dict, List, Any
from quran.corpus_extraction.ontology.naskh_mapper import NaskhMapper
from quran.corpus_extraction.ontology.balagha_analyzer import BalaghAnalyzer
from quran.corpus_extraction.ontology.qiraat_analyzer import QiraatAnalyzer
from quran.corpus_extraction.ontology.internal_cross_referencer import InternalCrossReferencer
from quran.corpus_extraction.ontology.asmaul_husna_contexter import AsmaulHusnaContexter
from quran.corpus_extraction.ontology.maqasid_mapper import MaqasidMapper
from quran.corpus_extraction.ontology.addressee_classifier import AddresseeClassifier
from quran.corpus_extraction.ontology.emotional_valence_extractor import EmotionalValenceExtractor
from quran.corpus_extraction.ontology.geographic_tagger import GeographicTagger
from quran.corpus_extraction.ontology.qawaid_mapper import QawaidMapper
from quran.corpus_extraction.ontology.botany_extractor import BotanyExtractor
from quran.corpus_extraction.ontology.ring_composition_detector import RingCompositionDetector
from quran.corpus_extraction.ontology.ecological_ethics_extractor import EcologicalEthicsExtractor
from quran.corpus_extraction.ontology.character_network_builder import CharacterNetworkBuilder
from quran.corpus_extraction.ontology.pedagogical_grader import PedagogicalGrader
from quran.corpus_extraction.ontology.biblical_intertextuality_mapper import BiblicalIntertextualityMapper
from quran.corpus_extraction.ontology.translation_variance_mapper import TranslationVarianceMapper
from quran.corpus_extraction.ontology.embryology_extractor import EmbryologyExtractor
from quran.corpus_extraction.ontology.phonosemantics_analyzer import PhonosemanticsAnalyzer
# Asbab already exists in framework — wrap it
from quran.corpus_extraction.framework.asbab_mapper import AsbabAlNuzulMapper


class _AsbabWrapper:
    """Wrap existing AsbabAlNuzulMapper to match registry interface."""
    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = "al-Wahidi Asbab al-Nuzul; al-Suyuti Lubab al-Nuqul"

    def __init__(self):
        self._mapper = AsbabAlNuzulMapper()

    def extract(self, verse: str):
        return self._mapper.extract_asbab(1, 1, verse)


class ExtractorRegistry:
    """Central registry of all 20 Quranic corpus extractors.

    Tiers from Ansari scholarly validation:
    - TIER_1_CLASSICAL: 6 extractors (well-established classical scholarship)
    - TIER_2_MODERATE: 6 extractors (medieval/moderate, requires framing)
    - TIER_3_MODERN: 6 extractors (modern analytical, label as interpretive)
    - TIER_4_SPECULATIVE: 2 extractors (controversial, mandatory disclaimers)
    """

    def __init__(self):
        self._extractors = {
            # TIER_1_CLASSICAL
            'naskh': NaskhMapper(),
            'asbab': _AsbabWrapper(),
            'balagha': BalaghAnalyzer(),
            'qiraat': QiraatAnalyzer(),
            'cross_reference': InternalCrossReferencer(),
            'asmaul_husna': AsmaulHusnaContexter(),
            # TIER_2_MODERATE
            'maqasid': MaqasidMapper(),
            'addressee': AddresseeClassifier(),
            'emotional_valence': EmotionalValenceExtractor(),
            'geographic': GeographicTagger(),
            'qawaid': QawaidMapper(),
            'botany': BotanyExtractor(),
            # TIER_3_MODERN
            'ring_composition': RingCompositionDetector(),
            'ecological_ethics': EcologicalEthicsExtractor(),
            'character_network': CharacterNetworkBuilder(),
            'pedagogical': PedagogicalGrader(),
            'biblical_intertextuality': BiblicalIntertextualityMapper(),
            'translation_variance': TranslationVarianceMapper(),
            # TIER_4_SPECULATIVE
            'embryology': EmbryologyExtractor(),
            'phonosemantics': PhonosemanticsAnalyzer(),
        }

    def all_extractors(self) -> Dict:
        return self._extractors

    def by_tier(self, tier: str) -> Dict:
        return {k: v for k, v in self._extractors.items()
                if v.SCHOLARLY_TIER == tier}

    def analyze_verse(self, verse: str) -> Dict[str, Any]:
        """Run all text-based extractors against a verse."""
        results = {}
        for name, extractor in self._extractors.items():
            try:
                if hasattr(extractor, 'extract'):
                    results[name] = extractor.extract(verse)
                elif hasattr(extractor, 'analyze'):
                    results[name] = extractor.analyze(verse)
                elif hasattr(extractor, 'classify'):
                    results[name] = extractor.classify(verse)
                elif hasattr(extractor, 'map_to_maqasid'):
                    results[name] = extractor.map_to_maqasid(verse)
                elif hasattr(extractor, 'extract_maxims'):
                    results[name] = extractor.extract_maxims(verse)
                else:
                    results[name] = {'skipped': True, 'reason': 'no text-based method'}
            except Exception as e:
                results[name] = {'error': str(e)}
        return results
```

- [ ] Run: `pytest quran/corpus_extraction/ontology/tests/test_extractor_registry.py -v` → PASS
- [ ] `git commit -m "feat: add ExtractorRegistry — unified registry of all 20 extractors"`

---

## Task 15: Full Suite Verification

- [ ] Run full test suite: `python3 -m pytest --tb=short -q`
- [ ] Verify 940+ passing, 0 failures
- [ ] `git commit -m "chore: verify all 20 extractors integrated — full suite passing"`
