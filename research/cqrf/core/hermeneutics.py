"""The hermeneutic registers of Qur'anic reading — the tradition's own layers.

CQRF's four levels (source / tradition / methodology / auxiliary) are an *epistemic*
hierarchy: they say where a claim gets its authority. They are **not** a hermeneutic
hierarchy — they say nothing about *which register of reading* a claim belongs to. The
framework was silently operating in one register (ẓāhir) while presenting itself as
register-neutral. This module makes the register explicit on every interpretive claim.

The registers, in the order the tradition itself places them:

  ẓāhir      outward: the apparent, linguistic, evidence-bound meaning. What tafsīr
             bi-l-maʾthūr, iʿrāb, gharīb and the legal reading establish. **Consensus.**
  taʾwīl     interpretation away from the apparent sense toward a possible alternative,
             *on evidence*. Classical usage also includes the realisation of meaning.
             **Consensus as a category; every individual taʾwīl is judged on its evidence.**
  ishāra     allusion: a hint perceived by the listener, without displacing ẓāhir.
             The Sufi exegetes (al-Sulāmī, al-Qushayrī). **Contested — not universal.**
  laṭāʾif     subtleties; ḥaqāʾiq realities. Deeper again on the same Sufi scheme.
             **Contested; often accepted only as personal insight, never as binding.**
  tafwīḍ     consignment: the meaning is real but known only to God (muqattaʿāt).
             Recorded, never resolved.

**Two rules the tradition insists on, encoded here:**

  1. `ishāra`/`laṭāʾif`/`ḥaqāʾiq` may **never** displace or contradict `ẓāhir`. A
     register claim that contradicts the apparent meaning is not a deeper reading; it is
     a different text. Encoded as `assert_not_displacing_apparent`.
  2. `taʾwīl` requires **evidence**. Without a cited justification it is refused — the
     same source-or-absent rule the rest of the framework uses.

**And one construct the framework must NOT model.** The report that every verse has a
ẓahr and a baṭn "to seven baṭns" is, per Ansari (2026-10-12), **weak or unauthentic**:
al-Suyūṭī notes the chains are questionable and Ibn Taymiyyah rejects the numerical
claim outright while affirming the Qur'an's depth. The *number seven* and the *chain of
nested baṭns* are therefore a blocked construct (`SEVEN_LAYERS_REPORT`), not a schema.
Modeling it would encode a weak report as structure.

The six registers are NOT a ladder in which each rung supersedes the last. They are
parallel modes of reading, and a verse can carry a ẓāhir reading and an ishāra at once —
which is precisely why the register must be a *field on each claim*, not a level on the
verse.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

ZAHIR = "zahir"
TAWIL = "tawil"
ISHARA = "ishara"
LATAIF = "lataif"
HAQAIQ = "haqaiq"
TAFWID = "tafwid"

REGISTERS = (ZAHIR, TAWIL, ISHARA, LATAIF, HAQAIQ, TAFWID)

# Ansari (2026-10-12): which registers are consensus, which contested, which consigned.
CONSENSUS = {ZAHIR}
CONTESTED = {ISHARA, LATAIF, HAQAIQ}
CONSIGNED = {TAFWID}
TAWIL_STATUS = "consensus as a category; each individual taʾwīl judged on its evidence"

# registers that may never contradict or replace the apparent meaning
SUBORDINATE_TO_ZAHIR = frozenset({ISHARA, LATAIF, HAQAIQ})

REGISTER_SPEC: Dict[str, Dict[str, str]] = {
    ZAHIR: {
        "name": "ẓāhir — outward",
        "status": "consensus",
        "established_by": "tafsīr bi-l-maʾthūr, iʿrāb, gharīb al-Qurʾān, aḥkām",
        "requires": "nothing beyond the source itself; every reading here is cited",
    },
    TAWIL: {
        "name": "taʾwīl — interpretation away from the apparent sense",
        "status": TAWIL_STATUS,
        "established_by": "a cited justification, not merely an inclination",
        "requires": ("`evidence` naming the justification; Ansari (2026-10-12): valid "
                     "taʾwīl must be supported by evidence and must not contradict the "
                     "apparent meaning without justification"),
    },
    ISHARA: {
        "name": "ishāra — allusion",
        "status": "contested",
        "established_by": "a named Sufi exegete (al-Sulāmī, al-Qushayrī)",
        "requires": "the exegete must be named; may not displace ẓāhir",
    },
    LATAIF: {
        "name": "laṭāʾif — subtleties",
        "status": "contested",
        "established_by": "a named Sufi exegete",
        "requires": "the exegete must be named; may not displace ẓāhir",
    },
    HAQAIQ: {
        "name": "ḥaqāʾiq — realities",
        "status": "contested",
        "established_by": "a named Sufi exegete; personal states are not transmissible",
        "requires": "the exegete must be named; may not displace ẓāhir",
    },
    TAFWID: {
        "name": "tafwīḍ — consignment to God",
        "status": "consigned",
        "established_by": "the position that the meaning is known only to God",
        "requires": ("recorded as one position among several (see the Ω catalogue); "
                     "never resolved, never scored"),
    },
}

# A construct the framework refuses to model as structure.
SEVEN_LAYERS_REPORT = {
    "construct": "each verse has a ẓahr and a baṭn, and each baṭn has a baṭn to seven baṭns",
    "status": "weak / inauthentic",
    "assessment": ("Ansari (2026-10-12): most classical scholars, including al-Suyūṭī and "
                   "Ibn Taymiyyah, considered these reports weak or unauthentic as hadith. "
                   "al-Suyūṭī noted the chains are questionable; Ibn Taymiyyah rejected the "
                   "numerical claim outright while affirming the Qur'an's depth."),
    "consequence": ("NOT modelled as structure. There is no `sevenBatinLevels` field and "
                    "none may be added. The permissible claim is only the qualitative one: "
                    "the Qur'an's meanings are inexhaustible (18:109)."),
}


class HermeneuticViolation(ValueError):
    """Raised when a register claim breaks the tradition's own constraints."""


