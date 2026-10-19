#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A surah read as mathematics: the surah IS the document, not a report about it.

The 28-letter alphabet is mapped one-to-one onto 28 mathematical symbols
(Greek glyphs identified by their Abjad value). Each ayah is therefore a string
over that symbol set -- the surah rewritten in a mathematical script -- laid out
verse by verse like the mushaf. Each ayah also carries its layer signature.

Emits ``research/science/ops/artifacts/output/SURAH_<n>_IN_MATH.tex``.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math.quran.alphabet import (  # noqa: E402
    ABJAD_VALUES, SIGMA28, normalize_to_alphabet,
)

_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
_CORPUS = _ROOT / "data" / "corpus"

# 28 mathematical glyphs, in Abjad order (letter -> symbol).
SYM = ["\\alpha", "\\beta", "\\gamma", "\\delta", "\\epsilon", "\\zeta",
       "\\eta", "\\theta", "\\iota", "\\kappa", "\\lambda", "\\mu",
       "\\nu", "\\xi", "\\mathrm{o}", "\\pi", "\\rho", "\\sigma",
       "\\tau", "\\upsilon", "\\phi", "\\chi", "\\psi", "\\omega",
       "\\Gamma", "\\Delta", "\\Theta", "\\Lambda"]
L2S = {c: SYM[j] for j, c in enumerate(SIGMA28)}
A = [ABJAD_VALUES[c] for c in SIGMA28]


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def word_symbol(word: str) -> str:
    return "".join(L2S[c] for c in normalize_to_alphabet(word))


def gather(surah: int):
    qc = _load(_OUT / f"qurancom_surah_{surah:03d}.json")
    verses = qc["verses"]; tafsir = qc["tafsir"]
    v2h = _load(_ROOT / "data" / "quran" / "data" / "verse_to_hadith_index.json")["verse_to_hadith"]
    qir = _load(_CORPUS / "qiraat_variants_selected.json").get("variants") or {}
    cl = _load(_CORPUS / "integrations" / "verse_clusters.json").get("verse_cluster_assignments") or {}
    asb = _load(_CORPUS / "asbab_corpus.json").get("entries") or {}
    themes = sorted({(asb.get(k) or {}).get("theme", "") for k in verses})
    tid = {t: i for i, t in enumerate(themes)}

    rows = []
    for vk in sorted(verses, key=lambda k: int(k.split(":")[1])):
        words = verses[vk].split()
        # each word becomes its own math atom so the verse wraps like a text;
        # tokens that carry no letter of Sigma_28 (pause marks) are dropped
        parts = []
        for w in words:
            s = word_symbol(w)
            if s:
                parts.append("$%s$" % s)
        text = " ".join(parts)
        v = [0] * 28
        for c in normalize_to_alphabet(verses[vk]):
            v[SIGMA28.index(c)] += 1
        rows.append(dict(
            vk=vk,
            text=text,
            alpha=sum(A[j] * v[j] for j in range(28)),
            w=len(words),
            l=sum(v),
            kappa=(int(cl[vk]) if vk in cl else -1),
            chi=len((qir.get(vk) or {}).get("variants") or {}),
            theta=tid.get((asb.get(vk) or {}).get("theme", ""), -1),
            tau=(tafsir.get(vk) or {}).get("chars", 0),
            lam=(len(v2h[vk]) if vk in v2h and isinstance(v2h[vk], list) else 0),
        ))
    return rows


def build(surah: int) -> str:
    rows = gather(surah)
    n = len(rows)
    W = sum(r["w"] for r in rows)
    L = sum(r["l"] for r in rows)

    o: List[str] = []
    o.append(r"\documentclass[11pt,a4paper]{article}")
    o.append(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
    o.append(r"\usepackage{amsmath,amssymb}")
    o.append(r"\usepackage{multicol}\usepackage[margin=18mm]{geometry}")
    o.append(r"\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Surah %d in mathematics},pdfauthor={QuranFrontier}}" % surah)
    o.append(r"\setlength{\parindent}{0pt}\setlength{\columnsep}{8mm}")
    o.append(r"\newcommand{\ay}[1]{{\footnotesize\textbf{#1}}\;}")

    # key: alphabet <-> Abjad values
    key_sym = r"\quad ".join(f"$\\underset{{{A[j]}}}{{{SYM[j]}}}$" for j in range(28))
    o.append(r"\newcommand{\key}{%s}" % key_sym)
    o.append(r"\begin{document}")
    o.append(r"{\Large\bfseries $\Sigma_{28}$}\qquad{\small $\mathcal{S}_{%d}$: $n=%d$, "
             r"$W=%d$, $L=%d$, $\sum\alpha_i=%d$}\vspace{0.3em}\hrule\vspace{0.6em}"
             % (surah, n, W, L, sum(r["alpha"] for r in rows)))
    o.append(r"{\footnotesize\key}\vspace{0.4em}\hrule\vspace{0.8em}")

    # the surah, verse by verse, in two columns like a page
    o.append(r"\begin{multicols}{2}\small")
    for r in rows:
        sig = (r"\textsuperscript{\tiny$\alpha%d,\kappa%d,\chi%d,\theta%d,"
               r"\tau%d,\lambda%d$}" %
               (r["alpha"], r["kappa"], r["chi"], r["theta"], r["tau"], r["lam"]))
        o.append(r"\ay{%d:%d}%s%s\par\vspace{0.4em}"
                 % (surah, int(r["vk"].split(":")[1]), r["text"], sig))
    o.append(r"\end{multicols}")
    o.append(r"\end{document}")
    return "\n".join(o) + "\n"


def main(surah: int = 2) -> None:
    p = _OUT / f"SURAH_{surah:03d}_IN_MATH.tex"
    p.write_text(build(surah), encoding="utf-8")
    print(f"wrote {p}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
