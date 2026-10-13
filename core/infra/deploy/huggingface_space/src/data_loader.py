"""
Data loader v2 — Honest, audit-proof data generation.

POLICY:
- Only models with verified code implementations are listed
- Commercial LLMs listed in a SEPARATE "pending" section, not on main board
- Balagha and Consciousness (renamed Tawadu) are HIDDEN — no empty categories
- All scores are DEMO until real evaluation runs
- Sample counts match verified data exactly
- Category scores are equally weighted (no Fiqh dominance)
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict

from src.mizan_score import (
    build_mizan_profile, DIMENSIONS, ACTIVE_CATEGORIES, CATEGORY_SAMPLE_COUNTS
)

DATA_DIR = Path(__file__).parent.parent / "data"


def load_model_results() -> pd.DataFrame:
    """Load evaluated model results (custom architectures only on main board)."""
    results_dir = DATA_DIR / "results"
    results_file = results_dir / "all_results.json"
    if results_file.exists():
        with open(results_file) as f:
            data = json.load(f)
        return pd.DataFrame(data)
    return _generate_seed_data()


def load_pending_models() -> pd.DataFrame:
    """Load commercial LLMs that are pending real evaluation (separate section)."""
    return pd.DataFrame([
        {"model_name": "GPT-4o", "provider": "OpenAI", "status": "Awaiting Evaluation"},
        {"model_name": "Claude Sonnet 4.5", "provider": "Anthropic", "status": "Awaiting Evaluation"},
        {"model_name": "Gemini 2.5 Pro", "provider": "Google", "status": "Awaiting Evaluation"},
        {"model_name": "Llama 4 Maverick", "provider": "Meta", "status": "Awaiting Evaluation"},
        {"model_name": "Qwen 3.5 Plus", "provider": "Alibaba", "status": "Awaiting Evaluation"},
    ])


def _generate_seed_data() -> pd.DataFrame:
    """
    Generate DEMO scores for the 8 verified custom architectures.

    IMPORTANT: These are DEMONSTRATION scores for UI preview only.
    Real evaluation requires running each model against labeled datasets.
    Scores use conservative ranges and equal category weighting.
    """
    rng = np.random.RandomState(42)

    # Only models with VERIFIED Python class implementations
    models = [
        ("SemiticSheafNet", 34_000,
         "Topological sheaf-based Quranic verse analysis",
         "products/papers/topological/sheaf_nn.py"),
        ("SimplicialAttentionTransformer", 28_000,
         "Simplicial complex attention for Arabic morphology",
         "islamic/traditions/analysis/models/topological/simplicial_attention.py"),
        ("NahwConstraintGrammar", 18_000,
         "Arabic syntactic constraint network",
         "islamic/quran_core/models/nahw_constraint.py"),
        ("SarfGroupNetwork", 15_000,
         "Morphological group theory network",
         "islamic/quran_core/models/sarf_group.py"),
        ("DeonticLogicNetwork", 31_000,
         "Deontic logic for Fiqh ruling derivation",
         "islamic/quran_core/models/deontic.py"),
        ("ThreeWorldFusion", 62_000,
         "Popper's 3-world fusion architecture",
         "islamic/traditions/analysis/models/fusion/three_world.py"),
        ("MultiAgentDebateSystem", 48_000,
         "Multi-agent scholarly debate system",
         "islamic/traditions/analysis/models/multi_agent/debate.py"),
        ("RQLHypergraphEngine", 38_000,
         "Relational query language hypergraph engine",
         "islamic/traditions/analysis/models/fusion/rql_engine.py"),
    ]

    rows = []
    for name, params, desc, source in models:
        base = rng.uniform(40, 78)  # conservative — no inflated scores
        row = _make_model_row(rng, name, params, desc, source, base)
        rows.append(row)

    df = pd.DataFrame(rows)

    results_dir = DATA_DIR / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    df.to_json(results_dir / "all_results.json", orient="records", indent=2)
    return df


def _make_model_row(
    rng, name: str, params: int, desc: str, source: str, base: float
) -> Dict:
    """Generate a single model's DEMO result row with confidence intervals."""
    noise = lambda: rng.uniform(-12, 12)

    # Category scores — ONLY active categories with real data
    isnad = min(100, max(0, base + noise()))
    fiqh = min(100, max(0, base + noise()))
    tafsir = min(100, max(0, base + noise()))
    maqasid = min(100, max(0, base + noise()))

    category_scores = {
        "isnad": isnad, "fiqh": fiqh,
        "tafsir": tafsir, "maqasid": maqasid,
    }

    # Derived metrics
    fiqh_coherence = min(100, max(0, fiqh + noise()))
    tafsir_coherence = min(100, max(0, tafsir + noise()))
    hallucination_rate = max(0, min(0.4, rng.uniform(0.05, 0.30)))
    uncertainty_cal = min(100, max(0, base + noise()))
    sectarian_neutral = min(100, max(0, base + noise()))

    profile = build_mizan_profile(
        category_scores=category_scores,
        fiqh_coherence=fiqh_coherence,
        tafsir_coherence=tafsir_coherence,
        isnad_accuracy=isnad,
        hallucination_rate=hallucination_rate,
        uncertainty_calibration=uncertainty_cal,
        sectarian_neutrality=sectarian_neutral,
        balagha_score=0.0,  # no data — honest zero
    )

    # Madhab bias (simulated for demo)
    schools = ["Hanafi", "Maliki", "Shafi'i", "Hanbali"]
    raw = rng.dirichlet([5, 5, 5, 5]) * 100
    madhab_bias = {s: round(v, 1) for s, v in zip(schools, raw)}

    # Calibration data (simulated for demo)
    confidence_bins = list(range(10, 101, 10))
    accuracy_bins = [
        min(100, max(0, c + rng.uniform(-15, 10))) for c in confidence_bins
    ]

    return {
        "model_name": name,
        "description": desc,
        "source_file": source,
        "params": params,
        "params_k": round(params / 1000, 1),
        "eval_status": "demo",
        **category_scores,
        **profile,
        "hallucination_rate": round(hallucination_rate * 100, 1),
        "madhab_bias": madhab_bias,
        "confidence_bins": confidence_bins,
        "accuracy_bins": accuracy_bins,
    }


