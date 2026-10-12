"""
Integration 2: HuggingFace Sentence Embeddings (Verse-Level)
Generates multilingual sentence embeddings for all 6,236 Quranic verses,
runs similarity search, and clusters verses into 20 semantic clusters.

Outputs:
  corpus/integrations/verse_embeddings.npy       — float32 array (6236, dim)
  corpus/integrations/verse_embedding_index.json — verse_key → array_index
  corpus/integrations/verse_clusters.json        — 20-cluster K-means assignments
"""

import json
import sys
import time
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(str(Path(__file__).resolve().parents[2]) + '/corpus')
QURAN_PATH = BASE_DIR / "normalized_quran_searchable.json"
INTEG_DIR = BASE_DIR / "integrations"
INTEG_DIR.mkdir(parents=True, exist_ok=True)

EMB_PATH = INTEG_DIR / "verse_embeddings.npy"
IDX_PATH = INTEG_DIR / "verse_embedding_index.json"
CLUSTER_PATH = INTEG_DIR / "verse_clusters.json"

# ---------------------------------------------------------------------------
# Model selection
# ---------------------------------------------------------------------------
PRIMARY_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
FALLBACK_MODEL = "sentence-transformers/LaBSE"
BATCH_SIZE = 64
N_CLUSTERS = 20
TARGET_VERSE = "2:255"  # Ayat al-Kursi


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def load_verses() -> tuple[list[str], list[str]]:
    """Return (verse_keys, arabic_texts) from normalized_quran_searchable.json."""
    with open(QURAN_PATH, encoding="utf-8") as f:
        data = json.load(f)
    verses = data["verses"]
    keys, texts = [], []
    for v in verses:
        surah = v["surah_number"]
        ayah = v["ayah_number"]
        # Use diacritic-stripped searchable text (cleaner for embeddings)
        text = v.get("text_ar_searchable") or v.get("text_ar", "")
        keys.append(f"{surah}:{ayah}")
        texts.append(text)
    return keys, texts


def build_model(model_name: str):
    """Load a SentenceTransformer model, falling back if primary fails."""
    from sentence_transformers import SentenceTransformer
    print(f"    Loading model: {model_name}")
    try:
        model = SentenceTransformer(model_name)
        return model, model_name
    except Exception as e:
        print(f"    Primary model failed ({e}), trying fallback: {FALLBACK_MODEL}")
        model = SentenceTransformer(FALLBACK_MODEL)
        return model, FALLBACK_MODEL


