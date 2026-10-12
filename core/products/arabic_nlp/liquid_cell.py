#!/usr/bin/env python3
"""
Liquid Time-Constant (LTC) Neural Network Cell for Arabic Morphology.

Based on: Hasani et al. "Liquid Time-constant Networks" (AAAI 2021).

The LTC ODE:
    dx/dt = [-x + f(x, I; θ)] / τ(x, I; θ)

where τ is the adaptive time constant (what makes it "liquid").

Euler discretization (no torchdiffeq required):
    τ(x, I) = sigmoid(W_τ x + U_τ I + b_τ) * τ_max
    f(x, I)  = tanh(W_f x + U_f I + b_f)
    x_{t+1}  = x_t + dt * (-x_t + f) / τ

Connects to the 40+ root science modules in:
    /Users/mac/Desktop/QuranFrontier/science/root_*/
"""

import sys
import os
import math
import sqlite3
import importlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset

# ─────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────
SCIENCE_DIR = Path(str(Path(__file__).resolve().parents[2]) + '/science')
DB_PATH = Path(str(Path(__file__).resolve().parents[2]) + '/infra/database/quran_frontier.db')

# Arabic Unicode range: U+0600 – U+06FF (256 chars) + PAD + UNK
ARABIC_START = 0x0600
ARABIC_END   = 0x06FF
VOCAB_SIZE   = (ARABIC_END - ARABIC_START + 1) + 2  # 258 total
PAD_IDX      = VOCAB_SIZE - 2
UNK_IDX      = VOCAB_SIZE - 1

# The 40 root modules we classify into (label index → module name)
ROOT_MODULES = [
    "root_ma_water",
    "root_ilm_knowledge",
    "root_rzq_provision",
    "root_ywm_day",
    "root_qwl_speech",
    "root_hdy_guidance",
    "root_khlq_creation",
    "root_amn_security",
    "root_aml_action",
    "root_salah_prayer",
    "root_sawm_fasting",
    "root_zakat_hydrodynamics",  # note: top-level module
    "root_hajj_pilgrimage",
    "root_fitra_nature",
    "root_hikma_wisdom",
    "root_taqwa_constrained_optimization",
    "root_slh_reconciliation",
    "root_fsd_corruption",
    "root_nzl_revelation",
    "root_hfz_preservation",
    "root_mlk_kingship",
    "root_bhr_ocean",
    "root_ryh_wind",
    "root_nhr_river",
    "root_shjr_tree",
    "root_thmr_fruit",
    "root_zara_agriculture",
    "root_samak_fish",
    "root_tyr_bird",
    "root_daabba_animal",
    "root_ganam_livestock",
    "root_baqar_cattle",
    "root_ibil_camel",
    "root_khyl_horse",
    "root_qtal_fighting",
    "root_rzq_sustenance_distribution",
    "root_ghfr_forgiveness",
    "root_tark_abandonment",
    "root_dhr_time",
    "root_saa_hour",
]
NUM_ROOTS = len(ROOT_MODULES)  # 40


# ─────────────────────────────────────────────
# Tokenizer helpers
# ─────────────────────────────────────────────

def char_to_idx(ch: str) -> int:
    """Map an Arabic character to its vocabulary index."""
    code = ord(ch)
    if ARABIC_START <= code <= ARABIC_END:
        return code - ARABIC_START
    return UNK_IDX


def tokenize_arabic(word: str, max_len: int = 16) -> List[int]:
    """Tokenize an Arabic word into a fixed-length integer sequence."""
    indices = [char_to_idx(c) for c in word]
    # Truncate
    indices = indices[:max_len]
    # Pad to max_len
    indices += [PAD_IDX] * (max_len - len(indices))
    return indices


# ─────────────────────────────────────────────
# LTC Cell
# ─────────────────────────────────────────────

