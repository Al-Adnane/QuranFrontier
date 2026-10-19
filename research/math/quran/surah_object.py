#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The surah as one mathematical object, layer by layer, with real content.

Same object form as the document that was accepted, but every layer is filled
with its real mathematical content (no statistics table):

  S = < A, {v_i}, mu, alpha, R, Gamma_R, Pi, Phi, kappa, chi, beta, tau, lambda >

  sign      v_i = pi(nu(a_i)),  mu = sum w_i delta_{a_i}
  Abjad     alpha_i = A.v_i
  morphology R: words->roots (Parikh images), root graph Gamma_R with rho
  syntax    Pi = POS transition operator over {N,V,P}
  semantics Phi: words->field vectors
  discourse kappa = cluster partition
  recitation chi
  occasion  beta = (period, theme partition)
  exegesis  tau = real Ibn Kathir length (Quran.com)
  intertext lambda

Emits ``research/science/ops/artifacts/output/SURAH_<n>_OBJECT.tex``. Real data throughout.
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
A = [ABJAD_VALUES[c] for c in SIGMA28]
_IDX = {c: j for j, c in enumerate(SIGMA28)}
POSMAP = {"noun": 0, "verb": 1, "particle": 2}
POSN = ["N", "V", "P"]


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def parikh(text: str) -> List[int]:
    v = [0] * 28
    for c in normalize_to_alphabet(text):
        v[_IDX[c]] += 1
    return v


def vec(vals, per=14) -> str:
    chunks = [", ".join(str(x) for x in vals[i:i + per])
              for i in range(0, len(vals), per)]
    return "\\begin{gathered}\\bigl(" + ",\\\\\n".join(chunks) + "\\bigr)\\end{gathered}"


def gather(surah: int):
    qc = _load(_OUT / f"qurancom_surah_{surah:03d}.json")
    verses = qc["verses"]; tafsir = qc["tafsir"]
    keys = sorted(verses, key=lambda k: int(k.split(":")[1]))

    v = [parikh(verses[k]) for k in keys]
    w = [len(verses[k].split()) for k in keys]
    l = [sum(x) for x in v]
    alpha = [sum(A[j] * x[j] for j in range(28)) for x in v]
    tau = [(tafsir.get(k) or {}).get("chars", 0) for k in keys]
    v2h = _load(_ROOT / "data" / "quran" / "data" / "verse_to_hadith_index.json")["verse_to_hadith"]
    lam = [(len(v2h[k]) if k in v2h and isinstance(v2h[k], list) else 0) for k in keys]
    qir = _load(_CORPUS / "qiraat_variants_selected.json").get("variants") or {}
    chi = [len((qir.get(k) or {}).get("variants") or {}) for k in keys]

    # per-word morphology/semantics -> verse-level
    roots = defaultdict(set); fieldsets = defaultdict(set)
    pos_seq = defaultdict(list)
    for x in _load(_CORPUS / "word_corpus.json"):
        if int(x.get("surah_number", 0) or 0) != surah:
            continue
        vk = str(x.get("verse_key", ""))
        r = str(x.get("root", "") or "")
        if r:
            roots[vk].add(r)
        cls = POSMAP.get(str(x.get("word_class", "") or ""))
        if cls is not None:
            pos_seq[vk].append(cls)
        for f in (x.get("semantic_fields") or []):
            if isinstance(f, dict) and f.get("field"):
                fieldsets[vk].add(str(f["field"]))

    # POS transition operator (3x3, row-stochastic) over the whole surah
    C = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    for vk in keys:
        s = pos_seq.get(vk, [])
        for a_, b_ in zip(s, s[1:]):
            C[a_][b_] += 1
    Pi = [[(C[i][j] / sum(C[i])) if sum(C[i]) else 0.0 for j in range(3)] for i in range(3)]

    cl = _load(_CORPUS / "integrations" / "verse_clusters.json").get("verse_cluster_assignments") or {}
    kappa = [int(cl.get(k)) if k in cl else -1 for k in keys]
    asb = _load(_CORPUS / "asbab_corpus.json").get("entries") or {}
    themes = sorted({(asb.get(k) or {}).get("theme", "") for k in keys})
    th_id = {t: i for i, t in enumerate(themes)}
    beta = [th_id[(asb.get(k) or {}).get("theme", "")] for k in keys]

    fields = sorted({f for s in fieldsets.values() for f in s})
    fid = {f: i for i, f in enumerate(fields)}
    phi = [[fid[f] for f in sorted(fieldsets.get(k, []))] for k in keys]

    # root Parikh images (real content of the morphology layer)
    rootvec = {}
    for k in keys:
        rootvec[k] = sorted({tuple(parikh(r)) for r in roots.get(k, ())})

    fw = _load(_OUT / f"surah_{surah:03d}.json")
    return dict(keys=keys, v=v, w=w, l=l, alpha=alpha, tau=tau, lam=lam, chi=chi,
                Pi=Pi, kappa=kappa, beta=beta, phi=phi, rootvec=rootvec,
                nfields=len(fields), nthemes=len(themes),
                rho=fw["graph"]["spectral_radius"], V=fw["vocabulary"]["type_count"],
                gamma=fw["vocabulary"]["zipf_exponent"])