def register_claim(register: str, *, claim: str,
                   evidence: Optional[str] = None,
                   exegete: Optional[str] = None,
                   contradicts_apparent: bool = False) -> Dict[str, Any]:
    """Record one reading under one register, enforcing that register's requirement.

    - ẓāhir: nothing extra needed (the citation carries it).
    - taʾwīl: `evidence` is required (Ansari: valid taʾwīl is supported by evidence).
    - ishāra / laṭāʾif / ḥaqāʾiq: `exegete` is required, and the claim may not contradict
      the apparent meaning.
    - tafwīḍ: recorded, never resolved.
    """
    if register not in REGISTERS:
        raise HermeneuticViolation(f"unknown register {register!r}; expected {REGISTERS}")
    if register == TAWIL and not evidence:
        raise HermeneuticViolation(
            "taʾwīl requires cited evidence; a taʾwīl without justification is refused")
    if register in SUBORDINATE_TO_ZAHIR:
        if not exegete:
            raise HermeneuticViolation(
                f"{register} requires a named exegete — it is a contested register and "
                "must be attributed, not asserted")
        if contradicts_apparent:
            raise HermeneuticViolation(
                f"{register} may not displace or contradict ẓāhir; a reading that does is "
                "not a deeper reading of this text")
    return {
        "register": register,
        "registerName": REGISTER_SPEC[register]["name"],
        "registerStatus": REGISTER_SPEC[register]["status"],
        "claim": claim,
        "evidence": evidence,
        "exegete": exegete,
        "subordinateToZahir": register in SUBORDINATE_TO_ZAHIR,
    }


def register_coverage(records) -> Dict[str, Any]:
    """Which registers actually appear in a corpus — measured, not assumed."""
    counts: Dict[str, int] = {r: 0 for r in REGISTERS}
    for rec in records:
        # the declared reading register
        hr = (rec.get("level3_methodology") or {}).get("hermeneuticRegister") or {}
        if hr.get("readingIn"):
            counts[hr["readingIn"]] = counts.get(hr["readingIn"], 0) + 1
        # explicit register claims, at either level
        for lvl in ("level2_classicalScholarship", "level3_methodology"):
            for c in (rec.get(lvl) or {}).get("registerClaims") or []:
                r = c.get("register", "")
                if r:
                    counts[r] = counts.get(r, 0) + 1
        # every retrieved citation carries its own register
        for c in (rec.get("level2_classicalScholarship") or {}).get("classicalTafsir") or []:
            r = c.get("register")
            if r:
                counts[r] = counts.get(r, 0) + 1
    present = [r for r, n in counts.items() if n]
    return {
        "counts": counts,
        "registersPresent": present,
        "registersAbsent": [r for r in REGISTERS if r not in present],
        "note": ("Collapse to a single register is the failure this module exists to "
                 "prevent: if only ẓāhir appears, the framework reads in one mode and "
                 "must say so rather than imply it spans the tradition's layers."),
    }
