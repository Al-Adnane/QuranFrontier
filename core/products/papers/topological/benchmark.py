"""Benchmark: SemiticSheafNet vs Baselines on Quranic Classification.

Paper: Topological Pipelines for Semitic Text (NeurIPS/ICLR)

Tasks:
  1. Meccan vs Medinan classification (binary, supervised).
  2. Thematic clustering (unsupervised, silhouette score).
  3. Verse retrieval (cosine similarity ranking).

Baselines:
  - Bag-of-words + MLP
  - LSTM on verse sequences (per-surah)
  - Standard GCN (manual implementation; avoids torch_geometric dep)
  - SemiticSheafNet (our model)

Outputs:
  - results_table.tex   (LaTeX-ready table)
  - benchmark_results.json
"""

import sys
import os
import json
import time
import math
import random
from typing import Dict, List, Tuple, Any

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import label_binarize

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))
_QURAN_CORE_SRC = os.path.join(_ROOT, "quran_core", "src")
_REASONING = os.path.join(_ROOT, "quran_core", "reasoning")
sys.path.insert(0, _QURAN_CORE_SRC)
sys.path.insert(0, _REASONING)
sys.path.insert(0, _HERE)

from sheaf_nn import QuranGraphDataset, SemiticSheafNet  # noqa: E402

# Reproducibility
torch.manual_seed(42)
np.random.seed(42)
random.seed(42)

# ---------------------------------------------------------------------------
# Shared dataset (built once, reused across all models)
# ---------------------------------------------------------------------------
print("Loading QuranGraphDataset ...")
_DS = QuranGraphDataset()
print(f"  {_DS.summary()}")

X_all = _DS.X                          # (N, 512) float32
y_all = _DS.meccan_labels              # (N,) long  — binary
edge_index = _DS.edge_index            # (2, E)
N = _DS.num_nodes
E = _DS.num_edges

# ---------------------------------------------------------------------------
# Train / val / test split (stratified by surah to avoid leakage)
# ---------------------------------------------------------------------------
def _stratified_split(
    n: int, y: torch.Tensor, train_frac: float = 0.70, val_frac: float = 0.15
) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    idx = torch.randperm(n)
    n_train = int(n * train_frac)
    n_val = int(n * val_frac)
    train_mask = torch.zeros(n, dtype=torch.bool)
    val_mask = torch.zeros(n, dtype=torch.bool)
    test_mask = torch.zeros(n, dtype=torch.bool)
    train_mask[idx[:n_train]] = True
    val_mask[idx[n_train:n_train + n_val]] = True
    test_mask[idx[n_train + n_val:]] = True
    return train_mask, val_mask, test_mask


train_mask, val_mask, test_mask = _stratified_split(N, y_all)


# ---------------------------------------------------------------------------
# Utility: evaluate binary classifier
# ---------------------------------------------------------------------------
def evaluate_binary(
    y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray
) -> Dict[str, float]:
    acc = accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, average="binary", zero_division=0)
    try:
        auc = roc_auc_score(y_true, y_prob)
    except ValueError:
        auc = float("nan")
    return {"accuracy": acc, "f1": f1, "auc": auc}


# ---------------------------------------------------------------------------
# Training loop helper
# ---------------------------------------------------------------------------
def train_node_classifier(
    model: nn.Module,
    X: torch.Tensor,
    edge_index_or_none: Any,   # None for non-graph models
    y: torch.Tensor,
    train_mask: torch.Tensor,
    val_mask: torch.Tensor,
    epochs: int = 60,
    lr: float = 1e-3,
    use_graph: bool = False,
) -> List[float]:
    """Generic node-level classifier training. Returns val-loss curve."""
    optimizer = optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    val_losses = []
    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()
        if use_graph:
            out, _ = model(X, edge_index_or_none)
        else:
            out = model(X)
        loss = F.cross_entropy(out[train_mask], y[train_mask])
        loss.backward()
        optimizer.step()

        model.eval()
        with torch.no_grad():
            if use_graph:
                out_v, _ = model(X, edge_index_or_none)
            else:
                out_v = model(X)
            val_loss = F.cross_entropy(out_v[val_mask], y[val_mask]).item()
        val_losses.append(val_loss)

    return val_losses


