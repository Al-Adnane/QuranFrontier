#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compute ALL layers for EVERY verse of a surah (the full per-verse matrix).

Levels per verse:
  S   structural  : W, L, A           (computed)
  morph           : |roots| (quran.ai morphology); fields null, no valid source
  G   discourse   : cluster kappa, asbab theta
  recit/intertext : qiraat chi, hadiths quoting the verse lambda
  exegesis        : tafsir tau        (real Ibn Kathir, Quran.com)
  E   embedding   : cosine to the M/K/N centroids, nearest group (measured by the
                    model when installed, else the values already stored)
  Lambda          : speech-act force, heuristic from surface markers
  Omega           : muqatta'at residual flag

Writes research/science/ops/artifacts/output/verse_matrix_<n>.json and research/science/ops/artifacts/output/BAQARAH_<n>_ALL_VERSES_MATRIX.tex.
"""
from __future__ import annotations

import json
import sys
import unicodedata
from pathlib import Path

from ._paths import ROOT as _ROOT

from research.math.quran.alphabet import abjad_value, normalize_to_alphabet
from research.cqrf.core.links import quotation_counts
from ._morphology import count_words, distinct_roots, words

_CORPUS = _ROOT / "data" / "corpus"
_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MUQATTA = {f"2:{j}" for j in [1]}  # muqatta'at opener(s) in this surah

IMPERATIVES = ["قل ", "آمنوا", "اتقوا", "أقيموا", "أنفقوا", "اعبدوا", "كلوا",
               "اشربوا", "اصبروا", "جاهدوا", "أطيعوا", "سارعوا", "واصبر",
               "فكلوا", "استغفروا", "وأنفقوا", "أوفوا", "فاعلموا", "آتوا",
               "أنزل", "واذكروا", "خذوا", "فاتقوا", "واسجدوا"]
INTERROG = ("ألم", "أف", "هل", "كيف", "ماذا", "لماذا", "أنى", "أي")


def _strip(s: str) -> str:
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def speech_act(uthmani: str) -> str:
    t = _strip(uthmani)
    if t.startswith(INTERROG) or "؟" in t:
        return "I"          # interrogative
    if any(m in t for m in IMPERATIVES):
        return "D"          # directive
    return "A"              # assertive


def text_figures(text: str):
    """(W, L, A) of a verse: words, letters, Abjad value."""
    return (count_words(text),
            len(normalize_to_alphabet(text)), abjad_value(text))


def group_cosines(surah: int, keys, search):
    """Cosine of every verse to the M/K/N centroids, and where it came from.

    Computed when ``sentence_transformers`` is installed. Otherwise the values
    already stored in ``verse_matrix_<n>.json`` are reused, and only if every
    verse's text figures are unchanged since they were measured.
    """
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        path = _OUT / f"verse_matrix_{surah:03d}.json"
        stored = {r["verse"]: r for r in _load(path)} if path.exists() else {}
        stale = [k for k in keys if k not in stored or text_figures(search[k])
                 != tuple(stored[k][c] for c in "WLA")]
        if stale:
            raise RuntimeError(
                f"sentence_transformers is not installed and {path.name} has no usable "
                f"cosines for {len(stale)} verses (first: {stale[0]})")
        return ({k: {c: stored[k][c] for c in ("cM", "cK", "cN", "nn")} for k in keys},
                "stored")

    import numpy as np
    emb = SentenceTransformer(_MODEL).encode(
        [search[k] for k in keys], normalize_embeddings=True,
        convert_to_numpy=True, show_progress_bar=False)
    idx = {k: i for i, k in enumerate(keys)}
    grp = {"M": range(2, 6), "K": (6, 7), "N": range(8, 11)}
    cent = {g: emb[[idx[f"2:{j}"] for j in js]].mean(0) for g, js in grp.items()}
    out = {}
    for k in keys:
        v = emb[idx[k]]
        cs = {g: float(np.dot(v, c) / (np.linalg.norm(v) * np.linalg.norm(c)))
              for g, c in cent.items()}
        out[k] = {**{f"c{g}": round(x, 3) for g, x in cs.items()}, "nn": max(cs, key=cs.get)}
    return out, "computed"


def main(surah: int = 2) -> None:
    # text sources
    payload = _load(_CORPUS / "normalized_quran_searchable.json")
    search = {f"{surah}:{int(v['ayah_number'])}": v.get("text_ar_searchable") or ""
              for v in payload["verses"] if int(v["surah_number"]) == surah}
    qc = _load(_OUT / f"qurancom_surah_{surah:03d}.json")
    uth = qc["verses"]
    tafsir = qc["tafsir"]
    keys = sorted(search, key=lambda k: int(k.split(":")[1]))

    # annotations
    morph = words(surah)
    cl = _load(_CORPUS / "integrations" / "verse_clusters.json").get("verse_cluster_assignments") or {}
    qir = _load(_CORPUS / "qiraat_variants_selected.json").get("variants") or {}
    asb = _load(_CORPUS / "asbab_corpus.json").get("entries") or {}
    quoted = quotation_counts()  # hadiths quoting each verse
    themes = sorted({(asb.get(k) or {}).get("theme", "") for k in keys})
    tid = {t: i for i, t in enumerate(themes)}

    cosines, cosine_source = group_cosines(surah, keys, search)

    # ontology group (2:1-2:20)
    def group(vk):
        j = int(vk.split(":")[1])
        if j == 1:
            return r"$\Omega$"
        if 2 <= j <= 5:
            return "M"
        if 6 <= j <= 7:
            return "K"
        if 8 <= j <= 20:
            return "N"
        return "-"

    rows = []
    for k in keys:
        c = cosines[k]
        W, L, A = text_figures(search[k])
        rows.append({
            "verse": k, "W": W, "L": L, "A": A,
            "roots": len(distinct_roots(morph[k])),
            "fields": None,  # no valid semantic-field source (see _morphology)
            "kappa": (int(cl[k]) if k in cl else -1),
            "chi": len((qir.get(k) or {}).get("variants") or {}),
            "theta": tid.get((asb.get(k) or {}).get("theme", ""), -1),
            "tau": (tafsir.get(k) or {}).get("chars", 0),
            "lam": quoted.get(k, 0),
            "cM": c["cM"], "cK": c["cK"], "cN": c["cN"],
            "nn": c["nn"], "cosine_source": cosine_source, "lam_force": speech_act(uth.get(k, "")),
            "group": group(k),
        })
    (_OUT / f"verse_matrix_{surah:03d}.json").write_text(json.dumps(rows, ensure_ascii=False))

    # ---- LaTeX (landscape longtable) ----
    o = []
    o.append(r"\documentclass[8pt,a4paper]{article}")
    o.append(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
    o.append(r"\usepackage{amsmath}\usepackage{booktabs}\usepackage{longtable}")
    o.append(r"\usepackage[landscape,margin=12mm]{geometry}\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Surah %d all-verse matrix},pdfauthor={QuranFrontier}}" % surah)
    o.append(r"\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.0}")
    o.append(r"\begin{document}")
    o.append(r"{\large\bfseries Surah %d --- every verse, every layer}\vspace{0.3em}\hrule\vspace{0.4em}" % surah)
    o.append(r"{\footnotesize $S=(W,L,A)$; $|R|$ roots; $\Phi$ fields (no valid source); $\kappa$ cluster; $\chi$ qiraat; "
             r"$\theta$ asbab-theme; $\tau$ tafsir chars; $\lambda$ hadiths quoting the verse; "
             r"$c_M,c_K,c_N$ cosine to centroids; $\widehat{\Lambda}$ speech-act "
             r"$(A/D/I$, heuristic); group.}\par\vspace{0.4em}")
    o.append(r"\begin{longtable}{@{}r r r r r r r r r r r r r r r c c@{}}")
    o.append(r"\toprule")
    o.append(r"$i$&W&L&A&$|R|$&$\Phi$&$\kappa$&$\chi$&$\theta$&$\tau$&$\lambda$&"
             r"$c_M$&$c_K$&$c_N$&nn&$\Lambda$&grp\\")
    o.append(r"\midrule\endhead\bottomrule\endfoot")
    for r in rows:
        o.append(f"{r['verse']}&{r['W']}&{r['L']}&{r['A']}&{r['roots']}&$\\bot$&"
                 f"{r['kappa']}&{r['chi']}&{r['theta']}&{r['tau']}&{r['lam']}&"
                 f"{r['cM']}&{r['cK']}&{r['cN']}&{r['nn']}&{r['lam_force']}&{r['group']}\\\\")
    o.append(r"\bottomrule\end{longtable}")
    o.append(r"\end{document}")
    (_OUT / f"BAQARAH_{surah:03d}_ALL_VERSES_MATRIX.tex").write_text("\n".join(o) + "\n", encoding="utf-8")
    print(f"rows: {len(rows)}; wrote verse_matrix_{surah:03d}.json + BAQARAH_{surah:03d}_ALL_VERSES_MATRIX.tex")
    print(f"cosine columns: {cosine_source}")
    print("sample:", rows[0], rows[1])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
