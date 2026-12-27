"""The exhaustive receipt: the grid is accounted for, the Ω is published, the digest is stable."""
from __future__ import annotations

from research.cqrf.ml import fatiha_master as E
import json

OPEN_DOMAINS = {"ijaz", "maqasid", "tadabbur", "ishari", "adabi_ijtimai", "ijaz_ilmi"}


def test_the_grid_is_fully_accounted_for():
    for r in E.READINGS:
        cells = E.build_exhaustive(r)["cells"]
        parts = [c["part"] for c in cells]
        assert len(cells) == 7 * 31, cells
        assert parts.count("EXACT") + parts.count("OPEN") + parts.count("Ω") == 7 * 31


def test_every_open_domain_layer_is_omega_and_nothing_else():
    for r in E.READINGS:
        for c in E.build_exhaustive(r)["cells"]:
            if c["domain"] == "open":
                assert c["part"] == "Ω" and c["glyph"] == "Ω" and c["domain"] == "open", c
                assert c["layer"] in OPEN_DOMAINS
            elif c["part"] == "Ω":
                raise AssertionError(f"Ω cell outside open domains: {c}")


def test_coverage_tally_matches_the_inventory():
    receipt = E.build_both()
    for r, v in receipt["readings"].items():
        t = v["tally"]
        assert t["EXACT"] + t["OPEN"] + t["Ω"] == 7 * 31, r
        assert t["Ω"] == 42 and v["emptyingInventory"]["cellsNotRepresentable"] == 42, r
        # 59 → 51 on 2026-12-25: local-source evidence (makki/madani, fawāṣil, rasm,
        # waqf, faḍāʾil, partitions) now fills eight layer cells of the Fātiḥa record.
        # 51 → 80 → 70 on 2026-12-26 (70: empty layers got sources): a commentary held for a verse no longer attests a subject. The 29
        # newly empty cells are maʿānī 5, bayān 5, badīʿ 7, qiṣaṣ 7, aḥkām 4, maʾthūr 1.
        # 70 → 67: al-Wujūh wa al-Naẓāʾir has an entry at 1:4, 1:6 and 1:7 (Ibn al-Jawzī).
        # 67 → 58: balāgha, maʾthūr, ʿāmm/khāṣṣ and manṭūq now read further works (record_layers).
        assert v["emptyingInventory"]["cellsWithoutFile"] == 58, r
        assert t["en"] == 14, t
        assert t["fibres"] == 4, t


def test_endings_are_exactly_two_countings_of_seven_parts():
    for r in E.READINGS:
        endings = E.build_exhaustive(r)["endings"]
        assert len({e["counting"] for e in endings}) == 2
        per_counting = {c: sum(1 for e in endings if e["counting"] == c) for c in ("basmala", "anamta")}
        assert per_counting == {"basmala": 7, "anamta": 7}


def test_fibres_carry_an_extension_set_and_metamorphic_invariance():
    for r in E.READINGS:
        for fb in E.build_exhaustive(r)["fibres"]:
            assert fb["extensionSet"], fb
            assert fb["metamorphicInvariant"] is True, fb


def test_checks_pass_and_the_receipt_digest_is_stable():
    receipt = E.build_both()
    for r, v in receipt["readings"].items():
        assert all(v["checks"].values()), {k: v for k, v in v["checks"].items() if not v}
        assert v["tally"]["checks"] == v["tally"]["checksTotal"] >= 27, (r, v["tally"])
    fresh = E.build_both()
    assert receipt["digest"] == fresh["digest"]
    for r, v in receipt["readings"].items():
        assert v["digest"] == fresh["readings"][r]["digest"]


def test_empty_cells_are_enumerated_verbatim():
    receipt = E.build_both()
    for r, v in receipt["readings"].items():
        inv = v["emptyingInventory"]
        empty = [c for c in v["cells"] if c["glyph"] == "?"]
        # 59 → 51 on 2026-12-25 (see test_coverage_tally_matches_the_inventory)
        assert len(empty) == 58
        assert len(inv["emptyCells"]) == 58


def test_check_passes_without_drift():
    receipt = E.build_both()
    r = E.check_exhaustive(receipt)
    assert r["ok"], r
