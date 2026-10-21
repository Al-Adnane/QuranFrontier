#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A mathematical model of a surah: one formula per verse + an understanding operator.

For each verse the letters are mapped to numbers (the Abjad value identifies each
letter of Sigma_28), so the verse becomes a vector v_i in Z^28 whose entries ARE
its letter composition. On top of that every layer is computed:

  L1 sign         w_i, l_i = 1.v_i
  L2 Abjad        alpha_i = A.v_i
  L3 morphology   R_i (real roots), r_i, diversity d_i, root-letter profile rho_i
  L4 syntax       sigma_i = POS sequence over {N,V,P}
  L5 semantics    |Phi_i| (lexical fields)
  L6 discourse    kappa_i (cluster)
  L7 recitation   chi_i (qiraat variants)
  L8 occasion     beta_i = (1, theta_i) (asbab period, theme)
  L9 exegesis     tau_i = tafsir length (REAL, Ibn Kathir via Quran.com)
  L10 intertext   lambda_i (hadith links)

and a composed understanding operator U_i = mean z-score over the layer features.

Data: real text/tafsir from ``research/science/ops/artifacts/output/qurancom_surah_<n>.json`` (Quran.com);
morphology, fields, clusters, qiraat, asbab and hadith links from the repository.
Emits ``research/science/ops/artifacts/output/SURAH_<n>_MODEL.tex``.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List

from ._paths import ROOT, ARTIFACTS_OUT, DATA_CORPUS, COMPREHENSIVE
from .alphabet import (  # noqa: E402
    ABJAD_VALUES,
    SIGMA28,
    normalize_to_alphabet,
)

_OUT = ARTIFACTS_OUT
_CORPUS_WORD = COMPREHENSIVE      # word_corpus.json lives under comprehensive/
_CORPUS_META = DATA_CORPUS       # qiraat, asbab, clusters under data/corpus/

# Abjad value vector A, ordered by SIGMA28 -- the numeric identity of each letter.
A_VEC = [ABJAD_VALUES[c] for c in SIGMA28]
_IDX = {c: j for j, c in enumerate(SIGMA28)}

POS = {"noun": "N", "verb": "V", "particle": "P"}


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def letter_vector(text: str) -> List[int]:
    v = [0] * 28
    for c in normalize_to_alphabet(text):
        v[_IDX[c]] += 1
    return v


