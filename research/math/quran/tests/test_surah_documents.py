# -*- coding: utf-8 -*-
"""The surah documents run, and their roots and word classes are the real ones.

Expected values are read straight from the source JSON, not through the modules.
Nothing is written to the real output folder.
"""

import importlib
import json
import re
import shutil
from collections import Counter

import pytest

from research.cqrf.core.links import quotation_counts
from research.math.quran import _morphology
from research.math.quran._paths import ARTIFACTS_OUT

MODULES = ["surah_object", "surah_formulas", "math_only", "surah_model", "verse_matrix"]
OTHERS = ["surah_in_math", "ayah_breakdown", "arabic_to_math"]
INPUTS = ["qurancom_surah_002.json", "surah_002.json", "verse_matrix_002.json"]
MORPH = json.loads((ARTIFACTS_OUT / "qurancom_morphology_002.json").read_text(encoding="utf-8"))["verses"]
ROOTS = {k: len({w["root"] for w in v["words"] if w["root"]}) for k, v in MORPH.items()}
LAMBDA = sum(n for k, n in quotation_counts().items() if k.startswith("2:"))


def _mod(name):
    return importlib.import_module(f"research.math.quran.{name}")


@pytest.fixture
def out(tmp_path, monkeypatch):
    for f in INPUTS:
        shutil.copy(ARTIFACTS_OUT / f, tmp_path / f)
    for m in MODULES + OTHERS:
        monkeypatch.setattr(_mod(m), "_OUT", tmp_path)
    return tmp_path


@pytest.mark.parametrize("name", MODULES + ["surah_in_math", "arabic_to_math"])
def test_runs_and_writes_a_document(name, out):
    before = set(out.iterdir())
    _mod(name).main(2)
    (tex,) = set(out.iterdir()) - before
    text = tex.read_text(encoding="utf-8")
    assert text.rstrip().endswith(r"\end{document}") and not re.search(r"[&={(]\s*None", text)


def test_roots_and_classes_match_the_morphology_file():
    model = {f"2:{r['i']}": r for r in _mod("surah_model").gather(2)[0]}
    only = _mod("math_only").gather(2)
    obj = _mod("surah_object").gather(2)
    assert ROOTS["2:1"] == 0 and ROOTS["2:2"] == 4
    for k, v in MORPH.items():
        pos = Counter(w["pos"] for w in v["words"])
        want = (pos["noun"], pos["verb"], pos["preposition"])
        assert model[k]["r"] == len(only["roots"][k]) == ROOTS[k]
        assert (model[k]["n"], model[k]["vc"], model[k]["p"]) == want
        assert tuple(only["classes"][k][c] for c in ("noun", "verb", "particle")) == want
    assert sum(r["p"] for r in model.values()) > 0
    assert all(abs(sum(row) - 1) < 1e-9 for row in obj["Pi"])


def test_word_count_is_the_same_everywhere_and_skips_marks():
    assert _morphology.count_words("\u06de \u0642\u0644 \u06da") == 1  # section mark, word, pause mark
    counts = [[r["w"] for r in _mod("surah_model").gather(2)[0]],
              [r["w"] for r in _mod("surah_in_math").gather(2)],
              _mod("surah_object").gather(2)["w"], _mod("surah_formulas").data(2)["w"],
              [r.words for r in _mod("ayah_breakdown").build_surah_ayahs(2)]]
    stored = json.loads((ARTIFACTS_OUT / "verse_matrix_002.json").read_text(encoding="utf-8"))
    assert all(c == [r["W"] for r in stored] for c in counts)
    assert sum(counts[0]) == 6117


def test_hadith_total_is_the_same_everywhere():
    assert LAMBDA == sum(_mod("surah_object").gather(2)["lam"])
    assert LAMBDA == sum(_mod("surah_formulas").data(2)["lam"])
    assert LAMBDA == sum(_mod("math_only").gather(2)["links"].values())
    assert LAMBDA == sum(r["lam"] for r in _mod("surah_model").gather(2)[0])


