"""`analyse` reads the full stored record, so a lexical verse is never called non-lexical."""
import json

import pytest

from research.cqrf.core import analyse_all, layers, per_verse_taxonomy, reader, verse_inputs

needs_db = pytest.mark.skipif(not layers.DB.is_file(), reason="local store absent")


def _taxonomy(key):
    v = verse_inputs.for_verse(key)
    out = per_verse_taxonomy.analyse_verse(key, v["record"], words=v["words"],
                                           qiraat=v["qiraat"], crossref_degree=v["edges"])
    return {r["discipline"]: r for r in out["rows"]}


def test_the_wrong_kind_of_record_is_refused():
    with pytest.raises(ValueError, match="not a full CQRF record"):
        per_verse_taxonomy.analyse_verse("2:178", {"1_text": {"textUthmani": "x"}})


def test_2_178_uses_what_its_record_holds():
    v = verse_inputs.for_verse("2:178")
    f = analyse_all.analyse(v["text"], verse_key="2:178", record=v["record"], freq=v["freq"],
                            edges=v["edges"], dimrow=v["dimrow"], qiraat=v["qiraat"])
    assert f["absent"] == []
    assert len(f["frameworks"]["F6_morphology"]["sequence"]) == 24
    assert len(f["frameworks"]["F11_transmission"]["differingReaders"]) == 15
    rows = _taxonomy("2:178")
    assert not any("non-lexical" in r["evidence"] for r in rows.values())
    assert rows["Āyāt al-Aḥkām"]["evidence"] == "al-Jaṣṣāṣ, Aḥkām al-Qurʾān"
    assert "ayah_content_irab" in rows["Naḥw wa Iʿrāb"]["evidence"]
    assert rows["Asbāb al-Nuzūl"]["verdict"] == "served"
    assert rows["Waqf wa al-Ibtidāʾ"]["verdict"] == "present"


def test_unknown_verses():
    assert verse_inputs.for_verse("2:287") is None
    assert verse_inputs.for_verse("115:1") is None


@needs_db
def test_command_output(capsys):
    from research.cqrf.tools import cqrf_cli
    assert cqrf_cli.main(["analyse", "2:178"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert list(d)[:2] == ["verseKey", "quran"]        # the verse comes first
    assert "ٱلْقِصَاصُ" in d["quran"]["text"] and d["quran"]["commentaries"]
    assert d["computableLayers"]["Ishtiqāq wa Ṣarf"]["distinctRoots"] == 21
    assert d["frameworks"]["computed"] == 17
    assert cqrf_cli.main(["analyse", "2:287"]) == 1


@needs_db
def test_reading_a_verse_shows_real_commentary():
    # 103:2 had only an empty Ibn Kathir entry in the record
    c = {x["key"]: x for x in reader.commentaries("103:2")}
    assert set(c) == set(reader.WORKS) and all(x["text"] for x in c.values())
    # a passage explaining several verses says so
    assert any("-" in x["covers"] for x in reader.commentaries("1:3"))
    # long passages are cut and marked; asking for one work gives all of it
    cut = next(x for x in reader.commentaries("2:255") if x["key"] == "tabari")
    whole, = reader.commentaries("2:255", only="tabari")
    assert cut["cut"] and len(whole["text"]) == cut["chars"] > len(cut["text"])


def test_translation_has_no_footnote_marks():
    assert reader.translation("1:2") == "[All] praise is [due] to Allāh, Lord of the worlds -"
    assert "seven heavens" in reader.translation("2:29")


@needs_db
def test_read_command(capsys):
    from research.cqrf.tools import cqrf_cli
    assert cqrf_cli.main(["read", "2:255"]) == 0
    out = capsys.readouterr().out
    assert out.index(reader.quran_block("2:255")["text"]) < out.index("WHAT THE SCHOLARS SAY") < out.index("2311")
    assert "¬" not in out and "¥" not in out
    assert cqrf_cli.main(["read", "2:287"]) == 1
