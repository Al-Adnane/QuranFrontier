"""Persistent Homology Analysis of Quranic Surahs.

Paper: Topological Pipelines for Semitic Text (NeurIPS/ICLR)

Uses the REAL persistent_homology.py from:
  quran_core/src/topology/persistent_homology.py

Computes:
  - Betti numbers (beta_0, beta_1) for all 114 surahs.
  - Identifies topologically unique surahs (outliers by Betti profile).
  - Correlates Betti numbers with linguistic features (verse count, revelation type).
  - Generates publication-quality matplotlib figures:
      homology_betti_heatmap.pdf
      homology_persistence_diagrams.pdf
      homology_betti_correlation.pdf
      homology_surah_topology.pdf
"""

import sys
import os
import math
import json
from typing import Dict, List, Tuple, Optional

import numpy as np
import matplotlib
matplotlib.use("Agg")   # non-interactive backend for paper figures
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import Patch
import seaborn as sns

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))
_TOPOLOGY_SRC = os.path.join(_ROOT, "quran_core", "src")
sys.path.insert(0, _TOPOLOGY_SRC)

# ---------------------------------------------------------------------------
# Import real persistent_homology module
# ---------------------------------------------------------------------------
try:
    from topology.persistent_homology import (  # type: ignore
        PersistenceDiagram,
        PersistencePair,
        _vietoris_rips_persistence,
        _build_surah_order_complex,
    )
    _REAL_HOMOLOGY = True
    print("[homology_analysis] Using REAL persistent_homology module.")
except ImportError as e:
    print(f"[homology_analysis] Warning: could not import persistent_homology: {e}")
    print("[homology_analysis] Falling back to standalone implementation.")
    _REAL_HOMOLOGY = False

# ---------------------------------------------------------------------------
# Import Quran metadata
# ---------------------------------------------------------------------------
try:
    from data.quran_metadata import VERSE_COUNTS, SURAH_METADATA  # type: ignore
except ImportError:
    VERSE_COUNTS = {
        1: 7, 2: 286, 3: 200, 4: 176, 5: 120, 6: 165, 7: 206, 8: 75,
        9: 129, 10: 109, 11: 123, 12: 111, 13: 43, 14: 52, 15: 99, 16: 128,
        17: 111, 18: 110, 19: 98, 20: 135, 21: 112, 22: 78, 23: 118, 24: 64,
        25: 77, 26: 227, 27: 93, 28: 88, 29: 69, 30: 60, 31: 34, 32: 30,
        33: 73, 34: 54, 35: 45, 36: 83, 37: 182, 38: 88, 39: 75, 40: 85,
        41: 54, 42: 53, 43: 89, 44: 59, 45: 37, 46: 35, 47: 38, 48: 29,
        49: 18, 50: 45, 51: 60, 52: 49, 53: 62, 54: 55, 55: 78, 56: 96,
        57: 29, 58: 22, 59: 24, 60: 13, 61: 14, 62: 11, 63: 11, 64: 18,
        65: 12, 66: 12, 67: 30, 68: 52, 69: 52, 70: 44, 71: 28, 72: 28,
        73: 20, 74: 56, 75: 40, 76: 31, 77: 50, 78: 40, 79: 46, 80: 42,
        81: 29, 82: 19, 83: 36, 84: 25, 85: 22, 86: 17, 87: 19, 88: 26,
        89: 30, 90: 20, 91: 15, 92: 21, 93: 11, 94: 8, 95: 8, 96: 19,
        97: 5, 98: 8, 99: 8, 100: 11, 101: 11, 102: 8, 103: 3, 104: 9,
        105: 5, 106: 4, 107: 7, 108: 3, 109: 6, 110: 3, 111: 5, 112: 4,
        113: 5, 114: 6,
    }
    SURAH_METADATA = {}

