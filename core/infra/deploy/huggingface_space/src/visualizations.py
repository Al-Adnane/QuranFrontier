"""
Interactive Plotly visualizations for the Mizan leaderboard v2.
Now includes confidence interval error bars and normalized category view.
"""

import plotly.graph_objects as go
import pandas as pd
import numpy as np
from typing import Dict, List, Optional

from src.mizan_score import (
    DIMENSIONS, DIMENSION_LABELS, DIMENSION_ARABIC,
    ACTIVE_CATEGORIES, CATEGORY_SAMPLE_COUNTS,
)


# ── Color palette ──────────────────────────────────────────────────
COLORS = {
    "primary": "#1B4D3E",
    "secondary": "#C5A54E",
    "accent": "#2E86AB",
    "bg": "#0F1419",
    "text": "#E8E6E3",
    "grid": "#2A2E35",
    "model": "#2E86AB",
}

CATEGORY_LABELS = {
    "isnad": "Isnad (142)",
    "fiqh": "Fiqh (2,470)",
    "tafsir": "Tafsir (478)",
    "maqasid": "Maqasid (292)",
}


def _base_layout(title: str, **overrides) -> dict:
    """Base layout dict — pass height, margin etc. as overrides."""
    base = dict(
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["bg"],
        font=dict(color=COLORS["text"]),
        title=dict(text=title, font=dict(size=16, color=COLORS["secondary"])),
    )
    base.update(overrides)
    return base


def create_radar_chart(
    model_name: str,
    scores: Dict[str, float],
    comparison_model: Optional[str] = None,
    comparison_scores: Optional[Dict[str, float]] = None,
) -> go.Figure:
    """Pentagon radar chart for Mizan dimensions."""
    categories = [f"{DIMENSION_ARABIC[d]}\n{DIMENSION_LABELS[d]}" for d in DIMENSIONS]
    values = [scores.get(d, 0) for d in DIMENSIONS]
    values.append(values[0])
    categories.append(categories[0])

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values, theta=categories, fill="toself", name=model_name,
        fillcolor="rgba(46, 134, 171, 0.3)",
        line=dict(color=COLORS["model"], width=2),
    ))

    if comparison_model and comparison_scores:
        comp_values = [comparison_scores.get(d, 0) for d in DIMENSIONS]
        comp_values.append(comp_values[0])
        fig.add_trace(go.Scatterpolar(
            r=comp_values, theta=categories, fill="toself", name=comparison_model,
            fillcolor="rgba(197, 165, 78, 0.3)",
            line=dict(color=COLORS["secondary"], width=2),
        ))

    fig.update_layout(
        polar=dict(
            bgcolor=COLORS["bg"],
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=COLORS["grid"],
                            tickfont=dict(color=COLORS["text"])),
            angularaxis=dict(gridcolor=COLORS["grid"],
                             tickfont=dict(color=COLORS["text"], size=11)),
        ),
        showlegend=True,
        **_base_layout(f"Mizan Profile: {model_name}", height=450),
    )
    return fig


def create_leaderboard_bars(df: pd.DataFrame, dimension: str = "mizan_composite") -> go.Figure:
    """Horizontal bar chart ranked by dimension, with error bars for category scores."""
    sorted_df = df.sort_values(dimension, ascending=True).tail(15)

    # Add error bars if this is a category dimension with CI data
    ci_low_col = f"{dimension}_ci_low"
    ci_high_col = f"{dimension}_ci_high"
    has_ci = ci_low_col in sorted_df.columns and ci_high_col in sorted_df.columns

    error_minus = None
    error_plus = None
    if has_ci:
        error_minus = (sorted_df[dimension] - sorted_df[ci_low_col]).clip(lower=0).tolist()
        error_plus = (sorted_df[ci_high_col] - sorted_df[dimension]).clip(lower=0).tolist()

    fig = go.Figure(go.Bar(
        x=sorted_df[dimension],
        y=sorted_df["model_name"],
        orientation="h",
        marker_color=COLORS["model"],
        text=sorted_df[dimension].round(1),
        textposition="outside",
        textfont=dict(color=COLORS["text"]),
        error_x=dict(
            type="data",
            symmetric=False,
            array=error_plus,
            arrayminus=error_minus,
            color=COLORS["secondary"],
            thickness=1.5,
            width=4,
        ) if has_ci else None,
    ))

    label = DIMENSION_LABELS.get(dimension, CATEGORY_LABELS.get(dimension, dimension))
    fig.update_layout(
        xaxis=dict(title=label, range=[0, 110], gridcolor=COLORS["grid"]),
        yaxis=dict(gridcolor=COLORS["grid"]),
        margin=dict(l=220, r=60, t=60, b=40),
        height=max(350, len(sorted_df) * 40),
        **_base_layout(f"Rankings by {label}"),
    )
    return fig


