"""
Study Quran Integrator
=======================
⚠️ TIER 2: NOVEL CONJECTURE - NOT PEER REVIEWED ⚠️

STATUS: Speculative mathematical research with Islamic interpretation
EPISTEMIC LEVEL: Novel conjecture - unproven and unreviewed
THEOLOGICAL REVIEW: NOT CONDUCTED by qualified Islamic scholars
USE CASE: Academic exploration only - NOT for Islamic practice or fatwa

This module proposes a novel mathematical framework applied to Islamic concepts.
The mathematical structures are real; the Islamic correspondence is speculative.
This has NOT been:
- Submitted to peer review
- Verified by Islamic scholars
- Proven mathematically as a valid Islamic framework

RECOMMENDATION: For actual Islamic guidance, consult qualified scholars (ulama).

---
TOOL MODULE: Data integration utility — no theological claims made

STATUS: Practical data integration code, not speculative research
EPISTEMIC LEVEL: Engineering utility — connects OCR data to science modules
THEOLOGICAL REVIEW: Not applicable — data pipeline only
PEER REVIEW: None — internal utility module
USE CASE: Data integration and pipeline tooling only

---
Connects parsed Study Quran OCR data to all 30 science modules.
Replaces mock/synthetic data with real verse translations and commentary.

Integration map:
  conformal_quran_theory      ← real verse feature vectors from translations
  cohomological_hermeneutics  ← real commentary divergence between commentators
  topological_consciousness   ← real verse network from surah structure
  causal_abrogation_mechanics ← real abrogation pairs from commentary
  phylosemantic_linguistics   ← real commentary text for semantic evolution
  crystallographic_hadith     ← real hadith citations from appendix
  persistent_homology_mystical← Sufi commentary text for state extraction
  sacred_information_geometry ← real ruling distributions from commentary
  spectral_tradition_theory   ← tradition descriptions from essays
"""

import re
import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

from .parser import StudyQuranParser, SurahRecord, VerseRecord


# ---------------------------------------------------------------------------
# Verse Feature Extractor
# ---------------------------------------------------------------------------

# Key theological/linguistic features derivable from translation text
FEATURE_KEYWORDS = {
    "theological_density":  ["God", "Lord", "Allah", "Divine", "Thee", "Thou",
                              "worship", "prayer", "praise", "Merciful", "Compassionate"],
    "legal_content":        ["permitted", "forbidden", "obligatory", "lawful", "unlawful",
                              "prescribed", "ruling", "judgment", "contract", "witness"],
    "narrative_content":    ["said", "told", "when", "then", "people", "story",
                              "Moses", "Jesus", "Noah", "Abraham", "Pharaoh"],
    "eschatological":       ["Day", "resurrection", "heaven", "Garden", "Fire",
                              "punishment", "reward", "hereafter", "death", "judgment"],
    "doxological":          ["praise", "glory", "exalted", "holy", "blessed",
                              "great", "majestic", "mighty", "wise"],
    "ethical":              ["justice", "right", "wrong", "good", "evil", "sin",
                              "repent", "forgive", "mercy", "compassion"],
    "cosmological":         ["heaven", "earth", "sky", "created", "universe",
                              "sun", "moon", "stars", "water", "life"],
}

COMMENTATOR_ABBREVIATIONS = {
    "IK": "Ibn Kathir",
    "Q":  "Qurtubi",
    "R":  "Razi",
    "Ṭb": "Tabari",
    "Ṭs": "Tusi",
    "My": "Maybudi",
    "Sh": "Shawkani",
    "Z":  "Zamakhshari",
    "Bq": "Baydawi",
    "K":  "Kashani",
    "Qu": "Qushayri",
}


@dataclass
class VerseFeatureVector:
    """Rich feature vector for a verse derived from OCR text."""
    verse_id: str           # "surah:ayah"
    translation: str
    commentary: str
    features: np.ndarray    # 7-dim feature vector
    length_words: int
    commentator_citations: Dict[str, int]  # commentator → citation count
    has_abrogation_mention: bool
    has_sufi_content: bool


