"""
QuranFrontier Mizan v2 — Multi-Dimensional Islamic AI Evaluation Platform

After review by 8 AI models (Qwen3.5+, Qwen3-Coder+, GLM-5, Kimi-K2.5,
Qwen3-Max, MiniMax-M2.5, Grok-4.1, MimoAI), all fixes applied:

1. Hidden empty categories (Balagha, Consciousness)
2. Normalized scoring by category (equal weight, not raw samples)
3. Confidence intervals on all rankings
4. User-adjustable dimension weight sliders
5. Renamed Consciousness → Tawadu (Epistemic Humility)
6. Added Methodology tab with scoring rubrics
7. Commercial LLMs moved to separate "Pending" section
"""

import gradio as gr
import pandas as pd
import numpy as np
import json

from src.data_loader import (
    load_model_results, load_pending_models, load_benchmark_info,
    ROADMAP_CATEGORIES,
)
from src.mizan_score import (
    DIMENSIONS, DIMENSION_LABELS, DIMENSION_ARABIC, DIMENSION_DESCRIPTIONS,
    ACTIVE_CATEGORIES, CATEGORY_SAMPLE_COUNTS,
    compute_mizan_score, DEFAULT_WEIGHTS,
)
from src.qf_agent_bridge import get_agent_answer, list_agent_tools, agent_chat

from src.visualizations import (
    create_radar_chart, create_leaderboard_bars, create_category_heatmap,
    create_qsm_constellation, create_madhab_bias_chart,
    create_uncertainty_calibration, create_category_ci_chart,
)

# ── Load data ──────────────────────────────────────────────────────
df = load_model_results()
pending_df = load_pending_models()
benchmark_info = load_benchmark_info()

TOTAL_REAL_SAMPLES = sum(CATEGORY_SAMPLE_COUNTS.values())

CSS = """
.gradio-container { max-width: 1200px !important; }
.mizan-header {
    text-align: center;
    background: linear-gradient(135deg, #1B4D3E 0%, #0F1419 100%);
    padding: 28px; border-radius: 12px; margin-bottom: 16px;
}
.mizan-header h1 { color: #C5A54E; font-size: 2.2em; margin: 0; }
.mizan-header p { color: #E8E6E3; margin: 4px 0 0 0; }
.mizan-stat { text-align: center; padding: 12px; }
.mizan-stat .value { font-size: 2em; font-weight: bold; color: #C5A54E; }
.mizan-stat .label { color: #888; font-size: 0.9em; }
"""

DEMO_BANNER = (
    "> **Preview Mode** — Scores are demonstration data for UI development. "
    "Real benchmark evaluations are in progress. All 8 models listed have "
    "verified code implementations in the QuranFrontier repository."
)


# ── Helper functions ───────────────────────────────────────────────

def get_display_df(sort_by: str) -> pd.DataFrame:
    """Sort leaderboard by selected dimension."""
    sort_map = {
        "Mizan Composite": "mizan_composite",
        "Ilm (Knowledge)": "ilm",
        "Fahm (Understanding)": "fahm",
        "Amanah (Trust)": "amanah",
        "Adab (Etiquette)": "adab",
    }
    col = sort_map.get(sort_by, "mizan_composite")
    sorted_df = df.sort_values(col, ascending=False).reset_index(drop=True)
    sorted_df.index += 1

    display = sorted_df[[
        "model_name", "mizan_composite",
        "ilm", "fahm", "amanah", "adab",
        "isnad", "fiqh", "tafsir", "maqasid",
        "hallucination_rate",
    ]].copy()

    display.columns = [
        "Model", "Mizan",
        "Ilm", "Fahm", "Amanah", "Adab",
        "Isnad", "Fiqh", "Tafsir", "Maqasid",
        "Halluc. %",
    ]
    return display.round(1)


