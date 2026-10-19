#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A purely mathematical rendering of a surah -- no English, no Arabic.

Emits ``research/science/ops/artifacts/output/SURAH_<n>_MATH_ONLY.tex``: the surah as a symbolic object whose
layers of understanding are declared as maps and realised, per ayah, in numbers
and index sets only.

Layers (symbols only):
  L1  sign            w_i = |tau(a_i)|,  l_i = |nu(a_i)|
  L2  Abjad           alpha_i = sum_{c in nu(a_i)} v(c)
  L3  morphology      R_i subset [N_r] (root ids), (n_i, v_i, p_i) word classes
  L4  syntax          sigma_i  (declared, unpopulated)
  L5  lexical fields  Phi_i subset [F]
  L6  discourse       kappa_i
  L7  recitation      chi_i     (qiraat variants)
  L8  occasion        beta_i = (pi_i, theta_i)  (period id, theme id)
  L9  exegesis        tau_i*    (tafsir entries; * = synthetic)
  L10 intertext       lambda_i  (hadith links)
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

from research.math.quran.ayah_breakdown import build_surah_ayahs  # noqa: E402

_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
_CORPUS = _ROOT / "data" / "corpus"


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def gather(surah: int):
    recs = {r.ayah: r for r in build_surah_ayahs(surah)}

    roots: Dict[str, List[str]] = defaultdict(list)
    fields: Dict[str, List[str]] = defaultdict(list)
    classes: Dict[str, Counter] = defaultdict(Counter)
    seen_r: Dict[str, set] = defaultdict(set)
    seen_f: Dict[str, set] = defaultdict(set)
    for w in _load(_CORPUS / "word_corpus.json"):
        if int(w.get("surah_number", 0) or 0) != surah:
            continue
        vk = str(w.get("verse_key", ""))
        r = str(w.get("root", "") or "")
        if r and r not in seen_r[vk]:
            seen_r[vk].add(r)
            roots[vk].append(r)
        cls = str(w.get("word_class", "") or "")
        if cls:
            classes[vk][cls] += 1
        for f in (w.get("semantic_fields") or []):
            if isinstance(f, dict) and f.get("field"):
                g = str(f["field"])
                if g not in seen_f[vk]:
                    seen_f[vk].add(g)
                    fields[vk].append(g)

    v2h = _load(_ROOT / "data" / "quran" / "data" / "verse_to_hadith_index.json")["verse_to_hadith"]
    links = {k: (len(v) if isinstance(v, list) else 0)
             for k, v in v2h.items() if k.startswith(f"{surah}:")}

    rinv = sorted({r for s in roots.values() for r in s})
    rid = {r: i for i, r in enumerate(rinv)}
    finv = sorted({g for s in fields.values() for g in s})
    fid = {g: i for i, g in enumerate(finv)}
    themes = sorted({recs[i].asbab_theme for i in recs})
    tid = {t: i for i, t in enumerate(themes)}

    return dict(recs=recs, roots=roots, rid=rid, fields=fields, fid=fid,
                links=links, themes=themes, tid=tid, classes=classes)


def _vec(nums, per_line=20):
    chunks = [", ".join(str(n) for n in nums[i:i + per_line])
              for i in range(0, len(nums), per_line)]
    return "\\begin{gathered}\\bigl(" + ", \\\\\n".join(chunks) + "\\bigr)\\end{gathered}"


def _set(ids):
    return (r"\{" + ",".join(str(x) for x in sorted(ids)) + r"\}") if ids else r"$\varnothing$"