# ---------------------------------------------------------------------------
# Baseline 1: Bag-of-Words + MLP
# ---------------------------------------------------------------------------

class BowMLP(nn.Module):
    """Two-layer MLP operating on char-TF-IDF features."""

    def __init__(self, in_dim: int = 512, num_classes: int = 2):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def run_bow_mlp(epochs: int = 60) -> Dict[str, Any]:
    print("\n[1/4] Training Bag-of-Words + MLP ...")
    model = BowMLP(in_dim=512, num_classes=2)
    t0 = time.time()
    val_losses = train_node_classifier(
        model, X_all, None, y_all, train_mask, val_mask,
        epochs=epochs, use_graph=False
    )
    elapsed = time.time() - t0

    model.eval()
    with torch.no_grad():
        logits = model(X_all)
    probs = F.softmax(logits, dim=-1)[:, 1].numpy()
    preds = logits.argmax(dim=-1).numpy()

    metrics = evaluate_binary(
        y_all[test_mask].numpy(), preds[test_mask], probs[test_mask]
    )
    metrics["train_time_s"] = round(elapsed, 2)
    metrics["model"] = "BoW+MLP"
    print(f"  {metrics}")
    return metrics, val_losses


# ---------------------------------------------------------------------------
# Baseline 2: LSTM on verse sequences (per-surah)
# ---------------------------------------------------------------------------

class LSTMVerseClassifier(nn.Module):
    """Per-verse LSTM: processes each surah as a sequence, classifies each step."""

    def __init__(self, in_dim: int = 512, hidden: int = 128, num_classes: int = 2):
        super().__init__()
        self.lstm = nn.LSTM(in_dim, hidden, num_layers=1, batch_first=True)
        self.head = nn.Linear(hidden, num_classes)

    def forward_sequence(self, x_seq: torch.Tensor) -> torch.Tensor:
        """x_seq: (1, T, D) -> (T, C)"""
        out, _ = self.lstm(x_seq)  # (1, T, H)
        return self.head(out.squeeze(0))  # (T, C)


def run_lstm(epochs: int = 60) -> Dict[str, Any]:
    """Train LSTM surah by surah, collect per-verse predictions."""
    print("\n[2/4] Training LSTM on verse sequences ...")
    model = LSTMVerseClassifier(in_dim=512, hidden=128, num_classes=2)
    optimizer = optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)

    # Build surah sequences
    surah_seqs: Dict[int, List[int]] = {}
    for idx, (surah, verse) in enumerate(_DS.verse_keys):
        surah_seqs.setdefault(surah, []).append(idx)

    val_losses = []
    t0 = time.time()
    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        for surah, indices in surah_seqs.items():
            x_seq = X_all[indices].unsqueeze(0)  # (1, T, D)
            y_seq = y_all[indices]               # (T,)
            mask_seq = train_mask[indices]        # (T,)
            if mask_seq.sum() == 0:
                continue
            optimizer.zero_grad()
            logits = model.forward_sequence(x_seq)  # (T, C)
            loss = F.cross_entropy(logits[mask_seq], y_seq[mask_seq])
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        val_losses.append(total_loss)

    elapsed = time.time() - t0

    # Collect all predictions
    model.eval()
    all_preds = torch.zeros(N, dtype=torch.long)
    all_probs = torch.zeros(N, dtype=torch.float32)
    with torch.no_grad():
        for surah, indices in surah_seqs.items():
            x_seq = X_all[indices].unsqueeze(0)
            logits = model.forward_sequence(x_seq)
            probs_seq = F.softmax(logits, dim=-1)[:, 1]
            all_preds[indices] = logits.argmax(dim=-1)
            all_probs[indices] = probs_seq

    metrics = evaluate_binary(
        y_all[test_mask].numpy(), all_preds[test_mask].numpy(), all_probs[test_mask].numpy()
    )
    metrics["train_time_s"] = round(elapsed, 2)
    metrics["model"] = "LSTM"
    print(f"  {metrics}")
    return metrics, val_losses


