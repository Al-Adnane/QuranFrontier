"""One model: the translator answers for any verse with its formulas and all 57 layers."""
import pytest

pytest.importorskip("sklearn")

from research.cqrf.ml import fatiha_master
from research.cqrf.ml.quran_math_translator import QuranMathTranslator, _sura_records, layers57
from research.cqrf.qmath import layers as qlayers


@pytest.fixture(scope="module")
def model():
    return QuranMathTranslator.load()


def test_the_translator_gives_formulas_and_every_layer(model):
    for key, encoded in (("1:2", True), ("78:1", True), ("2:255", False)):
        out = model.translate_verse(key)
        assert len(out["fieldLayer"]) == 57 and all(f["status"] for f in out["fieldLayer"])
        assert (out["formulas"]["status"] == "computed") is encoded


@pytest.mark.parametrize("reading", ["asim.hafs", "nafi.warsh"])
def test_al_fatihas_own_findings_are_in_the_57_layers(reading):
    rows = {name: (domain, r) for name, domain, r, _, _ in fatiha_master.LAYERS}
    for key, record in _sura_records(1).items():
        wide = {x["id"]: x["status"] for x in layers57(key, record, reading)}
        for c in fatiha_master.verse(key, reading)["layers"]:
            domain, names = rows[c["layer"]]
            if len(names) == 1 and domain != fatiha_master.OPEN and c["status"] == "attested":
                assert wide[qlayers.BY_NAME[names[0]].id] == "attested", (key, c["layer"])


def test_the_command_line_answers_through_the_one_model(capsys):
    from research.cqrf.ml import cli
    assert cli.main(["translate", "2:255"]) == 0
    out = capsys.readouterr().out
    assert "none written for this verse yet" in out and "layers: " in out
    assert cli.main(["layers", "115:1"]) == 1


def test_every_sample_verse_has_a_grammar_formula(model):
    for key in ("1:1", "2:255", "18:109", "114:6"):
        assert model.translate_verse(key)["grammarFormula"]["status"] == "computed"