def build(surah: int) -> str:
    g = gather(surah)
    recs, roots, rid, fields, fid = g["recs"], g["roots"], g["rid"], g["fields"], g["fid"]
    links, themes, tid, classes = g["links"], g["themes"], g["tid"], g["classes"]

    n = len(recs)
    W = sum(r.words for r in recs.values())
    L_ = sum(r.letters for r in recs.values())
    A = sum(r.abjad for r in recs.values())
    fw = _load(_OUT / f"surah_{surah:03d}.json")
    V = fw["vocabulary"]["type_count"]; gamma = fw["vocabulary"]["zipf_exponent"]
    rho = fw["graph"]["spectral_radius"]; Hw = fw["measure"]["word_entropy_nats"]
    Nr = len(rid); F = len(fid); T = len(themes)

    o: List[str] = []
    o.append(r"\documentclass[10pt,a4paper]{article}")
    o.append(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
    o.append(r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage{longtable}")
    o.append(r"\usepackage[margin=16mm]{geometry}\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Surah %d symbolic},pdfauthor={QuranFrontier}}" % surah)
    o.append(r"\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{1.05}")
    o.append(r"\allowdisplaybreaks\setlength{\parindent}{0pt}")
    o.append(r"\begin{document}")
    o.append(r"{\Large\bfseries $\mathcal{S}_{%d}$}\vspace{0.6em}\hrule\vspace{0.8em}" % surah)

    # 0 -- notation
    o.append(r"\section*{$\mathbf{0}$}")
    o.append(r"\begin{align*}")
    o.append(r"\Sigma_{28}&=\{c_1,\dots,c_{28}\},\qquad |\Sigma_{28}|=28,"
             r"\qquad \mathcal{A}=(a_1,\dots,a_{%d}), & \tau(a)&\in\mathcal{W}^{*},\quad \nu(a)\in\Sigma_{28}^{*} \\" % n)
    o.append(r"w_i&=|\tau(a_i)|,\qquad \ell_i=|\nu(a_i)|, & v&:\Sigma_{28}\to\mathbb{Z} \\")
    o.append(r"\alpha_i&=\sum_{c\in\nu(a_i)} v(c), & \mathcal{R}&:\mathcal{W}\to\Sigma_{28}^{+} \\")
    o.append(r"\mathcal{F}&=\{\varphi_0,\dots,\varphi_{%d}\}, & \kappa&:\mathcal{A}\to\mathbb{Z} \\" % (F - 1))
    o.append(r"\beta_i&=(\pi_i,\theta_i),\ \pi_i\in[1],\ \theta_i\in[%d], & \chi&:\mathcal{A}\to\mathbb{Z}_{\ge0} \\" % T)
    o.append(r"\sigma&:\mathcal{A}\to\varnothing, & N_\rho&=%d" % Nr)
    o.append(r"\end{align*}")

    # 1 -- layer maps
    o.append(r"\section*{$\mathbf{1}$}")
    o.append(r"\begin{align*}")
    o.append(r"L_1 &: i\mapsto(w_i,\ell_i) & L_6 &: i\mapsto\kappa_i \\")
    o.append(r"L_2 &: i\mapsto\alpha_i & L_7 &: i\mapsto\chi_i \\")
    o.append(r"L_3 &: i\mapsto(R_i,n_i,v_i,p_i),\ R_i\subseteq[N_\rho] & L_8 &: i\mapsto\beta_i=(\pi_i,\theta_i) \\")
    o.append(r"L_4 &: i\mapsto\sigma_i & L_9 &: i\mapsto\tau_i^{*} \\")
    o.append(r"L_5 &: i\mapsto\Phi_i\subseteq[%d] & L_{10} &: i\mapsto\lambda_i" % F)
    o.append(r"\end{align*}")

    # 2 -- object
    o.append(r"\section*{$\mathbf{2}$}")
    o.append(r"\[ \mathcal{S}_{%d}=\Bigl\langle\,(w_i,\ell_i,\alpha_i)_{i=1}^{%d},\ "
             r"(R_i,\Phi_i,\kappa_i,\chi_i,\beta_i,\tau_i^{*},\lambda_i)_{i=1}^{%d}\,\Bigr\rangle \]"
             % (surah, n, n))
    o.append(r"\begin{gather*}"
             r"W=\sum_i w_i=%d,\quad L=\sum_i\ell_i=%d,\quad A=\sum_i\alpha_i=%d,\quad V=%d,\\"
             r"\gamma=%.4f,\quad \rho(A)=%.4f,\quad H(p)=%.4f"
             r"\end{gather*}"
             % (W, L_, A, V, gamma, rho, Hw))

    # 3 -- realisation vectors
    o.append(r"\section*{$\mathbf{3}$}")
    o.append(r"\[ \mathbf{w}=%s \]" % _vec([recs[i].words for i in range(1, n + 1)]))
    o.append(r"\[ \boldsymbol{\ell}=%s \]" % _vec([recs[i].letters for i in range(1, n + 1)], 16))
    o.append(r"\[ \boldsymbol{\alpha}=%s \]" % _vec([recs[i].abjad for i in range(1, n + 1)], 12))
    o.append(r"\[ \boldsymbol{\kappa}=%s \]" % _vec([recs[i].cluster if recs[i].cluster is not None else -1
                                                    for i in range(1, n + 1)]))

    # 4 -- per-ayah scalars (field-set folded in)
    o.append(r"\section*{$\mathbf{4}$}")
    o.append(r"{\scriptsize")
    o.append(r"\begin{longtable}{@{}r r r r r l r r r r r r r r r@{}}")
    o.append(r"\toprule")
    o.append(r"$i$&$w_i$&$\ell_i$&$\alpha_i$&$|R_i|$&$\Phi_i\subseteq[%d]$&$n_i$&$v_i$&$p_i$&$\kappa_i$&"
             r"$\chi_i$&$\pi_i$&$\theta_i$&$\tau_i^{*}$&$\lambda_i$\\" % F)
    o.append(r"\midrule\endhead\bottomrule\endfoot")
    for i in range(1, n + 1):
        r = recs[i]
        vk = f"{surah}:{i}"
        cc = classes.get(vk, Counter())
        kap = r.cluster if r.cluster is not None else r"$\varnothing$"
        fset = _set([fid[x] for x in fields.get(vk, [])])
        o.append(f"{i}&{r.words}&{r.letters}&{r.abjad}&{len(roots.get(vk, []))}&{fset}&"
                 f"{cc.get('noun',0)}&{cc.get('verb',0)}&{cc.get('particle',0)}&"
                 f"{kap}&{r.qiraat_variants}&1&{tid[r.asbab_theme]}&"
                 f"{r.tafsir_entries}&{links.get(vk, 0)}\\\\")
    o.append(r"\bottomrule\end{longtable}}")
    o.append(r"\end{document}")
    return "\n".join(o) + "\n"


def main(surah: int = 2) -> None:
    p = _OUT / f"SURAH_{surah:03d}_MATH_ONLY.tex"
    p.write_text(build(surah), encoding="utf-8")
    print(f"wrote {p}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
