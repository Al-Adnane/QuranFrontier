import json
import pathlib
import subprocess
import sys

import pytest


def test_oracle_matches_python_sums():
    from research.math.suites.prover.lean_search import oracle
    assert oracle(1999) is False
    assert oracle(2000) is True
    assert oracle(1900) is True
    assert oracle(1901) is False


def test_mcts_finds_true_gap():
    from research.math.suites.prover.lean_search import search_gaps, oracle
    out = search_gaps(start_alpha=1950, iterations=10)
    assert out["best_reward"] == 1.0
    assert oracle(out["certified_alpha"]) is False


def test_lean_certifies_gap():
    from research.math.suites.prover.lean_search import certify_gap
    r = certify_gap(1949, timeout=240)
    assert r.ok, r.stderr[:500]


def test_top_boundary_compiles():
    r = subprocess.run(["lean", "research/math/formal/TopBoundary.lean"],
                       capture_output=True, text=True, timeout=300,
                       env={"PATH": f"{pathlib.Path.home()}/.elan/bin:{__import__('os').environ['PATH']}"})
    assert "error" not in (r.stdout + r.stderr).lower(), (r.stdout + r.stderr)[:800]


def test_r3small_compiles():
    import os
    r = subprocess.run(["lean", "research/math/formal/R3Small.lean"],
                       capture_output=True, text=True, timeout=300,
                       env={"PATH": f"{pathlib.Path.home()}/.elan/bin:{os.environ['PATH']}"})
    assert "error" not in (r.stdout + r.stderr).lower(), (r.stdout + r.stderr)[:800]


def test_lake_build():
    import os
    r = subprocess.run(["lake", "build"], capture_output=True, text=True, timeout=600,
                       env={"PATH": f"{pathlib.Path.home()}/.elan/bin:{os.environ['PATH']}",
                            "HOME": os.environ.get("HOME", str(pathlib.Path.home()))})
    assert "Build completed successfully" in (r.stdout + r.stderr), (r.stdout + r.stderr)[-800:]


def test_apfree_search_optimal_and_certified():
    from research.math.suites.prover.lean_search import search_apfree, apfree_oracle
    out = search_apfree(n=8, iterations=80)
    assert out["best_size"] == 4, out
    assert apfree_oracle(frozenset(out["best_subset"]), 8)
    assert out["status"] == "MACHINE_CHECKED"


def test_report_exists_and_honest():
    p = pathlib.Path("research/science/ops/artifacts/reports/frontier_report_surah002.json")
    assert p.exists()
    rep = json.loads(p.read_text())["frontier_report"]
    by_name = {x["name"]: x["status"] for x in rep}
    assert by_name["T1_strip_sur286"] == "PROVED"
    assert by_name["T2_peak_drift"] == "DESCRIPTIVE"
    assert by_name["T3_spectral_sur286"] == "PROVED_CLASSICAL"
    t1 = next(x for x in rep if x["name"] == "T1_strip_sur286")
    assert t1["all_in_strip"] is True and t1["n"] == 286


def _parse_lean_table(path):
    import re
    text = pathlib.Path(path).read_text()
    return [int(v) for _, v in re.findall(r"\|\s*(\d+)\s*=>\s*(\d+)", text)][:28]


def test_lean_tables_match_abjad_py_index_for_index():
    """The defect the suite used to miss: Lean abjadTable must equal ABJAD_MASHRIQI
    in Sigma-28 index order, not just as a set."""
    from research.cqrf.core.normalizer import ARABIC_ALPHABET_28
    from research.cqrf.core.abjad import ABJAD_MASHRIQI
    expected = [ABJAD_MASHRIQI[c] for c in ARABIC_ALPHABET_28]
    for f in ("research/math/formal/Sigma28Letter.lean", "research/math/formal/TopBoundary.lean"):
        assert _parse_lean_table(f) == expected, f


def test_lean_search_template_table_matches():
    from research.math.suites.prover.lean_search import _lean_table
    from research.cqrf.core.normalizer import ARABIC_ALPHABET_28
    from research.cqrf.core.abjad import ABJAD_MASHRIQI
    import re
    vals = [int(v) for _, v in re.findall(r"\|\s*(\d+)\s*=>\s*(\d+)", _lean_table())][:28]
    assert vals == [ABJAD_MASHRIQI[c] for c in ARABIC_ALPHABET_28]


def test_epistemic_lean_compiles():
    import os
    r = subprocess.run(["lean", "research/math/formal/Epistemic.lean"],
                       capture_output=True, text=True, timeout=300,
                       env={"PATH": f"{pathlib.Path.home()}/.elan/bin:{os.environ['PATH']}"})
    assert "error" not in (r.stdout + r.stderr).lower(), (r.stdout + r.stderr)[:800]


def test_gap_law_lean_compiles():
    import os
    r = subprocess.run(["lean", "research/math/formal/GapLaw.lean"],
                       capture_output=True, text=True, timeout=600,
                       env={"PATH": f"{pathlib.Path.home()}/.elan/bin:{os.environ['PATH']}"})
    assert "error" not in (r.stdout + r.stderr).lower(), (r.stdout + r.stderr)[:800]


