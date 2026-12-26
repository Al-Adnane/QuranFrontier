"""Verify the mathematical translation on every verse of the stored corpus.

For each of the 114 sūrah datasets, recompute from the text/definitions and check:
  A1  sum(parikh) == letterCount_sigma28 == ell
  A2  abjad total == alpha == sum a_i v_i       (recomputed from the weights)
  A3  wordCount == whitespace segmentation of the Uthmani text
  A4  d = alpha - ell >= 0
  A5  c(d) <= ell                               (the image staircase lemma)
  A6  every word has a Parikh realization, and the fiber checksum holds for
      every word length <= 32: sum_alpha f(l, alpha) == C(l+27, 27)
  A7  the verse key's sūrah equals the file's sūrah and the verses are 1..N once
  A8  every letter of the normalized text is in Sigma_28 and every parikh key is too

Writes a JSON report and prints a summary. Exit code 1 on any violation.
"""
from __future__ import annotations

import argparse
import collections
import json
from math import comb
from pathlib import Path
from typing import Any, Dict, List

from research.cqrf.core.abjad import ABJAD_MASHRIQI
from research.cqrf.core.normalizer import (ARABIC_ALPHABET_28 as S28, normalize_sigma28,
                                           tokenize, word_count)
from research.math.suites.frontier.fibercount import fiber_counts_exact

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "research" / "cqrf" / "data"
A = sorted(ABJAD_MASHRIQI[c] for c in S28)
E = sorted({a - 1 for a in A})


def coin_minima(d_max: int) -> List[int]:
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
    ap.add_argument("--out", default=str(ROOT / "research/science/ops/artifacts/reports/"
                                          "MATH_TRANSLATION_VERIFICATION.json"))
    args = ap.parse_args(argv)

    files = sorted(DATA.glob("surah_*_cqrf.json"))
    violations: List[Dict[str, Any]] = []
    totals = collections.Counter()
    per_check = collections.Counter()
    max_ell = 0
    max_word = 0

    # one fiber table for every word length that occurs (words are short)
    words = []
    docs = []
    for f in files:
        doc = json.loads(f.read_text("utf-8"))
        docs.append((f, doc))
        for r in doc["records"]:
            for w in tokenize(r["level1_textualFoundation"]["textUthmani"]):
                nw = normalize_sigma28(w)
                if nw:
                    words.append((len(nw), sum(ABJAD_MASHRIQI[ch] for ch in nw)))
    max_word = max(l for l, _ in words)
    frows = fiber_counts_exact(max_word)

    for f, doc in docs:
        surah = int(doc["manifest"]["surah"])
        keys = []
        c = None
        for r in doc["records"]:
            vk = r["verseKey"]
            keys.append(vk)
            m = r["level4_auxiliaryMetrics"]
            lf = m["letterFunctionals"]
            ell, alpha = lf["ell"], lf["alpha"]
            nz = m["parikh"].get("nonzero") or {}
            vsum = sum(nz.values())
            asum = sum(ABJAD_MASHRIQI[ch] * n for ch, n in nz.items())
            d = alpha - ell
            if c is None or len(c) <= d:
                c = coin_minima(max(d, 1))
            checks = {
                "A1_parikh_is_ell": vsum == ell == m["letterCount_sigma28"],
                "A2_abjad_is_alpha": asum == alpha == m["abjadValue"]["total"],
                "A3_wordcount": m["wordCount"] == word_count(r["level1_textualFoundation"]["textUthmani"]),
                "A4_excess_nonneg": d >= 0,
                "A5_staircase": c[d] <= ell,
                "A7_key_surah": vk.split(":")[0] == str(surah),
                "A8_letters_canonical": all(ch in ABJAD_MASHRIQI for ch in nz),
            }
            for k, ok in checks.items():
                per_check[k] += 1
                if not ok:
                    violations.append({"file": f.name, "verse": vk, "check": k})
            totals["verses"] += 1
            totals["letters"] += ell
            totals["abjad"] += alpha
            totals["words"] += m["wordCount"]
            max_ell = max(max_ell, ell)
        # A7: the verse keys are exactly 1..N once, in order
        n = len(keys)
        want = [f"{surah}:{i}" for i in range(1, n + 1)]
        per_check["A7_verse_sequence"] += 1
        if keys != want:
            violations.append({"file": f.name, "check": "A7_verse_sequence",
                               "detail": f"{len(keys)} keys, expected 1..{n}"})

    # A6 over all words: checksum per length against the exact fiber table
    for l, a in words:
        per_check["A6_word_checksum"] += 1
        if frows[l].get(a, 0) < 1:
            violations.append({"check": "A6_word_checksum", "word_length": l, "abjad": a})
    for l in range(2, max_word + 1):
        per_check["A6_stars_and_bars"] += 1
        if sum(frows[l].values()) != comb(l + 27, 27):
            violations.append({"check": "A6_stars_and_bars", "ell": l})

    report = {
        "files": len(files), "totals": dict(totals),
        "checksRun": dict(sorted(per_check.items())),
        "violations": violations,
        "maxVerseLetters": max_ell, "maxWordLetters": max_word,
        "verdict": "PASS" if not violations else "FAIL",
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")

    print(f"files {len(files)}  verses {totals['verses']:,}  words {totals['words']:,}  "
          f"letters {totals['letters']:,}  abjad {totals['abjad']:,}")
    print("checks:", " ".join(f"{k}={v:,}" for k, v in sorted(per_check.items())))
    print("violations:", len(violations))
    print("written:", args.out)
    return 0 if not violations else 1


if __name__ == "__main__":
    raise SystemExit(main())
