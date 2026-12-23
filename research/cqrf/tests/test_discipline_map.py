"""The 57-discipline map: every sub-discipline bucketed, coverage measured not asserted."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.cqrf.core import discipline_map as dm
from research.cqrf.tests._gates import requires_corpus

DATA = Path(__file__).resolve().parents[2] / "cqrf" / "data"


def test_every_sub_discipline_is_bucketed_exactly_once():
    assert len(dm.TAXONOMY) == 57
    for row in dm.TAXONOMY:
        assert row["bucket"] in dm.BUCKETS, row["name"]
        assert 1 <= row["layer"] <= 10, row["name"]
        assert row["note"], f"{row['name']} must carry a reason"


def test_ten_layers_all_present():
    layers = {r["layer"] for r in dm.TAXONOMY}
    assert layers == set(range(1, 11))
    assert set(dm.LAYERS) == set(range(1, 11))


def test_not_representable_is_used_only_where_it_is_true():
    """A reader-state or a juristic judgement cannot be represented without a category
    error. If a text-measurable discipline were parked here it would be an excuse."""
    nr = {r["name"] for r in dm.TAXONOMY if r["bucket"] == dm.NOT_REPRESENTABLE}
    for must_be in ("Khuṣūṣiyyat al-Khiṭāb", "Tathābbul al-Qalb", "Tazkiyat al-Nafs",
                    "Wujūh al-Iʿjāz", "Sanad wa Ijāzah"):
        assert must_be in nr, must_be
    # tajwīd IS measurable (audio) — it must not be hidden in not_representable
    assert "Tajwīd" not in nr


def test_ijaz_is_blocked_not_merely_absent():
    ijaz = next(r for r in dm.TAXONOMY if r["name"] == "Wujūh al-Iʿjāz")
    assert ijaz["bucket"] == dm.NOT_REPRESENTABLE
    assert "FORBIDDEN" in ijaz["note"].upper() or "forbidden" in ijaz["note"]


def test_coverage_is_measured_and_can_downgrade():
    """A discipline marked COVERED in the table but with no corpus evidence must be
    downgraded — the declared-vs-covered distinction is the point of the map."""
    fake = [{"level2_classicalScholarship": {"reception": {"perDiscipline": {}}}}]
    c = dm.build_coverage(fake, qiraat_store_verses=0)
    for d in c["disciplines"]:
        if d["bucket"] == dm.COVERED:
            assert d["versesCovered"], d["name"]
    assert c["counts"][dm.COVERED] == 0


def test_qiraat_measured_from_its_own_store():
    c = dm.build_coverage([], qiraat_store_verses=247)
    q = next(d for d in c["disciplines"] if d["name"] == "Aḥruf Sabʿah wa Qirāʾāt")
    assert q["versesCovered"] == 247 and q["bucket"] == dm.COVERED
    assert q["measuredFrom"].endswith("qiraat_variants_selected.json")


def test_taxonomy_does_not_claim_to_exhaust_al_itqan():
    c = dm.build_coverage([])
    assert "NOT their enumeration" in c["provenance"]
    assert "does not claim" in c["provenance"]


def test_manifest_carries_the_map():
    p = DATA / "surah_002_1_286_cqrf.json"
    if not p.exists():
        pytest.skip("rebuild first")
    m = json.loads(p.read_text(encoding="utf-8"))["manifest"]
    dmj = m["disciplineMap"]
    assert dmj["taxonomySize"] == 57
    assert sum(dmj["counts"].values()) == 57
    assert dmj["byBucket"][dm.NOT_REPRESENTABLE], "the refusal bucket must be populated"


# ---- measured state (2026-10-22) ------------------------------------------
def test_measured_state_reads_artefacts_not_declarations():
    """The bucket map read `reception.perDiscipline`, written before the classical
    corpus existed, so it reported `declared_only` for naskh/wujuh/amthal/qisas
    while 1,075 records for them sat on disk. A self-report that contradicts its
    own contents is worse than none."""
    s = dm.measured_state()
    ev = s["evidence"]
    assert ev["naskh"] > 0
    assert ev["wujuh wa-nazair"] > 0
    assert ev["qisas"] > 0


def test_no_taxonomy_row_claims_zero_evidence_for_a_family_on_disk():
    """A taxonomy row that says 'declared, zero evidence' while the corpus holds records
    for that family is the same defect `measured_state` was written to expose, still live
    in the static table. The five classical families now have PARTIAL rows measured from
    the corpus itself, and this pins that they can never silently regress to a note that
    contradicts the artefact."""
    counts = dm.classical_family_counts()
    for fam, c in counts.items():
        assert c["records"] > 0, fam
    for row in dm.TAXONOMY:
        fam = row.get("family")
        if not fam or fam not in counts:
            continue
        assert row["bucket"] == dm.PARTIAL, f"{row['name']} must be partial, not a claim"
        assert "zero evidence" not in row["note"], row["name"]


def test_build_coverage_measures_the_classical_families_from_the_corpus():
    """`build_coverage` reads `reception.perDiscipline`, which predates the classical
    corpus, so the four family rows would report `versesCovered: 0`. The
    `measuredElsewhere` mechanism (borrowed from qiraat_store) routes them to the
    corpus instead, and the unit is named so a record count cannot pose as a verse count."""
    cov = dm.build_coverage([])
    by_name = {e["name"]: e for e in cov["disciplines"]}
    qisas = by_name["Qaṣaṣ al-Qurʾān"]
    assert qisas["measuredFrom"].endswith("classical_corpus.json")
    assert qisas["versesCovered"] == 13, "only 13 qiṣaṣ rows carry a verse key"
    assert qisas["recordsHeld"] == 490, "and 490 records exist — the two are not one figure"
    assert qisas["unit"] == "verse"
    naskh = by_name["Nāsikh wa al-Mansūkh"]
    assert naskh["versesCovered"] == dm.measured_state()["evidence"]["naskh"], \
        "build_coverage and measured_state must not drift on the naskh union rule"


@requires_corpus
def test_measured_state_counts_the_layers_closed_2026_10_23():
    """tawjīh, mutashābih, fawāṣil and uṣūlī signals were 'absent' until their sources
    were found on disk (al-Dānī, qeraat_info.note) or computed from the text. They must
    now count — and the computed ones must still derive no explanation or verdict.

    Needs the corpus: tawjīh is counted from `qeraat_info.note` inside the Tafsir Center
    database, so without that store the layer is legitimately reported absent again.
    """
    s = dm.measured_state()
    for k in ("tawjih al-qira'at", "mutashabih taxonomy", "fawasil (counting schools)",
              "usuli categories (derived)"):
        assert k not in s["absent"], k
    assert s["detail"]["mutashabih"]["explanationsDerived"] == 0
    assert s["detail"]["usul"]["verdictsDerived"] == 0


def test_measured_state_separates_counts_from_completeness():
    """A non-zero count says evidence exists, never that the layer is done."""
    s = dm.measured_state()
    assert "not verdicts" in s["note"]


def test_layers_no_index_can_hold_are_named():
    s = dm.measured_state()
    held = " ".join(s["notHeldByAnyIndex"])
    for term in ("ijma", "amal", "isharat", "ijtihad"):
        assert term in held, term