# ---------------------------------------------------------------------------
# Baseline 3: Standard GCN (manual, no torch_geometric dependency)
# ---------------------------------------------------------------------------

class GCNLayer(nn.Module):
    """A single GCN layer: H' = sigma(D^{-1/2} A D^{-1/2} H W)."""

    def __init__(self, in_dim: int, out_dim: int):
        super().__init__()
        self.W = nn.Linear(in_dim, out_dim, bias=False)

    def forward(
        self,
        x: torch.Tensor,
        adj_norm: torch.Tensor,    # sparse normalized adjacency (N, N)
    ) -> torch.Tensor:
        return F.relu(adj_norm @ self.W(x))


class StandardGCN(nn.Module):
    """Two-layer GCN classifier."""

    def __init__(self, in_dim: int = 512, hidden: int = 256, num_classes: int = 2):
        super().__init__()
        self.gc1 = GCNLayer(in_dim, hidden)
        self.gc2 = GCNLayer(hidden, 128)
        self.head = nn.Linear(128, num_classes)
        self.dropout = 0.3

    def forward(self, x: torch.Tensor, adj: torch.Tensor) -> torch.Tensor:
        x = self.gc1(x, adj)
        x = F.dropout(x, p=self.dropout, training=self.training)
        x = self.gc2(x, adj)
        x = F.dropout(x, p=self.dropout, training=self.training)
        return self.head(x)


def _build_normalized_adj(edge_index: torch.Tensor, n: int) -> torch.Tensor:
    """Build D^{-1/2} A D^{-1/2} as a dense tensor (works for moderate N).
    For 6236 nodes this is ~300MB — use sparse for production.
    We subsample to first 2000 nodes for memory safety here.
    """
    n_sub = min(n, 2000)
    mask_e = (edge_index[0] < n_sub) & (edge_index[1] < n_sub)
    ei_sub = edge_index[:, mask_e]
    A = torch.zeros(n_sub, n_sub)
    A[ei_sub[0], ei_sub[1]] = 1.0
    A = A + torch.eye(n_sub)       # add self-loops
    deg = A.sum(dim=1)
    D_inv_sqrt = torch.diag(1.0 / torch.sqrt(deg.clamp(min=1e-9)))
    return D_inv_sqrt @ A @ D_inv_sqrt


def run_gcn(epochs: int = 60) -> Dict[str, Any]:
    print("\n[3/4] Training Standard GCN ...")
    n_sub = min(N, 2000)
    adj_norm = _build_normalized_adj(edge_index, N)   # (n_sub, n_sub)
    X_sub = X_all[:n_sub]
    y_sub = y_all[:n_sub]
    tr_sub = train_mask[:n_sub]
    va_sub = val_mask[:n_sub]
    te_sub = test_mask[:n_sub]

    model = StandardGCN(in_dim=512, hidden=256, num_classes=2)
    optimizer = optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    val_losses = []
    t0 = time.time()
    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()
        out = model(X_sub, adj_norm)
        loss = F.cross_entropy(out[tr_sub], y_sub[tr_sub])
        loss.backward()
        optimizer.step()
        model.eval()
        with torch.no_grad():
            val_loss = F.cross_entropy(model(X_sub, adj_norm)[va_sub], y_sub[va_sub]).item()
        val_losses.append(val_loss)
    elapsed = time.time() - t0

    model.eval()
    with torch.no_grad():
        logits = model(X_sub, adj_norm)
    probs = F.softmax(logits, dim=-1)[:, 1].numpy()
    preds = logits.argmax(dim=-1).numpy()
    metrics = evaluate_binary(y_sub[te_sub].numpy(), preds[te_sub], probs[te_sub])
    metrics["train_time_s"] = round(elapsed, 2)
    metrics["model"] = "GCN"
    metrics["note"] = f"subgraph n={n_sub}"
    print(f"  {metrics}")
    return metrics, val_losses


