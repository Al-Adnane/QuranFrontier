"""Run the open-problem probes over the whole corpus and write the results.

    python3 -m cqrf.tools.open_problems_report

Writes ``cqrf/data/open_problems.json``. Probes only: a finite corpus can test a
necessary condition of an open conjecture and cannot settle one. Problems with no
contact are listed rather than silently omitted.
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_DATA = _ROOT / "cqrf" / "data"

from research.cqrf.core import open_problems as op   # noqa: E402


def _all_records():
    recs = []
    for f in sorted(glob.glob(str(_DATA / "surah_*_cqrf.json"))):
        recs.append(json.loads(Path(f).read_text(encoding="utf-8")))
    return recs


def main() -> None:
    docs = _all_records()
    records = [r for d in docs for r in d["records"]]
    print(f"probes over {len(records)} verses from {len(docs)} surahs")

    from research.cqrf.core.model import SIGMA28, pi
    texts = [r["level1_textualFoundation"]["textUthmani"] for r in records]
    supports = [frozenset(c for c, i in zip(SIGMA28, pi(t)) if i) for t in texts]
    vectors = [pi(t) for t in texts]

    from research.cqrf.core import word_combinatorics as wc
    wcres = wc.measure(texts, [r["verseKey"] for r in records], sample=400)
    out = {
        "problems": op.PROBLEMS,
        "scan": op.scan_summary(),
        "scanEntries": op.SCAN_ENTRIES,
        "wordCombinatorics": wcres,
        "noContact": op.NO_CONTACT,
        "OP1_reconstruction": op.reconstruction_deck(texts[1], 2),
        "OP2_additive": op.additive_structure(vectors),
        "OP3_sunflower": op.sunflower_scan(supports, max_core=1),
        "OP4_frankl": op.frankl_union_closure(supports),
        "OP5_brouwer": {k: v for k, v in op.brouwer_check(texts).items() if k != "perSurah"},
        "scope": ("Probes only. Nothing here proves or disproves an open problem; a "
                  "finite corpus can test a necessary condition and cannot settle a "
                  "conjecture."),
    }
    dest = _DATA / "open_problems.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OP2 not Sidon: {not out['OP2_additive']['isSidon']} "
          f"({out['OP2_additive']['collidingSums']} colliding sums)")
    print(f"OP3 sunflowers found: {out['OP3_sunflower']['sunflowersFound']}")
    print(f"OP4 Frankl computed: {out['OP4_frankl'].get('computed')} "
          f"{out['OP4_frankl'].get('reason','')}")
    print(f"OP5 Brouwer: {out['OP5_brouwer']['graphsChecked']} graphs, "
          f"{out['OP5_brouwer']['violations']} violations")
    sc = out["scan"]
    print(f"scan: ~{sc['problemsApproximatelyScanned']} problems over {len(sc['sources'])} "
          f"sources; {sc['entriesWithContact']} entries carry contact {sc['byContact']}")
    w = out["wordCombinatorics"]
    print(f"WORDS probes on {w['wordsMeasured']} sampled words: "
          f"square violations {w['squareConjecture']['violations']}, "
          f"runs {w['runsConjecture']['violations']}, "
          f"palindrome {w['palindromicBound']['violations']}")
    print(f"-> {dest.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()
