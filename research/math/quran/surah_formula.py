#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render an entire surah as a single formal mathematical object.

Produces ``research/science/ops/artifacts/output/SURAH_<n>_AS_MATH.tex``: the surah written as one
mathematical structure

    S = < A, w, l, a, mu, T, Gamma, A_abjad, R, Phi, K, X, B, M >

whose components are explicit formulas populated with the surah's real data --
the word-count vector, letter-count vector, Abjad vector, the word measure,
the lexical graph, the annotation maps, and the meaning.

Text is ASCII-folded so the document compiles with the bundled Latin Modern
fonts.
"""

from __future__ import annotations

import json
import sys
import unicodedata
from pathlib import Path
from typing import List

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math.quran.ayah_breakdown import build_surah_ayahs  # noqa: E402

_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"

_PUNCT = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
          "\u2013": "-", "\u2014": "-", "\u2026": "..."}


def tex_safe(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = "".join(_PUNCT.get(c, c) for c in s)
    s = "".join(c if ord(c) < 128 else "" for c in s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"),
                 ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"),
                 ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(a, b)
    return s


def vec(nums: List[int], per_line: int = 18) -> str:
    """Format an integer list as a wrapped, multi-line LaTeX tuple."""
    chunks = [", ".join(str(n) for n in nums[i:i + per_line])
              for i in range(0, len(nums), per_line)]
    inner = ", \\\\\n".join(chunks)
    return "\\begin{gathered}\\bigl(" + inner + "\\bigr)\\end{gathered}"


def render(surah: int, name_en: str) -> str:
    recs = build_surah_ayahs(surah)
    n = len(recs)
    w = [r.words for r in recs]
    ell = [r.letters for r in recs]
    abj = [r.abjad for r in recs]
    W, L, A = sum(w), sum(ell), sum(abj)

    # cluster count vector (20 clusters)
    from collections import Counter
    cl = Counter(r.cluster for r in recs if r.cluster is not None)
    cl_vec = [cl.get(k, 0) for k in range(20)]
    qiraat_v = [(r.ayah, r.qiraat_variants) for r in recs if r.qiraat_variants]
    asbab_specific = [r.ayah for r in recs if r.has_specific_sabab]

    # surah-level graph/vocabulary figures (from the framework JSON)
    fw = json.loads((_OUT / f"surah_{surah:03d}.json").read_text(encoding="utf-8"))
    V = fw["vocabulary"]["type_count"]
    gamma = fw["vocabulary"]["zipf_exponent"]
    rho = fw["graph"]["spectral_radius"]
    edges = fw["graph"]["edges"]
    Hw = fw["measure"]["word_entropy_nats"]

    L_: List[str] = []
    L_.append(r"\documentclass[10pt,a4paper]{article}")
    L_.append(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
    L_.append(r"\usepackage{amsmath,amssymb}")
    L_.append(r"\usepackage[margin=22mm]{geometry}")
    L_.append(r"\usepackage{hyperref}")
    L_.append(r"\hypersetup{pdftitle={Surah %d %s as a mathematical object},pdfauthor={QuranFrontier}}"
              % (surah, tex_safe(name_en)))
    L_.append(r"\allowdisplaybreaks")
    L_.append(r"\setlength{\parindent}{0pt}")
    L_.append(r"\begin{document}")
    L_.append(r"{\Large\bfseries Surah %d (%s) as a mathematical object}\\[0.5em]"
              % (surah, tex_safe(name_en)))
    L_.append(r"\hrule\vspace{1em}")

    # ---- master definition ----
    L_.append(r"\section*{The surah, as one object}")
    L_.append(r"The entire surah is the following structure:")
    L_.append(r"\[ \mathcal{S}_{%d} \;=\; "
              r"\bigl\langle\, \mathcal{A},\; "
              r"\mathbf{w},\; \boldsymbol{\ell},\; \boldsymbol{\alpha},\; "
              r"\mu,\; \mathcal{T},\; \Gamma,\; "
              r"\mathcal{R},\; \Phi,\; \kappa,\; \chi,\; \beta,\; \mathcal{M} "
              r"\,\bigr\rangle \]" % surah)
    L_.append(r"where each component is defined and computed below. "
              r"$\mathcal{A}=(a_1,\dots,a_{%d})$ is the ordered ayah tuple; every "
              r"other component is a function of it." % n)

    # ---- ayah as tuple ----
    L_.append(r"\section*{1.\ The ayah map}")
    L_.append(r"Each ayah is a pair of strings over the script:")
    L_.append(r"\[ a_i = \bigl(\tau(a_i),\, \nu(a_i)\bigr),\qquad "
              r"\tau(a_i)\in \mathcal{W}^{*}\ \text{(token sequence)},\quad "
              r"\nu(a_i)\in \Sigma_{28}^{*}\ \text{(letter sequence)} \]")
    L_.append(r"from which the three integer vectors are read off:")
    L_.append(r"\begin{align*}")
    L_.append(r"w_i &= |\tau(a_i)| & &\text{(words per ayah)} \\")
    L_.append(r"\ell_i &= |\nu(a_i)| & &\text{(letters per ayah)} \\")
    L_.append(r"\alpha_i &= \sum_{c \in \nu(a_i)} v(c) & &\text{(Abjad of the ayah)}")
    L_.append(r"\end{align*}")

    # ---- the three vectors ----
    L_.append(r"\section*{2.\ The measured vectors}")
    L_.append(r"Word-count vector (length %d):" % n)
    L_.append(r"\[ \mathbf{w} = " + vec(w) + r" \in \mathbb{Z}^{%d} \]" % n)
    L_.append(r"Letter-count vector:")
    L_.append(r"\[ \boldsymbol{\ell} = " + vec(ell, 15) + r" \in \mathbb{Z}^{%d} \]" % n)
    L_.append(r"Abjad vector (classical al-Hisab, MODEL tier):")
    L_.append(r"\[ \boldsymbol{\alpha} = " + vec(abj, 11) + r" \in \mathbb{Z}^{%d} \]" % n)

    # ---- measures ----
    L_.append(r"\section*{3.\ The measure on the ayah set}")
    L_.append(r"The surah is a weighted measure on its ayahs, and its "
              r"normalisation is a probability:")
    L_.append(r"\[ \mu = \sum_{i=1}^{%d} w_i\,\delta_{a_i},\qquad "
              r"W = \mu(\mathcal{A}) = \sum_{i=1}^{%d} w_i = %d, "
              r"\qquad p_i = \frac{w_i}{W} \]" % (n, n, W))
    L_.append(r"\[ H(p) = -\sum_{i=1}^{%d} p_i \ln p_i = %.4f\ \text{nats}, "
              r"\qquad \frac{H(p)}{\ln %d} = %.5f \]"
              % (n, Hw, n, fw["measure"]["word_entropy_normalized"]))
    L_.append(r"Letter and Abjad totals follow the same shape:")
    L_.append(r"\[ L = \sum_i \ell_i = %d, \qquad A = \sum_i \alpha_i = %d. \]"
              % (L, A))

    # ---- vocabulary ----
    L_.append(r"\section*{4.\ The vocabulary object}")
    L_.append(r"\(\mathcal{T}\) is the type multiset and its counting function:")
    L_.append(r"\[ \mathcal{T} = \biguplus_{t \in \mathcal{W}} c_t\,\langle t\rangle, "
              r"\qquad c_t = \#\{i : t \in \tau(a_i)\}, \qquad "
              r"V = |\mathrm{supp}\,\mathcal{T}| = %d \]" % V)
    L_.append(r"\[ H(\mathcal{T}) = -\sum_t \frac{c_t}{W}\ln\frac{c_t}{W} = %.4f, "
              r"\qquad \ln f_r = \alpha_0 - \gamma \ln r,\quad \gamma = %.4f \]"
              % (fw["vocabulary"]["type_entropy_nats"], gamma))

    # ---- graph ----
    L_.append(r"\section*{5.\ The lexical operator}")
    L_.append(r"\(\Gamma=(V,E,A)\) is the co-occurrence graph; \(A\) is its "
              r"weight matrix and \(\rho\) its Perron root:")
    L_.append(r"\[ A_{uv} = \#\{i : u,v \in \tau(a_i)\},\qquad "
              r"A \in \mathbb{Z}_{\ge 0}^{%d\times %d},\qquad "
              r"\rho = \lambda_{\max}(A) = %.4f \]" % (V, V, rho))
    L_.append(r"\[ \mathrm{density} = \frac{2|E|}{V(V-1)} = %.6f,\qquad |E| = %d, "
              r"\qquad \rho \le \max_u \sum_v A_{uv}\ \text{(Gershgorin)} \]"
              % (fw["graph"]["density"], edges))

    # ---- abjad functional ----
    L_.append(r"\section*{6.\ The Abjad functional}")
    L_.append(r"With the Abjad table \(v:\Sigma_{28}\to\mathbb{Z}\) and "
              r"\(n_c\) the count of letter \(c\):")
    L_.append(r"\[ \mathcal{A}_{\mathrm{abjad}}(\mathcal{S}) = "
              r"\sum_{c \in \Sigma_{28}} v(c)\, n_c = \sum_{i=1}^{%d} \alpha_i = %d \]"
              % (n, A))

    # ---- annotation maps ----
    L_.append(r"\section*{7.\ The annotation maps}")
    L_.append(r"\[ \mathcal{R}: \mathcal{W} \to \Sigma_{28}^{+}\ \text{(root)},\quad "
              r"\Phi: \mathcal{W} \to 2^{\mathcal{F}}\ \text{(semantic fields)},\quad "
              r"\kappa: \mathcal{A} \to \{0,\dots,19\}\ \text{(cluster)} \]")
    L_.append(r"Cluster multiplicity vector \(\kappa_\#\) over the 20 clusters:")
    L_.append(r"\[ \kappa_\# = " + vec(cl_vec, 20) + r" \]")
    L_.append(r"Qiraat map \(\chi:\mathcal{A}\to\mathbb{Z}_{\ge 0}\) "
              r"(documented variant readings), nonzero entries:")
    L_.append(r"\[ \chi = \bigl\{" +
              ",\\ ".join(f"a_{{{a}}}\\!\\mapsto\\!{q}" for a, q in qiraat_v) +
              r"\bigr\} \]")
    L_.append(r"Asbab map \(\beta:\mathcal{A}\to\{\text{period}\}\times\{\text{theme}\}\) "
              r"is constant in period (\textit{madinan}); the %d verses with a "
              r"documented specific occasion are" % len(asbab_specific))
    L_.append(r"\[ \beta_{\text{specific}} = \{a_i : i \in " +
              vec(asbab_specific, 20) + r"\}. \]")

    # ---- meaning ----
    L_.append(r"\section*{8.\ Meaning}")
    L_.append(r"\(\mathcal{M}\) is the translation operator on the ayah set; it is "
              r"\emph{not} derived from the numbers above:")
    L_.append(r"\[ \mathcal{M}: \mathcal{A} \to \text{(English)}, "
              r"\qquad \mathcal{S}_{%d} \mapsto "
              r"\bigl(\mathcal{M}(a_1),\dots,\mathcal{M}(a_{%d})\bigr) \]" % (surah, n))
    L_.append(r"e.g.\ \(\mathcal{M}(a_2) = \) \textit{" +
              tex_safe(build_surah_ayahs(surah)[1].meaning) + r"}.")

    # ---- master assembly ----
    L_.append(r"\section*{9.\ The whole surah in one formula}")
    L_.append(r"\begin{gather*}")
    L_.append(r"\mathcal{S}_{%d} \;=\; \Bigl\langle\; "
              r"w_i = |\tau(a_i)|,\quad \ell_i = |\nu(a_i)|,\quad "
              r"\alpha_i = \!\!\sum_{c\in\nu(a_i)}\!\! v(c); \\" % surah)
    L_.append(r"p_i = \tfrac{w_i}{W},\quad "
              r"A_{uv} = \#\{i: u,v\in\tau(a_i)\},\quad \rho(A)=%.4f,\quad "
              r"\kappa_i,\ \chi_i,\ \beta_i \;\Bigr\rangle_{i=1}^{%d}"
              % (rho, n))
    L_.append(r"\end{gather*}")
    L_.append(r"with \(W=%d\), \(L=%d\), \(A_{\mathrm{abjad}}=%d\), \(V=%d\), "
              r"\(H(p)=%.4f\) nats, \(\gamma=%.4f\)."
              % (W, L, A, V, Hw, gamma))
    L_.append(r"\end{document}")
    return "\n".join(L_) + "\n"


def main(surah: int = 2) -> None:
    chapters = {c["number"]: c for c in json.loads(
        (_ROOT / "data" / "corpus" / "chapters.json").read_text(encoding="utf-8"))}
    tex = render(surah, chapters[surah].get("name_en", ""))
    path = _OUT / f"SURAH_{surah:03d}_AS_MATH.tex"
    path.write_text(tex, encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
