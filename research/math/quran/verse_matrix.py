#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compute ALL layers for EVERY verse of a surah (the full per-verse matrix).

Levels per verse:
  S   structural  : W, L, A           (computed)
  morph           : |roots|, |fields| (repository annotation)
  G   discourse   : cluster kappa, asbab theta
  recit/intertext : qiraat chi, hadith links lambda
  exegesis        : tafsir tau        (real Ibn Kathir, Quran.com)
  E   embedding   : cosine to the M/K/N centroids, nearest group (measured)
  Lambda          : speech-act force, heuristic from surface markers
  Omega           : muqatta'at residual flag

Writes research/science/ops/artifacts/output/verse_matrix_<n>.json and research/science/ops/artifacts/output/BAQARAH_<n>_ALL_VERSES_MATRIX.tex.
"""
from __future__ import annotations

import json
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math.quran.alphabet import abjad_value, normalize_to_alphabet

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


def main(surah: int = 2) -> None:
    import numpy as np
    from sentence_transformers import SentenceTransformer

    # text sources
    payload = _load(_CORPUS / "normalized_quran_searchable.json")
    search = {f"{surah}:{int(v['ayah_number'])}": v.get("text_ar_searchable") or ""
              for v in payload["verses"] if int(v["surah_number"]) == surah}
    qc = _load(_OUT / f"qurancom_surah_{surah:03d}.json")
    uth = qc["verses"]
    tafsir = qc["tafsir"]
    keys = sorted(search, key=lambda k: int(k.split(":")[1]))

    # annotations
    roots = defaultdict(set); fields = defaultdict(set); pos = defaultdict(list)
    for w in _load(_CORPUS / "word_corpus.json"):
        if int(w.get("surah_number", 0) or 0) != surah:
            continue
        vk = str(w.get("verse_key", ""))
        if w.get("root"):
            roots[vk].add(str(w["root"]))
        for f in (w.get("semantic_fields") or []):
            if isinstance(f, dict) and f.get("field"):
                fields[vk].add(str(f["field"]))
    cl = _load(_CORPUS / "integrations" / "verse_clusters.json").get("verse_cluster_assignments") or {}
    qir = _load(_CORPUS / "qiraat_variants_selected.json").get("variants") or {}
    asb = _load(_CORPUS / "asbab_corpus.json").get("entries") or {}
    v2h = _load(_ROOT / "data" / "quran" / "data" / "verse_to_hadith_index.json")["verse_to_hadith"]
    themes = sorted({(asb.get(k) or {}).get("theme", "") for k in keys})
    tid = {t: i for i, t in enumerate(themes)}

    # embeddings + centroids
    model = SentenceTransformer(_MODEL)
    emb = model.encode([search[k] for k in keys], normalize_embeddings=True,
                       convert_to_numpy=True, show_progress_bar=False)
    idx = {k: i for i, k in enumerate(keys)}
    grp = {"M": [f"2:{j}" for j in range(2, 6)], "K": [f"2:{j}" for j in (6, 7)],
           "N": [f"2:{j}" for j in range(8, 11)]}
    cent = {g: emb[[idx[k] for k in ks]].mean(0) for g, ks in grp.items()}

    def cos(v, c):
        return float(np.dot(v, c) / (np.linalg.norm(v) * np.linalg.norm(c)))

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
        v = emb[idx[k]]
        cs = {g: cos(v, cent[g]) for g in "MKN"}
        nn = max(cs, key=cs.get)
        W = len([t for t in search[k].split() if normalize_to_alphabet(t)])
        rows.append({
            "verse": k, "W": W, "L": len(normalize_to_alphabet(search[k])),
            "A": abjad_value(search[k]),
            "roots": len(roots.get(k, ())), "fields": len(fields.get(k, ())),
            "kappa": (int(cl[k]) if k in cl else -1),
            "chi": len((qir.get(k) or {}).get("variants") or {}),
            "theta": tid.get((asb.get(k) or {}).get("theme", ""), -1),
            "tau": (tafsir.get(k) or {}).get("chars", 0),
            "lam": (len(v2h[k]) if k in v2h and isinstance(v2h[k], list) else 0),
            "cM": round(cs["M"], 3), "cK": round(cs["K"], 3), "cN": round(cs["N"], 3),
            "nn": nn, "lam_force": speech_act(uth.get(k, "")),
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
    o.append(r"{\footnotesize $S=(W,L,A)$; $|R|,|\Phi|$; $\kappa$ cluster; $\chi$ qiraat; "
             r"$\theta$ asbab-theme; $\tau$ tafsir chars; $\lambda$ hadith links; "
             r"$c_M,c_K,c_N$ cosine to centroids; $\widehat{\Lambda}$ speech-act "
             r"$(A/D/I$, heuristic); group.}\par\vspace{0.4em}")
    o.append(r"\begin{longtable}{@{}r r r r r r r r r r r r r r r c c@{}}")
    o.append(r"\toprule")
    o.append(r"$i$&W&L&A&$|R|$&$|\Phi|$&$\kappa$&$\chi$&$\theta$&$\tau$&$\lambda$&"
             r"$c_M$&$c_K$&$c_N$&nn&$\Lambda$&grp\\")
    o.append(r"\midrule\endhead\bottomrule\endfoot")
    for r in rows:
        o.append(f"{r['verse']}&{r['W']}&{r['L']}&{r['A']}&{r['roots']}&{r['fields']}&"
                 f"{r['kappa']}&{r['chi']}&{r['theta']}&{r['tau']}&{r['lam']}&"
                 f"{r['cM']}&{r['cK']}&{r['cN']}&{r['nn']}&{r['lam_force']}&{r['group']}\\\\")
    o.append(r"\bottomrule\end{longtable}")
    o.append(r"\end{document}")
    (_OUT / f"BAQARAH_{surah:03d}_ALL_VERSES_MATRIX.tex").write_text("\n".join(o) + "\n", encoding="utf-8")
    print(f"rows: {len(rows)}; wrote verse_matrix_{surah:03d}.json + BAQARAH_{surah:03d}_ALL_VERSES_MATRIX.tex")
    print("sample:", rows[0], rows[1])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