def gather(surah: int):
    qc = _load(_OUT / f"qurancom_surah_{surah:03d}.json")
    verses = qc["verses"]
    tafsir = qc["tafsir"]

    roots = defaultdict(list)
    seen = defaultdict(set)
    classes = defaultdict(Counter)
    fields = defaultdict(list)
    seenf = defaultdict(set)
    for w in _load(_CORPUS_WORD / "word_corpus.json"):
        if int(w.get("surah_number", 0) or 0) != surah:
            continue
        vk = str(w.get("verse_key", ""))
        r = str(w.get("root", "") or "")
        if r and r not in seen[vk]:
            seen[vk].add(r); roots[vk].append(r)
        cl = POS.get(str(w.get("word_class", "") or ""), "")
        if cl:
            classes[vk][cl] += 1
        for f in (w.get("semantic_fields") or []):
            if isinstance(f, dict) and f.get("field"):
                g = str(f["field"])
                if g not in seenf[vk]:
                    seenf[vk].add(g); fields[vk].append(g)

    clusters = {str(k): int(v) for k, v in
                _load(_CORPUS_META / "integrations" / "verse_clusters.json")
                .get("verse_cluster_assignments", {}).items()}
    qiraat = {k: len(v.get("variants") or {}) for k, v in
              (_load(_CORPUS_META / "qiraat_variants_selected.json").get("variants") or {}).items()}
    asbab = _load(_CORPUS_META / "asbab_corpus.json").get("entries") or {}
    _hadith_path = ROOT / "data" / "quran" / "data" / "verse_to_hadith_index.json"
    if _hadith_path.exists():
        v2h = _load(_hadith_path)["verse_to_hadith"]
    else:
        v2h = {}
    links = {k: (len(v) if isinstance(v, list) else 0) for k, v in v2h.items()}
    themes = sorted({(asbab.get(vk) or {}).get("theme", "") for vk in verses})
    tid = {t: i for i, t in enumerate(themes)}

    rows = []
    for vk in sorted(verses, key=lambda k: int(k.split(":")[1])):
        i = int(vk.split(":")[1])
        text = verses[vk]
        v = letter_vector(text)
        rlist = roots.get(vk, [])
        rvec = [0] * 28
        for r in rlist:
            for c in normalize_to_alphabet(r):
                rvec[_IDX[c]] += 1
        pos_seq = "".join(sorted(classes.get(vk, Counter()).elements()))  # keep counts
        cc = classes.get(vk, Counter())
        rows.append(dict(
            i=i, v=v, w=len(text.split()), l=sum(v),
            alpha=sum(A_VEC[j] * v[j] for j in range(28)),
            r=len(rlist), rvec=rvec,
            n=cc.get("N", 0), vc=cc.get("V", 0), p=cc.get("P", 0),
            fld=len(fields.get(vk, [])),
            kappa=clusters.get(vk),
            chi=qiraat.get(vk, 0),
            theta=tid.get((asbab.get(vk) or {}).get("theme", ""), -1),
            tau=(tafsir.get(vk) or {}).get("chars", 0),
            lam=links.get(vk, 0),
        ))

    # understanding operator: mean of z-scores over the layer features
    feats = ["w", "l", "alpha", "r", "fld", "chi", "lam", "logtau"]
    for row in rows:
        row["logtau"] = math.log1p(row["tau"])
    for f in feats:
        vals = [row[f] for row in rows]
        mu = statistics.fmean(vals)
        sd = statistics.pstdev(vals) or 1.0
        for row in rows:
            row[f + "_z"] = (row[f] - mu) / sd
    for row in rows:
        row["U"] = sum(row[f + "_z"] for f in feats) / len(feats)

    return rows, themes, theses_meta(qc)


def theses_meta(qc) -> dict:
    return qc.get("source", {})


def fmt_vec(v: List[int], per=28) -> str:
    return "\\bigl(" + ",".join(str(x) for x in v) + "\\bigr)"


