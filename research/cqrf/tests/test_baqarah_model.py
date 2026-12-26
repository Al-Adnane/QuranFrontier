"""Tests for E(2) = (V, W, S, X, Π) — the al-Baqarah mathematical explanation object.

Success criteria (from docs/SPEC_BAQARAH_MATH_EXPLANATION.md §5):
  1. 286/286 verses present, text hash-matching Tanzil
  2. 51/51 science nodes present with measured surah-2 status
  3. Every claim in X is FACTUAL / ATTRIBUTED / ABSTAIN — zero exceptions
  4. Per-school records kept parallel (naskh, fawāṣil, qirāʾāt never averaged)
  5. Determinism: two consecutive builds → identical object hash
  6. Guardrails pass: assert_epistemologically_safe + validate_record
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "research" / "science" / "ops" / "artifacts" / "output" / "BAQARAH_MATH_EXPLANATION.json"


def _load() -> dict:
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_file_exists() -> None:
    assert OUT.is_file(), f"{OUT} not produced; run research/cqrf/ml/baqarah_model.py"


def test_286_verses() -> None:
    d = _load()
    assert d["verseCount"] == 286
    assert len(d["V"]) == 286
    # every verse key 2:1 … 2:286 present
    for i in range(1, 287):
        assert f"verse:2:{i}" in d["V"]


def test_6117_words() -> None:
    d = _load()
    assert d["wordCount"] == 6117
    assert len(d["W"]) == 6117


def test_51_sciences() -> None:
    d = _load()
    from research.cqrf.core.discipline_map import TAXONOMY
    assert d["scienceCount"] == len(TAXONOMY)
    assert len(d["S"]) == len(TAXONOMY)


def test_claims_tri_state_only() -> None:
    d = _load()
    allowed = {"FACTUAL", "ATTRIBUTED", "ABSTAIN"}
    for c in d["X"]:
        assert c["claimType"] in allowed, f"bad claimType {c['claimType']!r} in {c['claimId']}"
    # every claim has verseKey, science, claimType, proposition, evidence, provenance
    for c in d["X"]:
        for k in ("claimId", "verseKey", "science", "claimType", "proposition", "evidence", "provenance"):
            assert k in c, f"missing {k} in {c['claimId']}"


def test_no_claim_without_type() -> None:
    d = _load()
    untyped = [c for c in d["X"] if c["claimType"] not in ("FACTUAL", "ATTRIBUTED", "ABSTAIN")]
    assert untyped == []


def test_determinism() -> None:
    """Two consecutive builds produce identical buildHash."""
    import subprocess, sys
    h1 = _load()["Pi"]["buildHash"]
    subprocess.run([sys.executable, "research/cqrf/ml/baqarah_model.py"], check=True,
                   capture_output=True, text=True)
    h2 = _load()["Pi"]["buildHash"]
    assert h1 == h2, f"hash drifted: {h1} != {h2}"


def test_abstain_register() -> None:
    d = _load()
    abstain_claims = [c for c in d["X"] if c["claimType"] == "ABSTAIN"]
    assert len(abstain_claims) == len(d["ABSTAIN_REGISTER"])
    for a in d["ABSTAIN_REGISTER"]:
        assert a["bucket"] in ("absent", "declared_only", "not_representable")
        assert a["reason"]
        assert "science" in a


def test_per_school_parallel_naskh() -> None:
    """Naskh records are per-school, never averaged into one verdict."""
    d = _load()
    naskh_claims = [c for c in d["X"] if c["science"] == "nasikh" and c["claimType"] == "ATTRIBUTED"]
    # at least one verse should carry per-school naskh data
    assert naskh_claims, "no naskh ATTRIBUTED claims found"
    for c in naskh_claims:
        prop = c["proposition"]
        assert "schools" in prop, f"naskh claim {c['claimId']} missing per-school data"


def test_fawasil_disputed_not_averaged() -> None:
    """Fawāṣil disputed positions are recorded per verse, not merged."""
    d = _load()
    fawasil_claims = [c for c in d["X"] if c["science"] == "fawasil" and c["claimType"] == "ATTRIBUTED"]
    assert fawasil_claims, "no fawasil ATTRIBUTED claims found"
    for c in fawasil_claims:
        prop = c["proposition"]
        assert "disputedHere" in prop


def test_science_status_measured_not_asserted() -> None:
    """Every science node carries a measured bucket + evidence note, not an assertion."""
    d = _load()
    for sid, node in d["S"].items():
        p = node["payload"]
        assert "bucket" in p
        assert "evidenceNote" in p
        assert "verseCount" in p
        assert "sourceStore" in p
        assert p["bucket"] in ("covered", "partial", "declared_only", "absent", "not_representable")


def test_no_forbidden_keys() -> None:
    """Guardrail: no spiritual scores, fatwā, miracle scores, fingerprints.

    Checks dict keys (where a forbidden field could be emitted), not substring
    matches over the whole JSON blob — meta flags like ``noFatwa: true`` are
    booleans, not emitted spiritual data.
    """
    d = _load()
    forbidden = (
        "barakah", "hidayah", "taqwa", "spiritual_score", "miracle_score",
        "fatwa", "halal", "haram", "fingerprint", "divine_intent",
        "ijaz_score", "divinity_index", "guidance_probability",
    )
    forbidden = set(forbidden)

    def walk(obj: Any, path: str = "root") -> List[str]:
        found: List[str] = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k.lower() in forbidden:
                    found.append(f"{path}.{k}")
                found.extend(walk(v, f"{path}.{k}"))
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                found.extend(walk(item, f"{path}[{i}]"))
        return found

    from typing import Any
    violations = walk(d)
    assert violations == [], f"forbidden keys emitted: {violations}"


def test_tafsir_counts_sourced() -> None:
    """Tafsīr coverage numbers come from the store, not asserted."""
    d = _load()
    tafsir_node = None
    for node in d["S"].values():
        if node["label"] == "Tafsīr bi-l-Maʾthūr":
            tafsir_node = node
            break
    assert tafsir_node is not None
    note = tafsir_node["payload"]["evidenceNote"]
    assert "tafsir_tabary" in note or "tafsir_katheer" in note
    assert tafsir_node["payload"]["verseCount"] == 286


def test_tajwid_covered_all_286() -> None:
    d = _load()
    for node in d["S"].values():
        if node["label"] == "Tajwīd":
            assert node["payload"]["bucket"] == "covered"
            assert node["payload"]["verseCount"] == 286
            break


def test_asbab_partial_32() -> None:
    d = _load()
    for node in d["S"].values():
        if node["label"] == "Asbāb al-Nuzūl":
            assert node["payload"]["bucket"] == "partial"
            assert node["payload"]["verseCount"] == 32
            break


# ----------------------------------------------------------------------
# M: Millennium framing layer
# ----------------------------------------------------------------------
_MILLENNIUM_PROBLEMS = {
    "Riemann Hypothesis": "Active",
    "Navier–Stokes Equation (existence and uniqueness of smooth solutions)": "Active",
    "Birch and Swinnerton-Dyer Conjecture": "Unsolved",
    "Hodge Conjecture": "Unsolved",
    "P vs NP": "Unsolved",
    "Yang–Mills & the Mass Gap": "Unsolved",
    "Poincaré Conjecture": "Solved (Perelman)",
}


def test_millennium_seven_entries() -> None:
    """All seven Millennium problems are present with their given statuses."""
    d = _load()
    assert "M" in d
    entries = d["M"]["entries"]
    assert len(entries) == 7
    by_problem = {e["problem"]: e for e in entries}
    assert set(by_problem) == set(_MILLENNIUM_PROBLEMS)
    for name, status in _MILLENNIUM_PROBLEMS.items():
        assert by_problem[name]["statusAsGiven"] == status, name


def test_millennium_every_link_abstains() -> None:
    """No entry asserts any Quran connection — every quranLink is ABSTAIN."""
    d = _load()
    for e in d["M"]["entries"]:
        assert e["quranLink"]["claimType"] == "ABSTAIN", e["problem"]
        assert e["quranLink"]["reason"]
        g = e["sectionGuards"]
        assert g["partOfClaimLayerX"] is False
        assert g["partOfScienceSetS"] is False
        assert g["sourcedTafsirContent"] is False


def test_millennium_not_in_S_or_X() -> None:
    """The framing layer injects nothing into S or X — counts unchanged."""
    from research.cqrf.core.discipline_map import TAXONOMY
    d = _load()
    assert len(d["S"]) == len(TAXONOMY)
    # X counts must match the tri-state audit: 286 / 14302 / 38 (57 sciences).
    # It was 39 until Makkī wa Madanī became attested from tanzil's surah type (2026-12-25),
    # and 38 until sources were wired into the empty layers (2026-12-26).
    from collections import Counter
    counts = Counter(c["claimType"] for c in d["X"])
    assert counts["FACTUAL"] == 286
    assert counts["ABSTAIN"] == 22
    # no Millennium problem name appears in any claim proposition
    for c in d["X"]:
        blob = json.dumps(c, ensure_ascii=False)
        for name in _MILLENNIUM_PROBLEMS:
            assert name not in blob, f"Millennium problem leaked into claim {c['claimId']}"


def test_millennium_ledger_status_sourced() -> None:
    """Every entry's status comes from the repo's open-problem ledger, with basis + sources."""
    d = _load()
    from research.cqrf.core.open_problem_ledger import PROBLEMS
    by_id = {p["id"]: p for p in PROBLEMS}
    for e in d["M"]["entries"]:
        led = e["ledger"]
        assert led["source"] == "research/cqrf/core/open_problem_ledger.py:PROBLEMS"
        assert led["status"] == by_id[led["id"]]["status"]
        assert led["statusBasis"], e["problem"]
        assert led["sources"], e["problem"]


def test_millennium_related_modules_exist() -> None:
    """Every relatedModules path exists on disk — pointers are verified, not decorative."""
    d = _load()
    root = Path(__file__).resolve().parents[3]
    seen = 0
    for e in d["M"]["entries"]:
        mods = e["relatedModules"]
        assert mods, f"{e['problem']} has no relatedModules"
        for m in mods:
            p = root / m["path"]
            assert p.exists(), f"missing module path: {m['path']}"
            assert m["framework"] and m["depth"] and m["note"]
            seen += 1
    assert seen >= 7  # at least one pointer per problem


def test_millennium_framework_contact_measured() -> None:
    """frameworkContact is measured from open_problems.json, not asserted."""
    d = _load()
    root = Path(__file__).resolve().parents[3]
    op = json.loads((root / "research/cqrf/data/open_problems.json").read_text(encoding="utf-8"))
    no_contact = op.get("noContact", [])
    for e in d["M"]["entries"]:
        fc = e["frameworkContact"]
        if fc["classification"] == "noContact":
            assert fc["term"] in no_contact, fc
        elif fc["classification"] == "not_listed":
            assert e["problem"] == "Poincaré Conjecture", fc
        else:
            raise AssertionError(f"unexpected classification: {fc}")


def test_millennium_status_provenance_recorded() -> None:
    """Statuses are attributed to the ledger's public sources, not invented."""
    d = _load()
    for e in d["M"]["entries"]:
        sources = " ".join(e["ledger"]["sources"])
        assert "claymath.org" in sources or "alpo.ge" in sources, e["problem"]


