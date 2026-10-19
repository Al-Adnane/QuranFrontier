#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The surah as FORMULAS (no tables).

Every layer is written as a closed-form mathematical expression:

  * the alphabet as a basis of R^28 with the Abjad functional A;
  * the verse as an element of the free monoid Sigma_28*, its Parikh image
    pi(nu(a_i)) in N^28, and the homomorphisms (length, Abjad) applied to it;
  * the surah as a formal sum and as generating functions (polynomials);
  * the functionals (W, L, A, entropy, moments, Zipf, spectral radius) as
    formulas with the surah's constants substituted;
  * the understanding operator U as a closed form.

Emits ``research/science/ops/artifacts/output/SURAH_<n>_FORMULAS.tex``. Values are real (Quran.com text +
tafsir; repository morphology/qiraat/asbab/clusters/links).
"""

from __future__ import annotations

import json
import math
import statistics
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
A_VEC = [ABJAD_VALUES[c] for c in SIGMA28]
_IDX = {c: j for j, c in enumerate(SIGMA28)}


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def _parikh(text: str) -> List[int]:
    v = [0] * 28
    for c in normalize_to_alphabet(text):
        v[_IDX[c]] += 1
    return v


def data(surah: int):
    qc = _load(_OUT / f"qurancom_surah_{surah:03d}.json")
    verses = qc["verses"]
    tafsir = qc["tafsir"]
    keys = sorted(verses, key=lambda k: int(k.split(":")[1]))

    w = []; l = []; a = []; tau = []
    for vk in keys:
        v = _parikh(verses[vk])
        w.append(len(verses[vk].split()))
        l.append(sum(v))
        a.append(sum(A_VEC[j] * v[j] for j in range(28)))
        tau.append((tafsir.get(vk) or {}).get("chars", 0))

    v2h = _load(_ROOT / "data" / "quran" / "data" / "verse_to_hadith_index.json")["verse_to_hadith"]
    lam = [(len(v2h[k]) if k in v2h and isinstance(v2h[k], list) else 0) for k in keys]
    qiraat = (_load(_CORPUS / "qiraat_variants_selected.json").get("variants") or {})
    chi = [len((qiraat.get(k) or {}).get("variants") or {}) for k in keys]
    fld = defaultdict(int)
    for x in _load(_CORPUS / "word_corpus.json"):
        if int(x.get("surah_number", 0) or 0) != surah:
            continue
        vk = str(x.get("verse_key", ""))
        if x.get("semantic_fields"):
            fld[vk] = max(fld[vk], len({f["field"] for f in x["semantic_fields"]
                                        if isinstance(f, dict) and f.get("field")}))
    return dict(keys=keys, w=w, l=l, a=a, tau=tau, lam=lam, chi=chi, fld=fld, qc=qc)


def poly(counts: List[int], var="x") -> str:
    c = Counter(counts)
    terms = []
    for k in sorted(c):
        n = c[k]
        coef = "" if n == 1 else str(n)
        terms.append(f"{coef}{var}^{{{k}}}")
    return " + ".join(terms)


def build(surah: int) -> str:
    d = data(surah)
    w, l, a, tau, lam, chi = d["w"], d["l"], d["a"], d["tau"], d["lam"], d["chi"]
    n = len(w)
    W, L, A = sum(w), sum(l), sum(a)

    # moments & invariants
    mw = statistics.fmean(w); sw = statistics.pstdev(w)
    ml = statistics.fmean(l); sl = statistics.pstdev(l)
    Hw = -sum((c / n) * math.log(c / n) for c in Counter(w).values())
    fw = _load(_OUT / f"surah_{surah:03d}.json")
    rho = fw["graph"]["spectral_radius"]; V = fw["vocabulary"]["type_count"]
    gamma = fw["vocabulary"]["zipf_exponent"]

    # understanding operator features
    feats = {"w": w, "l": l, "a": a, "t": [math.log1p(x) for x in tau], "h": lam}
    z = {}
    for k, vals in feats.items():
        mu = statistics.fmean(vals); sd = statistics.pstdev(vals) or 1.0
        z[k] = [(v - mu) / sd for v in vals]
    U = [sum(z[k][i] for k in feats) / len(feats) for i in range(n)]
    Umax_i = max(range(n), key=lambda i: U[i])

    o: List[str] = []
    o.append(r"\documentclass[10pt,a4paper]{article}")
    o.append(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
    o.append(r"\usepackage{amsmath,amssymb}\usepackage[margin=20mm]{geometry}")
    o.append(r"\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Surah %d formulas},pdfauthor={QuranFrontier}}" % surah)
    o.append(r"\allowdisplaybreaks\setlength{\parindent}{0pt}")
    o.append(r"\newcommand{\pa}{\pi}")
    o.append(r"\begin{document}")
    o.append(r"{\Large\bfseries $\mathcal{S}_{%d}$: formulas}\vspace{0.4em}\hrule\vspace{0.7em}" % surah)

    # (1) alphabet algebra
    o.append(r"\textbf{(1) Alphabet as an algebra.}\par")
    o.append(r"\[ \Sigma_{28}=\{c_0,\dots,c_{27}\}\subset \mathbb{R}^{28},\qquad "
             r"c_j=e_j\ \text{(basis)},\qquad "
             r"A=\sum_{j=0}^{27} v(c_j)\,e_j^{\!\top}=%s \]" % _vec(A_VEC))

    # (2) verse: free monoid, Parikh, homomorphisms
    o.append(r"\textbf{(2) Verse as a monoid element and its images.}\par")
    o.append(r"\[ \nu(a_i)\in\Sigma_{28}^{*},\qquad "
             r"\pa:\Sigma_{28}^{*}\to\mathbb{N}^{28},\quad \pa(w)=\sum_{k} e_{w_k},\qquad "
             r"\mathbf{v}_i=\pa(\nu(a_i)) \]")
    o.append(r"\[ |\,\cdot\,|:\Sigma_{28}^{*}\to\mathbb{N},\quad "
             r"\ell_i=|\nu(a_i)|=\mathbf{1}\!\cdot\!\mathbf{v}_i,\qquad\qquad "
             r"v^{*}:\Sigma_{28}^{*}\to\mathbb{Z},\quad "
             r"v^{*}(w)=\sum_{k} v(w_k),\quad \alpha_i=A\,\mathbf{v}_i \]")
    o.append(r"\[ \mathbf{v}_{%d}=%s\ \Rightarrow\ "
             r"\ell_{%d}=%d,\ \alpha_{%d}=%d;\qquad "
             r"\mathbf{v}_{255}=%s\ \Rightarrow\ \alpha_{255}=%d \]"
             % (2, _vec(_parikh(data(surah)["qc"]["verses"]["2:2"])),
                2, l[1], 2, a[1],
                _vec(_parikh(data(surah)["qc"]["verses"]["2:255"])), a[254]))

    # (3) the surah as a formal sum + generating functions
    o.append(r"\textbf{(3) The surah as a formal sum and generating functions.}\par")
    o.append(r"\[ \mathcal{S}_{%d}=\sum_{i=1}^{%d}\nu(a_i)\in\mathbb{Z}\,\Sigma_{28}^{*}, "
             r"\qquad \pa(\mathcal{S}_{%d})=\sum_{i=1}^{%d}\mathbf{v}_i \]" % (surah, n, surah, n))
    o.append(r"\[ P_W(x)=\sum_{i=1}^{%d}x^{w_i}=%s \]" % (n, poly(w)))
    o.append(r"\[ P_L(x)=\sum_{i=1}^{%d}x^{\ell_i}=%s \]" % (n, poly(l)))

    # (4) functionals as formulas
    o.append(r"\textbf{(4) Functionals.}\par")
    o.append(r"\[ W=P_W'(1)=%d,\qquad L=P_L'(1)=%d,\qquad A=\sum_i\alpha_i=%d \]" % (W, L, A))
    o.append(r"\[ \mathbb{E}[w]=\frac{W}{%d}=%.4f,\qquad "
             r"\mathrm{Var}[w]=\frac{1}{%d}\sum_i(w_i-\mathbb{E}w)^2=%.4f \]" % (n, mw, n, sw ** 2))
    o.append(r"\[ \mathbb{E}[\ell]=%.4f,\qquad \mathrm{Var}[\ell]=%.4f \]" % (ml, sl ** 2))
    o.append(r"\[ H(w)=-\sum_{k}\frac{n_k}{%d}\ln\frac{n_k}{%d}=%.4f\ \text{nats},\qquad "
             r"\frac{H(w)}{\ln %d}=%.5f \]" % (n, n, Hw, n, Hw / math.log(n)))
    o.append(r"\[ \ln f_r=\ln\alpha_0-\gamma\ln r,\quad \gamma=%.4f,\qquad "
             r"V=%d,\qquad \rho(A)=\lim_{k\to\infty}\lVert A^{k}\mathbf{1}\rVert_2^{1/k}=%.4f \]"
             % (gamma, V, rho))

    # (5) understanding operator
    o.append(r"\textbf{(5) Understanding operator (composed).}\par")
    o.append(r"\[ U_i=\frac1K\sum_{k\in\mathcal{K}} z_i^{(k)},\qquad "
             r"z_i^{(k)}=\frac{f_i^{(k)}-\mu_k}{\sigma_k},\qquad "
             r"\mathcal{K}=\{\,w,\ \ell,\ \alpha,\ \ln(1{+}\tau),\ \lambda\,\},\ K=5 \]")
    o.append(r"\[ U_{%d}=\max_i U_i=%.4f\quad(\text{verse } %d) \]" % (Umax_i + 1, U[Umax_i], Umax_i + 1))

    # (6) the layer operators
    o.append(r"\textbf{(6) The ten layers as operators.}\par")
    o.append(r"\begin{gather*}"
             r"L_1=\mathbf{1}\!\circ\!\pi,\quad L_2=A\!\circ\!\pi,\quad "
             r"L_3=\{\mathcal{R},\sigma\},\quad L_4=\sigma,\quad L_5=|\Phi|,\\"
             r"L_6=\kappa,\quad L_7=\chi,\quad L_8=(1,\theta),\quad "
             r"L_9=\tau,\ \tau_i=|\text{tafsir}_i|,\quad L_{10}=\lambda"
             r"\end{gather*}")
    o.append(r"\[ \mathcal{S}_{%d}\ \xrightarrow{\ (L_1,\dots,L_{10})\ }\ "
             r"\bigl(\mathbf{w},\boldsymbol{\ell},\boldsymbol{\alpha},R,\sigma,\Phi,\kappa,"
             r"\boldsymbol{\chi},\beta,\boldsymbol{\tau},\boldsymbol{\lambda}\bigr) \]" % surah)
    o.append(r"\end{document}")
    return "\n".join(o) + "\n"


def _vec(vals, per=7):
    chunks = [", ".join(str(x) for x in vals[i:i + per])
              for i in range(0, len(vals), per)]
    return "\\begin{gathered}\\bigl(" + ",\\\\\n".join(chunks) + "\\bigr)\\end{gathered}"


def poly(counts: List[int], var="x", per=6) -> str:
    c = Counter(counts)
    terms = []
    for k in sorted(c):
        n = c[k]
        coef = "" if n == 1 else str(n)
        terms.append(f"{coef}{var}^{{{k}}}")
    chunks = [" + ".join(terms[i:i + per]) for i in range(0, len(terms), per)]
    return "\\begin{gathered}" + "\\\\\n+ ".join(chunks) + "\\end{gathered}"


def main(surah: int = 2) -> None:
    p = _OUT / f"SURAH_{surah:03d}_FORMULAS.tex"
    p.write_text(build(surah), encoding="utf-8")
    print(f"wrote {p}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
