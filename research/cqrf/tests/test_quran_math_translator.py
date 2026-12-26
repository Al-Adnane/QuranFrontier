"""QuranMathTranslator: a supervised verse → math/meaning-fields model.

The model is trained on the repository's own ontology labels and CQRF field states.
It is NOT trained to produce tafsīr, rulings, or spiritual scores; its semantic head
reproduces repository labels and carries their provenance and caveats.
"""
from pathlib import Path

import pytest

from research.cqrf.core.guardrails import assert_epistemologically_safe
from research.cqrf.ml.quran_math_translator import (DEFAULT_MODEL_PATH,
                                                    QuranMathTranslator)

MODEL_PATH = Path(DEFAULT_MODEL_PATH)

pytestmark = pytest.mark.skipif(
    not MODEL_PATH.is_file(),
    reason="QuranMathTranslator not trained; run "
           "python3 -m research.cqrf.ml.train_quran_math_translator train")


@pytest.fixture(scope="module")
def model():
    return QuranMathTranslator.load(MODEL_PATH)


def test_translate_verse_has_all_layers(model):
    out = model.translate_verse("2:255")
    assert {"formalLayer", "meaningLayer", "sciencesLayer", "fieldLayer",
            "tafsirCitations"} <= set(out)
    assert out["formalLayer"]["status"] == "EXACT"
    assert out["meaningLayer"]["status"] == "LEARNED_FROM_REPOSITORY_LABELS"
    assert out["sciencesLayer"]["status"] == "DESCRIPTIVE + LEARNED_WHERE_VARIABLE"
    # every CQRF field is present in the field layer
    from research.cqrf.core.discipline_map import TAXONOMY
    assert len(out["fieldLayer"]) == len(TAXONOMY)


def test_formal_layer_matches_exact_vector(model):
    out = model.translate_verse("2:1")
    assert out["formalLayer"]["ell"] == 3
    assert out["formalLayer"]["alpha"] == 71
    assert out["formalLayer"]["slack"] >= 0
    assert sum(out["formalLayer"]["parikh"].values()) == 3


def test_output_never_claims_tafsir_or_rulings(model):
    out = model.translate_verse("2:255")
    assert_epistemologically_safe(out)
    assert out["meaningLayer"]["note"].startswith("probabilities over")
    assert out["disclaimer"].startswith("mathematical and learned representation")


def test_field_layer_covers_measured_buckets(model):
    buckets = {f["bucket"] for f in model.translate_verse("2:255")["fieldLayer"]}
    assert {"partial", "declared_only", "absent", "not_representable"} <= buckets


def test_unknown_verse_raises_not_guesses(model):
    with pytest.raises(KeyError):
        model.translate_verse("999:1")


# ---- al-Fātiḥa: meaning as formulas ----

def test_fatiha_every_verse_and_word_is_translated(model):
    from research.cqrf.qmath import store
    words = {r["verseKey"]: list(r["wordSciences"]["words"]) for r in store.sura_records(1)}
    out = model.translate_surah(1)
    assert [o["verseKey"] for o in out] == [f"1:{i}" for i in range(1, 8)]
    for o in out:
        covered = [w for line in o["mathLayer"]["lines"] for w in line["words"]]
        assert covered == list(range(1, len(words[o["verseKey"]]) + 1)), o["verseKey"]
        assert o["mathLayer"]["symbols"]


def test_fatiha_reading_changes_verse_four(model):
    f = lambda r: model.translate_verse("1:4", r)["mathLayer"]["lines"][0]["formula"]
    assert (f("asim.hafs"), f("nafi.warsh")) == ("Ξ(b₁,d₁)", "Σ(b₁,d₁)")
    with pytest.raises(Exception, match="unknown reading"):
        f("nobody")


def test_fatiha_statements_and_request(model):
    forces = {o["verseKey"]: {l["force"] for l in o["mathLayer"]["lines"]} for o in model.translate_surah(1)}
    assert [k for k, v in forces.items() if "⇡" in v] == ["1:6", "1:7"]


def test_fatiha_formulas_are_consistent_with_the_commentary(model):
    pytest.importorskip("z3")
    from research.cqrf.ml import fatiha_master
    from research.cqrf.qmath import model as qm
    from research.cqrf.qmath.kernel import Prover, theory
    lines = [l["tree"] for o in model.translate_surah(1) for l in o["mathLayer"]["lines"]]
    sig = fatiha_master.signature()
    p = Prover(sig)
    th = theory(qm.load(1, qm.signature()).claims, "asim.hafs", ["saadi"])
    assert p.sat([*lines, *th.values()]) is True
    assert p.sat([*lines, ["om1", "m1", "b2", "b3"], ["!=", "b3", "b1"]]) is False
    # 1:5 "we": it binds every member of the group, not only the speaker b2
    assert p.sat([*lines, ["ze", "b4"], ["om2", "m1", "b4", "b3"], ["!=", "b3", "b1"]]) is False
    # 1:6 "us": guidance is asked for every member, the speaker included
    for who in ("b2", "b4"):
        assert p.sat([*lines, ["ze", who], ["~", ["ga", "b1", who, "p1"]]]) is False
    # 1:7: the blessed are on the path and in neither other group
    for bad in (["~", ["pi", "b4", "p1"]], ["th1", "b4"], ["th2", "b4"]):
        assert p.sat([*lines, ["de", "b1", "b4"], bad]) is False


def test_no_formula_is_invented_elsewhere(model):
    assert model.translate_verse("2:255")["mathLayer"] is None


def test_command_prints_only_symbols(capsys):
    import re
    from research.cqrf.ml.train_quran_math_translator import main
    assert main(["translate", "1", "--math"]) == 0
    out = capsys.readouterr().out
    assert len(re.findall(r"^\(1,\d\)$", out, re.M)) == 7 and not re.search(r"[A-Za-z]{2,}|[\u0600-\u06FF]", out)


def test_translator_carries_the_layer_model(model):
    for o in model.translate_surah(1, "nafi.warsh"):
        assert len(o["layerModel"]["layers"]) == 31
        assert {c["domain"] for c in o["layerModel"]["layers"]} == {"logic", "links", "form", "open"}
    assert model.translate_verse("1:4", "nafi.warsh")["layerModel"]["sound"]["paused"][0] == "ma"
    assert model.translate_verse("2:255")["layerModel"] is None
