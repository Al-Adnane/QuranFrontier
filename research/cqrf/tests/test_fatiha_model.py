"""The al-Fātiḥa model: hand-counted expectations, every reading, and deliberate breakages."""
import copy
import json
import re

import pytest

pytest.importorskip("z3")
from research.cqrf.ml import fatiha_master as fm
from research.cqrf.ml.fatiha_master import syllables, weight
from research.cqrf.qmath.text import READINGS

# Written out by hand, not by the program.
SPOKEN = {
    "1:1": "bis.mil.lā.hir.raḥ.mā.nir.ra.ḥīm",
    "1:2": "ʔal.ḥam.du.lil.lā.hi.rab.bil.ʕā.la.mīn",
    "1:3": "ʔar.raḥ.mā.nir.ra.ḥīm",
    "1:4": "mā.li.ki.yaw.mid.dīn",
    "1:5": "ʔiy.yā.ka.naʕ.bu.du.wa.ʔiy.yā.ka.nas.ta.ʕīn",
    "1:6": "ʔih.di.naṣ.ṣi.rā.ṭal.mus.ta.qīm",
    "1:7": "ṣi.rā.ṭal.la.ðī.na.ʔan.ʕam.ta.ʕa.lay.him.ġay.ril.maġ.ḍū.bi.ʕa.lay.him.wa.laḍ.ḍāl.līn",
}


@pytest.fixture(scope="module")
def m():
    return fm.build()


@pytest.mark.parametrize("r", READINGS)
def test_all_checks_pass_in_every_reading(r):
    bad = [k for k, ok in fm.verify(fm.build(r)).items() if not ok]
    assert not bad


def test_sound_matches_hand_syllables(m):
    assert {v["verseKey"]: ".".join(v["sound"]["paused"]) for v in m["verses"]} == SPOKEN


def test_reading_changes_formula_and_sound_together():
    v = fm.build("nafi.warsh")["verses"][3]
    assert v["math"]["lines"][0]["formula"].startswith("Σ")
    assert v["sound"]["paused"][:3] == ["ma", "li", "ki"] and v["sound"]["weightPaused"] == 10
    assert fm.build("ibnkathir.qunbul")["verses"][5]["sound"]["paused"][2:4] == ["nas", "si"]


@pytest.mark.parametrize("word,joined,paused", [
    ("عَظِيمٌ", 5, 4), ("كَاذِبَةٌ", 6, 5),      # weight is lost: not conserved in general
    ("رَقِيبًا", 5, 5), ("ٱلْوَاقِعَةُ", 7, 7), ("ٱلْعَـٰلَمِينَ", 8, 8)])
def test_weight_at_pause_is_not_an_invariant(word, joined, paused):
    assert (weight(syllables([word], False)), weight(syllables([word], True))) == (joined, paused)


def test_second_counting_has_a_light_ending(m):
    assert [e["lastWeight"] for e in m["endings"]["basmala"]] == [3] * 7
    assert [e["lastWeight"] for e in m["endings"]["anamta"]] == [3, 3, 3, 3, 3, 2, 3]


def test_pauses_follow_the_source(m):
    got = {v["verseKey"]: [(x["afterWord"], x["glyph"]) for x in v["pauses"]] for v in m["verses"]}
    assert got["1:1"] == [(2, "|"), (3, "|"), (4, "‖")]
    assert got["1:2"] == [(2, "|")]
    assert got["1:7"] == [(4, "|"), (5, "×"), (6, "×"), (7, "|"), (9, "‖")]


def test_layers_are_printed_by_domain(m):
    lines = [l.strip() for l in fm.math_only(m).splitlines()]
    for d, sub in fm.DOMAINS.items():
        rows = [l.split(" = ")[1] for l in lines if l.startswith(f"Λ{sub} ")]
        assert len(rows) == 7 and {len(x) for x in rows} == {sum(y[1] == d for y in fm.LAYERS)}
    assert [sum(y[1] == d for y in fm.LAYERS) for d in fm.DOMAINS] == [18, 2, 5, 6]


def test_word_variants_are_marked_only_where_on_file(m):
    q = [next(c["glyph"] for c in v["layers"] if c["layer"] == "qiraat") for v in m["verses"]]
    assert q == ["·", "·", "·", "⊤", "⊤", "⊤", "⊤"]


def test_contradicting_al_saadi_is_caught(m):
    from research.cqrf.qmath import model as qm
    from research.cqrf.qmath.kernel import theory
    said = theory(qm.load(1, qm.signature()).claims, "asim.hafs", ["saadi"])
    b = copy.deepcopy(m)
    b["verses"][0]["math"]["lines"][0]["tree"] = ["~", next(iter(said.values()))]
    assert fm.verify(b)["formulas do not contradict al-Saʿdī"] is False