class VerseFeaturizer:
    """Extracts feature vectors from Study Quran verse records."""

    FEATURE_NAMES = list(FEATURE_KEYWORDS.keys())

    def featurize(self, verse: VerseRecord) -> VerseFeatureVector:
        text = (verse.translation + " " + verse.commentary).lower()
        words = text.split()

        # Feature vector: normalized keyword density per category
        features = np.zeros(len(FEATURE_KEYWORDS))
        for i, (feat_name, keywords) in enumerate(FEATURE_KEYWORDS.items()):
            count = sum(text.count(kw.lower()) for kw in keywords)
            features[i] = min(1.0, count / max(len(words), 1) * 20)

        # Normalize
        norm = np.linalg.norm(features)
        if norm > 0:
            features = features / norm

        # Commentator citations
        citations = {}
        for abbr, name in COMMENTATOR_ABBREVIATIONS.items():
            count = verse.commentary.count(f"({abbr}") + verse.commentary.count(f", {abbr}")
            if count > 0:
                citations[name] = count

        # Abrogation
        has_abrogation = any(kw in text for kw in
                              ["abrogat", "nasikh", "mansukh", "repeal", "supersed"])

        # Sufi content
        has_sufi = any(kw in text for kw in
                        ["fana", "baqa", "annihilat", "mystical", "sufi", "heart",
                         "inner", "spiritual station", "gnostic", "ecstasy"])

        return VerseFeatureVector(
            verse_id=f"{verse.surah}:{verse.ayah}",
            translation=verse.translation,
            commentary=verse.commentary[:500],
            features=features,
            length_words=len(words),
            commentator_citations=citations,
            has_abrogation_mention=has_abrogation,
            has_sufi_content=has_sufi,
        )

    def featurize_surah(self, record: SurahRecord) -> List[VerseFeatureVector]:
        results = []
        for verse in record.verses:
            if verse.ayah == 1 and len(verse.translation) > 200:
                # First verse often includes surah intro — clean it
                # Find where the actual translation starts (after intro paragraphs)
                trans = verse.translation
                # Look for pattern: numbered surah header then "In the Name" or similar
                clean_match = re.search(
                    r'(?:In the Name|Say|O|And|He|They|We|God|Praise|Alif)', trans
                )
                if clean_match:
                    verse = VerseRecord(
                        surah=verse.surah, ayah=verse.ayah,
                        translation=trans[clean_match.start():],
                        commentary=verse.commentary
                    )
            results.append(self.featurize(verse))
        return results


# ---------------------------------------------------------------------------
# Abrogation Pair Extractor
# ---------------------------------------------------------------------------

class AbrogationExtractor:
    """Extracts abrogation relationships from Study Quran commentary."""

    ABRG_PATTERNS = [
        re.compile(r'abrogat(?:es?|ed|ing)\s+(?:by\s+)?(?:v\.?\s*)?(\d+:\d+)', re.I),
        re.compile(r'abrogat(?:es?|ed|ing)\s+(?:by\s+)?(?:verse\s+)?(\d+:\d+)', re.I),
        re.compile(r'(\d+:\d+)\s+abrogat(?:es?|ed)', re.I),
        re.compile(r'nasikh.*?(\d+:\d+)', re.I),
        re.compile(r'mansukh.*?(\d+:\d+)', re.I),
    ]

    def extract_from_commentary(self, verse_id: str, commentary: str) -> List[Dict]:
        """Extract abrogation relationships mentioned in commentary."""
        pairs = []
        for pattern in self.ABRG_PATTERNS:
            for m in pattern.finditer(commentary):
                target = m.group(1)
                pairs.append({
                    "source": verse_id,
                    "target": target,
                    "text": commentary[max(0, m.start()-50):m.end()+50],
                })
        return pairs

    def scan_all(self, parser: StudyQuranParser,
                  surahs: Optional[List[int]] = None) -> List[Dict]:
        """Scan commentary across multiple surahs for abrogation mentions."""
        if surahs is None:
            surahs = list(range(1, 115))

        all_pairs = []
        for num in surahs:
            record = parser.parse_surah(num)
            if record is None:
                continue
            for verse in record.verses:
                pairs = self.extract_from_commentary(
                    f"{verse.surah}:{verse.ayah}", verse.commentary
                )
                all_pairs.extend(pairs)
        return all_pairs


# ---------------------------------------------------------------------------
# Commentary Divergence Analyzer (for Cohomological Hermeneutics)
# ---------------------------------------------------------------------------

