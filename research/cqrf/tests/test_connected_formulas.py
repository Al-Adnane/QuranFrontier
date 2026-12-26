"""The core model shows each verse's grammar and meaning formulas (docs/CORE_MODEL_SPEC.md)."""
import json

import pytest

from research.cqrf.core import analyse_all, math_translation, verse_inputs
from research.cqrf.ml import fatiha_master
from research.cqrf.qmath import model, store, verse
from research.cqrf.qmath.kernel import Inconsistent, Verdict
from research.cqrf.tools import cqrf_cli


def _of(key, reading="asim.hafs"):
    return analyse_all.formulas(key, verse_inputs.for_verse(key)["record"], reading)


def _terms(key):
    return [w["terms"] for w in _of(key)["grammarFormula"]["words"]]


def test_every_verse_answers_in_symbols_only():
    seen = meaning = words = unread = 0
    for s in range(1, 115):
        for r in store.sura_records(s):
            v = verse_inputs.for_verse(r["verseKey"])
            out = analyse_all.math_only(r["verseKey"], v["text"], v["record"])      # raises on any word
            g = _of(r["verseKey"])["grammarFormula"]
            assert g["status"] == "computed", r["verseKey"]
            seen, meaning = seen + 1, meaning + ("𝒮 : ?" not in out)
            words, unread = words + len(g["words"]), unread + len(g["unclassified"])
    assert seen == 6236
    assert meaning == sum(len(store.sura_records(n)) for n in model.available())
    assert unread < words / 500


def test_a_verb_is_not_called_its_agent():
    assert _terms("112:3") == [["particle.nafy"], ["verb.present", "hidden_agent"],
                               ["particle.atf", "particle.nafy"], ["verb.present", "passive", "hidden_agent"]]
    old = math_translation.translate(112, 3)["arcs"]
    assert [a["relation"] for a in old if a["word"].startswith("يَلِدْ")] == ["VERB"]


def test_an_oath_particle_is_not_a_plain_preposition():
    assert _terms("103:1")[0][0] == "particle.qasam"


def test_a_shared_root_has_one_symbol():
    f = _of("112:3")["grammarFormula"]["formula"]
    roots = [x.partition("(")[0] for x in f.split(" ∧ ") if x.startswith("√")]
    assert len(roots) == 2 and len(set(roots)) == 1


def test_a_verse_without_a_formula_says_so():
    m = _of("2:255")["meaningFormula"]
    assert m["status"] == "absent" and m["value"] == "?" and "formula" not in m


@pytest.mark.parametrize("reading", ["asim.hafs", "nafi.warsh"])
def test_al_fatiha_shows_the_master_models_own_formulas(reading):
    for i in range(1, 8):
        want = [(x["force"], x["formula"]) for x in fatiha_master.translate(f"1:{i}", reading)["lines"]]
        got = [(x["force"], x["formula"]) for x in _of(f"1:{i}", reading)["meaningFormula"]["wording"]]
        assert got == want


def test_one_symbol_table_with_no_repeated_meaning():
    d = store.load_json(store.DATA / "signature.json")
    means = [v["means"] for part in ("consts", "preds", "grammar") for v in d[part].values()]
    assert len(set(means)) == len(means)
    assert fatiha_master.signature().glyphs == model.signature().glyphs


def test_proof_runs_across_suras():
    r = verse.prove(["~", ["sm", "b3"]], ["saadi"])
    assert r.verdict is Verdict.PROVED
    assert {k.partition(".")[0] for k in r.cores[0]} == {"1", "112"}


def test_contradictory_sources_are_refused_and_named():
    with pytest.raises(Inconsistent, match="1.A11, 1.A12, 1.IK5"):
        verse.prove(["sm", "b1"], ["saadi", "katheer"])
    with pytest.raises(ValueError, match="unknown sources"):
        verse.prove(["sm", "b1"], ["nobody"])


def test_the_command_line(capsys):
    assert cqrf_cli.main(["analyse", "112:3"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["grammarFormula"]["formula"] and d["meaningFormula"]["proved"] and d["frameworks"]
    assert cqrf_cli.main(["analyse", "112:3", "--math"]) == 0
    assert "¬ι(b₁,u)" in capsys.readouterr().out
    assert cqrf_cli.main(["analyse", "1:1", "--reading", "nobody"]) == 1
    capsys.readouterr()
    assert cqrf_cli.main(["prove", '["sm","b1"]', "--sources", "saadi", "katheer"]) == 1
    # refused for the sources' own contradiction, not because Lean failed to run
    assert "Inconsistent" in capsys.readouterr().err
