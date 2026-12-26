"""QuranSemanticInterlingua: formal semantic schema over the verse text itself."""
import pytest

from research.cqrf.core.guardrails import assert_epistemologically_safe
from research.cqrf.ml.quran_semantic_interlingua import (SEMANTIC_SCHEMA,
                                                         QuranSemanticInterlinguaModel)


@pytest.fixture(scope="module")
def model():
    return QuranSemanticInterlinguaModel()


def test_schema_contains_only_verses_with_explicit_content():
    assert "2:255" in SEMANTIC_SCHEMA
    assert "2:282" in SEMANTIC_SCHEMA
    assert "2:1" not in SEMANTIC_SCHEMA


def test_formal_layer_is_exact(model):
    out = model.predict("2:1")
    assert out["formalLayer"]["ell"] == 3
    assert out["formalLayer"]["alpha"] == 71
    assert sum(out["formalLayer"]["parikh"].values()) == 3


def test_semantic_layer_is_encoded_when_schema_exists(model):
    out = model.predict("2:282")
    assert out["semanticLayer"]["status"] == "ENCODED"
    assert out["semanticLayer"]["speechAct"] == "command"
    assert out["semanticLayer"]["deonticStatus"] == "obligation"
    assert any("write" in p["predicate"] for p in out["semanticLayer"]["predicates"])
    assert any("witness" in p["subject"] for p in out["semanticLayer"]["predicates"])


def test_declaration_verse_is_encoded_as_declaration(model):
    out = model.predict("2:255")
    assert out["semanticLayer"]["status"] == "ENCODED"
    assert out["semanticLayer"]["speechAct"] == "declaration"
    assert out["semanticLayer"]["deonticStatus"] == "none"


def test_quantities_are_captured_when_present(model):
    out = model.predict("2:282")
    qs = [q["quantity"] for q in out["semanticLayer"]["quantities"]]
    assert "two_witnesses_from_men" in qs
    assert "one_man_and_two_women" in qs


def test_conditions_are_captured_when_present(model):
    out = model.predict("2:282")
    assert "debt_for_specified_term" in out["semanticLayer"]["conditions"]


def test_abstains_when_no_schema(model):
    out = model.predict("2:1")
    assert out["semanticLayer"]["status"] == "ABSTAIN"
    assert out["semanticLayer"]["reason"].startswith("no formal semantic content")


def test_output_never_claims_tafsir_or_rulings(model):
    out = model.predict("2:282")
    assert_epistemologically_safe(out)
    assert out["disclaimer"].startswith("formal schema over verse text only")


def test_surah_prediction_covers_all_verses(model):
    rows = model.predict_surah(2)
    assert len(rows) == 286
    encoded = [r["verseKey"] for r in rows
               if r["semanticLayer"]["status"] == "ENCODED"]
    assert sorted(encoded) == sorted(SEMANTIC_SCHEMA)
