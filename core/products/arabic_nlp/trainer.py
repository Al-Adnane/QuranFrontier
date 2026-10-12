#!/usr/bin/env python3
"""
Training script for LiquidMorphologyModel.

- Loads dataset from QuranFrontier DB
- Trains LTC model for Arabic root classification (40 roots)
- Evaluates accuracy on hold-out split
- Saves model checkpoint (.pt)
- Plots training/validation curves with matplotlib

Usage:
    python trainer.py [--epochs 20] [--batch_size 32] [--lr 1e-3]
                      [--hidden 64] [--layers 2] [--tau_max 4.0]
                      [--checkpoint out/ltc_morph.pt]
"""

import argparse
import sys
import os
import time
import json
from pathlib import Path
from typing import List, Dict, Tuple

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
    DB_PATH,
)


# ─────────────────────────────────────────────
# Training utilities
# ─────────────────────────────────────────────

def accuracy(logits: torch.Tensor, labels: torch.Tensor) -> float:
    """Compute top-1 accuracy from logits."""
    preds = logits.argmax(dim=-1)
    return float((preds == labels).float().mean().item())


def train_one_epoch(
    model:     LiquidMorphologyModel,
    loader:    DataLoader,
    optimizer: torch.optim.Optimizer,
    criterion: nn.Module,
    device:    torch.device,
) -> Tuple[float, float]:
    """Train for one epoch. Returns (mean_loss, mean_accuracy)."""
    model.train()
    total_loss = 0.0
    total_acc  = 0.0
    n_batches  = 0

    for tokens, labels in loader:
        tokens = tokens.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()
        logits = model(tokens)
        loss = criterion(logits, labels)
        loss.backward()

        # Gradient clipping prevents exploding gradients in LTC cells
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
        optimizer.step()

        total_loss += loss.item()
        total_acc  += accuracy(logits, labels)
        n_batches  += 1

    return total_loss / max(n_batches, 1), total_acc / max(n_batches, 1)


@torch.no_grad()
def evaluate(
    model:     LiquidMorphologyModel,
    loader:    DataLoader,
    criterion: nn.Module,
    device:    torch.device,
) -> Tuple[float, float]:
    """Evaluate model. Returns (mean_loss, mean_accuracy)."""
    model.eval()
    total_loss = 0.0
    total_acc  = 0.0
    n_batches  = 0

    for tokens, labels in loader:
        tokens = tokens.to(device)
        labels = labels.to(device)

        logits = model(tokens)
        loss   = criterion(logits, labels)

        total_loss += loss.item()
        total_acc  += accuracy(logits, labels)
        n_batches  += 1

    return total_loss / max(n_batches, 1), total_acc / max(n_batches, 1)


# ─────────────────────────────────────────────
# Plot training curves
# ─────────────────────────────────────────────

def plot_curves(
    history:    Dict[str, List[float]],
    output_dir: Path,
) -> None:
    """Save training/validation loss and accuracy plots."""
    try:
        import matplotlib
        matplotlib.use("Agg")  # non-interactive backend
        import matplotlib.pyplot as plt

        epochs = range(1, len(history["train_loss"]) + 1)

        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        fig.suptitle("LTC Arabic Morphology — Training Curves", fontsize=14)

        # Loss
        axes[0].plot(epochs, history["train_loss"], label="Train Loss",  color="steelblue")
        axes[0].plot(epochs, history["val_loss"],   label="Val Loss",    color="coral", linestyle="--")
        axes[0].set_xlabel("Epoch")
        axes[0].set_ylabel("Cross-Entropy Loss")
        axes[0].set_title("Loss")
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)

        # Accuracy
        axes[1].plot(epochs, history["train_acc"], label="Train Acc", color="steelblue")
        axes[1].plot(epochs, history["val_acc"],   label="Val Acc",   color="coral", linestyle="--")
        axes[1].set_xlabel("Epoch")
        axes[1].set_ylabel("Accuracy")
        axes[1].set_title("Top-1 Accuracy")
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        axes[1].set_ylim(0, 1)

        plt.tight_layout()
        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / "ltc_training_curves.png"
        plt.savefig(str(out_path), dpi=120, bbox_inches="tight")
        plt.close(fig)
        print(f"  Training curves saved → {out_path}")

    except ImportError:
        print("  matplotlib not available — skipping plot")


# ─────────────────────────────────────────────
# Main training loop
# ─────────────────────────────────────────────

