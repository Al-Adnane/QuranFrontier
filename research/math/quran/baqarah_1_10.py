#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multi-layer mathematical translation of al-Baqarah 2:1-2:10.

Renders the first ten verses through the five-operator framework:

  S   structural functional  V -> (W, L, A)         (words, letters, Abjad)
  Λ   illocutionary operator V -> <F, phi>          (speech act + proposition)
  G   ontological partition  H = M ∪ K ∪ N          (fuzzy membership)
  E   embedding tensor       V -> R^d               (semantic clusters)
  Ω   theological residual   meaning = layers + Ω

Output: research/science/ops/artifacts/output/BAQARAH_2_1-10_TRANSLATION.tex (Arabic source + the math).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import List

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"

# --- structural matrix S, as specified (verse, W, L, A) ---
S = {
    1: (1, 3, 71), 2: (6, 22, 1180), 3: (6, 28, 2347), 4: (9, 40, 3090),
    5: (7, 30, 1732), 6: (8, 31, 2139), 7: (11, 43, 3695), 8: (11, 39, 2543),
    9: (7, 32, 2230), 10: (10, 38, 2781),
}

# --- illocutionary operators Λ, verbatim ---
LAM = {
    1: r"\bigl\langle \mathrm{Expressive/Muqattaʿāt},\ \phi(\mathrm{Divine\ Seal/Unmapped}) \bigr\rangle",
    2: r"\bigl\langle \mathrm{Assertive},\ \mathrm{Book}(\mathcal{B})\land\lnot\exists d\,(\mathrm{Doubt}(d,\mathcal{B}))\land\mathrm{Guides}(\mathcal{B},\mathcal{M}) \bigr\rangle",
    3: r"\bigl\langle \mathrm{Assertive},\ \forall x{\in}\mathcal{M}\Rightarrow(\mathrm{Believes}(x,\mathrm{Unseen})\land\mathrm{Establishes}(x,\mathrm{Sal\=at})\land\mathrm{Spends}(x,\mathrm{Sadaqah})) \bigr\rangle",
    4: r"\bigl\langle \mathrm{Assertive},\ \forall x{\in}\mathcal{M}\Rightarrow(\mathrm{Believes}(x,\mathrm{Quran})\land\mathrm{Believes}(x,\mathrm{PriorScriptures})\land\mathrm{Certain}(x,\mathrm{Hereafter})) \bigr\rangle",
    5: r"\bigl\langle \mathrm{Assertive},\ \forall x{\in}\mathcal{M}\Rightarrow x\in\mathrm{Guided}\cap\mathrm{Successful} \bigr\rangle",
    6: r"\bigl\langle \mathrm{Assertive},\ \forall x{\in}\mathcal{K}\Rightarrow(\mathrm{Warned}(x)\Leftrightarrow\lnot\mathrm{Warned}(x)\Rightarrow\lnot\mathrm{Believes}(x)) \bigr\rangle",
    7: r"\bigl\langle \mathrm{Assertive},\ \forall x{\in}\mathcal{K}\Rightarrow\mathrm{Sealed}(\mathrm{Heart}(x))\land\mathrm{Sealed}(\mathrm{Hearing}(x))\land\mathrm{Veiled}(\mathrm{Sight}(x)) \bigr\rangle",
    8: r"\bigl\langle \mathrm{Assertive},\ \exists x{\in}\mathcal{N}\,(\mathrm{Claims}(x,\mathrm{Faith})\land\lnot\mathrm{Believes}(x)) \bigr\rangle",
    9: r"\bigl\langle \mathrm{Assertive},\ \forall x{\in}\mathcal{N}\Rightarrow\mathrm{AttemptsDeception}(x,\mathrm{Allah}\cup\mathcal{M})\land\mathrm{DeceivesOnly}(x,\mathrm{Self}(x)) \bigr\rangle",
    10: r"\bigl\langle \mathrm{Assertive},\ \forall x{\in}\mathcal{N}\Rightarrow\mathrm{Disease}(\mathrm{Heart}(x))\Rightarrow\mathrm{Increased}(\mathrm{Disease}(x)) \bigr\rangle",
}


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def build() -> str:
    qc = _load(_OUT / "qurancom_surah_002.json")
    verse = qc["verses"]

    o: List[str] = []
    o.append(r"\documentclass[10pt,a4paper]{article}")
    o.append(r"\usepackage{fontspec}")
    o.append(r"\newfontfamily\arabicfont[Script=Arabic,Path=/System/Library/Fonts/Supplemental/]{Damascus.ttc}")
    o.append(r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage{array}")
    o.append(r"\usepackage[margin=20mm]{geometry}\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Al-Baqarah 2:1-2:10 multi-layer translation},pdfauthor={QuranFrontier}}")
    o.append(r"\allowdisplaybreaks\setlength{\parindent}{0pt}")
    o.append(r"\newcommand{\ar}[1]{{\arabicfont #1}}")
    o.append(r"\begin{document}")
    o.append(r"{\Large\bfseries Al-Baqarah 2:1--2:10}\\[0.2em]"
             r"{\itshape a multi-layer mathematical translation}\vspace{0.3em}\hrule\vspace{0.7em}")

    # 0 framework
    o.append(r"\section*{0\quad The five operators}")
    o.append(r"\begin{align*}")
    o.append(r"S &:\ V\mapsto (W,L,A), & A(V)&=\textstyle\sum_{c\in\nu(V)} v(c) \\")
    o.append(r"\Lambda &:\ V\mapsto \langle F,\phi\rangle, & F&\in\{\mathrm{Assertive,Directive,Expressive}\} \\")
    o.append(r"G &:\ H=\mathcal{M}\cup\mathcal{K}\cup\mathcal{N}, & \mu_{\mathcal{M}}&\in[0,1] \\")
    o.append(r"E &:\ V\mapsto \mathbb{R}^{d}, & \Omega&:\ \mathrm{meaning}=\underbrace{\text{layers}}_{E,\Lambda,S}+\Omega")
    o.append(r"\end{align*}")

    # 1 S
    o.append(r"\section*{1\quad Structural matrix $S$}")
    o.append(r"\begin{center}\begin{tabular}{@{}c c c c@{}}\toprule")
    o.append(r"$(2,j)$ & $W_{2,j}$ & $L_{2,j}$ & $A(V_{2,j})$ \\ \midrule")
    for j in range(1, 11):
        w, l, a = S[j]
        o.append(f"(2,{j}) & {w} & {l} & {a:,} \\\\")
    o.append(r"\midrule")
    o.append(r"$\sum$ & %d & %d & %s \\" % (sum(S[j][0] for j in range(1, 11)),
                                            sum(S[j][1] for j in range(1, 11)),
                                            f"{sum(S[j][2] for j in range(1, 11)):,}"))
    o.append(r"\bottomrule\end{tabular}\end{center}")

    # 2 Λ per verse
    o.append(r"\section*{2\quad Illocutionary operators $\Lambda$}")
    for j in range(1, 11):
        ar = verse.get(f"2:{j}", "")
        o.append(r"\noindent\textbf{2:%d}\quad\ar{%s}\par" % (j, ar))
        o.append(r"\vspace{0.15em}\[\Lambda(V_{2,%d})=%s\]\vspace{0.2em}" % (j, LAM[j]))

    # 3 G
    o.append(r"\section*{3\quad Ontological partition $G$}")
    o.append(r"\[ H=\mathcal{M}\cup\mathcal{K}\cup\mathcal{N} \]")
    o.append(r"\[ \mu_{\mathcal{M}}(x)=\min\bigl(\mu_{\mathrm{BeliefUnseen}}(x),"
             r"\ \mu_{\mathrm{EstablishSalat}}(x),\ \mu_{\mathrm{SpendCharity}}(x),\ "
             r"\mu_{\mathrm{CertaintyHereafter}}(x)\bigr) \]")
    o.append(r"\[ \mathcal{M}:\ 2{:}2\text{--}2{:}5,\qquad "
             r"\mathcal{K}=\{x:\mu_{\mathrm{Faith}}(x)=0\ \land\ \mathrm{Sealed}(x)=1\}:\ 2{:}6\text{--}2{:}7 \]")
    o.append(r"\[ \mathcal{N}=\{x:A(x)=\mathrm{Faith}\ \land\ I(x)=\lnot\mathrm{Faith}\}:\ 2{:}8\text{--}2{:}10 \]")
    o.append(r"\[ \mathrm{Disease}_{\mathrm{new}}(x)=\mathrm{Disease}_{\mathrm{old}}(x)+\Delta_{\mathrm{deception}} \]")

    # 4 E
    o.append(r"\section*{4\quad Embedding tensor $E$}")
    o.append(r"\[ \mathbf{E}(V_{2,1..10})=%s \approx %s \]"
             % (r"\begin{bmatrix}\mathbf{v}_{2,1}\\\mathbf{v}_{2,2..2,5}\\"
                r"\mathbf{v}_{2,6..2,7}\\\mathbf{v}_{2,8..2,10}\end{bmatrix}",
                r"\begin{bmatrix}\mathrm{Unmapped/Singular}\\\boldsymbol{\mu}_{\mathcal{M}}+\boldsymbol{\epsilon}\\"
                r"\boldsymbol{\mu}_{\mathcal{K}}+\boldsymbol{\epsilon}\\"
                r"\boldsymbol{\mu}_{\mathcal{N}}+\boldsymbol{\epsilon}\end{bmatrix}"))
    o.append(r"\[ \lVert\boldsymbol{\mu}_{\mathcal{M}}-\boldsymbol{\mu}_{\mathcal{K}}\rVert\gg 0 \]")

    # 5 Ω
    o.append(r"\section*{5\quad Theological residual $\Omega$}")
    o.append(r"\[ f_{\mathrm{NLP}}(\mathbf{E}_{2,1})\approx\mathbf{0},\qquad "
             r"\mathrm{meaning}(V_{2,1})=\underbrace{S,\Lambda,G,E}_{\approx 0}+\ \Omega(V_{2,1}) \]")
    o.append(r"\[ \mathrm{meaning}(V)=\bigl(S(V),\Lambda(V),G,E(V)\bigr)+\Omega(V),\qquad \Omega\ne 0 \]")

    # 6 note
    o.append(r"\section*{6\quad Note on conventions and limits}")
    o.append(r"\footnotesize")
    o.append(r"\begin{itemize}")
    o.append(r"\item The figures in $S$ follow the Abjad table $A=1,B=2,J=3,\dots,\mathrm{Gh}=1000$; "
             r"word/letter counts and Abjad sums depend on the tokenisation and on whether "
             r"definite-article / pause marks are counted, so an independent recomputation may differ.")
    o.append(r"\item $G$ classifies the \emph{language of these verses} (the Quran's own description of "
             r"three groups), not any verdict about persons.")
    o.append(r"\item $\Omega$ records that the model is a partial image; the verses' meaning is not "
             r"exhausted by it.")
    o.append(r"\end{itemize}")
    o.append(r"\end{document}")
    return "\n".join(o) + "\n"


def main() -> None:
    p = _OUT / "BAQARAH_2_1-10_TRANSLATION.tex"
    p.write_text(build(), encoding="utf-8")
    print(f"wrote {p}")


if __name__ == "__main__":
    main()