def test_ibn_kathir_marks_the_groups_without_dividing_all_people(m):
    from research.cqrf.qmath import model as qm
    from research.cqrf.qmath.kernel import Prover, theory
    sig = qm.signature()
    claims, p = qm.load(1, sig).claims, Prover(sig)
    ik = theory(claims, "asim.hafs", ["katheer"])
    both = {c.id: c.formula for c in claims if c.id in ("A11", "A12")}
    assert p.sat(ik.values()) is True
    # he says each community is both astray and under anger, so the marks are not rules for every member
    assert p.sat([*ik.values(), *both.values()]) is False
    assert p.entails(ik, ["~", ["ex", [["u", "B"]], ["&", ["th1", "u"], ["th2", "u"]]]]) is False
    assert fm.commentator_conflicts("asim.hafs") == [["A11", "A12", "IK5"]]
    assert any("A11, A12, IK5" in x for x in fm.open_points(m))
    by = {c["id"]: c["by"]["katheer"] for c in m["conclusions"]}
    assert by["K6"]["from"] == [["IK2", "IK3"]] and by["K9"]["from"] == [["IK1", "IK4"]]
    assert by["K7"]["verdict"] == by["K8"]["verdict"] == "proved"


def test_conclusions(m):
    by = {c["id"]: c["by"] for c in m["conclusions"]}
    assert ["1:5.1"] in by["K1"]["saadi"]["from"] and ["A4"] in by["K1"]["saadi"]["from"]
    # two independent routes: al-Saʿdī on 1:7 (A8), and his definition of the path on 1:6 (A14)
    assert [c for c in sorted(by["K7"]["saadi"]["from"]) if "1:6.2" not in c] == [["A11", "A14", "A6", "A9"], ["A6", "A8", "A9"]]
    assert by["K9"]["saadi"]["from"] == [["A14", "A6"]] and by["K9"]["baghawi"]["verdict"] == "open"
    assert by["K6"]["saadi"]["verdict"] == "proved" and by["K6"]["baghawi"]["verdict"] == "open"
    warsh = {c["id"]: c["by"] for c in fm.build("nafi.warsh")["conclusions"]}
    assert by["K5"]["saadi"]["verdict"] == "proved" and warsh["K5"]["saadi"]["verdict"] == "open"


def test_requests_are_never_premises(m):
    used = {k for c in m["conclusions"] for x in c["by"].values() for core in x["from"] for k in core}
    asked = {f"{v['verseKey']}.{i}" for v in m["verses"] for i, l in enumerate(v["math"]["lines"], 1) if l["force"] == "⇡"}
    assert asked == {"1:6.1", "1:7.1"} and not used & asked


@pytest.mark.parametrize("key", ["1:0", "1:8", "2:1", "", 3, None, True])
def test_bad_verse_is_refused(key):
    with pytest.raises(fm.SpecViolation):
        fm.verse(key)


def test_open_points_come_from_the_model(m):
    assert set(fm.CHECK_BASIS) <= set(fm.verify(m))
    left = fm.open_points(m)
    assert any(x.endswith("no quotation found: C18") for x in left)
    assert any(x.endswith(": BG1") for x in left)
    b = copy.deepcopy(m)
    for q in b["grammar"]:
        q["basis"] = "quoted"
    assert len(fm.open_points(b)) == len(left) - 1
    text = fm.report(m, fm.verify(m))
    assert f"{len(left)} points open" in text


def test_math_output_is_symbols_only(m):
    assert not re.search(r"[A-Za-z]{2,}|[\u0600-\u06FF]", fm.math_only(m))


def _break(m, f):
    b = copy.deepcopy(m)
    f(b)
    return fm.verify(b)


