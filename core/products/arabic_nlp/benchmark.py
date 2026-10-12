#!/usr/bin/env python3
"""
Benchmark: LTC vs LSTM vs GRU on Arabic root classification.

Uses the 40 root science modules as ground-truth label vocabulary.

Metrics reported:
  - Top-1 accuracy
  - Macro-F1
  - Convergence speed (epoch at which val_acc first exceeds 50 %)
  - Parameter count
  - Inference time per batch

Usage:
    python benchmark.py [--epochs 15] [--batch_size 32] [--runs 3]

Output:
  - Console table
  - benchmark_results.json
  - benchmark_curves.png  (accuracy curves per model)
"""

import argparse
import sys
import os
import json
import time
from copy import deepcopy
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split

# ── local imports ──────────────────────────────────────────────────────────────
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from liquid_cell import (
    LiquidMorphologyModel,
    MorphologyDataset,
    NUM_ROOTS,
    ROOT_MODULES,
    VOCAB_SIZE,
    PAD_IDX,
    DB_PATH,
)


# ─────────────────────────────────────────────
# Baseline models (LSTM & GRU)
# ─────────────────────────────────────────────

class RNNMorphologyModel(nn.Module):
    """
    Standard LSTM or GRU baseline for Arabic root classification.

    Same embedding + output head as LiquidMorphologyModel so the
    comparison is fair — only the recurrent core differs.
    """

    def __init__(
        self,
        rnn_type:    str   = "LSTM",   # "LSTM" or "GRU"
        embed_dim:   int   = 32,
        hidden_size: int   = 64,
        num_layers:  int   = 2,
        num_classes: int   = NUM_ROOTS,
        dropout:     float = 0.2,
    ) -> None:
        super().__init__()
        self.rnn_type = rnn_type.upper()

        self.embedding = nn.Embedding(
            num_embeddings=VOCAB_SIZE,
            embedding_dim=embed_dim,
            padding_idx=PAD_IDX,
        )

        rnn_cls = nn.LSTM if self.rnn_type == "LSTM" else nn.GRU
        self.rnn = rnn_cls(
            input_size=embed_dim,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )

        self.dropout    = nn.Dropout(p=dropout)
        self.output_head = nn.Linear(hidden_size, num_classes)

        self._init_weights()

    def _init_weights(self) -> None:
        for name, param in self.rnn.named_parameters():
            if "weight" in name:
                nn.init.orthogonal_(param)
            elif "bias" in name:
                nn.init.zeros_(param)

    def forward(self, char_sequence: torch.Tensor) -> torch.Tensor:
        x = self.embedding(char_sequence)  # (B, T, E)

        if self.rnn_type == "LSTM":
            out, (h_n, _) = self.rnn(x)
        else:
            out, h_n = self.rnn(x)

        # Last layer, last step
        final_h = h_n[-1]           # (B, H)
        final_h = self.dropout(final_h)
        return self.output_head(final_h)


# ─────────────────────────────────────────────
# Training helpers (shared)
# ─────────────────────────────────────────────

def _accuracy(logits: torch.Tensor, labels: torch.Tensor) -> float:
    return float((logits.argmax(-1) == labels).float().mean())


def _macro_f1(logits: torch.Tensor, labels: torch.Tensor, num_classes: int) -> float:
    """Compute macro-averaged F1 (pure PyTorch, no sklearn required)."""
    preds = logits.argmax(-1)
    f1_per_class = []
    for c in range(num_classes):
        tp = ((preds == c) & (labels == c)).sum().float()
        fp = ((preds == c) & (labels != c)).sum().float()
        fn = ((preds != c) & (labels == c)).sum().float()
        prec = tp / (tp + fp + 1e-9)
        rec  = tp / (tp + fn + 1e-9)
        f1   = 2 * prec * rec / (prec + rec + 1e-9)
        f1_per_class.append(f1.item())
    return sum(f1_per_class) / len(f1_per_class)


def _train_one_epoch(model, loader, optimizer, criterion, device):
    model.train()
    losses, accs = [], []
    for tokens, labels in loader:
        tokens, labels = tokens.to(device), labels.to(device)
        optimizer.zero_grad()
        logits = model(tokens)
        loss = criterion(logits, labels)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 5.0)
        optimizer.step()
        losses.append(loss.item())
        accs.append(_accuracy(logits, labels))
    return sum(losses) / len(losses), sum(accs) / len(accs)


@torch.no_grad()
def _evaluate(model, loader, criterion, device):
    model.eval()
    losses, accs, f1s = [], [], []
    for tokens, labels in loader:
        tokens, labels = tokens.to(device), labels.to(device)
        logits = model(tokens)
        losses.append(criterion(logits, labels).item())
        accs.append(_accuracy(logits, labels))
        f1s.append(_macro_f1(logits, labels, NUM_ROOTS))
    return (
        sum(losses) / len(losses),
        sum(accs) / len(accs),
        sum(f1s) / len(f1s),
    )


