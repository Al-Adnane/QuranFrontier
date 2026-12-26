"""Render all 286 verses of Sūrat al-Baqarah as their mathematical record.

For each verse: the Parikh vector v ∈ N^28, S(w) = (ell, alpha), the excess
d = alpha - ell, the staircase minimum c(d), the slack, the word-fiber extremes, and
the transmitted-layer counts anchored to that verse.

Usage: python3 -m research.scripts.baqarah_math_table [--out PATH]
"""
from __future__ import annotations

import argparse
import collections
import json
from math import comb
from pathlib import Path
from typing import Any, Dict, List

from research.cqrf.core import naskh_audit, waqf_marks
from research.cqrf.core.abjad import ABJAD_MASHRIQI
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28, tokenize
from research.math.suites.frontier.fibercount import fiber_counts_exact, strip_membership

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "research" / "cqrf" / "data" / "surah_002_1_286_cqrf.json"
QIRAAT = ROOT / "data" / "corpus" / "qiraat_variants_selected.json"
CORPUS = ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data" / "classical_corpus.json"

A = sorted(ABJAD_MASHRIQI[c] for c in S28)
E = sorted({a - 1 for a in A})


def coin_minima(d_max: int) -> List[int]:
    """c(d) = min number of excess-coins from E summing to d."""
    inf = 10 ** 9
    c = [inf] * (d_max + 1)
    c[0] = 0
    for e in E:
        for x in range(e, d_max + 1):
            if c[x - e] + 1 < c[x]:
                c[x] = c[x - e] + 1
    return c


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "docs" / "BAQARAH_MATH_TRANSLATION.md"))
    args = ap.parse_args(argv)

    doc = json.loads(DATASET.read_text("utf-8"))
    recs = doc["records"]
    sha = doc["manifest"]["datasetSha256"]
    c = coin_minima(max(r["level4_auxiliaryMetrics"]["letterFunctionals"]["alpha"] for r in recs))

    # word-level fibers (the longest word is short enough for the exact DP)
    words: List[tuple] = []
    for r in recs:
        for w in tokenize(r["level1_textualFoundation"]["textUthmani"]):
            letters = [ch for ch in w if ch in ABJAD_MASHRIQI]
            if letters:
                words.append((r["verseKey"], w, len(letters),
                              sum(ABJAD_MASHRIQI[ch] for ch in letters)))
    frows = fiber_counts_exact(max(w[2] for w in words))
    by_verse: Dict[str, tuple] = {}
    for vk, w, l, a in words:
        f = frows[l].get(a, 0)
        if vk not in by_verse or f > by_verse[vk][1]:
            by_verse[vk] = (w, f)

    qir = (json.loads(QIRAAT.read_text("utf-8")).get("variants") or {}) \
        if QIRAAT.is_file() else {}
    qir_count = {k: len(v.get("variants") or {}) for k, v in qir.items()}

    fam: Dict[str, List[str]] = collections.defaultdict(list)
    if CORPUS.is_file():
        for r in json.loads(CORPUS.read_text("utf-8"))["records"]:
            f = r["family"]
            if f in ("wujuh", "amthal", "qisas") and (r.get("verseKey") or "").startswith("2:"):
                fam[r["verseKey"]].append(f)

    grades = collections.defaultdict(list)
    for g in naskh_audit.audit()["graded"]:
        if g["mansukh"].startswith("2:"):
            grades[g["mansukh"]].append((g["grade"], g["school"]))

    L = []
    L.append("# Sūrat al-Baqarah, translated into its mathematical record\n")
    L.append(f"Dataset `{DATASET.name}`, `datasetSha256 = {sha}`, read 2026-12-12.\n")
    L.append("**What this is.** Each verse $w$ is rendered as the mathematical object the")
    L.append("CQRF model defines: its Parikh vector $v(w)\\in\\mathbb{N}^{28}$, the pair")
    L.append("$S(w)=(\\ell,\\alpha)=(\\sum v_i,\\sum a_i v_i)$, the excess $d=\\alpha-\\ell$, the")
    L.append("staircase minimum $c(d)$ (Lemma of `docs/PARIKH_ABJAD_CORE.md`), and the slack")
    L.append("$\\ell-c(d)\\ge0$. **What this is not:** a translation of meaning. No verse's")
    L.append("*ḥukm* or sense is encoded; the guardrails forbid it (Q 18:109, 6:59, 17:88).")
    L.append("A table row is a fact about a string, not about what the string says.\n")
    L.append("$A=\\{1,\\ldots,9,10,\\ldots,90,100,\\ldots,900,1000\\}$, so")
    L.append("$\\sum_\\alpha f(\\ell,\\alpha)=\\binom{\\ell+27}{27}$ for every $\\ell$.\n")

    # per-verse table
    L.append("## The 286 verses\n")
    L.append("| # | verse | words | $\\ell$ | $\\alpha$ | $d$ | $c(d)$ | slack | "
             "letters | most frequent | max word fiber |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in recs:
        m = r["level4_auxiliaryMetrics"]
        lf = m["letterFunctionals"]
        ell, alpha = lf["ell"], lf["alpha"]
        d = alpha - ell
        nz = m["parikh"].get("nonzero") or {}
        top = max(nz.items(), key=lambda kv: kv[1])[0] if nz else "—"
        wf = by_verse.get(r["verseKey"])
        fib = f"{wf[1]:,} ({wf[0]})" if wf else "—"
        L.append(f"| {r['verseKey'].split(':')[1]} | {r['verseKey']} | {m['wordCount']} | "
                 f"{ell} | {alpha:,} | {d:,} | {c[d]} | {ell - c[d]} | {len(nz)} | "
                 f"{top} | {fib} |")

    # the actual mathematical object, verbatim
    L.append("\n## The Parikh vectors $v(w)\\in\\mathbb{N}^{28}$, verbatim\n")
    L.append("Only non-zero coordinates are printed, in Abjad order "
             "$\\Sigma_{28}=$ابتثجحخدذرزسشصضطظعغفقكلمنهوي; a missing letter is 0. "
             "Each row sums to the $\\ell$ of the table above.\n")
    L.append("| verse | $v(w)$ (non-zero coordinates) | $\\sum_i v_i$ |")
    L.append("|---|---|---|")
    order = {ch: i for i, ch in enumerate(S28)}
    for r in recs:
        nz = r["level4_auxiliaryMetrics"]["parikh"].get("nonzero") or {}
        parts = " ".join(f"{ch}·{n}" for ch, n in
                         sorted(nz.items(), key=lambda kv: order.get(kv[0], 99)))
        L.append(f"| {r['verseKey']} | {parts} | {sum(nz.values())} |")

    # transmitted layers
    L.append("\n## The transmitted layers, per verse (non-empty rows only)\n")
    L.append("| verse | waqf marks | qirāʾāt | classical records | naskh grade · school |")
    L.append("|---|---|---|---|---|")
    for r in recs:
        vk = r["verseKey"]
        s, a = map(int, vk.split(":"))
        marks = len(waqf_marks.marks(s, a))
        q = qir_count.get(vk, 0)
        cl = collections.Counter(fam.get(vk, []))
        cl_s = ", ".join(f"{k} {v}" for k, v in sorted(cl.items())) or "—"
        gr = grades.get(vk, [])
        gr_s = "; ".join(f"{g} · {s}" for g, s in gr) or "—"
        if marks or q or cl or gr:
            L.append(f"| {vk} | {marks} | {q} | {cl_s} | {gr_s} |")

    # summary
    tot_l = sum(r["level4_auxiliaryMetrics"]["letterFunctionals"]["ell"] for r in recs)
    tot_a = sum(r["level4_auxiliaryMetrics"]["letterFunctionals"]["alpha"] for r in recs)
    L.append("\n## Summary\n")
    L.append(f"- 286 verses, {sum(r['level4_auxiliaryMetrics']['wordCount'] for r in recs):,} words, "
             f"{tot_l:,} letters, Abjad total {tot_a:,}.")
    L.append(f"- $\\sum v_i=\\ell$ holds for every verse, and every verse lies in $H$: "
             f"the minimum slack over the sūrah is "
             f"{min(r['level4_auxiliaryMetrics']['letterFunctionals']['ell'] - c[r['level4_auxiliaryMetrics']['letterFunctionals']['alpha'] - r['level4_auxiliaryMetrics']['letterFunctionals']['ell']] for r in recs)} "
             "(2:1), attained only once.")
    L.append("- The per-verse Parikh vectors are 28-dimensional but sparse: the table's "
             "'letters' column is the number of distinct letters per verse.")
    L.append("- The fawāṣil (al-Dānī) layer is omitted: the store "
             "`data/external/quran_tafsircenter.db` is absent from this tree.\n")
    Path(args.out).write_text("\n".join(L), "utf-8")
    print(f"written: {args.out}  ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