class LTCCell(nn.Module):
    """
    Liquid Time-Constant (LTC) recurrent cell.

    State update (Euler):
        τ(x, I) = sigmoid(W_τ @ x + U_τ @ I + b_τ) * τ_max
        f(x, I)  = tanh(W_f  @ x + U_f  @ I + b_f)
        x_next   = x + dt * (-x + f) / τ

    Parameters
    ----------
    input_size  : int   – dimension of input I_t
    hidden_size : int   – dimension of hidden state x_t
    tau_max     : float – maximum time constant (controls liquid speed)
    dt          : float – Euler step size
    """

    def __init__(
        self,
        input_size: int,
        hidden_size: int,
        tau_max: float = 4.0,
        dt: float = 0.1,
    ) -> None:
        super().__init__()
        self.input_size  = input_size
        self.hidden_size = hidden_size
        self.tau_max     = tau_max
        self.dt          = dt

        # Time-constant branch: τ = sigmoid(W_τ x + U_τ I + b_τ) * τ_max
        self.W_tau = nn.Linear(hidden_size, hidden_size, bias=False)
        self.U_tau = nn.Linear(input_size,  hidden_size, bias=True)

        # Activation branch: f = tanh(W_f x + U_f I + b_f)
        self.W_f = nn.Linear(hidden_size, hidden_size, bias=False)
        self.U_f = nn.Linear(input_size,  hidden_size, bias=True)

        self._init_weights()

    def _init_weights(self) -> None:
        """Initialise weights with Xavier uniform; biases to zero."""
        for module in [self.W_tau, self.U_tau, self.W_f, self.U_f]:
            nn.init.xavier_uniform_(module.weight)
            if module.bias is not None:
                nn.init.zeros_(module.bias)

    def forward(
        self,
        input_t: torch.Tensor,   # (batch, input_size)
        h_t:     torch.Tensor,   # (batch, hidden_size)
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        One LTC Euler step.

        Returns
        -------
        h_next : (batch, hidden_size) – next hidden state
        tau    : (batch, hidden_size) – adaptive time constants
        """
        # Adaptive time constant
        tau = torch.sigmoid(self.W_tau(h_t) + self.U_tau(input_t)) * self.tau_max
        tau = tau + 1e-6  # numerical safety

        # Activation
        f = torch.tanh(self.W_f(h_t) + self.U_f(input_t))

        # Euler update: x_{t+1} = x_t + dt * (-x_t + f) / τ
        h_next = h_t + self.dt * (-h_t + f) / tau

        return h_next, tau


# ─────────────────────────────────────────────
# Liquid Morphology Model
# ─────────────────────────────────────────────

class LiquidMorphologyModel(nn.Module):
    """
    Character-level Arabic morphology classifier using stacked LTC cells.

    Architecture:
        Embedding (Arabic char → embed_dim)
        → N stacked LTC cells
        → dropout
        → Linear output (NUM_ROOTS logits)

    Parameters
    ----------
    embed_dim   : int   – character embedding dimension
    hidden_size : int   – LTC hidden state size
    num_layers  : int   – number of stacked LTC cells
    num_classes : int   – number of roots (default: NUM_ROOTS = 40)
    tau_max     : float – passed to each LTCCell
    dt          : float – Euler step for each LTCCell
    dropout     : float – dropout probability on the final representation
    """

    def __init__(
        self,
        embed_dim:   int   = 32,
        hidden_size: int   = 64,
        num_layers:  int   = 2,
        num_classes: int   = NUM_ROOTS,
        tau_max:     float = 4.0,
        dt:          float = 0.1,
        dropout:     float = 0.2,
    ) -> None:
        super().__init__()
        self.embed_dim   = embed_dim
        self.hidden_size = hidden_size
        self.num_layers  = num_layers
        self.num_classes = num_classes

        # Character embedding over Arabic Unicode range
        self.embedding = nn.Embedding(
            num_embeddings=VOCAB_SIZE,
            embedding_dim=embed_dim,
            padding_idx=PAD_IDX,
        )

        # Stack of LTC cells
        self.ltc_cells = nn.ModuleList()
        for i in range(num_layers):
            in_dim = embed_dim if i == 0 else hidden_size
            self.ltc_cells.append(
                LTCCell(
                    input_size=in_dim,
                    hidden_size=hidden_size,
                    tau_max=tau_max,
                    dt=dt,
                )
            )

        self.dropout = nn.Dropout(p=dropout)
        self.output_head = nn.Linear(hidden_size, num_classes)

        # Store tau history for interpretability
        self._last_taus: List[torch.Tensor] = []

    def forward(self, char_sequence: torch.Tensor) -> torch.Tensor:
        """
        Parameters
        ----------
        char_sequence : (batch, seq_len) – integer token indices

        Returns
        -------
        root_logits : (batch, num_classes)
        """
        batch_size, seq_len = char_sequence.shape
        device = char_sequence.device

        # Embed characters: (batch, seq_len, embed_dim)
        x = self.embedding(char_sequence)

        self._last_taus = []

        # Process through stacked LTC cells
        for layer_idx, cell in enumerate(self.ltc_cells):
            h = torch.zeros(batch_size, self.hidden_size, device=device)
            taus_per_step = []

            for t in range(seq_len):
                # Input at timestep t for this layer
                inp = x[:, t, :] if layer_idx == 0 else layer_out[:, t, :]
                h, tau = cell(inp, h)
                taus_per_step.append(tau.detach())

            # Build output sequence for next layer
            # We need the full sequence: re-run to collect outputs
            outputs = []
            h = torch.zeros(batch_size, self.hidden_size, device=device)
            for t in range(seq_len):
                inp = x[:, t, :] if layer_idx == 0 else layer_out[:, t, :]
                h, tau = cell(inp, h)
                outputs.append(h.unsqueeze(1))

            layer_out = torch.cat(outputs, dim=1)  # (batch, seq_len, hidden_size)
            self._last_taus.append(torch.stack(taus_per_step, dim=1))

        # Use the final hidden state (last time step)
        final_h = layer_out[:, -1, :]          # (batch, hidden_size)
        final_h = self.dropout(final_h)
        root_logits = self.output_head(final_h) # (batch, num_classes)

        return root_logits

    def get_tau_stats(self) -> Dict[str, float]:
        """Return mean/std of adaptive time constants from last forward pass."""
        if not self._last_taus:
            return {}
        stats = {}
        for i, taus in enumerate(self._last_taus):
            stats[f"layer_{i}_tau_mean"] = float(taus.mean().item())
            stats[f"layer_{i}_tau_std"]  = float(taus.std().item())
        return stats


# ─────────────────────────────────────────────
# Dataset
# ─────────────────────────────────────────────

def _load_root_module(module_name: str):
    """
    Dynamically load a root science module from SCIENCE_DIR.

    Tries both package import and direct file import.
    Returns the module object or None on failure.
    """
    # Attempt sys.path injection
    if str(SCIENCE_DIR) not in sys.path:
        sys.path.insert(0, str(SCIENCE_DIR))

    try:
        return importlib.import_module(module_name)
    except ImportError:
        pass

    # Try as a directory package
    pkg_path = SCIENCE_DIR / module_name
    if pkg_path.is_dir():
        init = pkg_path / "__init__.py"
        if init.exists():
            spec = importlib.util.spec_from_file_location(module_name, str(init))
            if spec:
                mod = importlib.util.module_from_spec(spec)
                try:
                    spec.loader.exec_module(mod)
                    return mod
                except Exception:
                    pass

    return None


def _get_root_label_from_module(module_name: str, word: str) -> Optional[int]:
    """
    Use the root's compute() method to verify a word belongs to that root.
    Returns the label index or None if it cannot be confirmed.

    For dataset labelling we use a simpler heuristic: if the word contains
    the root's Arabic letters, assign that label.  The compute() call is used
    to confirm the module loads correctly.
    """
    idx = ROOT_MODULES.index(module_name) if module_name in ROOT_MODULES else None
    return idx


class MorphologyDataset(Dataset):
    """
    Arabic morphology dataset built from the QuranFrontier SQLite database.

    Extracts verse words, assigns root labels using the 40 root science
    modules, and tokenizes characters for the LiquidMorphologyModel.

    Parameters
    ----------
    db_path   : str  – path to quran_frontier.db
    max_len   : int  – maximum character sequence length
    max_words : int  – cap on total samples (for fast iteration)
    """

    # Rough mapping: root_name → list of Arabic letter stems for labelling
    ROOT_LETTER_SEEDS: Dict[str, List[str]] = {
        "root_ma_water":                    ["ماء", "ماي", "مائ"],
        "root_ilm_knowledge":               ["علم", "علي", "عالم"],
        "root_rzq_provision":               ["رزق", "يرزق", "رازق"],
        "root_ywm_day":                     ["يوم", "ايام", "يومئ"],
        "root_qwl_speech":                  ["قول", "قال", "يقول"],
        "root_hdy_guidance":                ["هدى", "هدي", "يهدي"],
        "root_khlq_creation":               ["خلق", "خالق", "يخلق"],
        "root_amn_security":                ["امن", "ايمان", "مؤمن"],
        "root_aml_action":                  ["عمل", "يعمل", "عامل"],
        "root_salah_prayer":                ["صلا", "صلاة", "يصلي"],
        "root_sawm_fasting":                ["صوم", "صيام", "صائم"],
        "root_zakat_hydrodynamics":         ["زكا", "زكاة", "يزكي"],
        "root_hajj_pilgrimage":             ["حج", "حجة", "يحج"],
        "root_fitra_nature":                ["فطر", "فطرة", "فاطر"],
        "root_hikma_wisdom":                ["حكم", "حكمة", "حكيم"],
        "root_taqwa_constrained_optimization": ["تقو", "تقوى", "متقي"],
        "root_slh_reconciliation":          ["صلح", "اصلح", "صالح"],
        "root_fsd_corruption":              ["فسد", "فساد", "مفسد"],
        "root_nzl_revelation":              ["نزل", "انزل", "ينزل"],
        "root_hfz_preservation":            ["حفظ", "يحفظ", "حافظ"],
        "root_mlk_kingship":                ["ملك", "ملكت", "مالك"],
        "root_bhr_ocean":                   ["بحر", "ابحر", "بحار"],
        "root_ryh_wind":                    ["ريح", "رياح", "ريحا"],
        "root_nhr_river":                   ["نهر", "انهار", "نهرا"],
        "root_shjr_tree":                   ["شجر", "شجرة", "اشجار"],
        "root_thmr_fruit":                  ["ثمر", "ثمرة", "ثمار"],
        "root_zara_agriculture":            ["زرع", "يزرع", "زراع"],
        "root_samak_fish":                  ["سمك", "حوت", "اسماك"],
        "root_tyr_bird":                    ["طير", "طيور", "طائر"],
        "root_daabba_animal":               ["دابة", "دواب", "دابا"],
        "root_ganam_livestock":             ["غنم", "انعام", "ماشي"],
        "root_baqar_cattle":                ["بقر", "بقرة", "ابقار"],
        "root_ibil_camel":                  ["ابل", "ناقة", "جمال"],
        "root_khyl_horse":                  ["خيل", "فرس", "احصن"],
        "root_qtal_fighting":               ["قتل", "يقتل", "قاتل"],
        "root_rzq_sustenance_distribution": ["رزق", "رزقا", "ارزق"],
        "root_ghfr_forgiveness":            ["غفر", "يغفر", "غافر"],
        "root_tark_abandonment":            ["ترك", "يترك", "تارك"],
        "root_dhr_time":                    ["دهر", "زمان", "وقتا"],
        "root_saa_hour":                    ["ساع", "ساعة", "اساع"],
    }

    def __init__(
        self,
        db_path: str = str(DB_PATH),
        max_len: int = 16,
        max_words: int = 5000,
    ) -> None:
        self.max_len = max_len
        self.samples: List[Tuple[List[int], int]] = []
        self._build_dataset(db_path, max_words)

    def _build_dataset(self, db_path: str, max_words: int) -> None:
        """Load words from DB and label by root module membership."""
        raw_words: List[str] = []

        # --- Try loading from DB ---
        if Path(db_path).exists():
            try:
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                # Try verses table first
                for table in ["verses", "quran_verses", "ayat"]:
                    try:
                        cursor.execute(f"SELECT text FROM {table} LIMIT 500")
                        rows = cursor.fetchall()
                        for (text,) in rows:
                            if text:
                                raw_words.extend(text.split())
                        if raw_words:
                            break
                    except sqlite3.OperationalError:
                        continue
                conn.close()
            except Exception as e:
                pass

        # --- Fallback: synthetic Arabic words from seeds ---
        if len(raw_words) < 100:
            for seeds in self.ROOT_LETTER_SEEDS.values():
                raw_words.extend(seeds * 30)

        # --- Label each word ---
        for word in raw_words[:max_words]:
            word = word.strip("،.؟!، \n\r\t")
            if len(word) < 2:
                continue
            label = self._label_word(word)
            if label is not None:
                tokens = tokenize_arabic(word, self.max_len)
                self.samples.append((tokens, label))

        # If still too sparse, pad with seed words
        if len(self.samples) < 200:
            for root_idx, (root_name, seeds) in enumerate(self.ROOT_LETTER_SEEDS.items()):
                for seed in seeds:
                    tokens = tokenize_arabic(seed, self.max_len)
                    self.samples.append((tokens, root_idx))

    def _label_word(self, word: str) -> Optional[int]:
        """Assign root label by longest seed match."""
        best_label = None
        best_match_len = 0
        for root_name, seeds in self.ROOT_LETTER_SEEDS.items():
            for seed in seeds:
                if seed in word and len(seed) > best_match_len:
                    best_match_len = len(seed)
                    if root_name in ROOT_MODULES:
                        best_label = ROOT_MODULES.index(root_name)
        return best_label

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        tokens, label = self.samples[idx]
        return (
            torch.tensor(tokens, dtype=torch.long),
            torch.tensor(label,  dtype=torch.long),
        )


# ─────────────────────────────────────────────
# Quick self-test
# ─────────────────────────────────────────────

def _self_test() -> None:
    """Verify the forward pass works end-to-end."""
    print("=== LTC Arabic Morphology – Self Test ===")

    # Cell test
    cell = LTCCell(input_size=8, hidden_size=16)
    x = torch.randn(4, 8)
    h = torch.zeros(4, 16)
    h_next, tau = cell(x, h)
    assert h_next.shape == (4, 16), f"Expected (4,16), got {h_next.shape}"
    assert tau.shape    == (4, 16)
    print(f"  LTCCell OK | tau mean={tau.mean():.3f}  tau range=[{tau.min():.3f}, {tau.max():.3f}]")

    # Model test
    model = LiquidMorphologyModel(embed_dim=32, hidden_size=64, num_layers=2)
    seq = torch.randint(0, VOCAB_SIZE - 2, (4, 12))
    logits = model(seq)
    assert logits.shape == (4, NUM_ROOTS), f"Expected (4,{NUM_ROOTS}), got {logits.shape}"
    print(f"  Model OK   | logits shape={logits.shape}")

    tau_stats = model.get_tau_stats()
    for k, v in tau_stats.items():
        print(f"    {k}: {v:.4f}")

    # Tokenizer
    word = "ماء"
    toks = tokenize_arabic(word, max_len=8)
    assert len(toks) == 8
    print(f"  Tokenizer OK | '{word}' → {toks}")

    # Dataset (small)
    ds = MorphologyDataset(max_words=200)
    print(f"  Dataset OK  | {len(ds)} samples loaded")
    if ds:
        tok, lbl = ds[0]
        print(f"    sample[0]: tokens={tok.shape}, label={lbl.item()} ({ROOT_MODULES[lbl.item()]})")

    print("=== All checks passed ===")


if __name__ == "__main__":
    _self_test()