def _convergence_epoch(val_accs: List[float], threshold: float = 0.50) -> Optional[int]:
    """Epoch (1-indexed) at which val_acc first exceeds threshold."""
    for i, acc in enumerate(val_accs):
        if acc >= threshold:
            return i + 1
    return None  # never reached


def _inference_time_ms(model, loader, device) -> float:
    """Mean batch inference time in milliseconds."""
    model.eval()
    times = []
    with torch.no_grad():
        for tokens, _ in loader:
            tokens = tokens.to(device)
            t0 = time.perf_counter()
            _ = model(tokens)
            times.append((time.perf_counter() - t0) * 1000)
            if len(times) >= 20:
                break
    return sum(times) / len(times) if times else 0.0


# ─────────────────────────────────────────────
# Per-model benchmark run
# ─────────────────────────────────────────────

def benchmark_model(
    model:       nn.Module,
    model_name:  str,
    train_loader: DataLoader,
    val_loader:   DataLoader,
    epochs:       int,
    lr:           float,
    device:       torch.device,
) -> Dict:
    """Train one model and collect all metrics."""
    model = model.to(device)
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=epochs, eta_min=lr * 0.05
    )

    n_params = sum(p.numel() for p in model.parameters() if p.requires_grad)

    val_accs: List[float] = []
    val_f1s:  List[float] = []
    val_losses: List[float] = []
    train_accs: List[float] = []

    print(f"\n  — {model_name} ({n_params:,} params) —")
    print(f"    {'Ep':>3} | {'TrAcc':>6} | {'VaAcc':>6} | {'MacF1':>6} |")
    print(f"    " + "-" * 35)

    t_start = time.time()
    for epoch in range(1, epochs + 1):
        _, tr_acc = _train_one_epoch(model, train_loader, optimizer, criterion, device)
        va_loss, va_acc, va_f1 = _evaluate(model, val_loader, criterion, device)
        scheduler.step()

        train_accs.append(tr_acc)
        val_accs.append(va_acc)
        val_f1s.append(va_f1)
        val_losses.append(va_loss)

        print(f"    {epoch:>3} | {tr_acc:>5.1%} | {va_acc:>5.1%} | {va_f1:>5.3f} |")

    total_time = time.time() - t_start

    # Inference speed
    infer_ms = _inference_time_ms(model, val_loader, device)

    return {
        "model": model_name,
        "n_params": n_params,
        "final_val_acc":   round(val_accs[-1],  4),
        "best_val_acc":    round(max(val_accs), 4),
        "final_macro_f1":  round(val_f1s[-1],   4),
        "best_macro_f1":   round(max(val_f1s),  4),
        "convergence_epoch_50pct": _convergence_epoch(val_accs, 0.50),
        "convergence_epoch_70pct": _convergence_epoch(val_accs, 0.70),
        "training_time_s": round(total_time, 2),
        "inference_ms_per_batch": round(infer_ms, 3),
        "val_acc_history":  [round(a, 4) for a in val_accs],
        "train_acc_history":[round(a, 4) for a in train_accs],
        "val_f1_history":   [round(f, 4) for f in val_f1s],
    }


# ─────────────────────────────────────────────
# Report formatting
# ─────────────────────────────────────────────

def print_comparison_table(results: List[Dict]) -> None:
    cols = ["model", "n_params", "best_val_acc", "best_macro_f1",
            "convergence_epoch_50pct", "inference_ms_per_batch"]
    header = (
        f"  {'Model':<22} | {'Params':>8} | {'BestAcc':>7} | "
        f"{'MacroF1':>7} | {'Conv@50%':>8} | {'Infer ms':>8}"
    )
    print("\n" + "=" * 74)
    print("  BENCHMARK RESULTS: LTC vs LSTM vs GRU — Arabic Root Classification")
    print("=" * 74)
    print(header)
    print("  " + "-" * 71)
    for r in results:
        conv = r["convergence_epoch_50pct"]
        conv_str = str(conv) if conv else ">"+ str(len(r["val_acc_history"]))
        print(
            f"  {r['model']:<22} | {r['n_params']:>8,} | {r['best_val_acc']:>6.1%} | "
            f"{r['best_macro_f1']:>7.4f} | {conv_str:>8} | {r['inference_ms_per_batch']:>7.2f}ms"
        )
    print("=" * 74)

    # Winner analysis
    best_acc_model = max(results, key=lambda r: r["best_val_acc"])
    best_f1_model  = max(results, key=lambda r: r["best_macro_f1"])
    fastest_model  = min(
        [r for r in results if r["convergence_epoch_50pct"]],
        key=lambda r: r["convergence_epoch_50pct"],
        default=None,
    )
    print(f"\n  Best Accuracy  : {best_acc_model['model']} ({best_acc_model['best_val_acc']:.1%})")
    print(f"  Best Macro-F1  : {best_f1_model['model']}  ({best_f1_model['best_macro_f1']:.4f})")
    if fastest_model:
        print(f"  Fastest Conv.  : {fastest_model['model']} (epoch {fastest_model['convergence_epoch_50pct']})")