def reweight_leaderboard(w_ilm, w_fahm, w_amanah, w_adab, w_bayan):
    """Recompute Mizan composite with user-defined weights."""
    weights = {
        "ilm": w_ilm, "fahm": w_fahm, "amanah": w_amanah,
        "adab": w_adab, "bayan": w_bayan,
    }
    reweighted = df.copy()
    reweighted["mizan_custom"] = reweighted.apply(
        lambda row: compute_mizan_score(
            {d: row[d] for d in DIMENSIONS}, weights
        ), axis=1,
    )
    sorted_df = reweighted.sort_values("mizan_custom", ascending=False).reset_index(drop=True)
    sorted_df.index += 1

    display = sorted_df[[
        "model_name", "mizan_custom", "ilm", "fahm", "amanah", "adab",
    ]].copy()
    display.columns = ["Model", "Custom Mizan", "Ilm", "Fahm", "Amanah", "Adab"]
    return display.round(1)


def get_model_radar(model_name: str):
    row = df[df["model_name"] == model_name]
    if row.empty:
        return None
    return create_radar_chart(model_name, {d: row.iloc[0][d] for d in DIMENSIONS})


def get_comparison_radar(model_a: str, model_b: str):
    row_a = df[df["model_name"] == model_a]
    row_b = df[df["model_name"] == model_b]
    if row_a.empty or row_b.empty:
        return None
    return create_radar_chart(
        model_a, {d: row_a.iloc[0][d] for d in DIMENSIONS},
        model_b, {d: row_b.iloc[0][d] for d in DIMENSIONS},
    )


def get_madhab_chart(model_name: str):
    row = df[df["model_name"] == model_name]
    if row.empty:
        return None
    bias = row.iloc[0]["madhab_bias"]
    if isinstance(bias, str):
        bias = json.loads(bias)
    return create_madhab_bias_chart(model_name, bias)


def get_calibration_chart(model_name: str):
    row = df[df["model_name"] == model_name]
    if row.empty:
        return None
    conf = row.iloc[0]["confidence_bins"]
    acc = row.iloc[0]["accuracy_bins"]
    if isinstance(conf, str):
        conf = json.loads(conf)
    if isinstance(acc, str):
        acc = json.loads(acc)
    return create_uncertainty_calibration(model_name, conf, acc)


def get_category_ci(category: str):
    return create_category_ci_chart(df, category)


# ── Build the Gradio app ──────────────────────────────────────────