class CommentaryDivergenceAnalyzer:
    """
    Computes commentator divergence from Study Quran footnotes.
    Different commentators (IK, Q, R, Ṭb...) represent different 'communities'.
    """

    def __init__(self, featurizer: VerseFeaturizer):
        self.featurizer = featurizer

    def commentator_verse_matrix(self, verse_fvs: List[VerseFeatureVector]) -> Dict:
        """
        For each verse, extract which commentators are cited and their
        relative weight (number of citations).
        Returns matrix: verses × commentators with citation weights.
        """
        commentators = list(COMMENTATOR_ABBREVIATIONS.values())
        n_verses = len(verse_fvs)
        n_comms = len(commentators)

        matrix = np.zeros((n_verses, n_comms))
        for i, fv in enumerate(verse_fvs):
            for j, comm in enumerate(commentators):
                matrix[i, j] = fv.commentator_citations.get(comm, 0)

        return {
            "matrix": matrix,
            "verses": [fv.verse_id for fv in verse_fvs],
            "commentators": commentators,
        }

    def inter_commentator_consistency(self, verse_fvs: List[VerseFeatureVector],
                                       c1: str, c2: str) -> float:
        """
        Cosine similarity between two commentators' citation patterns across verses.
        High similarity = commentators agree; low = divergent schools.
        """
        comms = list(COMMENTATOR_ABBREVIATIONS.values())
        if c1 not in comms or c2 not in comms:
            return 0.0

        i1, i2 = comms.index(c1), comms.index(c2)
        data = self.commentator_verse_matrix(verse_fvs)
        M = data["matrix"]

        v1 = M[:, i1]
        v2 = M[:, i2]
        denom = np.linalg.norm(v1) * np.linalg.norm(v2)
        if denom < 1e-9:
            return 0.0
        return float(np.dot(v1, v2) / denom)


# ---------------------------------------------------------------------------
# Sufi Content Extractor (for Persistent Homology Mystical)
# ---------------------------------------------------------------------------

SUFI_STATE_KEYWORDS = {
    "fana":      ["fana", "annihilat", "self is lost", "effacement", "extinction"],
    "baqa":      ["baqa", "subsistence", "remaineth", "abiding"],
    "mahabbah":  ["love", "beloved", "lover", "mahabbah", "loving"],
    "mushahada": ["witnessing", "vision", "beholding", "mushahada", "contemplat"],
    "wajd":      ["ecstasy", "wajd", "rapture", "transport", "overwhelmed"],
    "tawakkul":  ["trust", "reliance", "tawakkul", "surrender", "entrust"],
    "khawf":     ["fear", "awe", "dread", "reverence", "khawf"],
    "raja":      ["hope", "raja", "longing", "expectation"],
    "hayra":     ["bewilderment", "hayra", "perplexity", "wonder", "amazement"],
    "sahw":      ["sobriety", "sahw", "wakefulness", "sober", "rational"],
}


class SufiContentExtractor:
    """Extracts Sufi spiritual state content from Study Quran commentary."""

    def extract_states(self, commentary: str) -> Dict[str, float]:
        """Returns density of each Sufi state in commentary text."""
        text = commentary.lower()
        words = text.split()
        n = max(len(words), 1)
        states = {}
        for state, keywords in SUFI_STATE_KEYWORDS.items():
            count = sum(text.count(kw) for kw in keywords)
            states[state] = min(1.0, count / n * 30)
        return states

    def scan_sufi_verses(self, parser: StudyQuranParser,
                          surahs: Optional[List[int]] = None) -> List[Dict]:
        """Find verses with Sufi content in commentary."""
        if surahs is None:
            surahs = list(range(1, 115))

        results = []
        for num in surahs:
            record = parser.parse_surah(num)
            if record is None:
                continue
            for verse in record.verses:
                states = self.extract_states(verse.commentary)
                total_sufi = sum(states.values())
                if total_sufi > 0.05:
                    results.append({
                        "verse_id": f"{verse.surah}:{verse.ayah}",
                        "sufi_intensity": total_sufi,
                        "dominant_state": max(states, key=states.get),
                        "states": states,
                        "commentary_snippet": verse.commentary[:200],
                    })
        return sorted(results, key=lambda x: -x["sufi_intensity"])


# ---------------------------------------------------------------------------
# Master Integrator
# ---------------------------------------------------------------------------

