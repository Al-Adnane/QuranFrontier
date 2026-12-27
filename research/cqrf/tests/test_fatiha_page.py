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
    built = {fm._raw()["preds"][n]["glyph"] for n in fm._raw()["definitions"]}
    named = set(re.findall(r'<b class="[cp]" data-g="([^"]+)"', s)) - {"φ", "ψ"} - built
    flat = re.sub(r"<[^>]+>", "", s)
    assert {"𝔥", "𝔎"} <= named and all(f"⟦{g}⟧ = ?" in flat for g in named)


def test_both_readings_are_on_the_page(m):
    s = fp.page(m)
    one, two = (re.findall(rf'<div class="{c}">([\s\S]*?)</article>', s) for c in ("r1", "r2"))
    assert len(one) == len(two) == 1                      # only 1:4 differs among the verses
    assert 'data-g="Ξ"' in one[0] and 'data-g="Σ"' in two[0]
    assert ">11</b>" in one[0] and ">10</b>" in two[0]    # the sound changes with the word


def test_the_page_shows_what_the_one_model_holds(m):
    """Locks the page to the model: all 57 layers, and every verse's grammar and commentary formulas."""
    s = fp.page(m)
    flat = re.sub(r"\s", "", html.unescape(re.sub(r"<[^>]+>", "", s)))
    assert all(f">λ{str(n).translate(fp.SUB)}</th>" in s for n in range(1, 58))
    for v in m["verses"]:
        record = fp.one.record(v["verseKey"])
        assert len(record["fieldLayer"]) == 57
        wanted = [record["grammarFormula"]["formula"]]
        wanted += [x["formula"] for x in fp.qverse.meaning(v["verseKey"], m["reading"])["commentary"]]
        for f in wanted:
            assert re.sub(r"\s", "", f) in flat


def test_no_symbol_is_left_off_the_unknown_list(m):
    flat = re.sub(r"<[^>]+>", "", fp.page(m))
    raw = fm._raw()
    built = {raw["preds"][n]["glyph"] for n in raw["definitions"]}
    said = " ".join(x["formula"] for v in m["verses"]
                    for x in [*v["math"]["lines"], *fp.qverse.meaning(v["verseKey"], m["reading"])["commentary"]])
    for part in ("consts", "preds"):
        for x in raw[part].values():
            if re.search(re.escape(x["glyph"]) + "(?![₀-₉])", said):
                assert f"⟦{x['glyph']}⟧ = ?" in flat or x["glyph"] in built, x["glyph"]


def test_the_stored_page_is_the_page_the_model_writes(m):
    assert fp.OUT.read_text(encoding="utf-8") == fp.page(m)


def _flat(s):
    return re.sub(r"\s", "", html.unescape(re.sub(r"<[^>]+>", "", s)))


@pytest.fixture(scope="module", params=fm.READINGS)
def both(request):
    return fm.build(request.param)


def _verdicts(m):
    """For each conclusion, the rows of its own card: (source number, row text)."""
    cards = re.findall(r'<div class="card (?:no)?">([\s\S]*?)</div>', fp._proofs(m))
    assert len(cards) == len(m["conclusions"])
    out = []
    for c, body in zip(m["conclusions"], cards):
        assert _flat(c["formula"]) in _flat(body)
        out.append([(n, _flat(r)) for n, r in re.findall(r'<p class="m from"><em>(.)</em>([\s\S]*?)</p>', body)])
    return out


def test_every_verdict_of_every_source_is_on_the_page(both):
    sig = fm.signature()
    assert _flat(fp._proofs(both)) in _flat(fp.page(fm.build()))
    for c, rows in zip(both["conclusions"], _verdicts(both)):
        assert {n for n, _ in rows} == {fp._number(src) for src in c["by"]}
        for src, x in c["by"].items():
            mine = [r for n, r in rows if n == fp._number(src)]
            if x["verdict"] == "open":
                assert len(mine) == 1 and "⊬" in mine[0] and "⊢" not in mine[0]
                continue
            assert len(mine) == len(x["from"]) and all("⊢" in r and "⊬" not in r for r in mine)
            no = _flat(fp.show(["~", c["tree"]], sig))
            assert all((no in r) == (x["verdict"] == "refuted") for r in mine)


def test_the_twelfth_conclusion_keeps_three_different_verdicts(m):
    i = [c["id"] for c in m["conclusions"]].index("K12")
    c, rows = m["conclusions"][i], _verdicts(m)[i]
    assert [c["by"][s]["verdict"] for s in ("baghawi", "katheer", "saadi")] == ["open", "refuted", "proved"]
    said = {n: r for n, r in rows}
    no = _flat(fp.show(["~", c["tree"]], fm.signature()))
    assert "⊬" in said[fp._number("baghawi")]
    assert "⊢" + no in said[fp._number("katheer")]
    assert "⊢" in said[fp._number("saadi")] and no not in said[fp._number("saadi")]


def test_each_source_keeps_its_own_premises(both):
    lines = {v["verseKey"]: v["math"]["lines"] for v in both["verses"]}
    flat = _flat(fp._proofs(both))
    sets = {}
    for src in fm.COMMENTATORS:
        n = str(fp.SOURCES.index(fp._number(src)) + 1).translate(fp.SUB)
        shown = re.findall(f"S{n}=" + r"\{((?:\([0-9,]+\)[₀-₉]|[^{}()])*)\}", flat)
        assert len(shown) == 1
        sets[src] = shown[0]
        assert shown[0] == ",".join(map(fp._name, fm._premises(lines, both["reading"], src)))
    assert "I₅" in sets["katheer"] and "I₅" not in sets["saadi"]
    assert all(a in sets["saadi"] and a not in sets["katheer"] for a in ("A₁₁", "A₁₂"))


def test_premise_names_do_not_collide():
    ids = [c.id for c in fp.qmodel.load(1, fp.qmodel.signature()).claims]
    assert len({fp._name(k) for k in ids}) == len(ids)
    assert len(set(fp.FAMILY.values())) == len(fp.FAMILY)


def test_every_picture_carries_the_number_of_its_premises(m):
    pictures = re.findall(r'<svg viewBox="0 0 380 226"[\s\S]*?</svg>', fp.page(m))
    assert pictures and all(f'class="who" x="14" y="18">{fp._number("saadi")}</text>' in p for p in pictures)


def test_only_the_second_reading_shows_the_second_numbering():
    first, second = (_flat(fp.countings(fm.build(r))) for r in fm.READINGS)
    rows = ["(1,1)↦∅", *(f"(1,{v})↦(1,{v - 1})" for v in range(2, 7)), "(1,7)↦(1,6),(1,7)"]
    assert all(r in second for r in rows) and "↦" not in first
    assert "N₁=?" in first and "N₁=?" in second