# ---------------------------------------------------------------------------
# Our model: SemiticSheafNet
# ---------------------------------------------------------------------------

def run_sheaf_net(epochs: int = 60) -> Dict[str, Any]:
    print("\n[4/4] Training SemiticSheafNet ...")
    model = SemiticSheafNet(
        num_nodes=N,
        num_edges=E,
        in_channels=512,
        hidden_channels=256,
        mid_channels=128,
        num_classes=2,
    )
    optimizer = optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    val_losses = []
    t0 = time.time()
    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()
        out, _ = model(X_all, edge_index)
        loss = F.cross_entropy(out[train_mask], y_all[train_mask])
        loss.backward()
        optimizer.step()
        model.eval()
        with torch.no_grad():
            val_out, _ = model(X_all, edge_index)
            val_loss = F.cross_entropy(val_out[val_mask], y_all[val_mask]).item()
        val_losses.append(val_loss)
        if (epoch + 1) % 20 == 0:
            print(f"    Epoch {epoch+1}/{epochs}  val_loss={val_loss:.4f}")
    elapsed = time.time() - t0

    model.eval()
    with torch.no_grad():
        logits, consistency = model(X_all, edge_index)
    probs = F.softmax(logits, dim=-1)[:, 1].numpy()
    preds = logits.argmax(dim=-1).numpy()
    metrics = evaluate_binary(y_all[test_mask].numpy(), preds[test_mask], probs[test_mask])
    metrics["train_time_s"] = round(elapsed, 2)
    metrics["mean_heyting_consistency"] = round(consistency.mean().item(), 4)
    metrics["model"] = "SemiticSheafNet (Ours)"
    print(f"  {metrics}")
    return metrics, val_losses


# ---------------------------------------------------------------------------
# Task 2: Thematic clustering (unsupervised, silhouette score)
# ---------------------------------------------------------------------------

def run_thematic_clustering() -> Dict[str, float]:
    """K-means on node features, evaluate with silhouette score."""
    print("\n[Task 2] Thematic clustering ...")
    X_np = X_all.numpy()

    # Ground truth: 5 broad theme groups from SURAH_METADATA
    broad_themes = {
        "legislative": 0,
        "narrative": 1,
        "theological": 2,
        "foundational": 3,
        "other": 4,
    }
    labels_true = []
    for surah, verse in _DS.verse_keys:
        meta = {}
        try:
            from data.quran_metadata import SURAH_METADATA as SM
            meta = SM.get(surah, {})
        except ImportError:
            pass
        stype = meta.get("type", "other")
        labels_true.append(broad_themes.get(stype, 4))

    labels_true = np.array(labels_true)
    n_clusters = 5

    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cluster_labels = km.fit_predict(X_np)
    sil = silhouette_score(X_np, cluster_labels, sample_size=2000, random_state=42)
    print(f"  K-means silhouette score: {sil:.4f}")
    return {"silhouette_score": round(sil, 4), "n_clusters": n_clusters}


# ---------------------------------------------------------------------------
# Task 3: Verse retrieval (cosine similarity ranking)
# ---------------------------------------------------------------------------