def test_absent_field_layer_is_not_a_feature_of_u():
    m = _mod("surah_model")
    assert "fld" not in m.FEATS
    assert re.search(r"K=%d \\\]" % len(m.FEATS), m.build(2))


def test_verse_matrix_keeps_stored_cosines_and_marks_fields_absent(out, monkeypatch):
    monkeypatch.setitem(__import__("sys").modules, "sentence_transformers", None)
    path = out / "verse_matrix_002.json"
    old = {r["verse"]: r for r in json.loads(path.read_text(encoding="utf-8"))}
    _mod("verse_matrix").main(2)
    rows = json.loads(path.read_text(encoding="utf-8"))
    assert len(rows) == 286 and sum(r["lam"] for r in rows) == LAMBDA
    for r in rows:
        assert all(r[c] == old[r["verse"]][c] for c in ("cM", "cK", "cN", "nn"))
        assert r["roots"] == ROOTS[r["verse"]] and r["fields"] is None
        assert r["cosine_source"] == "stored"


def test_verse_matrix_refuses_cosines_of_a_changed_text(out, monkeypatch):
    monkeypatch.setitem(__import__("sys").modules, "sentence_transformers", None)
    path = out / "verse_matrix_002.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    rows[5]["A"] += 1
    path.write_text(json.dumps(rows), encoding="utf-8")
    with pytest.raises(RuntimeError, match="1 verses"):
        _mod("verse_matrix").main(2)


def test_reader_accepts_compressed_json(tmp_path):
    import gzip
    with gzip.open(tmp_path / "a.json.gz", "wt", encoding="utf-8") as fh:
        fh.write('{"x": 1}')
    assert _morphology.load_json(tmp_path / "a.json") == {"x": 1}
    with pytest.raises(FileNotFoundError):
        _morphology.load_json(tmp_path / "b.json")


def test_formalizer_uses_the_real_roots_for_verses_and_anchors(monkeypatch):
    f = _mod("quran_formalizer")
    f.selftest()
    seq = {k: [w["root"] for w in v["words"] if w["root"]] for k, v in MORPH.items()}
    m = {f"2:{v['ayah']}": v["metadata"] for v in f._load_repo_verses(2, 1, 10)}
    assert all(m[k]["morphology"]["roots"] == seq[k] for k in m)
    assert m["2:1"]["morphology"]["root_count"] == 0
    assert m["2:2"]["morphology"]["root_count"] == 4
    assert f.root_anchors()["M"][0].split() == seq["2:2"]
    monkeypatch.setitem(__import__("sys").modules, "sentence_transformers", None)
    doc = f.QuranFormalizerPipeline().convert_corpus(f._load_repo_verses(2, 1, 10))
    assert len(doc["@graph"]) == 10          # runs without the language model


@pytest.mark.parametrize("name,output", [("final_jsonld", "BAQARAH_2_1-10.jsonld"),
                                         ("verse_model", "BAQARAH_FULL_FORMALIZATION.tex")])
def test_verse_exports_run_on_real_roots(name, output, out, monkeypatch):
    monkeypatch.setattr(_mod(name), "_OUT", out)
    _mod(name).main(2)
    text = (out / output).read_text(encoding="utf-8")
    if name == "final_jsonld":
        graph = json.loads(text)["@graph"]
        assert [v["morphology"]["root_count"] for v in graph] == [ROOTS[f"2:{j}"] for j in range(1, 11)]
        assert all(v["morphology"]["semantic_fields"] is None for v in graph)
    else:
        shown = sum(int(n) for n in re.findall(r"\\lambda=(\d+)\$", text))
        assert shown == LAMBDA
        assert r"$\langle$ " + ", ".join(r"\ar{%s}" % r for r in
               [w["root"] for w in MORPH["2:21"]["words"] if w["root"]]) in text
