#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Translate a surah from Arabic into mathematics, layer by layer, in one document.

Produces ``research/science/ops/artifacts/output/SURAH_<n>_ARABIC_TO_MATH.tex``:

  Part I   the translation grammar -- every layer as a map, with its formula
  Part II  the per-ayah translation -- the Arabic script of each ayah next to
           its mathematical rendering across ALL layers (sign, morphology,
           semantics, topic, qiraat, asbab, meaning)
  Part III provenance notes

The Arabic is typeset with a system Naskh font via fontspec/XeLaTeX.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Set

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math.quran.ayah_breakdown import build_surah_ayahs  # noqa: E402

_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
_CORPUS = _ROOT / "data" / "corpus"
_FONT_DIR = "/System/Library/Fonts/Supplemental"
_FONT = "Damascus.ttc"


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def load_arabic(surah: int) -> Dict[str, str]:
    """Full (diacritised) Arabic per verse key."""
    return {x["verse_key"]: x.get("text_ar", "")
            for x in _load(_CORPUS / "verses_raw.json")
            if int(x.get("surah_number", 0) or 0) == surah}


def load_roots_fields(surah: int):
    roots: Dict[str, List[str]] = defaultdict(list)
    fields: Dict[str, List[str]] = defaultdict(list)
    seen_r: Dict[str, Set[str]] = defaultdict(set)
    seen_f: Dict[str, Set[str]] = defaultdict(set)
    for w in _load(_CORPUS / "word_corpus.json"):
        if int(w.get("surah_number", 0) or 0) != surah:
            continue
        vk = str(w.get("verse_key", ""))
        r = str(w.get("root", "") or "")
        if r and r not in seen_r[vk]:
            seen_r[vk].add(r)
            roots[vk].append(r)
        for f in (w.get("semantic_fields") or []):
            if isinstance(f, dict) and f.get("field"):
                g = str(f["field"])
                if g not in seen_f[vk]:
                    seen_f[vk].add(g)
                    fields[vk].append(g)
    return roots, fields


def tex_escape_latin(s: str) -> str:
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"),
                 ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"),
                 ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(a, b)
    return s