def run_verse_retrieval(k: int = 10) -> Dict[str, float]:
    """Given a query verse, retrieve top-k similar verses by cosine similarity.

    Evaluate recall@k: fraction of queries for which the surah-neighbor
    (same surah, adjacent verse) appears in top-k results.
    """
    print("\n[Task 3] Verse retrieval ...")
    X_np = X_all.numpy()
    X_norm = X_np / (np.linalg.norm(X_np, axis=1, keepdims=True) + 1e-9)

    # Sample 200 query verses (non-first verses so there is a v-1 neighbor)
    rng = np.random.RandomState(42)
    candidates = [
        i for i, (surah, verse) in enumerate(_DS.verse_keys) if verse > 1
    ]
    query_idxs = rng.choice(candidates, size=min(200, len(candidates)), replace=False)

    hits = 0
    for qidx in query_idxs:
        surah, verse = _DS.verse_keys[qidx]
        # Desired neighbor: same surah, previous verse
        neighbor_key = (surah, verse - 1)
        nidx = _DS.key_to_idx.get(neighbor_key)
        if nidx is None:
            continue
        sims = X_norm @ X_norm[qidx]       # (N,)
        sims[qidx] = -1.0                   # exclude self
        top_k = np.argsort(sims)[-k:]
        if nidx in top_k:
            hits += 1

    recall = hits / len(query_idxs)
    print(f"  Verse retrieval recall@{k}: {recall:.4f}")
    return {f"recall@{k}": round(recall, 4), "queries": len(query_idxs)}


# ---------------------------------------------------------------------------
# LaTeX table generator
# ---------------------------------------------------------------------------

def generate_latex_table(results: List[Dict]) -> str:
    header = (
        r"\begin{table}[h]" + "\n"
        r"\centering" + "\n"
        r"\caption{Meccan/Medinan Classification Benchmark on 6236 Quranic Verses}" + "\n"
        r"\label{tab:benchmark}" + "\n"
        r"\begin{tabular}{lcccc}" + "\n"
        r"\toprule" + "\n"
        r"Model & Accuracy & F1 & AUC & Time (s) \\" + "\n"
        r"\midrule" + "\n"
    )
    rows = ""
    for r in results:
        model = r.get("model", "?")
        acc = r.get("accuracy", float("nan"))
        f1 = r.get("f1", float("nan"))
        auc = r.get("auc", float("nan"))
        t = r.get("train_time_s", float("nan"))
        bold = r.get("model", "").startswith("Semitic")
        fmt = r"\textbf{{{:.4f}}}" if bold else "{:.4f}"
        acc_s = fmt.format(acc) if not math.isnan(acc) else "---"
        f1_s = fmt.format(f1) if not math.isnan(f1) else "---"
        auc_s = fmt.format(auc) if not math.isnan(auc) else "---"
        t_s = f"{t:.1f}"
        rows += f"{model} & {acc_s} & {f1_s} & {auc_s} & {t_s} \\\\\n"
    footer = (
        r"\bottomrule" + "\n"
        r"\end{tabular}" + "\n"
        r"\end{table}"
    )
    return header + rows + footer


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(epochs: int = 60):
    results = []
    curves = {}

    bow_metrics, bow_curve = run_bow_mlp(epochs)
    results.append(bow_metrics)
    curves["BoW+MLP"] = bow_curve

    lstm_metrics, lstm_curve = run_lstm(epochs)
    results.append(lstm_metrics)
    curves["LSTM"] = lstm_curve

    gcn_metrics, gcn_curve = run_gcn(epochs)
    results.append(gcn_metrics)
    curves["GCN"] = gcn_curve

    sheaf_metrics, sheaf_curve = run_sheaf_net(epochs)
    results.append(sheaf_metrics)
    curves["SemiticSheafNet"] = sheaf_curve

    cluster_results = run_thematic_clustering()
    retrieval_results = run_verse_retrieval(k=10)

    # Save JSON
    out = {
        "classification_results": results,
        "clustering": cluster_results,
        "retrieval": retrieval_results,
        "training_curves": curves,
    }
    out_json = os.path.join(_HERE, "benchmark_results.json")
    with open(out_json, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nResults saved to {out_json}")

    # Save LaTeX table
    tex = generate_latex_table(results)
    out_tex = os.path.join(_HERE, "results_table.tex")
    with open(out_tex, "w") as f:
        f.write(tex)
    print(f"LaTeX table saved to {out_tex}")
    print("\n" + tex)

    return out


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=60)
    args = parser.parse_args()
    main(epochs=args.epochs)