@pytest.mark.parametrize("name,f", [
    ("text is the stored text", lambda b: b["verses"][1].update(text=b["verses"][0]["text"])),
    ("every word is covered by a formula", lambda b: b["verses"][4]["math"]["lines"].pop()),
    ("formulas do not contradict each other",
     lambda b: b["verses"][2]["math"]["lines"][0].update(tree=["~", b["verses"][0]["math"]["lines"][1]["tree"]])),
    ("every quotation is in its source",
     lambda b: b["basmala"]["positions"][0].update(quotation="وَذَهَبَ قُرَّاءُ مِصْرَ")),
    ("sound recomputes from the text", lambda b: b["verses"][0]["sound"]["paused"].pop()),
    ("a full pause closes only at a verse end", lambda b: b["verses"][0]["pauses"][0].update(glyph="‖")),
    ("links join the request to the path", lambda b: b["links"].pop()),
    ("both countings give seven verses", lambda b: b["endings"]["anamta"].pop()),
    ("basmala dispute left open", lambda b: b["basmala"].update(settled=["basmala"])),
    ("grammar links are in the iʿrāb records", lambda b: b["grammar"][3].update(word="1:7#2")),
    ("conclusions follow, with no spare premise",
     lambda b: b["conclusions"][0]["by"]["saadi"]["from"][0].append("1:2.1")),
    ("conclusions follow, with no spare premise",
     lambda b: b["conclusions"][6]["by"]["saadi"].update(verdict="open")),
    ("every ⊤ names its evidence", lambda b: b["verses"][0]["layers"][0].update(evidence=[])),
    ("open layers carry no verdict", lambda b: b["verses"][0]["layers"][-1].update(glyph="⊤")),
    ("seven verses, 31 layers each", lambda b: b["verses"][6]["layers"].pop()),
])
def test_breakage_is_caught(m, name, f):
    assert fm.verify(m)[name] is True and _break(m, f)[name] is False


@pytest.mark.parametrize("f", [      # corruptions that used to pass every check
    lambda b: b["verses"][3]["math"]["lines"][0].update(tree=["~", ["Xi", "b1", "d1"]]),
    lambda b: b["verses"][5]["math"]["lines"][0].update(force="⊦"),
    lambda b: b["verses"][0]["math"]["lines"][0].update(formula="η(b₁,b₂)"),
    lambda b: b["conclusions"].clear(), lambda b: b["grammar"].clear(),
    lambda b: b["protocol"].update(conflicts={}), lambda b: b["protocol"]["claims"][0].update(passage=None),
    lambda b: b["conclusions"][0].update(meaning="x")])
def test_any_change_is_caught(m, f):
    assert _break(m, f)["nothing differs from a fresh build"] is False


def test_groups_overlap_for_ibn_kathir_only(m):
    by = {c["id"]: {s: x["verdict"] for s, x in c["by"].items()} for c in m["conclusions"]}
    assert by["K12"] == {"saadi": "proved", "baghawi": "open", "katheer": "refuted"}
    assert by["K10"]["saadi"] == by["K10"]["katheer"] == "proved"


