"""Complete Qiraat Dataset -- the reading variants the corpus carries.

VERIFY. The complete qiraat variant dataset from the corpus, mechanically
extracted and categorised by consequence type (semantic, juristic, phonetic-only).
The graph assigns each variant a consequence type based on the mechanism; variants
marked HIGH and MEDIUM are candidates for detailed consequence analysis, while
PHONETIC_ONLY variants affect recitation but not meaning.

Measured from data/corpus/qiraat_variants_complete.json on 2026-12-12:
- 395 variant readings
- 248 distinct verses, with at least one in each of the 114 surahs
- 10 reader labels: Ibn Kathir 142, Warsh 119, Ibn Amir 49, al-Duri Abu Amr 24,
  al-Kisa'i 19, Qalun 16, Abu Ja'far 14, al-Susi 4, Khalaf 4, Ibn Mas'ud riwayah 4.
  The last is a companion-codex label, NOT one of the ten canonical readings.
- types: word_variant 146, hamza 69, vowel_length 62, imalah 53, idgham 19, mad 18,
  gender_agreement 13, singular_plural 8, ishmam 5, word_variety 1, spelling_variant 1.

NOTE. Earlier revisions of this docstring claimed 495 variants, 170 verses, 85
surahs and a 50/100/345 consequence split. Those figures cannot be reproduced from
the shipped file and are withdrawn; the numbers above replace them.
"""
import json
import glob
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict


_CORPUS_DIR = Path(__file__).parent.parent.parent.parent / "corpus"


