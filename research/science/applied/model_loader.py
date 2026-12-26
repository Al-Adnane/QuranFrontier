"""Load an Islamic-science model by class name. Used by the 13 applied/* aggregators."""
from __future__ import annotations

import importlib
import re
from pathlib import Path

SCIENCE = Path(__file__).resolve().parents[1]

#: Module name -> class name, where the two differ.
CLASS_NAMES = {
    "ShuraConsultationVertex": "ShuraConsultationVertexAlgebraTheory",
    "QalbHeartDynamical": "QalbHeartDynamicalSystemsTheory",
}

#: Moved to _archive/pseudoscience_2026-12-23 on purpose. Do not restore them to make a count go up.
ARCHIVED = {
    "basira_insight_vision", "umm_al_kitab_archetype", "mizan_cosmic_balance_homology",
    "kawn_cosmic_becoming_process", "zakat_hydrodynamics", "qasas_narrative_complexity",
    "furqan_discrimination_manifold", "tartil_recitation_acoustic", "mithaq_covenant_homotopy",
    "teen_salsal_morphogenetic",
}


def load_model(name: str):
    snake = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
    hits = sorted(SCIENCE.glob(f"*/{snake}/{snake}.py"))
    if not hits:
        why = "archived as pseudoscience on 2026-12-23" if snake in ARCHIVED else "not in research/science"
        raise ModuleNotFoundError(f"{snake}: {why}")
    domain = hits[0].parents[1].name
    module = importlib.import_module(f"research.science.{domain}.{snake}.{snake}")
    return getattr(module, CLASS_NAMES.get(name, name))