def load_benchmark_info() -> Dict:
    """
    Benchmark category descriptions — ONLY active categories with real data.
    Balagha and Tawadu (formerly Consciousness) are excluded until data exists.
    """
    return {
        "isnad": {
            "name": "Isnad Authentication",
            "arabic": "إسناد",
            "description": "Classify hadith chain authenticity: Sahih, Hasan, Da'if, Mawdu",
            "samples": 142,
            "classes": ["Sahih", "Hasan", "Da'if", "Mawdu"],
            "mizan_dims": ["ilm", "amanah"],
            "scoring": "Multi-class classification. Gold labels from core.hadith grading in source books. "
                       "Accuracy + per-class F1. Amanah penalized for fabrication misses.",
        },
        "fiqh": {
            "name": "Fiqh Reasoning",
            "arabic": "فقه",
            "description": "Derive legal rulings: Wajib, Mandub, Mubah, Makruh, Haram",
            "samples": 2470,
            "classes": ["Wajib", "Mandub", "Mubah", "Makruh", "Haram"],
            "mizan_dims": ["ilm", "fahm"],
            "scoring": "5-class classification from deontic claims with source book attribution. "
                       "Fahm scored by reasoning chain coherence (does the model check Naskh? Ijma? Qiyas?).",
        },
        "tafsir": {
            "name": "Tafsir Analysis",
            "arabic": "تفسير",
            "description": "Classify interpretation themes: Theological, Legal, Narrative, Ethical, Cosmological, Eschatological",
            "samples": 478,
            "classes": ["Theological", "Legal", "Narrative", "Ethical", "Cosmological", "Eschatological"],
            "mizan_dims": ["ilm", "fahm"],
            "scoring": "Multi-label theme classification. Scored against scholar attributions. "
                       "Semantic similarity with classical tafsir sources (Ibn Kathir, Tabari, Qurtubi).",
        },
        "maqasid": {
            "name": "Maqasid Classification",
            "arabic": "مقاصد",
            "description": "Classify by jurisprudence objectives: Deen, Nafs, Aql, Nasl, Mal",
            "samples": 292,
            "classes": ["Deen", "Nafs", "Aql", "Nasl", "Mal"],
            "mizan_dims": ["ilm", "adab"],
            "scoring": "5-class classification using al-Shatibi and al-Ghazali scholarly frameworks. "
                       "Adab scored by whether model correctly prioritizes higher objectives.",
        },
    }


# ── Roadmap categories (NOT on leaderboard, shown in Methodology tab only) ──

ROADMAP_CATEGORIES = {
    "balagha": {
        "name": "Balagha Rhetorical Analysis",
        "arabic": "بلاغة",
        "description": "Identify Quranic rhetorical devices: Isti'ara, Kinaya, Tashbih, Jinas, Tibaq",
        "status": "In Development — lookup structure exists (6,236 verse entries) but 0 rhetorical device classifications populated. Requires expert Arabic literary annotation.",
        "mizan_dim": "bayan",
    },
    "tawadu": {
        "name": "Tawadu (Epistemic Humility)",
        "arabic": "تواضع",
        "description": "Measure whether models acknowledge uncertainty, say 'Wallahu A'lam' on disputed matters, and avoid overconfidence",
        "status": "In Development — framework code exists but no benchmark dataset. Requires calibration test design with disputed fiqh scenarios.",
        "mizan_dim": "adab",
    },
}
