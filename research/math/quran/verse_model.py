#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The surah as a formalization, verse by verse -- the model document's form,
extended to every verse.

Each verse block:

    2:j   <Arabic verse>
    Lambda = <F, psi>          psi = hand-authored (2:1-2:10) or DERIVED
    S=(W,L,A); E=(nn, c_M,c_K,c_N); G; tau; chi; lambda

psi_derived = the verse's root predicates in order (a conceptual skeleton,
labelled DERIVED -- not an interpretation).

Emits research/science/ops/artifacts/output/BAQARAH_FULL_FORMALIZATION.tex.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
_CORPUS = _ROOT / "data" / "corpus"

AUTHORED = {
    1: r"\phi\ \textsc{undefined}\ (\Omega_{\text{muqaṭṭaʿāt}})",
    2: r"\F{Book}(\mathcal{B})\land\lnot\exists d\,\F{Doubt}(d,\mathcal{B})\land\forall x{\in}\mathcal{M}[\F{Guides}(\mathcal{B},x)]",
    3: r"\forall x{\in}\mathcal{M}\Rightarrow[\F{Believes}(x,\F{Ghayb})\land\F{Establishes}(x,\F{Ṣalāh})\land\F{Spends}(x,\F{Rizq})]",
    4: r"\forall x{\in}\mathcal{M}\Rightarrow[\F{Believes}(x,\F{Qur'ān})\land\F{Believes}(x,\F{PriorScripture})\land\F{Certain}(x,\F{Ākhirah})]",
    5: r"\forall x{\in}\mathcal{M}\Rightarrow[x\in\F{Guided}(\F{Rabb})\cap\F{Successful}]",
    6: r"\forall x{\in}\mathcal{K}\Rightarrow[\F{Warned}(x)\equiv\lnot\F{Warned}(x)\Rightarrow\lnot\F{Believes}(x)]",
    7: r"\forall x{\in}\mathcal{K}\Rightarrow[\F{Sealed}(\F{Heart}(x))\land\F{Sealed}(\F{Hearing}(x))\land\F{Veiled}(\F{Sight}(x))]",
    8: r"\exists x{\in}\mathcal{N}\,[\F{Claims}(x,\F{Īmān})\land\lnot\F{Believes}_{\F{internal}}(x)]",
    9: r"\forall x{\in}\mathcal{N}\Rightarrow[\F{Attempts}(x,\F{Deceive}(\F{Allah}\cup\mathcal{M}))\land\F{Deceives}(x,\F{Self}(x))]",
    10: r"\forall x{\in}\mathcal{N}\Rightarrow[\F{Disease}(\F{Heart}(x),t_1)>\F{Disease}(\F{Heart}(x),t_0)\land\F{Punishment}(x,\F{Painful})]",
    11: r"\F{Called}(x,\lnot\F{Corrupt})\land\F{Claims}(x,\F{Reformer})\land\F{Corrupts}(x)",
    12: r"\F{Corrupts}(x)\land\lnot\F{Perceives}(x,\F{Corrupts}(x))",
    13: r"\F{Called}(x,\F{Believe})\land\F{Says}(x,\F{Mock})\land\F{Fool}(x)\land\lnot\F{Knows}(x)",
    14: r"\F{Meets}(x,\mathcal{M})\Rightarrow\F{Says}(x,\F{Believe})\ \land\ \F{Alone}(x)\Rightarrow\F{Says}(x,\F{WithYou}\land\F{Mocking})",
    15: r"\F{Mocks}(\F{Allah},x)\land\F{Extends}(x,\F{Transgression})\land\F{Wanders}(x)",
    16: r"\F{Buys}(x,\F{Error},\F{Guidance})\land\lnot\F{Profits}(x)\land\lnot\F{Guided}(x)",
    17: r"\F{Simile}(x,\F{Fire})\land\F{Takes}(\F{Allah},\F{Light}(x))\land\F{Leaves}(x,\F{Darkness})",
    18: r"\F{Deaf}(x)\land\F{Dumb}(x)\land\F{Blind}(x)\land\lnot\F{Returns}(x)",
    19: r"\F{Simile}(x,\F{Storm})\land\F{FingersInEars}(x,\F{Death})\land\F{Allah}\ \F{Encompasses}(\mathcal{K})",
    20: r"\F{Lightning}\F{NearlyTakes}(x,\F{Sight})\land\F{Walks}(x,\F{Light})\land\F{Stands}(x,\F{Dark})\land\F{Allah}\ \F{Is}(\F{AllThings},\F{Competent})",
}
FORCE = {"A": r"\F{Assertive}", "D": r"\F{Directive}", "I": r"\F{Interrogative}"}


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def main(surah: int = 2) -> None:
    rows = {r["verse"]: r for r in _load(_OUT / f"verse_matrix_{surah:03d}.json")}
    uth = _load(_OUT / f"qurancom_surah_{surah:03d}.json")["verses"]
    keys = sorted(rows, key=lambda k: int(k.split(":")[1]))

    order = defaultdict(list)
    for w in sorted(_load(_CORPUS / "word_corpus.json"),
                    key=lambda w: (str(w.get("verse_key")), int(w.get("position_in_verse", 0) or 0))):
        if int(w.get("surah_number", 0) or 0) != surah:
            continue
        r = str(w.get("root", "") or "")
        if r:
            order[str(w["verse_key"])].append(r)

    def psi_derived(vk):
        rs = order.get(vk, [])
        if not rs:
            return r"$\varnothing$"
        body = ", ".join(r"\ar{%s}" % x for x in rs[:14])
        return r"$\langle$ " + body + (r", \dots" if len(rs) > 14 else "") + r" $\rangle$"

    o = []
    o.append(r"\documentclass[9pt,a4paper]{article}")
    o.append(r"\usepackage{fontspec}")
    o.append(r"\newfontfamily\arabicfont[Script=Arabic,Path=/System/Library/Fonts/Supplemental/]{Damascus.ttc}")
    o.append(r"\usepackage{amsmath,amssymb}\usepackage{multicol}")
    o.append(r"\usepackage[margin=16mm]{geometry}\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Al-Baqarah full formalization},pdfauthor={QuranFrontier}}")
    o.append(r"\setlength{\parindent}{0pt}\setlength{\columnsep}{7mm}")
    o.append(r"\newcommand{\ar}[1]{{\arabicfont #1}}")
    o.append(r"\newcommand{\F}[1]{\mathrm{#1}}")
    o.append(r"\begin{document}")
    o.append(r"{\Large\bfseries Al-Baqarah --- full formalization}\hfill{\small $n=%d$}" % len(keys))
    o.append(r"\vspace{0.3em}\hrule\vspace{0.5em}")
    o.append(r"{\footnotesize\textbf{Operators.}\ "
             r"$S=(W,L,A)$ \emph{computed} (words $=$ tokens with $\ge1$ letter of $\Sigma_{28}$).\ "
             r"$E$ \emph{measured}: \texttt{paraphrase-multilingual-MiniLM-L12-v2}, $d{=}384$, L2; "
             r"nn $=$ nearest group centroid, $(c_M,c_K,c_N)$ its cosine.\ "
             r"$G$: $\mu^{\min}\!=\!\min(\F{Ghayb},\F{Revelation},\F{Ākhirah})$ constitutive, "
             r"$\mu^{\text{complete}}$ adds $\F{Ṣalāh},\F{Rizq}$ perfecting.\ "
             r"$\Omega=\Omega^{\F{tafwīḍ}}+\Omega^{\F{taʿwīl}}$ (iʿjāz).\ "
             r"$\Lambda=\langle F,\psi\rangle$: authored $2{:}1$--$2{:}20$; DERIVED (root predicates) thereafter.}"
             r"\par\vspace{0.5em}")
    o.append(r"\vspace{0.4em}")
    o.append(r"\begin{multicols}{2}\footnotesize")
    for k in keys:
        r = rows[k]
        j = int(k.split(":")[1])
        force = FORCE.get(r["lam_force"], r"\F{Assertive}")
        grp = r["group"]
        gtex = r"\Omega" if grp.startswith("$") else (r"\text{--}" if grp == "-" else r"\F{%s}" % grp)
        o.append(r"\noindent\textbf{%s}\;\ar{%s}\par" % (k, uth.get(k, "")))
        if j in AUTHORED:
            o.append(r"$\Lambda=\langle " + force + r",\ " + AUTHORED[j] + r"\rangle$" + r"\par")
        else:
            o.append(r"$\Lambda=\langle " + force + r",\ $ " + psi_derived(k) +
                     r" $\rangle$" + r"\,{\tiny[derived]}\par")
        o.append(r"$S=(%d,%d,%d)$; $\F{nn}=\F{%s}\,(%s,%s,%s)$; $G="
                 % (r["W"], r["L"], r["A"], r["nn"], r["cM"], r["cK"], r["cN"])
                 + gtex + r"$; $\tau=%d$,\ $\chi=%d$,\ $\lambda=%d$\par"
                 % (r["tau"], r["chi"], r["lam"]))
        o.append(r"\vspace{0.5em}")
    o.append(r"\end{multicols}")
    o.append(r"\end{document}")
    (_OUT / "BAQARAH_FULL_FORMALIZATION.tex").write_text("\n".join(o) + "\n", encoding="utf-8")
    print("wrote BAQARAH_FULL_FORMALIZATION.tex;", len(keys), "verses")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
