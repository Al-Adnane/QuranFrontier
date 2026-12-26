import copy
import html
import re

import pytest

from research.cqrf.ml import fatiha_master as fm, fatiha_page as fp


@pytest.fixture(scope="module")
def m():
    return fm.build()


@pytest.fixture(scope="module")
def text(m):
    s = re.sub(r"<(script|style)[\s\S]*?</\1>", "", fp.page(m))
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def test_no_word_of_any_language(text):
    assert not re.findall(r"[A-Za-z]{2,}", text)
    assert not re.findall(r"[\u0600-\u06ff\u0590-\u05ff\u0400-\u04ff\u3040-\u9fff]", text)


def test_all_formulas_and_conclusions_are_there(m, text):
    flat = re.sub(r"\s", "", text)
    for f in [l["formula"] for v in m["verses"] for l in v["math"]["lines"]] + [c["formula"] for c in m["conclusions"]] \
            + [c["formula"] for k in ("claims", "conclusions") for c in m["protocol"][k]]:
        assert re.sub(r"\s", "", f) in flat


def test_no_outside_resource(m):
    assert not re.search(r"https?://|src=|@import", fp.page(m))


def test_example_world_is_checked(m, monkeypatch):
    fp.check_world(m)
    for pred, row in (("om1", ("m1", "b2", "b3")), ("th1", ("b3",)), ("Xi", ("b3", "d1"))):
        w = copy.deepcopy(fp.WORLD)
        w[pred].add(row)
        monkeypatch.setattr(fp.holds, "__defaults__", (w, None))
        with pytest.raises(ValueError):
            fp.check_world(m)


def test_conclusions_hold_in_the_world(m):
    assert all(fp.holds(c["tree"]) for c in m["conclusions"] if c["by"]["saadi"]["verdict"] == "proved")


def test_both_truth_values_are_taught():
    for f in fp.facts():
        assert {b for _, b in f} == {True, False}


def test_every_symbol_is_listed_as_unknown(m):
    s = fp.page(m)
    named = set(re.findall(r'<b class="[cp]" data-g="([^"]+)"', s)) - {"φ", "ψ"}
    flat = re.sub(r"<[^>]+>", "", s)
    assert {"κ₁", "κ₂"} <= named and all(f"⟦{g}⟧ = ?" in flat for g in named)


def test_both_readings_are_on_the_page(m):
    s = fp.page(m)
    one, two = (re.findall(rf'<div class="{c}">([\s\S]*?)</article>', s) for c in ("r1", "r2"))
    assert len(one) == len(two) == 1                      # only 1:4 differs among the verses
    assert 'data-g="Ξ"' in one[0] and 'data-g="Σ"' in two[0]
    assert ">11</b>" in one[0] and ">10</b>" in two[0]    # the sound changes with the word