# ---------------------------------------------------------------------------
# Standalone fallback homology (used when frontierqu not installed)
# ---------------------------------------------------------------------------
if not _REAL_HOMOLOGY:
    from dataclasses import dataclass, field

    @dataclass
    class PersistencePair:
        dimension: int
        birth: float
        death: float

        @property
        def persistence(self):
            if self.death == float("inf"):
                return float("inf")
            return self.death - self.birth

    @dataclass
    class PersistenceDiagram:
        pairs: List = field(default_factory=list)

        def betti(self, dimension: int) -> int:
            alive = [p for p in self.pairs if p.dimension == dimension]
            if dimension == 0:
                return max(len([p for p in alive if p.death == float("inf")]), 1)
            return len([p for p in alive if p.death == float("inf")])

        def filter_by_dimension(self, dim: int) -> List:
            return [p for p in self.pairs if p.dimension == dim]

    def _vietoris_rips_persistence(dist, edges):
        n = dist.shape[0]
        pairs = []
        parent = list(range(n))
        rank = [0] * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x, y):
            rx, ry = find(x), find(y)
            if rx == ry:
                return False
            if rank[rx] < rank[ry]:
                rx, ry = ry, rx
            parent[ry] = rx
            if rank[rx] == rank[ry]:
                rank[rx] += 1
            return True

        edge_weights = [(dist[i, j], i, j) for i, j in edges]
        edge_weights.sort()
        components = n
        for weight, i, j in edge_weights:
            if union(i, j):
                pairs.append(PersistencePair(0, 0.0, weight))
                components -= 1
        for _ in range(components):
            pairs.append(PersistencePair(0, 0.0, float("inf")))

        parent2 = list(range(n))
        rank2 = [0] * n

        def find2(x):
            while parent2[x] != x:
                parent2[x] = parent2[parent2[x]]
                x = parent2[x]
            return x

        def union2(x, y):
            rx, ry = find2(x), find2(y)
            if rx == ry:
                return False
            if rank2[rx] < rank2[ry]:
                rx, ry = ry, rx
            parent2[ry] = rx
            if rank2[rx] == rank2[ry]:
                rank2[rx] += 1
            return True

        for weight, i, j in edge_weights:
            if find2(i) == find2(j):
                pairs.append(PersistencePair(1, weight, weight + 0.5))
            else:
                union2(i, j)
        return PersistenceDiagram(pairs=pairs)


# ---------------------------------------------------------------------------
# Per-surah homology computation
# ---------------------------------------------------------------------------

def _build_surah_complex(surah: int) -> Tuple[np.ndarray, List[Tuple[int, int]]]:
    """Build the simplicial complex for a single surah.

    Vertices: verses 1..V_s.
    Edges: sequential (v, v+1) with distance 1.0.
           Occasional long-range edges (|i-j| == 5) with distance 1.5.
    """
    V = VERSE_COUNTS.get(surah, 1)
    if V < 2:
        return np.array([[0.0]]), []
    dist = np.full((V, V), 2.0)
    np.fill_diagonal(dist, 0.0)
    edges = []
    for i in range(V - 1):
        dist[i, i + 1] = 1.0
        dist[i + 1, i] = 1.0
        edges.append((i, i + 1))
    # Long-range connections at stride 5
    for i in range(V - 5):
        j = i + 5
        if dist[i, j] > 1.5:
            dist[i, j] = 1.5
            dist[j, i] = 1.5
    return dist, edges


def compute_surah_betti_numbers() -> Dict[int, Dict[str, int]]:
    """Compute Betti numbers for all 114 surahs."""
    print("Computing Betti numbers for 114 surahs ...")
    results = {}
    for surah in range(1, 115):
        dist, edges = _build_surah_complex(surah)
        if len(edges) == 0:
            results[surah] = {"beta0": 1, "beta1": 0, "n_pairs": 0}
            continue
        diag = _vietoris_rips_persistence(dist, edges)
        b0 = diag.betti(0)
        b1 = diag.betti(1)
        results[surah] = {
            "beta0": b0,
            "beta1": b1,
            "n_pairs": len(diag.pairs),
            "diagram": diag,
        }
    return results