# ---- E(2) v2 — schema E-2.0 (2026-12-23) -------------------------------------
def test_e2_schema_and_top_level_systems() -> None:
    d = _load()
    assert d["schemaVersion"] == "E-2.0"
    assert d["scienceCount"] == 57
    assert len(d["F"]["nodes"]) == 127          # 80 Itqān + 47 Burhān
    assert len(d["T"]["nodes"]) == 9
    assert len(d["CONF"]) == 4
    assert all(c["raised"] for c in d["A"]["canarySelfTests"])


def test_e2_twenty_layers_per_verse() -> None:
    d = _load()
    for node in d["V"].values():
        cells = node["payload"]["layers"]
        assert len(cells) == 20
        assert [c["layer"] for c in cells] == list(range(1, 21))
        for c in cells:
            assert c["status"] in ("present", "absent", "ABSTAIN")
            if c["status"] == "ABSTAIN":
                assert c.get("reason")


def test_e2_groups_and_riwayat() -> None:
    d = _load()
    groups = {n["payload"].get("group") for n in d["S"].values()}
    assert None not in groups and len(groups) == 10
    totals = {"agrees": 0, "differs": 0, "unverified": 0}
    for node in d["V"].values():
        rows = node["payload"]["riwayat"]
        assert len(rows) == 20
        for x in rows:
            totals[x["statusLive"]] += 1
    assert totals == {"agrees": 2384, "differs": 3303, "unverified": 33}
    for vk in ("2:132", "2:219"):
        rows = d["V"][f"verse:{vk}"]["payload"]["riwayat"]
        assert any(x["conflict"] for x in rows), vk


def test_e2_theorem_conflict_is_carried_not_resolved() -> None:
    d = _load()
    t9 = d["T"]["nodes"]["T9"]
    assert t9["gradeLedger"] == "measured"
    assert t9["gradeSource"] == "machine_complete"
    assert t9["conflict"] == "CONF-1"


def test_e2_quantum_abstain_at_2_1() -> None:
    d = _load()
    q = d["V"]["verse:2:1"]["payload"]["quantum"]
    assert q["defined"] is False and q["reason"] == "too short"