def build(surah: int) -> str:
    d = gather(surah)
    n = len(d["keys"])
    W, L, Ab = sum(d["w"]), sum(d["l"]), sum(d["alpha"])

    o: List[str] = []
    o.append(r"\documentclass[10pt,a4paper]{article}")
    o.append(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
    o.append(r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage[margin=19mm]{geometry}")
    o.append(r"\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Surah %d object},pdfauthor={QuranFrontier}}" % surah)
    o.append(r"\allowdisplaybreaks\setlength{\parindent}{0pt}\setlength{\tabcolsep}{4pt}")
    o.append(r"\begin{document}")
    o.append(r"{\Large\bfseries $\mathcal{S}_{%d}$}\vspace{0.4em}\hrule\vspace{0.7em}" % surah)

    # the object
    o.append(r"\[ \boxed{\;\mathcal{S}_{%d}=\Bigl\langle\ A,\ \{\mathbf{v}_i\}_{i=1}^{%d},\ "
             r"\mu,\ \{\alpha_i\},\ \mathcal{R},\ \Gamma,\ \Pi,\ \Phi,\ \kappa,\ \chi,\ "
             r"\beta,\ \tau,\ \lambda\ \Bigr\rangle\;} \]" % (surah, n))
    o.append(r"\[ A=%s \]" % vec(A))

    # sign
    o.append(r"\noindent$\mathbf{1.}$\;\textbf{sign.}\ "
             r"$\mathbf{v}_i=\pi(\nu(a_i))\in\mathbb{N}^{28},\quad "
             r"\mu=\sum_{i=1}^{%d} w_i\,\delta_{a_i},\quad W=%d,\quad L=%d$" % (n, W, L))
    o.append(r"\[ \mathbf{w}=%s \]" % vec(d["w"], 18))
    o.append(r"\[ \boldsymbol{\ell}=%s \]" % vec(d["l"], 16))

    # Abjad
    o.append(r"\noindent$\mathbf{2.}$\;\textbf{Abjad.}\ "
             r"$\alpha_i=A\!\cdot\!\mathbf{v}_i,\quad \sum_i\alpha_i=%d$" % Ab)
    o.append(r"\[ \boldsymbol{\alpha}=%s \]" % vec(d["alpha"], 12))

    # morphology
    o.append(r"\noindent$\mathbf{3.}$\;\textbf{morphology.}\ "
             r"$\mathcal{R}:\mathcal{W}\to\Sigma_{28}^{+},\qquad "
             r"R_i=\{\pi(\mathcal{R}(u)):u\in\tau(a_i)\}\subset\mathbb{N}^{28}$")
    rv = d["rootvec"][d["keys"][1]]
    o.append(r"\[ R_{2}=%s \]" % vec([x for t in rv[:6] for x in t], 14))
    o.append(r"\[ \Gamma=(V,E),\ \ A_{\mathcal{R}}=(\#\{i:u,v\in\tau(a_i)\}),\ \ "
             r"\rho(A_{\mathcal{R}})=%.4f,\ \ V=%d \]" % (d["rho"], d["V"]))

    # syntax
    o.append(r"\noindent$\mathbf{4.}$\;\textbf{syntax.}\ "
             r"$\Pi=(\Pi_{kl})$ the part-of-speech transition operator over "
             r"$\{N,V,P\}$, row-stochastic:")
    o.append(r"\[ \Pi=\begin{pmatrix} %s \end{pmatrix} \]"
             % r" \\ ".join(" & ".join(f"{x:.3f}" for x in row) for row in d["Pi"]))

    # semantics
    o.append(r"\noindent$\mathbf{5.}$\;\textbf{semantics.}\ "
             r"$\Phi:\mathcal{W}\to 2^{\mathcal{F}},\ \ \mathcal{F}=\{\varphi_0,\dots,\varphi_{%d}\},"
             r"\qquad \Phi_i\subseteq[%d]$" % (d["nfields"] - 1, d["nfields"]))
    o.append(r"\[ \Phi_{1}=%s,\quad \Phi_{2}=%s \]"
             % (_set(d["phi"][0]), _set(d["phi"][1])))

    # discourse
    o.append(r"\noindent$\mathbf{6.}$\;\textbf{discourse.}\ "
             r"$\kappa:\mathcal{A}\to\{0,\dots,19\},\qquad \kappa_{\#}=(n_0,\dots,n_{19})$")
    o.append(r"\[ \kappa_{\#}=%s \]" % vec([d["kappa"].count(k) for k in range(20)], 20))

    # recitation
    o.append(r"\noindent$\mathbf{7.}$\;\textbf{recitation.}\ "
             r"$\chi:\mathcal{A}\to\mathbb{Z}_{\ge0},\quad \sum_i\chi_i=%d,\quad "
             r"\#\{i:\chi_i>0\}=%d$" % (sum(d["chi"]), sum(1 for x in d["chi"] if x)))
    o.append(r"\[ \boldsymbol{\chi}=%s \]" % vec(d["chi"], 22))

    # occasion
    o.append(r"\noindent$\mathbf{8.}$\;\textbf{occasion.}\ "
             r"$\beta:\mathcal{A}\to[%d]$" % d["nthemes"])
    o.append(r"\[ \beta_{\#}=%s \]"
             % vec([d["beta"].count(k) for k in range(d["nthemes"])], 8))
    o.append(r"\noindent")

    # exegesis
    o.append(r"\noindent$\mathbf{9.}$\;\textbf{exegesis.}\ "
             r"$\tau:\mathcal{A}\to\mathbb{Z}_{\ge0}$\ (Ibn Kathir, Quran.com), "
             r"$\ \sum_i\tau_i=%d$" % sum(d["tau"]))
    o.append(r"\[ \boldsymbol{\tau}=%s \]" % vec(d["tau"], 10))

    # intertext
    o.append(r"\noindent$\mathbf{10.}$\;\textbf{intertext.}\ "
             r"$\lambda:\mathcal{A}\to\mathbb{Z}_{\ge0},\qquad \sum_i\lambda_i=%d$" % sum(d["lam"]))
    o.append(r"\[ \boldsymbol{\lambda}=%s \]" % vec(d["lam"], 22))

    # master
    o.append(r"\vspace{0.3em}\hrule\vspace{0.3em}")
    o.append(r"\[ \mathcal{S}_{%d}=\Bigl(\mathcal{R},\Pi,\Phi,\kappa,\chi,\beta,\tau,\lambda\Bigr)"
             r"\circ\Bigl(\{w_i\},\{\ell_i\},A\!\cdot\!\mathbf{v}_i,\ "
             r"\pi(\nu(a_i))\cdot\Gamma\Bigr),\qquad \gamma=%.4f \]" % (surah, d["gamma"]))
    o.append(r"\end{document}")
    return "\n".join(o) + "\n"


def _set(ids):
    return (r"\{" + ",".join(str(x) for x in ids) + r"\}") if ids else r"\varnothing"


def main(surah: int = 2) -> None:
    p = _OUT / f"SURAH_{surah:03d}_OBJECT.tex"
    p.write_text(build(surah), encoding="utf-8")
    print(f"wrote {p}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