def plot_benchmark(results: List[Dict], out_dir: Path) -> None:
    """Save accuracy curves for all models."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle("Benchmark: LTC vs LSTM vs GRU — Arabic Root Classification (40 roots)", fontsize=13)

        colors = ["steelblue", "coral", "seagreen"]
        markers = ["o", "s", "^"]

        for i, r in enumerate(results):
            epochs = range(1, len(r["val_acc_history"]) + 1)
            axes[0].plot(epochs, r["val_acc_history"],  label=r["model"],
                         color=colors[i], marker=markers[i], markevery=2)
            axes[1].plot(epochs, r["val_f1_history"],   label=r["model"],
                         color=colors[i], marker=markers[i], markevery=2)

        axes[0].set_title("Validation Accuracy")
        axes[0].set_xlabel("Epoch")
        axes[0].set_ylabel("Top-1 Accuracy")
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)

        axes[1].set_title("Validation Macro-F1")
        axes[1].set_xlabel("Epoch")
        axes[1].set_ylabel("Macro-F1")
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "benchmark_curves.png"
        plt.savefig(str(out_path), dpi=120, bbox_inches="tight")
        plt.close(fig)
        print(f"\n  Benchmark curves saved → {out_path}")

    except ImportError:
        print("  matplotlib not available — skipping plot")


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main(args: argparse.Namespace) -> None:
    device = torch.device(
        "cuda" if torch.cuda.is_available() else
        "mps"  if torch.backends.mps.is_available() else
        "cpu"
    )
    print(f"\n=== Arabic Morphology Benchmark ===")
    print(f"  Device      : {device}")
    print(f"  Epochs      : {args.epochs}")
    print(f"  Batch size  : {args.batch_size}")
    print(f"  Runs        : {args.runs}")
    print(f"  40 roots    : {ROOT_MODULES[:5]} …")

    # Dataset
    print("\nLoading dataset …")
    dataset = MorphologyDataset(db_path=args.db_path, max_len=16, max_words=args.max_words)
    print(f"  Samples: {len(dataset)}")

    val_size   = max(1, int(0.2 * len(dataset)))
    train_size = len(dataset) - val_size
    train_ds, val_ds = random_split(
        dataset, [train_size, val_size],
        generator=torch.Generator().manual_seed(42),
    )

    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True)
    val_loader   = DataLoader(val_ds,   batch_size=args.batch_size, shuffle=False)

    # Model definitions  (same embed/hidden for fair comparison)
    embed  = 32
    hidden = 64
    layers = 2
    drop   = 0.2

    def make_ltc():
        return LiquidMorphologyModel(
            embed_dim=embed, hidden_size=hidden, num_layers=layers,
            tau_max=4.0, dt=0.1, dropout=drop,
        )

    def make_lstm():
        return RNNMorphologyModel("LSTM", embed, hidden, layers, NUM_ROOTS, drop)

    def make_gru():
        return RNNMorphologyModel("GRU",  embed, hidden, layers, NUM_ROOTS, drop)

    model_factories = [
        ("LTC  (Liquid)", make_ltc),
        ("LSTM (Baseline)", make_lstm),
        ("GRU  (Baseline)", make_gru),
    ]

    all_results: List[Dict] = []

    for run_idx in range(args.runs):
        if args.runs > 1:
            print(f"\n{'─'*60}")
            print(f"  RUN {run_idx + 1}/{args.runs}")
            print(f"{'─'*60}")

        run_results = []
        for name, factory in model_factories:
            model = factory()
            result = benchmark_model(
                model, name, train_loader, val_loader,
                epochs=args.epochs, lr=args.lr, device=device,
            )
            run_results.append(result)

        all_results.append(run_results)

    # Average over runs if multiple
    if args.runs > 1:
        final_results = []
        for mi in range(len(model_factories)):
            base = deepcopy(all_results[0][mi])
            for metric in ["best_val_acc", "best_macro_f1",
                            "final_val_acc", "final_macro_f1"]:
                base[metric] = round(
                    sum(all_results[r][mi][metric] for r in range(args.runs)) / args.runs, 4
                )
            final_results.append(base)
    else:
        final_results = all_results[0]

    # Display
    print_comparison_table(final_results)

    # Plot
    out_dir = Path(args.out_dir)
    plot_benchmark(final_results, out_dir)

    # Save JSON
    out_json = out_dir / "benchmark_results.json"
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w") as f:
        json.dump(final_results, f, indent=2)
    print(f"  Results JSON → {out_json}")


# ─────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark LTC vs LSTM vs GRU")
    parser.add_argument("--epochs",     type=int,   default=15)
    parser.add_argument("--batch_size", type=int,   default=32)
    parser.add_argument("--lr",         type=float, default=1e-3)
    parser.add_argument("--max_words",  type=int,   default=5000)
    parser.add_argument("--runs",       type=int,   default=1,
                        help="Number of independent runs to average over")
    parser.add_argument("--db_path",    type=str,   default=str(DB_PATH))
    parser.add_argument("--out_dir",    type=str,
                        default=str(HERE / "out"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    main(args)