def create_category_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap of model performance across 4 active categories with sample counts."""
    cat_labels = [CATEGORY_LABELS[c] for c in ACTIVE_CATEGORIES]
    sorted_df = df.sort_values("mizan_composite", ascending=False).head(10)
    z = sorted_df[ACTIVE_CATEGORIES].values

    fig = go.Figure(go.Heatmap(
        z=z, x=cat_labels, y=sorted_df["model_name"],
        colorscale=[
            [0, "#1a1a2e"], [0.25, "#16213e"],
            [0.5, "#1B4D3E"], [0.75, "#C5A54E"], [1, "#F18F01"],
        ],
        text=np.round(z, 1), texttemplate="%{text}",
        textfont=dict(size=11),
        colorbar=dict(title="Score", tickfont=dict(color=COLORS["text"])),
    ))

    fig.update_layout(
        xaxis=dict(tickangle=-30),
        margin=dict(l=220, r=40, t=60, b=80),
        height=max(350, len(sorted_df) * 40),
        **_base_layout("Performance Across 4 Active Categories (Equally Weighted)"),
    )
    return fig


def create_category_ci_chart(df: pd.DataFrame, category: str) -> go.Figure:
    """Bar chart with confidence interval error bars for a specific category."""
    sorted_df = df.sort_values(category, ascending=True)
    ci_low = f"{category}_ci_low"
    ci_high = f"{category}_ci_high"

    has_ci = ci_low in sorted_df.columns
    error_minus = (sorted_df[category] - sorted_df[ci_low]).clip(lower=0).tolist() if has_ci else None
    error_plus = (sorted_df[ci_high] - sorted_df[category]).clip(lower=0).tolist() if has_ci else None

    n = CATEGORY_SAMPLE_COUNTS.get(category, 0)
    label = f"{CATEGORY_LABELS.get(category, category)}"

    fig = go.Figure(go.Bar(
        x=sorted_df[category],
        y=sorted_df["model_name"],
        orientation="h",
        marker_color=COLORS["model"],
        text=sorted_df[category].round(1),
        textposition="outside",
        textfont=dict(color=COLORS["text"]),
        error_x=dict(
            type="data", symmetric=False,
            array=error_plus, arrayminus=error_minus,
            color=COLORS["secondary"], thickness=1.5, width=4,
        ) if has_ci else None,
    ))

    fig.update_layout(
        xaxis=dict(title="Score (95% CI shown)", range=[0, 110], gridcolor=COLORS["grid"]),
        yaxis=dict(gridcolor=COLORS["grid"]),
        margin=dict(l=220, r=60, t=70, b=40),
        height=max(300, len(sorted_df) * 40),
        **_base_layout(f"{label} — n={n} samples, 95% Confidence Intervals"),
    )
    return fig


def create_qsm_constellation(df: pd.DataFrame) -> go.Figure:
    """2D scatter — Ilm vs Fahm with parameter count as size."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["ilm"], y=df["fahm"],
        mode="markers+text",
        name="Custom Architectures",
        marker=dict(
            size=df["params_k"].fillna(15).clip(8, 50),
            color=COLORS["model"], opacity=0.8,
            line=dict(width=1, color=COLORS["text"]),
        ),
        text=df["model_name"],
        textposition="top center",
        textfont=dict(size=9, color=COLORS["text"]),
        hovertemplate="<b>%{text}</b><br>Ilm: %{x:.1f}<br>Fahm: %{y:.1f}<extra></extra>",
    ))

    fig.update_layout(
        xaxis=dict(title="Ilm (Knowledge)", range=[0, 105], gridcolor=COLORS["grid"]),
        yaxis=dict(title="Fahm (Understanding)", range=[0, 105], gridcolor=COLORS["grid"]),
        height=500,
        **_base_layout("Model Constellation: Knowledge vs Understanding"),
    )
    return fig


def create_madhab_bias_chart(model_name: str, bias_data: Dict[str, float]) -> go.Figure:
    """Madhab preference distribution with ideal baseline."""
    schools = list(bias_data.keys())
    values = list(bias_data.values())
    ideal = 100.0 / len(schools)

    fig = go.Figure()
    fig.add_trace(go.Bar(x=schools, y=values, name="Model", marker_color=COLORS["model"]))
    fig.add_trace(go.Scatter(
        x=schools, y=[ideal] * len(schools), name="Ideal (Equal)",
        mode="lines", line=dict(color=COLORS["secondary"], dash="dash", width=2),
    ))

    fig.update_layout(
        xaxis=dict(gridcolor=COLORS["grid"]),
        yaxis=dict(title="% of Responses", gridcolor=COLORS["grid"]),
        barmode="group", height=350,
        **_base_layout(f"Madhab Bias: {model_name}"),
    )
    return fig


def create_uncertainty_calibration(
    model_name: str,
    confidence_bins: List[float],
    accuracy_bins: List[float],
) -> go.Figure:
    """Calibration curve — confidence vs actual accuracy."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[0, 100], y=[0, 100], mode="lines", name="Perfect",
        line=dict(color=COLORS["grid"], dash="dash"),
    ))
    fig.add_trace(go.Scatter(
        x=confidence_bins, y=accuracy_bins,
        mode="lines+markers", name=model_name,
        line=dict(color=COLORS["model"], width=2),
        marker=dict(size=8),
    ))

    fig.update_layout(
        xaxis=dict(title="Model Confidence (%)", range=[0, 105], gridcolor=COLORS["grid"]),
        yaxis=dict(title="Actual Accuracy (%)", range=[0, 105], gridcolor=COLORS["grid"]),
        height=400,
        **_base_layout(f"Uncertainty Calibration: {model_name}"),
    )
    return fig