def test_gap_law_table_generated():
    from research.cqrf.core.normalizer import ARABIC_ALPHABET_28
    from research.cqrf.core.abjad import ABJAD_MASHRIQI
    text = pathlib.Path("research/math/formal/GapLaw.lean").read_text()
    import re
    vals = [int(v) for _, v in re.findall(r"\|\s*(\d+)\s*=>\s*(\d+)", text)][:28]
    assert vals == [ABJAD_MASHRIQI[c] for c in ARABIC_ALPHABET_28]


def test_ledger_t9_machine_complete():
    import sys
    sys.path.insert(0, "cqrf/tools")
    from proof_ledger import THEOREM_CLAIMS
    t9 = next(e for e in THEOREM_CLAIMS if e["id"] == "T9")
    assert t9["grade"] == "machine_complete", t9


def test_z3_witness_verifier():
    from research.math.suites.frontier.z3witness import verify_witness_z3, witness_exists_z3
    v = [0] * 28
    v[0] = 5
    v[1] = 5
    assert verify_witness_z3(v, 10, 15)["sat"] is True
    assert verify_witness_z3(v, 10, 16)["status"] == "PROVED"  # unsat refusal
    assert witness_exists_z3(10, 10001)["sat"] is False
    got = witness_exists_z3(2, 1900)
    assert got["sat"] is True and len(got["model"]) == 28


def test_bridge_never_validates():
    from research.math.suites.frontier.bridge import describe_verse_geometry
    out = describe_verse_geometry(["abc", "abd", "xyz"])
    assert out["status"] == "DESCRIPTIVE"
    assert "NOT findings" in out["warning"]


def test_ontology_maxsat():
    from research.math.suites.frontier.ontology import select_consistent_labels
    out = select_consistent_labels(
        [("RING_COMPOSITION", 0.9), ("LINEAR_PROGRESSION", 0.8),
         ("CHIASMUS_CANDIDATE", 0.7)],
        [("RING_COMPOSITION", "LINEAR_PROGRESSION")])
    assert out["status"] == "INSTRUMENT"
    assert "LINEAR_PROGRESSION" not in out["selected"]
    assert "RING_COMPOSITION" in out["selected"]


def test_report_anchors():
    import hashlib
    import json
    from research.cqrf.core.normalizer import normalize_sigma28
    rep = {x["name"]: x for x in
           json.loads(pathlib.Path("research/science/ops/artifacts/reports/frontier_report_surah002.json").read_text())["frontier_report"]}
    assert rep["anchor_sha256_sur286"]["n"] == 286
    assert rep["anchor_sha256_sur286"]["distinct"] == 284
    assert ["2:47", "2:122"] in rep["anchor_sha256_sur286"]["duplicate_pairs"]
    d = json.loads(pathlib.Path("research/cqrf/data/surah_002_1_286_cqrf.json").read_text())
    t0 = d["records"][0]["level1_textualFoundation"]["textUthmani"]
    assert rep["anchor_sha256_sur286"]["head"] == hashlib.sha256(
        normalize_sigma28(t0).encode("utf-8")).hexdigest()


def test_frontier_models_offline_fallback():
    import os
    os.environ.pop("ANTHROPIC_API_KEY", None)
    os.environ.pop("OPENAI_API_KEY", None)
    from research.math.suites.prover.frontier_models import (
        auto_generator, llm_expand_gap, llm_expand_subset, StubGenerator)
    assert auto_generator()[1] == "offline"
    assert len(llm_expand_gap()("alpha:1950")) == 4
    assert len(llm_expand_subset(8)("subset:0,1")) > 0
    assert StubGenerator([("alpha:1999", 0.9)]).propose("x") == [("alpha:1999", 0.9)]


def test_mcts_with_stub_generator_finds_certified_gap():
    from research.math.suites.prover.mcts import MCTSProofSearch
    from research.math.suites.prover.lean_search import eval_gap_claim, certify_gap
    from research.math.suites.prover.frontier_models import StubGenerator
    stub = StubGenerator([("alpha:1999", 0.9), ("alpha:2000", 0.4)])
    # 30 iterations, not 10: measured across 20 seeds, 10 iterations gets the wrong
    # action for 1 seed in 20, so the old assertion failed about 5% of runs. Seeding
    # alone would have hidden that, so both are fixed.
    search = MCTSProofSearch(expand_fn=lambda s: stub.propose(s),
                             eval_fn=eval_gap_claim, iterations=30, seed=0)
    out = search.search("alpha:1950")
    assert out["best_action"] == "alpha:1999" and out["best_reward"] == 1.0


@pytest.mark.slow
def test_gap_1999_is_certified_by_lean():
    """Split from the search test above: `certify_gap` shells out to Lean, and a 240 s
    budget is exceeded when the whole suite runs in parallel. Left merged, the failure mode
    was 'the machine was busy', which reads as a regression and is not one."""
    from research.math.suites.prover.lean_search import certify_gap
    assert certify_gap(1999, timeout=600).ok