# ---------------------------------------------------------------------------
# Feature extraction for correlation analysis
# ---------------------------------------------------------------------------

def extract_linguistic_features() -> Dict[int, Dict]:
    """Extract numeric linguistic features per surah."""
    meccan_types = {"MECCAN_EARLY", "MECCAN_LATE", "MECCAN"}
    feats = {}
    for surah, vc in VERSE_COUNTS.items():
        meta = SURAH_METADATA.get(surah, {})
        revelation = meta.get("revelation", "UNKNOWN")
        is_meccan = 1 if any(m in revelation for m in meccan_types) else 0
        feats[surah] = {
            "verse_count": vc,
            "is_meccan": is_meccan,
            "surah_position": surah,
            "log_verse_count": math.log1p(vc),
        }
    return feats


def find_topologically_unique_surahs(
    betti: Dict[int, Dict], top_n: int = 10
) -> List[Tuple[int, float]]:
    """Find surahs with most unusual Betti profiles (L2 distance from mean)."""
    vectors = np.array([[betti[s]["beta0"], betti[s]["beta1"]] for s in range(1, 115)])
    mean = vectors.mean(axis=0)
    dists = np.linalg.norm(vectors - mean, axis=1)
    idx_sorted = np.argsort(dists)[::-1]
    return [(int(idx_sorted[i]) + 1, float(dists[idx_sorted[i]])) for i in range(top_n)]


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

FIG_DIR = _HERE


def fig_betti_heatmap(betti: Dict[int, Dict], out: str = "homology_betti_heatmap.pdf"):
    """Heatmap of beta0 and beta1 across all 114 surahs."""
    b0 = [betti[s]["beta0"] for s in range(1, 115)]
    b1 = [betti[s]["beta1"] for s in range(1, 115)]
    data = np.array([b0, b1])   # (2, 114)

    fig, ax = plt.subplots(figsize=(18, 3))
    sns.heatmap(
        data, ax=ax, cmap="viridis", yticklabels=["β₀", "β₁"],
        xticklabels=[str(s) if s % 10 == 0 else "" for s in range(1, 115)],
        cbar_kws={"label": "Betti number"},
    )
    ax.set_title("Betti Numbers β₀ and β₁ for All 114 Surahs", fontsize=14)
    ax.set_xlabel("Surah Number")
    plt.tight_layout()
    path = os.path.join(FIG_DIR, out)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path}")


def fig_persistence_diagrams(
    betti: Dict[int, Dict],
    surah_sample: Optional[List[int]] = None,
    out: str = "homology_persistence_diagrams.pdf",
):
    """Persistence diagrams for a representative sample of surahs."""
    if surah_sample is None:
        # Choose: Al-Baqarah (2, longest), Al-Ikhlas (112, shortest),
        # Al-Kahf (18, narrative), Al-Fatihah (1, foundational),
        # Yasin (36, heart of Quran), An-Nahl (16, theological)
        surah_sample = [1, 2, 18, 36, 112, 114]

    n = len(surah_sample)
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    axes = axes.flatten()

    colors = {0: "#2196F3", 1: "#F44336"}
    for ax, surah in zip(axes, surah_sample):
        info = betti.get(surah, {})
        diag = info.get("diagram")
        name = SURAH_METADATA.get(surah, {}).get("name_en", f"Surah {surah}")

        if diag is None:
            ax.text(0.5, 0.5, "No diagram", ha="center", va="center", transform=ax.transAxes)
            ax.set_title(f"S{surah}: {name}")
            continue

        max_val = 2.5
        for p in diag.pairs:
            birth = p.birth
            death = min(p.death, max_val) if p.death != float("inf") else max_val
            marker = "^" if p.death == float("inf") else "o"
            ax.scatter(birth, death, c=colors.get(p.dimension, "gray"),
                       marker=marker, s=40, alpha=0.7,
                       label=f"H{p.dimension}" if p.dimension in [0, 1] else "")

        ax.plot([0, max_val], [0, max_val], "k--", lw=0.8, alpha=0.5)
        ax.set_xlim(-0.1, max_val + 0.1)
        ax.set_ylim(-0.1, max_val + 0.1)
        ax.set_xlabel("Birth")
        ax.set_ylabel("Death")
        ax.set_title(f"S{surah}: {name} (β₀={info['beta0']}, β₁={info['beta1']})")

        handles = [Patch(color=colors[d], label=f"H{d}") for d in [0, 1]]
        ax.legend(handles=handles, fontsize=7, loc="lower right")

    plt.suptitle("Persistence Diagrams for Representative Surahs", fontsize=13, y=1.01)
    plt.tight_layout()
    path = os.path.join(FIG_DIR, out)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path}")


