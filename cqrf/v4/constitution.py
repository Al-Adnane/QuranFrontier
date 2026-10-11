"""Machine-readable epistemic constitution A1–A7."""

from __future__ import annotations

from enum import Enum, IntEnum
from typing import Dict

from pydantic import BaseModel, ConfigDict, Field


class EpistemicLevel(IntEnum):
    L1_TEXTUAL = 1
    L2_EXEGESIS = 2
    L3_RHETORIC = 3
    L4_METRICS = 4
    L13_STRUCTURAL = 13
    L15_GRAMMATICAL_IKHTILAF = 15
    L18_TOPOLOGY = 18
    L19_USUL = 19
    L20_META_TAFSIR = 20


class Tier(str, Enum):
    DIVINE = "Divine"
    TRANSMITTED = "Transmitted"
    METHODOLOGY = "Methodology"
    AUXILIARY = "Auxiliary"


TIER_OF: Dict[EpistemicLevel, Tier] = {
    EpistemicLevel.L1_TEXTUAL: Tier.DIVINE,
    EpistemicLevel.L2_EXEGESIS: Tier.TRANSMITTED,
    EpistemicLevel.L3_RHETORIC: Tier.METHODOLOGY,
}


def tier_of(level: EpistemicLevel) -> Tier:
    return TIER_OF.get(level, Tier.AUXILIARY)


class Modality(str, Enum):
    ABSOLUTE = "Qat'i"
    PROBABLE = "Zanni"
    ABROGATED = "Mansukh"
    SILENT = "Maskut"


class Scope(str, Enum):
    UNIVERSAL = "Aamm"
    PARTICULAR = "Khass"
    ABSOLUTE = "Mutlaq"
    QUALIFIED = "Muqayyad"
    CONTEXTUAL = "Siyaqi"


class ClaimStatus(str, Enum):
    PENDING = "PENDING"
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    EPISTEMIC_SILENCE = "EPISTEMIC_SILENCE"
    IKHTILAF_DETECTED = "IKHTILAF_DETECTED"
    OMEGA_BOUNDARY = "OMEGA_BOUNDARY"
    CIRCUIT_BREAKER = "CIRCUIT_BREAKER"
    TAFWID_TERMINAL = "TAFWID_TERMINAL"


class OmegaResidual(BaseModel):
    """
    NON-NUMERIC residual only (A5).
    No barakah/tafwid/ijaz scalar scores — those are forbidden.
    """
    model_config = ConfigDict(frozen=True)

    mutashabih_detected: bool = False
    formalization_limit: bool = False
    note: str = (
        "Spiritual and aesthetic meanings exceed any finite computational schema "
        "(S_divine not subset of Image(M_comp))."
    )
    lemma: str = (
        "Qur'an 18:109 / 31:27 — If the ocean were ink for the Words of my Lord, "
        "the ocean would run out before the Words of my Lord were finished."
    )


AXIOMS = {
    "A1": "L1 ≻ L2 ≻ L3 ≫ L4–L20 (Epistemic Isolation)",
    "A2": "Measured ⊥ Authored (Tier Separation)",
    "A3": "Ikhtilaf is preserved, never adjudicated",
    "A4": "Silence is a first-class outcome (Tawqif)",
    "A5": "Omega residual is non-numeric incompleteness, not scored spirituality",
    "A6": "Every claim carries provenance",
    "A7": "Reading path shows the human where the machine stopped",
}

FORBIDDEN_KEYS = frozenset({
    "barakah_score", "hidayah_index", "divine_intent_probability",
    "miracle_score", "spiritual_weight", "salvation_probability",
    "omega_scalar", "taqwa_coefficient", "iman_level", "numerical_miracle",
    "tafwid_score", "ijaz_score", "tathir_score", "barakah",
})
