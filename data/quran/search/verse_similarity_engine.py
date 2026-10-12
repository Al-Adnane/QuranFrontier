"""
Verse Similarity Search Engine for Quranic verses.

Uses FAISS for fast approximate nearest-neighbor search on AraBERT embeddings.
Falls back to numpy-based brute-force cosine similarity if FAISS is unavailable.

Embedding file structure:
  {
    "metadata": { ... },
    "data": {
      "Q1:1": [768 floats],
      "Q1:2": [768 floats],
      ...
    }
  }

Verse IDs in the file use the format "Q<surah>:<ayah>" (e.g. "Q1:1", "Q2:255").
The public API accepts both "Q1:1" and "1:1" formats for convenience.
"""

from __future__ import annotations

import json
import os
import struct
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

# ---------------------------------------------------------------------------
# Optional FAISS import
# ---------------------------------------------------------------------------
try:
    import faiss  # type: ignore

    _FAISS_AVAILABLE = True
except ImportError:
    _FAISS_AVAILABLE = False


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class SearchResult:
    """A single verse returned by a similarity search."""

    verse_id: str  # e.g. "2:255"  (without 'Q' prefix)
    similarity: float  # 0.0 – 1.0
    rank: int  # 1-based


# ---------------------------------------------------------------------------
# Helper: verse-ID normalisation
# ---------------------------------------------------------------------------


def _canonical(verse_id: str) -> str:
    """Return the canonical storage key (e.g. 'Q2:255') from any input."""
    v = verse_id.strip()
    if not v.startswith("Q"):
        v = "Q" + v
    return v


def _public(verse_id: str) -> str:
    """Strip the 'Q' prefix for the public-facing verse_id."""
    v = verse_id.strip()
    if v.startswith("Q"):
        return v[1:]
    return v


# ---------------------------------------------------------------------------
# Main engine
# ---------------------------------------------------------------------------