def fig_betti_correlation(
    betti: Dict[int, Dict],
    feats: Dict[int, Dict],
    out: str = "homology_betti_correlation.pdf",
):
    """Scatter plots: Betti numbers vs linguistic features."""
    surahs = list(range(1, 115))
    b0 = [betti[s]["beta0"] for s in surahs]
    b1 = [betti[s]["beta1"] for s in surahs]
    vc = [feats[s]["verse_count"] for s in surahs]
    log_vc = [feats[s]["log_verse_count"] for s in surahs]
    is_meccan = [feats[s]["is_meccan"] for s in surahs]
    colors = ["#2196F3" if m else "#F44336" for m in is_meccan]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    # Panel 1: beta0 vs log(verse_count)
    axes[0].scatter(log_vc, b0, c=colors, alpha=0.7, s=30)
    axes[0].set_xlabel("log(verse count)")
    axes[0].set_ylabel("β₀ (connected components)")
    axes[0].set_title("β₀ vs Verse Count")
    r0 = np.corrcoef(log_vc, b0)[0, 1]
    axes[0].annotate(f"r = {r0:.3f}", xy=(0.05, 0.92), xycoords="axes fraction", fontsize=9)

    # Panel 2: beta1 vs log(verse_count)
    axes[1].scatter(log_vc, b1, c=colors, alpha=0.7, s=30)
    axes[1].set_xlabel("log(verse count)")
    axes[1].set_ylabel("β₁ (independent cycles)")
    axes[1].set_title("β₁ vs Verse Count")
    r1 = np.corrcoef(log_vc, b1)[0, 1]
    axes[1].annotate(f"r = {r1:.3f}", xy=(0.05, 0.92), xycoords="axes fraction", fontsize=9)

    # Panel 3: beta0 vs surah position (revelation era colour-coded)
    axes[2].scatter(surahs, b0, c=colors, alpha=0.7, s=30)
    axes[2].set_xlabel("Surah number")
    axes[2].set_ylabel("β₀")
    axes[2].set_title("β₀ vs Surah Position")
    handles = [
        Patch(color="#2196F3", label="Meccan"),
        Patch(color="#F44336", label="Medinan"),
    ]
    axes[2].legend(handles=handles, fontsize=8)

    plt.suptitle("Betti Numbers vs Linguistic Features", fontsize=12, y=1.02)
    plt.tight_layout()
    path = os.path.join(FIG_DIR, out)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path}")

    return {"r_beta0_log_vc": round(r0, 4), "r_beta1_log_vc": round(r1, 4)}