def build(surah: int) -> str:
    rows, themes, meta = gather(surah)
    n = len(rows)
    W = sum(r["w"] for r in rows)
    L = sum(r["l"] for r in rows)
    Amax = sum(r["alpha"] for r in rows)
    ranked = sorted(rows, key=lambda r: -r["U"])

    o: List[str] = []
    o.append(r"\documentclass[9pt,a4paper]{article}")
    o.append(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
    o.append(r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage{longtable}")
    o.append(r"\usepackage[landscape,margin=14mm]{geometry}\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Surah %d model},pdfauthor={QuranFrontier}}" % surah)
    o.append(r"\setlength{\tabcolsep}{3.5pt}\renewcommand{\arraystretch}{1.03}")
    o.append(r"\allowdisplaybreaks\setlength{\parindent}{0pt}")
    o.append(r"\begin{document}")
    o.append(r"{\Large\bfseries $\mathcal{M}_{%d}=$ surah as a model}\vspace{0.4em}\hrule\vspace{0.6em}" % surah)

    # 0 notation
    o.append(r"\section*{$\mathbf{0}$}")
    o.append(r"\[ \Sigma_{28}=\{c_0,\dots,c_{27}\},\qquad "
             r"A=(v(c_0),\dots,v(c_{27}))=%s \]" % fmt_vec(A_VEC))
    o.append(r"\[ \mathbf{v}_i=\sum_{c\in\nu(a_i)} e_{c}\in\mathbb{Z}^{28},\qquad "
             r"w_i=|\tau(a_i)|,\qquad \ell_i=\mathbf{1}\!\cdot\!\mathbf{v}_i,\qquad "
             r"\alpha_i=A\!\cdot\!\mathbf{v}_i \]")
    o.append(r"\[ \rho_i=\sum_{r\in R_i}\mathbf{v}(r),\qquad d_i=r_i/w_i,\qquad "
             r"\sigma_i\in\{N,V,P\}^{*},\qquad \tau_i\in\mathbb{Z}_{\ge0} \]")

    # 1 verse formula
    o.append(r"\section*{$\mathbf{1}$}")
    o.append(r"\[ a_i \;\longmapsto\; \mathbf{v}_i=\sum_{j} (\mathbf{v}_i)_j\, e_j "
             r"\;\wedge\; \alpha_i=A\!\cdot\!\mathbf{v}_i,\quad R_i,\quad \sigma_i,\quad "
             r"\kappa_i,\ \chi_i,\ \beta_i=(\pi_i,\theta_i),\ \tau_i,\ \lambda_i \]")
    o.append(r"Surah invariants: $W=%d$, $L=%d$, $A=%d$, $n=%d$." % (W, L, Amax, n))

    # 2 worked examples
    o.append(r"\section*{$\mathbf{2}$}")
    for idx in (1, 2, 255):
        r = next((x for x in rows if x["i"] == idx), None)
        if not r:
            continue
        o.append(r"\[ a_{%d}:\quad \mathbf{v}=%s,\quad \alpha=%d,\quad w=%d,\ "
                 r"\ell=%d,\quad r=%d,\quad \sigma:%d N+%d V+%d P,\quad "
                 r"\tau=%d,\ \lambda=%d \]"
                 % (idx, fmt_vec(r["v"]), r["alpha"], r["w"], r["l"], r["r"],
                    r["n"], r["vc"], r["p"], r["tau"], r["lam"]))

    # 3 understanding operator
    o.append(r"\section*{$\mathbf{3}$}")
    o.append(r"\[ U_i=\frac{1}{K}\sum_{k=1}^{K} z_i^{(k)},\qquad "
             r"z_i^{(k)}=\frac{f_i^{(k)}-\mu_k}{\sigma_k},\qquad "
             r"f=(w,\ell,\alpha,r,|\Phi|,\chi,\lambda,\ln(1{+}\tau)),\ K=8 \]")

    # 4 per-verse table
    o.append(r"\section*{$\mathbf{4}$}")
    o.append(r"{\scriptsize")
    o.append(r"\begin{longtable}{@{}r r r r r r r r r r r r r r r r r@{}}")
    o.append(r"\toprule")
    o.append(r"$i$&$w$&$\ell$&$\alpha$&$r$&$d$&$N$&$V$&$P$&$|\Phi|$&$\kappa$&$\chi$&$\theta$&"
             r"$\tau$&$\lambda$&$U$\\\midrule\endhead\bottomrule\endfoot")
    for r in rows:
        d = (r["r"] / r["w"]) if r["w"] else 0
        kap = r["kappa"] if r["kappa"] is not None else r"$\varnothing$"
        o.append(f"{r['i']}&{r['w']}&{r['l']}&{r['alpha']}&{r['r']}&{d:.2f}&"
                 f"{r['n']}&{r['vc']}&{r['p']}&{r['fld']}&{kap}&{r['chi']}&{r['theta']}&"
                 f"{r['tau']}&{r['lam']}&{r['U']:.2f}\\\\")
    o.append(r"\bottomrule\end{longtable}}")

    # 5 ranking
    o.append(r"\section*{$\mathbf{5}$}")
    o.append(r"\begin{tabular}{@{}r r r@{}}\toprule $i$&$U$&$\tau$\\\midrule")
    for r in ranked[:20]:
        o.append(f"{r['i']}&{r['U']:.2f}&{r['tau']}\\\\")
    o.append(r"\bottomrule\end{tabular}")

    o.append(r"\section*{$\mathbf{6}$}")
    o.append(r"\[ \tau:\text{Ibn Kathir (Quran.com)},\quad "
             r"\text{themes}=%d,\quad U=\text{MODEL} \]" % len(themes))
    o.append(r"\end{document}")
    return "\n".join(o) + "\n"


def main(surah: int = 2) -> None:
    p = _OUT / f"SURAH_{surah:03d}_MODEL.tex"
    p.write_text(build(surah), encoding="utf-8")
    print(f"wrote {p}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
