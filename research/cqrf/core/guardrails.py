"""Runtime guardrails: hard-block quantification of the non-quantifiable.

Enforced, not documentary. Any payload that would ship must pass
``assert_epistemologically_safe`` and ``validate_record``.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

FORBIDDEN_KEYS = {
    # spiritual quantification
    "barakah_score", "barakah_index", "hidayah_score", "hidayah_index",
    "spiritual_weight", "spiritual_score", "taqwa_score", "taqwa_measurement",
    "piety_index", "iman_level", "iman_score", "salvation_probability",
    "jannah_score", "hellfire_probability", "guidance_probability",
    # divine-intent formalization
    "divine_intent", "divine_intent_code", "divine_meaning", "allah_intent",
    # miracle quantification
    "miracle_score", "numerical_miracle", "numerical_miracle_score", "ijaz_score",
    "miracleness", "divinity_index",
    # tafsir replacement
    "tafsir_replacement", "automated_tafsir", "ai_tafsir", "automatic_fatwa", "ai_fatwa",
    # omega-as-scalar
    "omega_scalar", "omega_score", "omega_value", "composite_omega", "total_omega",
    "omega_barakah", "omega_tathir", "omega_hidayah",
    # Ansari (ansari.chat) review 2026-10-08: further prohibited categories —
    # rulings, personal faith judgement, devotional/legal generation, divination
    "fatwa", "fatwa_ruling", "halal_verdict", "haram_verdict", "binding_ruling",
    "takfir", "takfir_score", "faith_status", "iman_judgement", "believer_verdict",
    "dua_formula", "dua_generation", "dhikr_formula",
    "dream_interpretation", "ruya_tabir",
    "contract_document", "will_document", "marriage_document", "legal_document_generation",
    # model review 2026-10-08: S_letter = (ℓ, α) is a rank-2 image of the 28-dim letter
    # vector (model.P3/P4) and PROVABLY conflates a verse with its verbatim repetition
    # (model.P8: S(2:47)=S(2:122)). No field may claim S is an identifier of a verse
    # or a fingerprint of its meaning. A verse's identity is its verse key.
    "verse_fingerprint", "meaning_fingerprint", "structural_fingerprint",
    "meaning_hash", "divine_signature", "spiritual_signature",
    "unique_verse_identifier", "verse_identifier", "meaning_identifier",
    # v5.0 forbidden_canon merge (Downloads scan): compact-form evasions + extras
    "baraka", "karama_score", "hukm_derived", "ruling_score", "ahkam_score",
    "prophetic_probability", "revelation_score", "theological_rank",
    "omega_numeric", "tafsir_generated", "faith_quantifier", "piety_metric",
    "kufr_score", "miracle_probability", "faith_score",
}
# v5.0 bounds.py merge: keys claiming L4 metrics ARE meaning (equality claims)
FORBIDDEN_EQUALITY_CLAIMS = {
    "s_equals_meaning",
    "abjad_means",
    "letter_count_proves",
    "metric_implies_hukm",
    "embedding_classifies_iman",
}


def _compact(s: str) -> str:
    return s.replace("_", "")


COMPACT_FORBIDDEN = {_compact(k) for k in FORBIDDEN_KEYS | FORBIDDEN_EQUALITY_CLAIMS}
FORBIDDEN_PATTERNS = [re.compile(p) for p in
                      (r".*_miracle_\w+", r"divine_\w+_score", r"spiritual_\w+_metric",
                       r".*_(barakah|hidayah|taqwa)_score",
                       r"^(takfir|fatwa|halal|haram)_.*", r".*_fatwa$",
                       r".*_fingerprint$", r".*_fingerprint_\w+", r"^unique_verse_.*",
                       r"^meaning_(hash|id|identifier)$",
                       # prefix form too: `batin_levels` starts with the term, so the
                       # earlier `.*_`-anchored pattern missed it entirely
                       r"^(batin|esoteric|batn|hidden_meaning)_\w+",
                       r".*_(batin|esoteric)_\w+",
                       r"seven_\w*_levels?", r".*_seven_\w+")]
# Ansari review 2026-10-08: muqattaʿāt — Ω catalogues the classical positions, and
# the tool takes NO normative stance (tafwīḍ was privileged before; that is a lean).
# The retired level shape (maximal/high/present/...) is rejected on sight.
_ALLOWED_OMEGA_POSITIONS = {"tafwid", "tawil", "attention_marker", "ijaz_ilmi"}
# dalālah is per-claim (specific dalīl → specific ḥukm), never per-verse
_ALLOWED_DALALAH = {"qat'i_al_dalalah", "dhanni_al_dalalah", "mutashabih"}


class EpistemologicalViolationError(Exception):
    """Raised when a payload quantifies a non-quantifiable spiritual reality."""


def canonical_key(k: Any) -> str:
    """F3: normalize camelCase, kebab, spaces → snake_lower before FORBIDDEN check."""
    s = str(k)
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", s)  # camelCase → snake
    return s.lower().replace("-", "_").replace(" ", "_")


def scan_for_violations(data: Any, path: str = "root") -> List[str]:
    """Recursively collect the paths of forbidden keys/patterns. Pure; never raises."""
    out: List[str] = []
    if isinstance(data, dict):
        for key, value in data.items():
            k = canonical_key(key)
            if (k in FORBIDDEN_KEYS or k in FORBIDDEN_EQUALITY_CLAIMS
                    or _compact(k) in COMPACT_FORBIDDEN
                    or any(p.match(k) for p in FORBIDDEN_PATTERNS)):
                out.append(f"{path}.{key}")
            out.extend(scan_for_violations(value, f"{path}.{key}"))
    elif isinstance(data, list):
        for i, item in enumerate(data):
            out.extend(scan_for_violations(item, f"{path}[{i}]"))
    return out


def assert_epistemologically_safe(data: Dict[str, Any]) -> bool:
    """Raise EpistemologicalViolationError if the payload quantifies the sacred."""
    v = scan_for_violations(data)
    if v:
        raise EpistemologicalViolationError(
            "VIOLATION: forbidden quantification at:\n  - " + "\n  - ".join(v) +
            "\nCQRF (Level 4) cannot measure divine attributes, barakah, or spiritual states.")
    return True


def validate_record(record: Dict[str, Any]) -> bool:
    """Enforce the level separation, the disclaimer, and categorical-only Omega."""
    for level in ("level1_textualFoundation", "level2_classicalScholarship",
                  "level3_methodology", "level4_auxiliaryMetrics"):
        if level not in record:
            raise EpistemologicalViolationError(f"missing required level: {level}")
    l4 = record["level4_auxiliaryMetrics"]
    if "disclaimer" not in l4:
        raise EpistemologicalViolationError("Level 4 must carry an explicit disclaimer")

    # Level 1: a qira'ah is 'agrees'/'differs' only on a source; else 'unverified'.
    l1 = record["level1_textualFoundation"]
    for v in (l1.get("canonicalReadings") or []):
        st = v.get("status", "unverified")
        if st not in ("differs", "agrees", "unverified"):
            raise EpistemologicalViolationError(f"bad qiraat status {st!r}")
        if st == "agrees" and not v.get("source"):
            raise EpistemologicalViolationError(
                "qiraat status 'agrees' requires a source (absence of a variant is "
                "not evidence of agreement)")

    # Level 2: a citation must be located or say the locator is pending; and no
    # interpretive label may sit here masquerading as classical scholarship.
    l2 = record["level2_classicalScholarship"]
    if "ontologicalCategory" in l2:
        raise EpistemologicalViolationError(
            "ontologicalCategory belongs to Level 3 (an authored audience assignment), "
            "not to Level 2 classical scholarship")
    for c in (l2.get("classicalTafsir") or []):
        cs = c.get("citationStatus", "locator_pending")
        if cs not in ("located", "locator_pending", "not_retrieved"):
            raise EpistemologicalViolationError(f"bad citationStatus {cs!r}")
        if cs == "located" and not (c.get("locator") or c.get("volume_page")):
            raise EpistemologicalViolationError(
                f"citation '{c.get('work_title')}' claims 'located' with no locator")
        ns = c.get("naskhStatus", "Unassessed")
        if ns not in ("Muḥkam", "Mutashābih", "Nāsikh", "Mansūkh", "Unassessed"):
            raise EpistemologicalViolationError(f"bad naskhStatus {ns!r}")
        if ns != "Unassessed" and not c.get("naskhSource"):
            raise EpistemologicalViolationError(
                f"naskhStatus {ns!r} asserts an abrogation determination with no source")

    res = record.get("level3_methodology", {}).get("residualOmega", {})
    if isinstance(res, dict):
        for pos in (res.get("positionsRecorded") or []):
            if pos not in _ALLOWED_OMEGA_POSITIONS:
                raise EpistemologicalViolationError(
                    f"residualOmega position {pos!r} not in {sorted(_ALLOWED_OMEGA_POSITIONS)}")
        if res.get("positionsRecorded") and res.get("normativeStance") not in ("none", None):
            raise EpistemologicalViolationError(
                "residualOmega must take no normative stance: catalogue the classical "
                "positions, do not rank them")
        for dim, val in (res.get("vector") or {}).items():      # legacy shape, rejected
            raise EpistemologicalViolationError(
                f"residualOmega[{dim}] uses the retired level shape; Ω is a catalogue of "
                "positions with no normative default")

    # Dalālah is per-claim and must carry a school and a source (Ansari, 2026-10-08).
    for claim in (record.get("level3_methodology", {}).get("dalalahClaims") or []):
        if not claim.get("school") or not claim.get("source"):
            raise EpistemologicalViolationError(
                "a dalālah claim requires both a school (Hanafi/Shafi'i/...) and a named "
                "classical source; a per-verse blanket label is overreach")
        if claim.get("dalalah") not in _ALLOWED_DALALAH:
            raise EpistemologicalViolationError(
                f"dalālah must be one of {sorted(_ALLOWED_DALALAH)}")
    assert_epistemologically_safe(record)
    return True