def fig_surah_topology_summary(
    betti: Dict[int, Dict],
    unique_surahs: List[Tuple[int, float]],
    out: str = "homology_surah_topology.pdf",
):
    """Bar chart of Betti numbers + topological uniqueness ranking."""
    surahs = list(range(1, 115))
    b0 = [betti[s]["beta0"] for s in surahs]
    b1 = [betti[s]["beta1"] for s in surahs]

    fig = plt.figure(figsize=(16, 8))
    gs = gridspec.GridSpec(2, 2, figure=fig)

    # Top: Betti 0 bar chart
    ax0 = fig.add_subplot(gs[0, :])
    ax0.bar(surahs, b0, color="#2196F3", alpha=0.8, label="β₀")
    ax0.bar(surahs, b1, color="#F44336", alpha=0.8, label="β₁", bottom=b0)
    ax0.set_xlabel("Surah Number")
    ax0.set_ylabel("Betti Number")
    ax0.set_title("Betti Numbers for All 114 Surahs")
    ax0.legend()
    ax0.set_xlim(0.5, 114.5)

    # Bottom left: Topologically unique surahs
    ax1 = fig.add_subplot(gs[1, 0])
    unique_ids = [s for s, _ in unique_surahs[:10]]
    unique_scores = [d for _, d in unique_surahs[:10]]
    names = [SURAH_METADATA.get(s, {}).get("name_en", f"S{s}") for s in unique_ids]
    bars = ax1.barh(range(10), unique_scores[::-1], color="#9C27B0", alpha=0.8)
    ax1.set_yticks(range(10))
    ax1.set_yticklabels([f"S{s}: {n}" for s, n in zip(reversed(unique_ids), reversed(names))],
                        fontsize=8)
    ax1.set_xlabel("Topological Distinctiveness (L2 from mean Betti)")
    ax1.set_title("Top 10 Topologically Unique Surahs")

    # Bottom right: 2D Betti scatter
    ax2 = fig.add_subplot(gs[1, 1])
    ax2.scatter(b0, b1, alpha=0.5, s=20, c=surahs, cmap="plasma")
    for s, _ in unique_surahs[:5]:
        ax2.annotate(
            f"S{s}", (betti[s]["beta0"], betti[s]["beta1"]),
            fontsize=7, ha="center", va="bottom",
        )
    ax2.set_xlabel("β₀")
    ax2.set_ylabel("β₁")
    ax2.set_title("β₀ vs β₁ Phase Space")

    plt.suptitle("Topological Analysis of the Quran's 114 Surahs", fontsize=13)
    plt.tight_layout()
    path = os.path.join(FIG_DIR, out)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("Persistent Homology Analysis")
    print("=" * 60)

    betti = compute_surah_betti_numbers()
    feats = extract_linguistic_features()
    unique = find_topologically_unique_surahs(betti, top_n=10)

    print("\nTop 10 topologically unique surahs:")
    for surah, score in unique:
        name = SURAH_METADATA.get(surah, {}).get("name_en", f"Surah {surah}")
        b0 = betti[surah]["beta0"]
        b1 = betti[surah]["beta1"]
        print(f"  S{surah:3d} {name:25s}  β₀={b0}  β₁={b1}  dist={score:.4f}")

    print("\nGenerating figures ...")
    fig_betti_heatmap(betti)
    fig_persistence_diagrams(betti)
    corr = fig_betti_correlation(betti, feats)
    fig_surah_topology_summary(betti, unique)

    # Save JSON results
    summary = {
        "betti_numbers": {
            str(s): {"beta0": betti[s]["beta0"], "beta1": betti[s]["beta1"]}
            for s in range(1, 115)
        },
        "topologically_unique": [
            {"surah": s, "name": SURAH_METADATA.get(s, {}).get("name_en", ""), "score": d}
            for s, d in unique
        ],
        "correlations": corr,
    }
    out_json = os.path.join(FIG_DIR, "homology_results.json")
    with open(out_json, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nResults saved to {out_json}")

    # Print stat summary
    b0_arr = [betti[s]["beta0"] for s in range(1, 115)]
    b1_arr = [betti[s]["beta1"] for s in range(1, 115)]
    print(f"\nβ₀: mean={np.mean(b0_arr):.2f}  std={np.std(b0_arr):.2f}  "
          f"min={min(b0_arr)}  max={max(b0_arr)}")
    print(f"β₁: mean={np.mean(b1_arr):.2f}  std={np.std(b1_arr):.2f}  "
          f"min={min(b1_arr)}  max={max(b1_arr)}")
    print(f"Correlation β₀ vs log(verse_count): {corr['r_beta0_log_vc']}")
    print(f"Correlation β₁ vs log(verse_count): {corr['r_beta1_log_vc']}")
    print("\nDone.")


if __name__ == "__main__":
    main()