def train(args: argparse.Namespace) -> Dict[str, List[float]]:
    """Full training run. Returns history dict."""

    device = torch.device(
        "cuda"  if torch.cuda.is_available() else
        "mps"   if torch.backends.mps.is_available() else
        "cpu"
    )
    print(f"\n=== LTC Arabic Morphology Trainer ===")
    print(f"  Device         : {device}")
    print(f"  DB             : {args.db_path}")
    print(f"  Epochs         : {args.epochs}")
    print(f"  Batch size     : {args.batch_size}")
    print(f"  LR             : {args.lr}")
    print(f"  Hidden size    : {args.hidden}")
    print(f"  LTC layers     : {args.layers}")
    print(f"  τ_max          : {args.tau_max}")
    print(f"  Checkpoint     : {args.checkpoint}")

    # ── Dataset ───────────────────────────────────────────────────────────────
    print("\n[1/4] Loading dataset …")
    dataset = MorphologyDataset(
        db_path=args.db_path,
        max_len=16,
        max_words=args.max_words,
    )
    print(f"  Total samples  : {len(dataset)}")
    if len(dataset) < 10:
        print("  WARNING: very few samples — check DB path")

    val_size   = max(1, int(0.2 * len(dataset)))
    train_size = len(dataset) - val_size
    train_ds, val_ds = random_split(
        dataset,
        [train_size, val_size],
        generator=torch.Generator().manual_seed(42),
    )
    print(f"  Train / Val    : {train_size} / {val_size}")

    train_loader = DataLoader(
        train_ds, batch_size=args.batch_size, shuffle=True,  drop_last=False
    )
    val_loader   = DataLoader(
        val_ds,   batch_size=args.batch_size, shuffle=False, drop_last=False
    )

    # ── Model ─────────────────────────────────────────────────────────────────
    print("\n[2/4] Building LiquidMorphologyModel …")
    model = LiquidMorphologyModel(
        embed_dim=args.embed,
        hidden_size=args.hidden,
        num_layers=args.layers,
        num_classes=NUM_ROOTS,
        tau_max=args.tau_max,
        dt=args.dt,
        dropout=args.dropout,
    ).to(device)

    n_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"  Parameters     : {n_params:,}")

    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=args.epochs, eta_min=args.lr * 0.05
    )

    # ── Training loop ─────────────────────────────────────────────────────────
    print("\n[3/4] Training …")
    print(f"  {'Epoch':>5} | {'Train Loss':>10} | {'Train Acc':>9} | {'Val Loss':>8} | {'Val Acc':>7} | {'LR':>8} | {'Time':>6}")
    print("  " + "-" * 72)

    history: Dict[str, List[float]] = {
        "train_loss": [], "train_acc": [],
        "val_loss":   [], "val_acc":   [],
    }

    best_val_acc = 0.0
    checkpoint_path = Path(args.checkpoint)
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)

    for epoch in range(1, args.epochs + 1):
        t0 = time.time()

        train_loss, train_acc = train_one_epoch(model, train_loader, optimizer, criterion, device)
        val_loss,   val_acc   = evaluate(model, val_loader, criterion, device)
        scheduler.step()

        history["train_loss"].append(train_loss)
        history["train_acc"].append(train_acc)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)

        lr_cur = optimizer.param_groups[0]["lr"]
        elapsed = time.time() - t0
        print(
            f"  {epoch:>5} | {train_loss:>10.4f} | {train_acc:>8.3%} | "
            f"{val_loss:>8.4f} | {val_acc:>6.3%} | {lr_cur:>8.2e} | {elapsed:>5.1f}s"
        )

        # Save best checkpoint
        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            torch.save(
                {
                    "epoch":      epoch,
                    "model_state_dict": model.state_dict(),
                    "optimizer_state_dict": optimizer.state_dict(),
                    "val_acc":    val_acc,
                    "val_loss":   val_loss,
                    "args":       vars(args),
                    "root_modules": ROOT_MODULES,
                },
                str(checkpoint_path),
            )

    print(f"\n  Best val accuracy : {best_val_acc:.3%}")
    print(f"  Checkpoint saved  : {checkpoint_path}")

    # Tau statistics from last batch
    tau_stats = model.get_tau_stats()
    if tau_stats:
        print("\n  Adaptive Time Constants (final epoch):")
        for k, v in tau_stats.items():
            print(f"    {k}: {v:.4f}")

    # ── Plot ──────────────────────────────────────────────────────────────────
    print("\n[4/4] Saving plots …")
    out_dir = checkpoint_path.parent
    plot_curves(history, out_dir)

    # Save history JSON
    hist_path = out_dir / "ltc_history.json"
    with open(hist_path, "w") as f:
        json.dump(history, f, indent=2)
    print(f"  History JSON → {hist_path}")

    return history


# ─────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train LTC Arabic Morphology Model"
    )
    parser.add_argument("--epochs",      type=int,   default=20)
    parser.add_argument("--batch_size",  type=int,   default=32)
    parser.add_argument("--lr",          type=float, default=1e-3)
    parser.add_argument("--embed",       type=int,   default=32,
                        help="Character embedding dimension")
    parser.add_argument("--hidden",      type=int,   default=64,
                        help="LTC hidden state size")
    parser.add_argument("--layers",      type=int,   default=2,
                        help="Number of stacked LTC cells")
    parser.add_argument("--tau_max",     type=float, default=4.0,
                        help="Max time constant τ_max")
    parser.add_argument("--dt",          type=float, default=0.1,
                        help="Euler step dt")
    parser.add_argument("--dropout",     type=float, default=0.2)
    parser.add_argument("--max_words",   type=int,   default=5000,
                        help="Max words to load from DB")
    parser.add_argument("--db_path",     type=str,   default=str(DB_PATH))
    parser.add_argument("--checkpoint",  type=str,
                        default=str(HERE / "out" / "ltc_morph.pt"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    history = train(args)
    print("\nDone.")
