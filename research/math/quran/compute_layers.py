#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compute the layers that were previously asserted: S (structural) and E (embedding).

S: from the repository's own `corpus/normalized_quran_searchable.json`, under one
   stated convention (words = whitespace tokens containing >=1 letter of Sigma_28;
   letters = |normalize_to_alphabet(text)|; Abjad = sum of al-Hisab values).

E: real sentence embeddings of the verses with the model the repository declares
   (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, 384-d, L2),
   then the cluster centroids for M (2:2-2:5), K (2:6-2:7), N (2:8-2:10) and
   their distances.

Writes `research/science/ops/artifacts/output/computed_layers_002.json`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math.quran.alphabet import abjad_value, normalize_to_alphabet

_CORPUS = _ROOT / "data" / "corpus"
_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def load_verses(surah: int) -> dict:
    payload = json.loads((_CORPUS / "normalized_quran_searchable.json").read_text(encoding="utf-8"))
    out = {}
    for v in payload["verses"]:
        if int(v["surah_number"]) == surah:
            out[f"{surah}:{int(v['ayah_number'])}"] = v.get("text_ar_searchable") or ""
    return out


def structural(text: str) -> tuple:
    """(W, L, A) under the stated convention."""
    tokens = [t for t in text.split() if normalize_to_alphabet(t)]
    return len(tokens), len(normalize_to_alphabet(text)), abjad_value(text)


def main() -> None:
    import numpy as np
    from sentence_transformers import SentenceTransformer

    verses = load_verses(2)
    keys = sorted(verses, key=lambda k: int(k.split(":")[1]))

    # ---- S ----
    S = {k: structural(verses[k]) for k in keys}
    S10 = {k: S[k] for k in keys[:10]}

    # ---- E ----
    model = SentenceTransformer(_MODEL)
    emb = model.encode([verses[k] for k in keys], normalize_embeddings=True,
                       convert_to_numpy=True, show_progress_bar=False)
    idx = {k: i for i, k in enumerate(keys)}

    def centroid(group):
        return emb[[idx[k] for k in group]].mean(axis=0)

    M = [f"2:{j}" for j in range(2, 6)]
    K = [f"2:{j}" for j in (6, 7)]
    N = [f"2:{j}" for j in range(8, 11)]
    cM, cK, cN = centroid(M), centroid(K), centroid(N)

    def cos(a, b):
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

    dist_MK = float(np.linalg.norm(cM - cK))
    dist_KN = float(np.linalg.norm(cK - cN))
    dist_MN = float(np.linalg.norm(cM - cN))

    # verse 2:1 (muqatta'at) vs the three centroids
    v2_1 = emb[idx["2:1"]]
    sim21 = {"M": cos(v2_1, cM), "K": cos(v2_1, cK), "N": cos(v2_1, cN)}

    # internal coherence: mean pairwise cosine inside each group
    def coherence(group):
        vs = emb[[idx[k] for k in group]]
        Mx = vs @ vs.T
        iu = np.triu_indices(len(group), 1)
        return float(Mx[iu].mean())

    result = {
        "model": _MODEL,
        "dim": int(emb.shape[1]),
        "S_convention": "words=non-empty Sigma28 tokens; letters=|normalize|; Abjad=al-Hisab",
        "S_2_1..10": {k: {"W": S[k][0], "L": S[k][1], "A": S[k][2]} for k in keys[:10]},
        "S_totals_2_1..10": {
            "W": sum(S[k][0] for k in keys[:10]),
            "L": sum(S[k][1] for k in keys[:10]),
            "A": sum(S[k][2] for k in keys[:10]),
        },
        "S_totals_surah": {
            "W": sum(S[k][0] for k in keys),
            "L": sum(S[k][1] for k in keys),
            "A": sum(S[k][2] for k in keys),
        },
        "E": {
            "centroid_dist": {"MK": dist_MK, "KN": dist_KN, "MN": dist_MN},
            "centroid_cos": {"MK": cos(cM, cK), "KN": cos(cK, cN), "MN": cos(cM, cN)},
            "coherence": {"M": coherence(M), "K": coherence(K), "N": coherence(N)},
            "v2_1_cos_to_centroids": sim21,
            "v2_1_norm": float(np.linalg.norm(emb[idx["2:1"]])),
        },
    }
    (_OUT / "computed_layers_002.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))

    print("S (2:1..2:10):")
    for k in keys[:10]:
        print(f"  {k}: W={S[k][0]} L={S[k][1]} A={S[k][2]}")
    print("S totals 2:1-2:10:", result["S_totals_2_1..10"])
    print("S totals surah 2:", result["S_totals_surah"])
    print("E centroid distances:", {k: round(v, 4) for k, v in result["E"]["centroid_dist"].items()})
    print("E centroid cosines:", {k: round(v, 4) for k, v in result["E"]["centroid_cos"].items()})
    print("E coherence:", {k: round(v, 4) for k, v in result["E"]["coherence"].items()})
    print("E v2:1 cos to centroids:", {k: round(v, 4) for k, v in sim21.items()})


if __name__ == "__main__":
    main()