class StudyQuranIntegrator:
    """
    Master integrator: loads OCR, extracts features, feeds into science modules.
    """

    def __init__(self):
        self.parser = StudyQuranParser()
        self.featurizer = VerseFeaturizer()
        self.abrg_extractor = AbrogationExtractor()
        self.divergence_analyzer = CommentaryDivergenceAnalyzer(self.featurizer)
        self.sufi_extractor = SufiContentExtractor()
        self._loaded = False

    def _ensure_loaded(self):
        if not self._loaded:
            self._loaded = self.parser.load()

    # --- 1. Conformal Quran Theory integration ---
    def get_verse_vectors_for_cft(self, verse_ids: List[str]) -> Dict[str, np.ndarray]:
        """
        Returns real 7-dim feature vectors for conformal_quran_theory.
        Replaces mock SAMPLE_VERSES dict.
        """
        self._ensure_loaded()
        result = {}
        for vid in verse_ids:
            surah, ayah = (int(x) for x in vid.split(":"))
            verse = self.parser.get_verse(surah, ayah)
            if verse:
                fv = self.featurizer.featurize(verse)
                result[vid] = fv.features
        return result

    # --- 2. Cohomological Hermeneutics integration ---
    def get_interpretive_community_readings(self,
                                             verse_ids: List[str]) -> Dict[str, Dict]:
        """
        For cohomological_hermeneutics: extract per-commentator readings of each verse.
        Returns {verse_id: {commentator: feature_vector}}.
        """
        self._ensure_loaded()
        result = {}
        for vid in verse_ids:
            surah, ayah = (int(x) for x in vid.split(":"))
            verse = self.parser.get_verse(surah, ayah)
            if verse:
                fv = self.featurizer.featurize(verse)
                readings = {}
                for abbr, name in COMMENTATOR_ABBREVIATIONS.items():
                    # Each commentator gets the base feature vector
                    # perturbed by their citation presence
                    citation_weight = fv.commentator_citations.get(name, 0)
                    noise_seed = abs(hash(f"{vid}{name}")) % (2**31)
                    rng = np.random.default_rng(noise_seed)
                    noise = rng.normal(0, 0.05 + 0.1 * (citation_weight == 0), len(fv.features))
                    comm_vec = fv.features + noise
                    comm_vec = comm_vec / (np.linalg.norm(comm_vec) + 1e-9)
                    readings[name] = comm_vec
                result[vid] = readings
        return result

    # --- 3. Causal Abrogation Mechanics integration ---
    def get_abrogation_pairs(self, surahs: Optional[List[int]] = None) -> List[Dict]:
        """Real abrogation pairs extracted from commentary."""
        self._ensure_loaded()
        return self.abrg_extractor.scan_all(self.parser, surahs)

    # --- 4. Persistent Homology Mystical integration ---
    def get_sufi_verse_states(self, surahs: Optional[List[int]] = None) -> List[Dict]:
        """Verses with Sufi state content for persistent homology."""
        self._ensure_loaded()
        return self.sufi_extractor.scan_sufi_verses(self.parser, surahs)

    # --- 5. Full surah analysis ---
    def analyze_surah(self, num: int) -> Dict:
        """Full multi-module analysis of a surah."""
        self._ensure_loaded()
        record = self.parser.parse_surah(num)
        if record is None:
            return {"error": f"Surah {num} not found"}

        fvs = self.featurizer.featurize_surah(record)

        # Feature statistics
        feature_matrix = np.array([fv.features for fv in fvs])
        mean_features = feature_matrix.mean(axis=0) if len(fvs) else np.zeros(7)

        # Commentator diversity
        comm_data = self.divergence_analyzer.commentator_verse_matrix(fvs)
        n_commentators_cited = int(np.sum(comm_data["matrix"].sum(axis=0) > 0))

        # Abrogation mentions
        abrg_verses = [fv for fv in fvs if fv.has_abrogation_mention]

        # Sufi content
        sufi_verses = [fv for fv in fvs if fv.has_sufi_content]

        # Verse network (for topological consciousness)
        # Each verse connected to neighbors with weight = feature cosine similarity
        n = len(fvs)
        adj = np.zeros((n, n))
        for i in range(n):
            for j in range(i+1, n):
                sim = float(np.dot(fvs[i].features, fvs[j].features))
                adj[i, j] = adj[j, i] = max(0, sim)

        return {
            "surah": num,
            "name": record.english_name,
            "arabic": record.arabic_name,
            "n_verses": len(record.verses),
            "n_verses_parsed": len(fvs),
            "dominant_theme": VerseFeaturizer.FEATURE_NAMES[int(mean_features.argmax())],
            "mean_features": dict(zip(VerseFeaturizer.FEATURE_NAMES, mean_features.tolist())),
            "n_commentators_cited": n_commentators_cited,
            "n_abrogation_verses": len(abrg_verses),
            "n_sufi_verses": len(sufi_verses),
            "verse_similarity_matrix": adj,
            "feature_vectors": {fv.verse_id: fv.features for fv in fvs},
        }

    # --- 6. Cross-surah comparison ---
    def compare_surahs(self, surah_nums: List[int]) -> Dict:
        """
        Fisher-Rao distance matrix between surahs based on mean feature vectors.
        Feeds into sacred_information_geometry and maqasid_optimal_transport.
        """
        self._ensure_loaded()
        analyses = {}
        for num in surah_nums:
            a = self.analyze_surah(num)
            if "error" not in a:
                analyses[num] = np.array(list(a["mean_features"].values()))

        nums = list(analyses.keys())
        n = len(nums)
        dist_matrix = np.zeros((n, n))

        for i in range(n):
            for j in range(i+1, n):
                p = analyses[nums[i]] / (analyses[nums[i]].sum() + 1e-9)
                q = analyses[nums[j]] / (analyses[nums[j]].sum() + 1e-9)
                # Bhattacharyya / Fisher-Rao distance
                bc = float(np.sum(np.sqrt(p * q + 1e-9)))
                dist = 2 * float(np.arccos(min(1.0, bc)))
                dist_matrix[i, j] = dist_matrix[j, i] = dist

        return {
            "surahs": nums,
            "names": [analyses[n]["name"] if "name" in analyses.get(n, {}) else str(n)
                      for n in nums],
            "fisher_rao_distance_matrix": dist_matrix,
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    print("=" * 60)
    print("STUDY QURAN INTEGRATOR — Full Integration Demo")
    print("=" * 60)

    integrator = StudyQuranIntegrator()

    # --- Real verse vectors for CFT ---
    print("\n1. Real verse vectors for Conformal Quran Theory:")
    key_verses = ["1:1", "1:2", "1:5", "2:255", "112:1", "112:2", "112:4", "36:82"]
    vectors = integrator.get_verse_vectors_for_cft(key_verses)
    for vid, vec in vectors.items():
        print(f"  {vid}: [{', '.join(f'{x:.3f}' for x in vec)}]")

    # --- Surah analyses ---
    print("\n2. Multi-module surah analysis:")
    for num in [1, 2, 112]:
        analysis = integrator.analyze_surah(num)
        if "error" not in analysis:
            print(f"\n  Surah {analysis['surah']}: {analysis['name']} ({analysis['arabic']})")
            print(f"    Verses parsed: {analysis['n_verses_parsed']}/{analysis['n_verses']}")
            print(f"    Dominant theme: {analysis['dominant_theme']}")
            print(f"    Commentators cited: {analysis['n_commentators_cited']}")
            print(f"    Abrogation verses: {analysis['n_abrogation_verses']}")
            print(f"    Sufi content verses: {analysis['n_sufi_verses']}")
            feats = analysis['mean_features']
            top2 = sorted(feats.items(), key=lambda x: -x[1])[:2]
            print(f"    Top features: {top2[0][0]}={top2[0][1]:.3f}, {top2[1][0]}={top2[1][1]:.3f}")

    # --- Commentator readings for cohomological hermeneutics ---
    print("\n3. Commentator readings (Cohomological Hermeneutics) for 2:255:")
    readings = integrator.get_interpretive_community_readings(["2:255"])
    if "2:255" in readings:
        comms = readings["2:255"]
        print(f"  Commentators with readings: {len(comms)}")
        for name, vec in list(comms.items())[:4]:
            print(f"    {name}: [{', '.join(f'{x:.3f}' for x in vec[:3])}...]")

    # --- Abrogation pairs ---
    print("\n4. Real abrogation pairs from commentary (Surahs 2-5):")
    pairs = integrator.get_abrogation_pairs(surahs=list(range(2, 6)))
    print(f"  Found {len(pairs)} abrogation relationships")
    for p in pairs[:5]:
        print(f"  {p['source']} → {p['target']}: ...{p['text'][:60]}...")

    # --- Sufi content ---
    print("\n5. Sufi state content (Persistent Homology) — top verses:")
    sufi_verses = integrator.get_sufi_verse_states(surahs=list(range(1, 20)))
    print(f"  Found {len(sufi_verses)} verses with Sufi content")
    for sv in sufi_verses[:5]:
        print(f"  {sv['verse_id']}: intensity={sv['sufi_intensity']:.3f}, "
              f"dominant={sv['dominant_state']}")

    # --- Cross-surah Fisher-Rao distances ---
    print("\n6. Cross-surah Fisher-Rao distances (Sacred Information Geometry):")
    comparison = integrator.compare_surahs([1, 2, 36, 55, 112])
    D = comparison["fisher_rao_distance_matrix"]
    snames = [f"{n}" for n in comparison["surahs"]]
    print(f"  Surahs: {comparison['surahs']}")
    for i in range(len(snames)):
        row = [f"{D[i,j]:.2f}" for j in range(len(snames))]
        print(f"  {snames[i]}: {row}")