def test_command_line(capsys):
    assert fm.main([]) == 0 and "FAIL" not in capsys.readouterr().out
    assert fm.main(["--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)["verses"]) == 7


def test_protocol_layers(m):
    from research.cqrf.ml import fatiha_master as fp
    b = m["protocol"]
    assert {c["layer"] for c in b["claims"]} == {3, 4} and all(fp.verify_protocol(b).values())
    assert [c["force"] for c in b["claims"] if c["id"] == "C13"] == ["⇡"] and "C13" not in fp.premises()
    assert b["checksum"]["rhyme"] == list("mnmnnmn") and b["checksum"]["weights"][1] == 20
    views = {c["id"]: c["views"] for c in b["claims"]}
    assert views["C11"]["saadi"] == "agrees"
    # Ibn Kathīr lets the groups overlap; the protocol does not. Both are kept.
    assert list(b["conflicts"]) == ["katheer"] and "IK5" in b["conflicts"]["katheer"]
    bad = copy.deepcopy(b)
    bad["claims"][3]["quotation"] = "كلام غير موجود"
    bad["claims"][5]["tree"] = ["~", bad["claims"][10]["tree"]]
    checks = fp.verify_protocol(bad)
    assert not checks["protocol quotations are in their sources"] and not checks["protocol claims do not contradict each other"]


def test_obligation_and_prohibition(m):
    q7 = next(c for c in m["protocol"]["conclusions"] if c["id"] == "Q7")
    assert q7["from"] == [["C11", "C18", "C19"]]
    from research.cqrf.ml import fatiha_master as fp
    from research.cqrf.qmath.kernel import Prover
    p, th = Prover(fp.signature()), fp.premises()
    assert p.entails(th, ["fo", "b2", "b3"]) is False     # nothing yet says that b3 is not God
    assert p.entails({**th, "x": ["!=", "b3", "b1"]}, ["fo", "b2", "b3"]) is True


@pytest.mark.parametrize("r,joined,paused,weights", [      # written out by hand
    ("asim.hafs", "him", "him", (42, 42)),
    ("nafi.warsh", "him", "him", (42, 42)),
    ("hamza.khalaf", "hum", "hum", (42, 42)),
    ("yaqub.ruways", "hum", "hum", (42, 42)),
    ("ibnkathir.bazzi", "hi.mū", "him", (44, 44)),
    ("abujafar.ibnwardan", "hi.mū", "him", (44, 44)),
])
def test_alayhim_in_each_reading(r, joined, paused, weights):
    b = fm.build(r)
    s = b["verses"][6]["sound"]
    assert ".".join(s["joined"]).count(f"ʕa.lay.{joined}.") == 2
    assert (s["weightJoined"], s["weightPaused"]) == weights
    assert ".".join(b["endings"]["anamta"][5]["paused"]).endswith(f"lay.{paused}")   # stopping on the word


def test_qalun_has_both_ways():
    v = fm.build("nafi.qalun")["verses"][6]
    assert (v["sound"]["weightJoined"], v["soundToo"]["weightJoined"]) == (42, 44)


def test_theology_and_refutation_cells_cite_al_saadi(m):
    got = {(v["verseKey"], c["layer"]) for v in m["verses"] for c in v["layers"]
           if any("al-Saʿdī, at the end of 1:7" in e for e in c["evidence"])}
    assert got == {("1:2", "aqida"), ("1:4", "aqida"), ("1:5", "aqida"), ("1:6", "aqida"), ("1:6", "jadal")}
    # 59 → 51 on 2026-12-25: the Fātiḥa record now carries local-source evidence for
    # makkī/madanī, fawāṣil, rasm, waqf, faḍāʾil and partitions, so eight layer cells
    # that were unknown (`?`) have a known glyph.
    # 51 → 80 → 70 on 2026-12-26 (70: empty layers got sources): see test_fatiha_exhaustive.
    # 70 → 67: al-Wujūh wa al-Naẓāʾir now has an entry at 1:4, 1:6 and 1:7 (Ibn al-Jawzī).
        # 67 → 58: balāgha, maʾthūr, ʿāmm/khāṣṣ and manṭūq now read further works (record_layers).
    assert sum(c["glyph"] == "?" for v in m["verses"] for c in v["layers"]) == 58


def _said(reading, i, key="sound"):
    v = fm.build(reading)["verses"][i]
    return ".".join(v[key]["paused"]) if key in v else None


def test_blended_sad():                                    # ẕ: ṣād blended with zāy
    path = "ʔih.di.na{0}.{0}i.rā.ṭal.mus.ta.qīm"
    assert _said("hamza.khalaf", 5) == path.format("ẕ") and _said("hamza.khalaf", 5, "soundToo") is None
    assert _said("hamza.khallad", 5) == path.format("ṣ") and _said("hamza.khallad", 5, "soundToo") == path.format("ẕ")
    assert _said("hamza.khalaf", 6).startswith("ẕi.rā.ṭal") and _said("hamza.khallad", 6).startswith("ṣi.rā.ṭal")
    assert _said("hamza.khallad", 6, "soundToo") is None
    for r in READINGS:
        assert "ẕ" not in (_said(r, 5) + _said(r, 6)) or r == "hamza.khalaf"


def test_hamza_softens_only_when_stopping_on_the_word():   # ʾ: softened hamza
    for r in READINGS:
        v = fm.build(r)["verses"][4]
        assert ".".join(v["sound"]["paused"]) == SPOKEN["1:5"]
        ways = [[".".join(w) for w in s["ways"]] for s in v.get("stops", [])]
        assert ways == ([["ʔiy.yā.ka.naʕ.bu.du.wa.ʾiy.yāk", "ʔiy.yā.ka.naʕ.bu.du.wa.ʔiy.yāk"]]
                        if r.startswith("hamza.") else [])


def test_points_added_from_the_conversation(m):
    from research.cqrf.ml import fatiha_master as fp
    by = {c["id"]: c for c in m["protocol"]["claims"]}
    assert [by[k]["passage"] for k in ("C21", "C22", "C23")] == ["baghawi/1:2", "baghawi/1:6", "saadi/1:6"]
    assert by["C22"]["force"] == "⇡" and "C22" not in fp.premises() and {"C21", "C23"} <= set(fp.premises())


def test_rulings_of_the_four_schools(m):
    r = m["rulings"]
    assert r["schools"] == ["Shāfiʿī", "Ḥanafī", "Mālikī", "Ḥanbalī"]
    assert [x["holds"] for x in r["rows"]] == [[True, False, False, False], [True, False, True, True],
                                               [True, False, False, True], [False] * 4]
    assert all(len(x["quotations"]) == 4 for x in r["rows"])
    assert _break(m, lambda b: b["rulings"]["rows"][2]["quotations"].__setitem__(1, "كلام غير موجود"))["every quotation is in its source"] is False
    left = fm.open_points(m)
    assert any("C23" in x for x in left) and any("Aḥmad" in x for x in left) and any("not checked against the books" in x for x in left)
