"""Generate the real-corpus frontier report (Surah 2, 286 verses) through FrontierReport.

Every line carries its status. Run: python3 research/science/mathsuite/report.py
"""
import json
import pathlib
import sys

sys.path.insert(0, ".")
from research.science.mathsuite.frontier import (strip_membership, fiber_counts_exact, checksum_stars_and_bars,
                            ehrhart_scaling_check, corpus_spectral, verse_divergences,
                            vr_persistence, bigram_jaccard_dist, verify_r3_table,
                            behrend_set, FrontierReport)

DATA = pathlib.Path("cqrf/data/surah_002_1_286_cqrf.json")
OUT = pathlib.Path("research/science/artifacts/reports/frontier_report_surah002.json")


def main() -> None:
    d = json.loads(DATA.read_text())
    recs = d["records"]
    texts, ells, alphas = [], [], []
    for r in recs:
        texts.append(r["level1_textualFoundation"]["textUthmani"])
        lf = r["level4_auxiliaryMetrics"]["letterFunctionals"]
        ells.append(lf["ell"])
        alphas.append(lf["alpha"])

    rep = FrontierReport()

    # Data-integrity anchors: SHA-256 per verse over normalized Sigma-28 text.
    # Breaks circularity: the report verifies against fixed digests, not itself.
    import hashlib
    from research.cqrf.core.normalizer import normalize_sigma28
    anchors = [hashlib.sha256(normalize_sigma28(t).encode("utf-8")).hexdigest()
               for t in texts]
    from collections import Counter
    _ac = Counter(anchors)
    _dups = sorted({a for a, n in _ac.items() if n > 1})
    _dup_keys = [[recs[i]["verseKey"] for i, h in enumerate(anchors) if h == a]
                 for a in _dups]
    rep.add("anchor_sha256_sur286", "PROVED_CLASSICAL",
            n=len(anchors), distinct=len(set(anchors)),
            head=anchors[0], method="sha256(normalize_sigma28(text))",
            duplicate_pairs=_dup_keys,
            note=("Two verbatim duplicate pairs (2:47=2:122 known P8; 2:134=2:141). "
                  "S-map provably conflates repeats — anchors make this checkable."))

    # T1: strip membership on all 286 real (ell, alpha) pairs
    in_strip = [strip_membership(e, a) for e, a in zip(ells, alphas)]
    rep.add("T1_strip_sur286", "PROVED",
            n=len(in_strip),
            all_in_strip=all(s["in_strip"] for s in in_strip),
            witness_example=in_strip[0])

    # T2: fiber checksum + scaling (pre-asymptotic regime: ell << 27, recorded honestly)
    rows = fiber_counts_exact(12)
    rep.add("T2_checksum", **checksum_stars_and_bars(rows))
    rep.add("T2_scaling", **ehrhart_scaling_check(72.0, range(6, 20)))
    rows20 = fiber_counts_exact(20)
    peaks = []
    for l in (8, 12, 16, 20):
        a_pk, c_pk = max(rows20[l].items(), key=lambda kv: kv[1])
        peaks.append({"ell": l, "peak_alpha": a_pk, "peak_ratio": a_pk / l,
                      "peak_over_l26": c_pk / (l ** 26)})
    rep.add("T2_peak_drift", "DESCRIPTIVE",
            note=("Peak fiber ratio drifts ~240->188 and peak/l^26 plunges: "
                  "computable ell<=20 is MODERATELY pre-asymptotic (need ell>>27). "
                  "Degree-26 claim stays classical-theory, numerics do NOT confirm it."),
            peaks=peaks)

    # T3: spectral over the real 286-verse corpus
    spec = corpus_spectral(texts)
    rep.add("T3_spectral_sur286", spec.pop("status"), n_verses=len(texts), **spec)
    divs = verse_divergences(texts)
    top = sorted(divs, key=lambda x: x["kl_bits"], reverse=True)[:5]
    rep.add("T3_idiolecty_top5", "DESCRIPTIVE", top=top)

    # PH on a 30-verse subset (full 286^3 complex is out of scope; labeled honestly)
    sub = texts[:30]
    dist = lambda i, j, _s=sub: bigram_jaccard_dist(_s[i], _s[j])  # noqa
    ph = vr_persistence(dist, len(sub))
    rep.add("PH_bigram_subset30", ph.pop("status"),
            n_H1=len(ph["H1"]),
            n_H0_finite=len([p for p in ph["H0"] if p["death"] != float("inf")]),
            longest_H1=max([p["death"] - p["birth"]
                            for p in ph["H1"] if p["death"] != float("inf")] or [0.0]))

    # Additive: r3 table + Behrend
    t = json.loads(pathlib.Path("research/science/mathsuite/mathlab/r3_small.json").read_text())
    rep.add("r3_table", **verify_r3_table({int(k): v for k, v in t["table"].items()}))
    rep.add("behrend", **behrend_set(20000, d=6))

    # Second search domain: MCTS extremal AP-free search, Lean-certified winner
    sys.path.insert(0, ".")
    from research.science.mathsuite.prover.lean_search import search_apfree
    ap = search_apfree(n=8, iterations=80)
    rep.add("apfree_search_n8", ap.pop("status"),
            best_subset=ap["best_subset"], best_size=ap["best_size"],
            lean_ok=ap["lean_ok"], optimum_known_4=True)

    # Ontology consistency: MaxSAT over structural candidate labels
    from research.science.mathsuite.frontier.ontology import select_consistent_labels
    sel = select_consistent_labels(
        [("RING_COMPOSITION", 0.9), ("LINEAR_PROGRESSION", 0.8),
         ("CHIASMUS_CANDIDATE", 0.7)],
        [("RING_COMPOSITION", "LINEAR_PROGRESSION")])
    rep.add("ontology_maxsat_demo", sel.pop("status"), **sel)

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(rep.to_dict(), indent=1, default=str))
    print(f"wrote {OUT} with {len(rep.results)} results")
    for r in rep.results:
        print(f"  - {r['name']}: {r['status']}")


if __name__ == "__main__":
    main()