def build(surah: int, name_en: str) -> str:
    recs = {r.ayah: r for r in build_surah_ayahs(surah)}
    arabic = load_arabic(surah)
    roots, fields = load_roots_fields(surah)
    n = len(recs)
    W = sum(r.words for r in recs.values())
    L_ = sum(r.letters for r in recs.values())
    A = sum(r.abjad for r in recs.values())

    fw = _load(_OUT / f"surah_{surah:03d}.json")
    V = fw["vocabulary"]["type_count"]
    gamma = fw["vocabulary"]["zipf_exponent"]
    rho = fw["graph"]["spectral_radius"]
    Hw = fw["measure"]["word_entropy_nats"]

    o: List[str] = []
    o.append(r"\documentclass[10pt,a4paper]{article}")
    o.append(r"\usepackage{fontspec}")
    o.append(r"\newfontfamily\arabicfont[Script=Arabic,Path=%s/]{%s}" % (_FONT_DIR, _FONT))
    o.append(r"\usepackage{amsmath,amssymb}")
    o.append(r"\usepackage[margin=20mm]{geometry}")
    o.append(r"\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Surah %d %s - Arabic to mathematics},pdfauthor={QuranFrontier}}"
             % (surah, name_en))
    o.append(r"\allowdisplaybreaks")
    o.append(r"\setlength{\parindent}{0pt}")
    o.append(r"\newcommand{\ar}[1]{{\arabicfont #1}}")
    o.append(r"\begin{document}")
    o.append(r"{\LARGE\bfseries Surah %d (%s)}\\[0.3em]" % (surah, name_en))
    o.append(r"{\large\itshape Arabic $\to$ Mathematics: a layer-by-layer translation}\\[0.6em]")
    o.append(r"\hrule\vspace{0.6em}")
    o.append(r"A translation renders a source text into a target language. Here the "
             r"target is mathematics: each layer of the surah becomes a map, and each "
             r"ayah is shown in the Arabic script beside its mathematical reading across "
             r"\emph{every} layer. Nothing below is a claim about meaning; the layers are "
             r"computed, and the meaning line is a translation, not a derivation.")
    o.append(r"\vspace{0.6em}")

    # ---------- Part I: the grammar ----------
    o.append(r"\section*{Part I --- The translation grammar}")
    o.append(r"\begin{center}\footnotesize\begin{tabular}{@{}ll@{}}")
    o.append(r"\textbf{Layer} & \textbf{Map} \\ \hline")
    o.append(r"Sign & $\nu:\mathcal{A}\to\Sigma_{28}^{*}$ \quad letters, $w_i=|\tau(a_i)|$, $\ell_i=|\nu(a_i)|$ \\")
    o.append(r"Abjad & $\alpha_i=\sum_{c\in\nu(a_i)}v(c)$ \\")
    o.append(r"Morphology & $\mathcal{R}:\mathcal{W}\to\Sigma_{28}^{+}$ \quad word $\to$ root \\")
    o.append(r"Semantics & $\Phi:\mathcal{W}\to 2^{\mathcal{F}}$ \quad word $\to$ fields \\")
    o.append(r"Topic & $\kappa:\mathcal{A}\to\{0,\dots,19\}$ \quad verse $\to$ cluster \\")
    o.append(r"Qiraat & $\chi:\mathcal{A}\to\mathbb{Z}_{\ge 0}$ \quad variant readings \\")
    o.append(r"Asbab & $\beta:\mathcal{A}\to\{\text{period}\}\times\{\text{theme}\}$ \\")
    o.append(r"Meaning & $\mathcal{M}:\mathcal{A}\to(\text{English})$ \\")
    o.append(r"\end{tabular}\end{center}")
    o.append(r"\vspace{0.4em}")
    o.append(r"Surah invariants: $W=\sum_i w_i=%d$, $L=\sum_i \ell_i=%d$, "
             r"$A=\sum_i\alpha_i=%d$; vocabulary $V=%d$ with Zipf $\gamma=%.4f$; "
             r"lexical operator with $\rho(A)=%.4f$; $H(p)=%.4f$ nats over $n=%d$ ayahs."
             % (W, L_, A, V, gamma, rho, Hw, n))
    o.append(r"\newpage")

    # ---------- Part II: per-ayah translation ----------
    o.append(r"\section*{Part II --- Per-ayah translation}")
    o.append(r"\vspace{0.3em}")
    for i in range(1, n + 1):
        r = recs[i]
        vk = f"{surah}:{i}"
        ar = arabic.get(vk, "")
        rset = roots.get(vk, [])
        fset = fields.get(vk, [])
        roots_tex = ("\\{" + ", ".join("\\ar{%s}" % x for x in rset) + "\\}") if rset else r"$\varnothing$"
        fields_tex = ("\\{" + ", ".join("\\ar{%s}" % x for x in fset) + "\\}") if fset else r"$\varnothing$"
        beta = "madinan" if r.asbab_period == "madinan" else tex_escape_latin(r.asbab_period)
        o.append(r"\noindent\textbf{%d:%d}\quad\textit{%s}\par"
                 % (surah, i, tex_escape_latin(r.meaning)))
        o.append(r"\noindent\ar{%s}\par" % ar)
        o.append(r"\noindent\footnotesize\quad"
                 r"$\langle w,\ell,\alpha\rangle=\langle %d,%d,%d\rangle$;\ "
                 r"$\mathcal{R}=$\,%s;\ $\Phi=$\,%s;\ "
                 r"$\kappa=%s$,\ $\chi=%d$,\ $\beta=%s$,\ $|\mathcal{M}|=%d$ words.\par"
                 % (r.words, r.letters, r.abjad, roots_tex, fields_tex,
                    (r.cluster if r.cluster is not None else r"\varnothing"),
                    r.qiraat_variants, beta, len(r.meaning.split())))
        o.append(r"\vspace{0.55em}")

    # ---------- Part III: notes ----------
    o.append(r"\newpage")
    o.append(r"\section*{Part III --- Provenance}")
    o.append(r"\begin{itemize}\footnotesize")
    o.append(r"\item The Arabic is \texttt{corpus/verses\_raw.json} (\texttt{text\_ar}, "
             r"fully vocalised); letters $\ell_i$ and Abjad $\alpha_i$ are computed from the "
             r"normalized form in \texttt{corpus/normalized\_quran\_searchable.json}.")
    o.append(r"\item Roots $\mathcal{R}$ and fields $\Phi$ are the corpus's own annotations "
             r"(\texttt{corpus/word\_corpus.json}); $\kappa$ from \texttt{verse\_clusters.json}; "
             r"$\chi$ from \texttt{qiraat\_variants\_selected.json}; $\beta$ from "
             r"\texttt{asbab\_corpus.json}.")
    o.append(r"\item $\mathcal{M}$ (meaning) is a translation into English, not a computed "
             r"quantity. It is shown for the reader and carries no mathematical content.")
    o.append(r"\item This is a descriptive rendering: it records structure, not doctrine.")
    o.append(r"\end{itemize}")
    o.append(r"\end{document}")
    return "\n".join(o) + "\n"


def main(surah: int = 2) -> None:
    chapters = {c["number"]: c for c in _load(_CORPUS / "chapters.json")}
    tex = build(surah, chapters[surah].get("name_en", ""))
    path = _OUT / f"SURAH_{surah:03d}_ARABIC_TO_MATH.tex"
    path.write_text(tex, encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