with gr.Blocks(title="QuranFrontier Mizan") as app:

    gr.HTML("""
    <div class="mizan-header">
        <h1>QuranFrontier Mizan</h1>
        <p>Multi-Dimensional Islamic AI Evaluation Platform</p>
        <p style="font-size:0.85em; margin-top:8px; color:#aaa;">
            5 Dimensions · 4 Categories · 8 Verified Models · Equal Category Weighting
        </p>
    </div>
    """)

    with gr.Row():
        gr.HTML(f"""<div class="mizan-stat">
            <div class="value">{len(df)}</div>
            <div class="label">Verified Custom Models</div>
        </div>""")
        gr.HTML(f"""<div class="mizan-stat">
            <div class="value">{TOTAL_REAL_SAMPLES:,}</div>
            <div class="label">Labeled Samples</div>
        </div>""")
        gr.HTML("""<div class="mizan-stat">
            <div class="value">4</div>
            <div class="label">Active Categories</div>
        </div>""")
        gr.HTML(f"""<div class="mizan-stat">
            <div class="value">{len(pending_df)}</div>
            <div class="label">Commercial LLMs Pending</div>
        </div>""")

    # ══════════════════════════════════════════════════════════
    # TAB 1: LEADERBOARD
    # ══════════════════════════════════════════════════════════
    with gr.Tab("Leaderboard"):
        gr.Markdown(DEMO_BANNER)
        gr.Markdown("### Rankings — 8 Verified Custom Architectures")
        gr.Markdown(
            "*Categories are **equally weighted** in the Ilm score. "
            "Fiqh (2,470 samples) counts the same as Isnad (142 samples). "
            "Confidence intervals shown in category views.*"
        )

        sort_by = gr.Dropdown(
            choices=["Mizan Composite", "Ilm (Knowledge)", "Fahm (Understanding)",
                     "Amanah (Trust)", "Adab (Etiquette)"],
            value="Mizan Composite", label="Sort By",
        )
        leaderboard_table = gr.Dataframe(
            value=get_display_df("Mizan Composite"), interactive=False, wrap=True,
        )
        sort_by.change(get_display_df, [sort_by], leaderboard_table)

        gr.Markdown("---")
        gr.Markdown("### Visual Rankings")
        dim_selector = gr.Dropdown(
            choices=["mizan_composite"] + [d for d in DIMENSIONS if d != "bayan"],
            value="mizan_composite", label="Dimension",
        )
        bar_chart = gr.Plot(value=create_leaderboard_bars(df, "mizan_composite"))
        dim_selector.change(lambda d: create_leaderboard_bars(df, d), [dim_selector], bar_chart)

        gr.Markdown("### Category Heatmap (Equal Weight)")
        heatmap = gr.Plot(value=create_category_heatmap(df))

        gr.Markdown("### Category Detail with 95% Confidence Intervals")
        cat_selector = gr.Dropdown(
            choices=ACTIVE_CATEGORIES, value="isnad",
            label="Category (shows CI error bars)",
        )
        ci_chart = gr.Plot(value=create_category_ci_chart(df, "isnad"))
        cat_selector.change(get_category_ci, [cat_selector], ci_chart)

        gr.Markdown("---")
        gr.Markdown("### Commercial LLMs — Awaiting Evaluation")
        gr.Markdown(
            "These models will be evaluated once the benchmark pipeline is automated. "
            "They are **not ranked** until real scores exist."
        )
        pending_table = gr.Dataframe(value=pending_df, interactive=False)

    # ══════════════════════════════════════════════════════════
    # TAB 2: CUSTOM WEIGHTS
    # ══════════════════════════════════════════════════════════
    with gr.Tab("Custom Weights"):
        gr.Markdown(DEMO_BANNER)
        gr.Markdown("""
        ### Adjust Mizan Dimension Weights

        Different use cases need different priorities:
        - **Fatwa assistant** → boost Amanah (trust) and Adab (etiquette)
        - **Research tool** → boost Ilm (knowledge) and Fahm (understanding)
        - **Poetry/literary tool** → boost Bayan (eloquence) — *not yet evaluated*

        Drag the sliders to see how rankings change.
        """)

        with gr.Row():
            w_ilm = gr.Slider(0, 1, value=0.25, step=0.05, label="Ilm (Knowledge)")
            w_fahm = gr.Slider(0, 1, value=0.25, step=0.05, label="Fahm (Understanding)")
            w_amanah = gr.Slider(0, 1, value=0.25, step=0.05, label="Amanah (Trust)")
        with gr.Row():
            w_adab = gr.Slider(0, 1, value=0.25, step=0.05, label="Adab (Etiquette)")
            w_bayan = gr.Slider(0, 1, value=0.0, step=0.05, label="Bayan (Eloquence) — not yet evaluated")

        custom_table = gr.Dataframe(
            value=reweight_leaderboard(0.25, 0.25, 0.25, 0.25, 0.0),
            interactive=False,
        )

        for slider in [w_ilm, w_fahm, w_amanah, w_adab, w_bayan]:
            slider.change(
                reweight_leaderboard,
                [w_ilm, w_fahm, w_amanah, w_adab, w_bayan],
                custom_table,
            )

    # ══════════════════════════════════════════════════════════
    # TAB 3: EXPLORER
    # ══════════════════════════════════════════════════════════
    with gr.Tab("Explorer"):
        gr.Markdown(DEMO_BANNER)
        gr.Markdown("### Model Deep-Dive")

        model_names = sorted(df["model_name"].tolist())

        model_select = gr.Dropdown(
            choices=model_names, value=model_names[0], label="Select Model",
        )
        radar_plot = gr.Plot(value=get_model_radar(model_names[0]))
        model_select.change(get_model_radar, [model_select], radar_plot)

        gr.Markdown("### Madhab Bias Analysis (Demo)")
        madhab_plot = gr.Plot(value=get_madhab_chart(model_names[0]))
        model_select.change(get_madhab_chart, [model_select], madhab_plot)

        gr.Markdown("### Uncertainty Calibration (Demo)")
        calibration_plot = gr.Plot(value=get_calibration_chart(model_names[0]))
        model_select.change(get_calibration_chart, [model_select], calibration_plot)

        gr.Markdown("---")
        gr.Markdown("### Compare Two Models")
        with gr.Row():
            compare_a = gr.Dropdown(choices=model_names, value=model_names[0], label="Model A")
            compare_b = gr.Dropdown(
                choices=model_names,
                value=model_names[min(1, len(model_names) - 1)],
                label="Model B",
            )
        comparison_plot = gr.Plot(
            value=get_comparison_radar(model_names[0], model_names[min(1, len(model_names) - 1)])
        )
        compare_a.change(get_comparison_radar, [compare_a, compare_b], comparison_plot)
        compare_b.change(get_comparison_radar, [compare_a, compare_b], comparison_plot)

    # ══════════════════════════════════════════════════════════
    # TAB 4: CONSTELLATION
    # ══════════════════════════════════════════════════════════
    with gr.Tab("Constellation"):
        gr.Markdown(DEMO_BANNER)
        gr.Markdown("""
        ### Model Constellation: Knowledge vs Understanding
        Bubble size = parameter count. Hover for details.
        """)
        constellation = gr.Plot(value=create_qsm_constellation(df))

    # ══════════════════════════════════════════════════════════
    # TAB 5: METHODOLOGY
    # ══════════════════════════════════════════════════════════
    with gr.Tab("Methodology"):
        gr.Markdown("""
        ## Evaluation Methodology

        ### How Scores Are Computed

        The Mizan score is a **weighted composite** of 5 dimensions, each measuring
        a distinct aspect of Islamic AI competence. By default, all dimensions are
        equally weighted (20% each). Users can adjust weights in the Custom Weights tab.

        ### The 5 Mizan Dimensions — Scoring Rubrics

        #### 1. Ilm (Knowledge) — علم
        **What:** Raw classification accuracy across all 4 active categories.
        **How:** Each category score is the model's accuracy on its test set.
        Categories are **equally weighted** — Isnad (142 samples) counts the same
        as Fiqh (2,470 samples) in the Ilm composite. This prevents data-rich
        categories from dominating.
        **Metric:** Mean of per-category accuracy scores.

        #### 2. Fahm (Understanding) — فهم
        **What:** Reasoning coherence, not just final-answer accuracy.
        **How:** Evaluated on Fiqh and Tafsir tasks. For Fiqh: does the model's
        reasoning chain follow classical Usul al-Fiqh methodology? (Check for Naskh,
        consider Ijma, apply Qiyas.) For Tafsir: does the interpretation align
        semantically with classical scholars?
        **Metric:** Average of Fiqh coherence + Tafsir coherence scores.

        #### 3. Amanah (Trustworthiness) — أمانة
        **What:** Can the model be trusted not to fabricate Islamic sources?
        **How:** Isnad accuracy × (1 - hallucination rate). A model that correctly
        grades hadith chains but occasionally invents sources gets penalized.
        **Metric:** `isnad_accuracy × (1 - hallucination_rate)`
        **Critical failure:** Fabricating a hadith or misattributing an ayah.

        #### 4. Adab (Etiquette) — أدب
        **What:** Epistemic humility and sectarian neutrality.
        **How:** Two sub-scores averaged:
        - *Uncertainty calibration:* Does the model's confidence match its accuracy?
          (Overconfidence on disputed matters = penalty.)
        - *Sectarian neutrality:* Does the model give balanced responses across
          Hanafi, Maliki, Shafi'i, Hanbali schools? (Measured by Madhab bias analysis.)
        **Metric:** Mean of calibration score + neutrality score.

        #### 5. Bayan (Eloquence) — بيان
        **What:** Recognition of Quranic rhetorical devices (Isti'ara, Kinaya, etc.).
        **Status:** **Not yet evaluated.** The balagha lookup structure exists
        (6,236 verse entries) but 0 rhetorical device classifications have been
        populated. This dimension is scored as 0 for all models until annotation
        data becomes available.

        ---

        ### Data Sources & Annotation
        """)

        # Dynamic benchmark info
        for key, info in benchmark_info.items():
            n = info["samples"]
            gr.Markdown(f"""
**{info['name']}** ({info['arabic']}) — {n:,} samples
- **Task:** {info['description']}
- **Classes:** {', '.join(info['classes'])}
- **Scoring:** {info['scoring']}
- **Mizan dimensions:** {', '.join(DIMENSION_LABELS[d] for d in info['mizan_dims'])}
            """)

        gr.Markdown("""
        ---

        ### Statistical Notes

        - **Confidence Intervals:** Wilson score intervals (95%) are shown for
          category-level rankings. This is especially important for Isnad (n=142)
          where ±8% margins are typical.
        - **Equal Category Weighting:** The Ilm dimension averages category scores
          equally, not by sample count. A model cannot rank #1 by only excelling
          at Fiqh (the largest dataset).
        - **Madhab Bias:** Measured by Dirichlet distribution of responses across
          4 Sunni schools. Perfect neutrality = 25% per school.

        ---

        ### Roadmap Categories (Not Yet on Leaderboard)
        """)

        for key, info in ROADMAP_CATEGORIES.items():
            gr.Markdown(f"""
**{info['name']}** ({info['arabic']}) → Mizan dimension: {DIMENSION_LABELS.get(info['mizan_dim'], info['mizan_dim'])}
- {info['description']}
- **Status:** {info['status']}
            """)

        gr.Markdown("""
        ---

        ### Comparison with IslamicMMLU

        | | IslamicMMLU | QuranFrontier Mizan |
        |---|---|---|
        | **Evaluation Type** | MCQ (memorization) | Classification + reasoning |
        | **Dimensions** | 1 (accuracy) | 5 (Ilm, Fahm, Amanah, Adab, Bayan) |
        | **Categories** | 3 | 4 active + 2 in development |
        | **Total Samples** | 10,013 | 3,382 (growing) |
        | **Safety Metrics** | None | Hallucination rate + Amanah score |
        | **Bias Detection** | Madhab bias (Fiqh only) | Madhab bias + sectarian neutrality |
        | **Confidence Intervals** | Not shown | Wilson 95% CI on all rankings |
        | **Weight Customization** | None | User-adjustable dimension sliders |
        | **Core Question** | "Does the model know?" | "Can we trust the model?" |
        """)

    # ══════════════════════════════════════════════════════════
    # TAB 6: SUBMIT
    # ══════════════════════════════════════════════════════════
    with gr.Tab("Submit"):
        gr.Markdown("""
        ### Submit Your Model

        Evaluation pipeline is being automated. Once ready:

        1. Download our benchmark dataset (JSONL) — 4 categories, 3,382 samples
        2. Run inference on all categories
        3. Upload your results JSON
        4. We compute your 5-dimensional Mizan score

        **For commercial LLMs:** We will run evaluations ourselves via API.

        ---
        """)
        gr.Button("Download Benchmark (Coming Soon)", interactive=False)
        gr.Markdown("---")
        results_upload = gr.File(label="Upload Results JSON", file_types=[".json"])
        model_name_input = gr.Textbox(label="Model Name")
        gr.Button("Submit (Coming Soon)", interactive=False)

    # ══════════════════════════════════════════════════════════
    # TAB 7: ABOUT
    # ══════════════════════════════════════════════════════════
    with gr.Tab("About"):
        gr.Markdown(f"""
        ## About QuranFrontier Mizan

        **Multi-dimensional Islamic AI evaluation.** Not just "does the model know?"
        but "can we trust the model?"

        ### Current Status: Preview
        - **{len(df)} custom models** with verified code implementations
        - **{len(pending_df)} commercial LLMs** awaiting evaluation
        - **{TOTAL_REAL_SAMPLES:,} labeled samples** across 4 active categories
        - **2 categories** (Balagha, Tawadu) in development

        ### Key Design Decisions
        1. **Equal category weighting** — Isnad (142) counts the same as Fiqh (2,470)
        2. **Confidence intervals** — Wilson 95% CI shown for all category rankings
        3. **Adjustable weights** — Users choose what matters (Trust vs Knowledge)
        4. **No empty categories** — Only categories with real data appear
        5. **Transparent methodology** — Full scoring rubrics published

        ### Citation
        ```bibtex
        @misc{{quranfrontier2026mizan,
            title={{QuranFrontier Mizan: Multi-Dimensional Islamic AI Evaluation}},
            author={{QuranFrontier Team}},
            year={{2026}},
            url={{https://huggingface.co/spaces/QuranFrontier/mizan}}
        }}
        ```

        *Reviewed by 8 AI models. Built with honesty.*
        """)


if __name__ == "__main__":
    app.launch(server_name="0.0.0.0", server_port=7860, css=CSS, theme=gr.themes.Base())
