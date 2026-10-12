"""Qiraat Consequence Graph — queryable dataset of reading variants and
the grammatical mechanism + downstream consequence each produces.

This is the one genuinely novel asset extracted from the QSM corpus. It
is NOT a formula wrapped around a label: it is reviewed, cited linked
data answering a question no existing resource answers directly —
"which reading variant produces which consequence, and by what
grammatical mechanism?"

The Quranic Arabic Corpus provides morphology but not variant→consequence
links. Tanzil provides variant text but not the linkage to rulings. This
graph is that missing edge set.

Every locus records: the two readings, their reader attributions, the
mechanism (case governance, verb form, vowel length, person, root
choice), the consequence type (juristic / semantic / theological /
aspectual / pragmatic), and a scholarly note. Attributions not
independently reverified are flagged `needs_verification`.
"""
import json
from pathlib import Path
from typing import Dict, List, Optional

_DATA = Path(__file__).with_name("qiraat_consequences.json")


class QiraatGraph:
    kind = "VERIFY"
    source = "Ten mutawatir qiraat; reviewed variant→consequence linkage"

    def __init__(self, data_path: Optional[Path] = None):
        with open(data_path or _DATA, encoding="utf-8") as f:
            self._doc = json.load(f)
        self.loci: List[Dict] = self._doc["loci"]

    # ── queries ──────────────────────────────────────────────
    def all(self) -> List[Dict]:
        return self.loci

    def by_verse(self, surah: int, ayah: int) -> List[Dict]:
        return [l for l in self.loci if l["surah"] == surah and l["ayah"] == ayah]

    def by_consequence_type(self, ctype: str) -> List[Dict]:
        valid = self._doc["consequence_types"]
        if ctype not in valid:
            raise ValueError(f"unknown consequence type {ctype!r}; "
                             f"expected one of {sorted(valid)}")
        return [l for l in self.loci if l["consequence_type"] == ctype]

    def by_reader(self, reader: str) -> List[Dict]:
        r = reader.lower()
        out = []
        for l in self.loci:
            for rd in l["readings"]:
                if any(r in x.lower() for x in rd["readers"]):
                    out.append(l)
                    break
        return out

    def by_mechanism(self, mechanism: str) -> List[Dict]:
        return [l for l in self.loci if l["mechanism"] == mechanism]

    def needs_review(self) -> List[Dict]:
        """Loci with any attribution flagged for scholarly verification."""
        return [l for l in self.loci
                if any(rd.get("needs_verification") for rd in l["readings"])]

    def corrections(self) -> List[Dict]:
        """Loci where this graph corrects an error in the source module."""
        return [l for l in self.loci if "correction" in l]

    def stats(self) -> Dict:
        by_type: Dict[str, int] = {}
        for l in self.loci:
            by_type[l["consequence_type"]] = by_type.get(l["consequence_type"], 0) + 1
        return {
            "total_loci": len(self.loci),
            "by_consequence_type": by_type,
            "needs_verification": len(self.needs_review()),
            "corrections_over_source": len(self.corrections()),
        }

    # ── integrity ────────────────────────────────────────────
    def verify(self) -> bool:
        assert self.loci, "graph is empty"
        for l in self.loci:
            assert len(l["readings"]) >= 2, f"{l['id']}: needs >=2 readings"
            for rd in l["readings"]:
                assert rd["arabic"] and rd["consequence"], f"{l['id']}: incomplete reading"
                assert rd["readers"], f"{l['id']}: missing reader attribution"
            assert l["consequence_type"] in self._doc["consequence_types"]
        # The wudu locus must carry the real juristic split
        wudu = self.by_verse(5, 6)
        assert wudu and wudu[0]["consequence_type"] == "juristic"
        rulings = {rd["consequence"].split(" —")[0] for rd in wudu[0]["readings"]}
        assert rulings == {"ghusl", "mash"}
        # The Fatiha correction must be recorded
        assert self.corrections(), "malik/maalik correction should be present"
        return True


if __name__ == "__main__":
    g = QiraatGraph()
    assert g.verify()
    import pprint
    pprint.pprint(g.stats())