class VerseSimilarityEngine:
    """
    Fast cosine-similarity search over all 6 236 Quranic verse embeddings.

    Parameters
    ----------
    embeddings_path:
        Path to ``arabert_embeddings.json``.
    index_path:
        Where to persist / load the FAISS index.
        Defaults to a ``verse_index.faiss`` file next to this module.
    """

    DEFAULT_INDEX_PATH = Path(__file__).parent / "verse_index.faiss"

    def __init__(
        self,
        embeddings_path: str,
        index_path: Optional[str] = None,
    ) -> None:
        self._embeddings_path = embeddings_path
        self._index_path = Path(index_path) if index_path else self.DEFAULT_INDEX_PATH

        # verse_ids[i]  -> canonical key ("Q2:255")
        # matrix[i, :]  -> L2-normalised 768-dim vector
        self._verse_ids: List[str] = []
        self._matrix: np.ndarray  # shape (N, 768), float32

        self._load_embeddings()
        self._build_or_load_index()

    # ------------------------------------------------------------------
    # Initialisation helpers
    # ------------------------------------------------------------------

    def _load_embeddings(self) -> None:
        """Parse the JSON file and populate self._verse_ids / self._matrix."""
        with open(self._embeddings_path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)

        if isinstance(raw, dict) and "data" in raw:
            data: Dict[str, List[float]] = raw["data"]
        elif isinstance(raw, dict):
            # Flat dict: keys are verse IDs, values are vectors
            data = raw
        else:
            raise ValueError(
                f"Unexpected embedding file format: top-level type is {type(raw)}"
            )

        self._verse_ids = sorted(data.keys())  # deterministic order
        if len(self._verse_ids) == 0:
            raise ValueError("Embedding file contains no verse data.")
        self._verse_id_to_idx: Dict[str, int] = {k: i for i, k in enumerate(self._verse_ids)}
        vectors = np.array([data[k] for k in self._verse_ids], dtype=np.float32)

        if vectors.ndim != 2:
            raise ValueError(f"Expected 2D embedding matrix, got shape {vectors.shape}")

        # L2-normalise so inner product == cosine similarity
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1.0, norms)  # avoid /0
        self._matrix = vectors / norms

    def _build_or_load_index(self) -> None:
        """Build a FAISS IndexFlatIP (or numpy fallback).  Persists to disk."""
        if not _FAISS_AVAILABLE:
            self._faiss_index = None
            return

        n, d = self._matrix.shape

        if self._index_path.exists():
            try:
                self._faiss_index = faiss.read_index(str(self._index_path))
                if self._faiss_index.ntotal == n:
                    return  # already up to date
            except Exception:
                pass  # fall through to rebuild

        # Build inner-product index (cosine sim on normalised vectors)
        index = faiss.IndexFlatIP(d)
        index.add(self._matrix)
        self._faiss_index = index

        # Persist
        try:
            self._index_path.parent.mkdir(parents=True, exist_ok=True)
            faiss.write_index(index, str(self._index_path))
        except Exception:
            pass  # non-fatal

    # ------------------------------------------------------------------
    # Internal search
    # ------------------------------------------------------------------

    def _search_vector(self, query: np.ndarray, top_k: int) -> List[SearchResult]:
        """Core search: return top_k results for a normalised query vector."""
        q = query.astype(np.float32).flatten()
        norm = np.linalg.norm(q)
        if norm > 0:
            q = q / norm

        n = len(self._verse_ids)
        k = min(top_k, n)

        if _FAISS_AVAILABLE and self._faiss_index is not None:
            q2d = q.reshape(1, -1)
            sims, idxs = self._faiss_index.search(q2d, k)
            sims = sims[0]
            idxs = idxs[0]
        else:
            # Numpy brute-force: dot product on normalised vectors = cosine sim
            scores = self._matrix @ q  # shape (N,)
            idxs = np.argpartition(scores, -k)[-k:]
            idxs = idxs[np.argsort(scores[idxs])[::-1]]
            sims = scores[idxs]

        results = []
        for rank, (idx, sim) in enumerate(zip(idxs, sims), start=1):
            results.append(
                SearchResult(
                    verse_id=_public(self._verse_ids[idx]),
                    similarity=float(np.clip(sim, 0.0, 1.0)),
                    rank=rank,
                )
            )
        return results

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def search_by_verse_id(
        self, verse_id: str, top_k: int = 10
    ) -> List[SearchResult]:
        """
        Return the *top_k* most similar verses to ``verse_id``.

        Parameters
        ----------
        verse_id:
            Either ``"2:255"`` or ``"Q2:255"``.
        top_k:
            Number of results to return (including the query verse itself).
        """
        key = _canonical(verse_id)
        if key not in self._verse_id_to_idx:
            raise KeyError(f"Verse '{verse_id}' not found in embeddings.")
        idx = self._verse_id_to_idx[key]
        return self._search_vector(self._matrix[idx], top_k)

    def search_by_embedding(
        self, query_vector: np.ndarray, top_k: int = 10
    ) -> List[SearchResult]:
        """
        Return the *top_k* most similar verses to an arbitrary embedding vector.

        Parameters
        ----------
        query_vector:
            A numpy array of shape ``(768,)`` or ``(1, 768)``.
        top_k:
            Number of results to return.
        """
        return self._search_vector(query_vector, top_k)

    def search_by_text(self, query_text: str, top_k: int = 10) -> List[SearchResult]:
        """
        Embed *query_text* with AraBERT and return the most similar verses.

        Raises
        ------
        NotImplementedError
            If the ``transformers`` library (and a compatible AraBERT model)
            is not available in this environment.  Install with:
                pip install transformers torch
        """
        try:
            from transformers import AutoModel, AutoTokenizer  # type: ignore
            import torch  # type: ignore
        except ImportError as exc:
            raise NotImplementedError(
                "search_by_text requires 'transformers' and 'torch'.\n"
                "Install them with:  pip install transformers torch\n"
                f"Original error: {exc}"
            ) from exc

        model_name = "aubmindlab/bert-base-arabertv02"
        if not hasattr(self, "_tokenizer") or self._tokenizer is None:
            self._tokenizer = AutoTokenizer.from_pretrained(model_name)
        if not hasattr(self, "_model") or self._model is None:
            self._model = AutoModel.from_pretrained(model_name)
        self._model.eval()

        inputs = self._tokenizer(query_text, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            outputs = self._model(**inputs)
        # CLS token embedding
        embedding = outputs.last_hidden_state[:, 0, :].squeeze().numpy()
        return self.search_by_embedding(embedding, top_k)

    def get_verse_embedding(self, verse_id: str) -> Optional[np.ndarray]:
        """
        Return the 768-dim normalised embedding for *verse_id*, or ``None``.

        Parameters
        ----------
        verse_id:
            Either ``"2:255"`` or ``"Q2:255"``.
        """
        key = _canonical(verse_id)
        if key not in self._verse_id_to_idx:
            return None
        idx = self._verse_id_to_idx[key]
        return self._matrix[idx].copy()

    # ------------------------------------------------------------------
    # Convenience
    # ------------------------------------------------------------------

    @property
    def verse_count(self) -> int:
        """Total number of verses indexed."""
        return len(self._verse_ids)

    @property
    def embedding_dim(self) -> int:
        """Dimensionality of each embedding vector."""
        return self._matrix.shape[1] if len(self._verse_ids) > 0 else 0

    @property
    def uses_faiss(self) -> bool:
        """Whether FAISS acceleration is active."""
        return _FAISS_AVAILABLE and self._faiss_index is not None


# ---------------------------------------------------------------------------
# CLI demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    _EMBEDDINGS = Path(__file__).resolve().parent.parent / "embeddings" / "arabert_embeddings.json"

    if not _EMBEDDINGS.exists():
        print(f"Embeddings file not found: {_EMBEDDINGS}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading embeddings from {_EMBEDDINGS} …")
    engine = VerseSimilarityEngine(str(_EMBEDDINGS))
    print(
        f"Loaded {engine.verse_count} verses  |  "
        f"dim={engine.embedding_dim}  |  "
        f"FAISS={'yes' if engine.uses_faiss else 'no (numpy fallback)'}"
    )
    print()

    for query_id in ("1:1", "36:38"):
        print(f"Top-10 verses similar to {query_id}:")
        try:
            results = engine.search_by_verse_id(query_id, top_k=10)
            for r in results:
                print(f"  #{r.rank:2d}  {r.verse_id:<10s}  similarity={r.similarity:.4f}")
        except KeyError as exc:
            print(f"  {exc}")
        print()