def cosine_similarity_matrix(query_vec: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    """Compute cosine similarities between a 1-D query and all rows in matrix."""
    q_norm = query_vec / (np.linalg.norm(query_vec) + 1e-10)
    m_norms = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-10
    m_normed = matrix / m_norms
    return m_normed @ q_norm


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("HuggingFace Sentence Embeddings for Quranic Verses")
    print("=" * 60)

    # 1. Load verses
    print("\n[1] Loading verses...")
    verse_keys, verse_texts = load_verses()
    n_verses = len(verse_keys)
    print(f"    Loaded {n_verses:,} verses")
    print(f"    Sample: {verse_keys[0]} → {verse_texts[0][:60]}...")

    # Find Ayat al-Kursi index
    try:
        kursi_idx = verse_keys.index(TARGET_VERSE)
        print(f"    Ayat al-Kursi (2:255) at index {kursi_idx}")
        print(f"    Text: {verse_texts[kursi_idx][:80]}...")
    except ValueError:
        print(f"    WARNING: {TARGET_VERSE} not found in verse keys")
        kursi_idx = 0

    # 2. Load model
    print("\n[2] Loading sentence-transformer model...")
    model, used_model = build_model(PRIMARY_MODEL)
    print(f"    Model loaded: {used_model}")

    # Test the model dimension
    test_emb = model.encode(["بسم الله"], show_progress_bar=False)
    emb_dim = test_emb.shape[1]
    print(f"    Embedding dimension: {emb_dim}")

    # 3. Generate embeddings for all verses (batch processing)
    print(f"\n[3] Generating embeddings for {n_verses:,} verses (batch_size={BATCH_SIZE})...")
    t0 = time.time()
    embeddings = model.encode(
        verse_texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=False,
    )
    embeddings = embeddings.astype(np.float32)
    elapsed = time.time() - t0
    print(f"    Done in {elapsed:.1f}s  —  shape: {embeddings.shape}  dtype: {embeddings.dtype}")

    # 4. Save embeddings + index
    print("\n[4] Saving embeddings...")
    np.save(str(EMB_PATH), embeddings.astype(np.float32))
    print(f"    Saved: {EMB_PATH}  ({EMB_PATH.stat().st_size / 1e6:.1f} MB)")

    index_data = {
        "metadata": {
            "model": used_model,
            "embedding_dim": emb_dim,
            "n_verses": n_verses,
            "dtype": "float32",
            "created_at": "2026-03-19",
            "array_file": "verse_embeddings.npy",
        },
        "verse_key_to_index": {k: i for i, k in enumerate(verse_keys)},
        "index_to_verse_key": verse_keys,
    }
    with open(IDX_PATH, "w", encoding="utf-8") as f:
        json.dump(index_data, f, ensure_ascii=False, indent=2)
    print(f"    Saved: {IDX_PATH}")

    # 5. Similarity search: 5 most similar to Ayat al-Kursi (2:255)
    print(f"\n[5] Similarity search — top 5 verses similar to {TARGET_VERSE} (Ayat al-Kursi)...")
    kursi_vec = embeddings[kursi_idx]
    sims = cosine_similarity_matrix(kursi_vec, embeddings)
    # Exclude itself
    sims[kursi_idx] = -1.0
    top5_indices = np.argsort(sims)[::-1][:5]

    print(f"\n    Ayat al-Kursi: {verse_keys[kursi_idx]}")
    print(f"    Text: {verse_texts[kursi_idx][:100]}")
    print("\n    Top 5 most similar verses:")
    top_similar = []
    for rank, idx in enumerate(top5_indices, 1):
        score = float(sims[idx])
        key = verse_keys[idx]
        text_preview = verse_texts[idx][:80]
        print(f"      {rank}. [{key}] score={score:.4f}  {text_preview}...")
        top_similar.append({"rank": rank, "verse_key": key, "similarity": score, "text_preview": text_preview})

    # 6. K-means clustering
    print(f"\n[6] Clustering {n_verses:,} verses into {N_CLUSTERS} semantic clusters...")
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import normalize

    # Normalize for cosine-based clustering
    emb_normalized = normalize(embeddings, norm="l2")
    t0 = time.time()
    km = KMeans(n_clusters=N_CLUSTERS, random_state=42, n_init=10, max_iter=300)
    labels = km.fit_predict(emb_normalized)
    elapsed = time.time() - t0
    print(f"    K-means done in {elapsed:.1f}s  —  inertia: {km.inertia_:.2f}")

    # Build cluster data
    cluster_info = {}
    cluster_counts = np.bincount(labels, minlength=N_CLUSTERS)

    for cid in range(N_CLUSTERS):
        member_indices = np.where(labels == cid)[0]
        member_keys = [verse_keys[i] for i in member_indices]

        # Find the 5 verses closest to the centroid
        centroid = km.cluster_centers_[cid]
        centroid_norm = centroid / (np.linalg.norm(centroid) + 1e-10)
        member_embs = emb_normalized[member_indices]
        dists = member_embs @ centroid_norm  # cosine similarities
        closest_local = np.argsort(dists)[::-1][:5]
        representative_keys = [member_keys[j] for j in closest_local]
        representative_texts = [verse_texts[member_indices[j]][:60] for j in closest_local]

        cluster_info[str(cid)] = {
            "cluster_id": cid,
            "size": int(cluster_counts[cid]),
            "representative_verses": representative_keys,
            "representative_texts": representative_texts,
            "verse_keys": member_keys,
        }

    # Print cluster summary
    print(f"\n    Cluster summaries (sorted by size):")
    for cid in sorted(range(N_CLUSTERS), key=lambda c: -cluster_counts[c]):
        info = cluster_info[str(cid)]
        sample = ", ".join(info["representative_verses"][:3])
        print(f"      Cluster {cid:2d}: {info['size']:4d} verses  reps: {sample}")

    # 7. Save cluster data
    cluster_output = {
        "metadata": {
            "model": used_model,
            "n_clusters": N_CLUSTERS,
            "n_verses": n_verses,
            "algorithm": "KMeans (scikit-learn)",
            "normalization": "L2 (cosine similarity space)",
            "created_at": "2026-03-19",
            "reference_verse_similarity": {
                "query": TARGET_VERSE,
                "top_5": top_similar,
            },
        },
        "verse_cluster_assignments": {verse_keys[i]: int(labels[i]) for i in range(n_verses)},
        "clusters": cluster_info,
    }

    with open(CLUSTER_PATH, "w", encoding="utf-8") as f:
        json.dump(cluster_output, f, ensure_ascii=False, indent=2)
    print(f"\n    Saved: {CLUSTER_PATH}  ({CLUSTER_PATH.stat().st_size / 1e6:.2f} MB)")

    # Final summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Model:              {used_model}")
    print(f"  Verses embedded:    {n_verses:,}")
    print(f"  Embedding shape:    {embeddings.shape}")
    print(f"  Embedding dtype:    {embeddings.dtype}")
    print(f"  Embedding file:     {EMB_PATH.stat().st_size / 1e6:.1f} MB")
    print(f"  Clusters:           {N_CLUSTERS}")
    print(f"  Files saved:")
    print(f"    {EMB_PATH}")
    print(f"    {IDX_PATH}")
    print(f"    {CLUSTER_PATH}")

    return {
        "embeddings_shape": list(embeddings.shape),
        "model": used_model,
        "top_similar_to_kursi": top_similar,
        "cluster_sizes": {str(c): int(cluster_counts[c]) for c in range(N_CLUSTERS)},
    }


if __name__ == "__main__":
    main()