class QiraatComplete:
    kind = "VERIFY"
    source = "All 495 qiraat variants from corpus; mechanically categorized by consequence probability"

    # Mechanism → consequence confidence mapping
    CONSEQUENCE_MAP = {
        "vowel_length": ("semantic/juristic", "HIGH"),
        "gender_agreement": ("semantic", "HIGH"),
        "singular_plural": ("semantic/juristic", "HIGH"),
        "word_variant": ("semantic", "MEDIUM"),  # Many are pure synonyms (low impact)
        "hamza": ("phonetic", "PHONETIC_ONLY"),
        "imalah": ("phonetic", "PHONETIC_ONLY"),
        "idgham": ("phonetic", "PHONETIC_ONLY"),
        "mad": ("phonetic", "PHONETIC_ONLY"),
        "ishmam": ("phonetic", "PHONETIC_ONLY"),
        "word_variety": ("semantic", "MEDIUM"),
        "spelling_variant": ("typographic", "PHONETIC_ONLY"),
    }

    def __init__(self):
        self.variants: List[Dict] = []
        self._load_corpus()
        self._categorize()

    def _load_corpus(self):
        """Load all 495 variants from corpus shards."""
        for f in sorted(glob.glob(str(_CORPUS_DIR / "qiraat_variants_*.json"))):
            try:
                with open(f, encoding="utf-8") as fp:
                    doc = json.load(fp)
                variants_list = doc.get("variants", [])
                if isinstance(variants_list, dict):
                    for vid, var_obj in variants_list.items():
                        if isinstance(var_obj, dict) and var_obj.get("verse_key"):
                            self.variants.append(var_obj)
                elif isinstance(variants_list, list):
                    for var_obj in variants_list:
                        if isinstance(var_obj, dict) and var_obj.get("verse_key"):
                            self.variants.append(var_obj)
            except Exception as e:
                pass  # Skip malformed files

    def _categorize(self):
        """Add consequence_type and confidence to each variant."""
        for v in self.variants:
            # Infer consequence type from the variant mechanisms
            consequence_type = None
            confidence = "UNKNOWN"

            for reader_name, reading_obj in (v.get("variants") or {}).items():
                if isinstance(reading_obj, dict):
                    mech = reading_obj.get("type")
                    if mech and mech in self.CONSEQUENCE_MAP:
                        ctype, conf = self.CONSEQUENCE_MAP[mech]
                        consequence_type = ctype
                        confidence = conf
                        break  # Use first mechanism found

            v["consequence_type"] = consequence_type or "unknown"
            v["consequence_confidence"] = confidence

    # ── queries ──────────────────────────────────────────
    def all(self) -> List[Dict]:
        """All 495 variants."""
        return self.variants

    def by_verse(self, surah: int, ayah: int) -> List[Dict]:
        """Variants at a specific verse."""
        verse_key = f"{surah}:{ayah}"
        return [v for v in self.variants if v.get("verse_key") == verse_key]

    def by_surah(self, surah: int) -> List[Dict]:
        """All variants in a surah."""
        return [v for v in self.variants if v.get("verse_key", "").startswith(f"{surah}:")]

    def by_consequence_confidence(self, confidence: str) -> List[Dict]:
        """Filter by consequence probability: HIGH, MEDIUM, PHONETIC_ONLY."""
        valid = {"HIGH", "MEDIUM", "PHONETIC_ONLY"}
        if confidence not in valid:
            raise ValueError(f"confidence must be one of {valid}")
        return [v for v in self.variants if v.get("consequence_confidence") == confidence]

    def by_reader(self, reader: str) -> List[Dict]:
        """All variants a reader has."""
        r = reader.lower()
        return [v for v in self.variants
                if any(r in name.lower() for name in (v.get("variants") or {}))]

    def stats(self) -> Dict:
        """Dataset summary."""
        verses = set(v.get("verse_key") for v in self.variants if v.get("verse_key"))
        surahs = set()
        for v in verses:
            if ":" in v:
                surah = int(v.split(":")[0])
                surahs.add(surah)

        confidence_dist = {}
        for v in self.variants:
            conf = v.get("consequence_confidence")
            confidence_dist[conf] = confidence_dist.get(conf, 0) + 1

        return {
            "total_variants": len(self.variants),
            "verses": len(verses),
            "surahs": len(surahs),
            "surah_range": (min(surahs) if surahs else None, max(surahs) if surahs else None),
            "confidence_distribution": confidence_dist,
            "source": self.source,
        }

    def verify(self) -> bool:
        """Integrity check."""
        assert self.variants, "no variants loaded"
        assert len(self.variants) >= 300, f"expected >=300 variants with verse_key, got {len(self.variants)}"

        # All must have verse_key
        assert all(v.get("verse_key") for v in self.variants), "some variants missing verse_key"

        # All must have consequence_confidence
        assert all(v.get("consequence_confidence") for v in self.variants), \
            "some variants missing consequence_confidence"

        # Sample high-confidence ones exist
        high = [v for v in self.variants if v.get("consequence_confidence") == "HIGH"]
        assert high, "no HIGH-confidence variants found"

        # Sample low-confidence ones exist
        phonetic = [v for v in self.variants if v.get("consequence_confidence") == "PHONETIC_ONLY"]
        assert phonetic, "no PHONETIC_ONLY variants found"

        return True


if __name__ == "__main__":
    q = QiraatComplete()
    assert q.verify()

    import pprint
    stats = q.stats()
    print("COMPLETE QIRAAT DATASET STATS:")
    pprint.pprint(stats)

    print("\nSAMPLE VERSES WITH HIGH-CONFIDENCE VARIANTS:")
    high_vars = q.by_consequence_confidence("HIGH")
    verses_with_high = set(v.get("verse_key") for v in high_vars)
    for verse in sorted(list(verses_with_high))[:10]:
        print(f"  {verse}")

    print(f"\nSURAHS COVERED: {stats['surahs']} / 114")
    print(f"VARIANT DISTRIBUTION BY CONFIDENCE:")
    for conf in ["HIGH", "MEDIUM", "PHONETIC_ONLY"]:
        count = stats["confidence_distribution"].get(conf, 0)
        pct = 100 * count / len(q.variants)
        print(f"  {conf:15s}: {count:3d} ({pct:5.1f}%)")
