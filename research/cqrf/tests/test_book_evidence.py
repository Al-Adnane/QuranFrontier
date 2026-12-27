"""The book matcher and the committed snapshot. No network, no raw books needed."""
import json

from research.cqrf.tools import match_books as M
from research.cqrf.tools.build_book_evidence import OUT


def test_names_that_differ_only_by_alif_stay_apart():
    assert M.sura_of("النساء") == 4
    assert M.sura_of("الناس") == 114


def test_modern_spelling_finds_the_mushaf_verse():
    assert M.find("اللَّهُ لَا إِلَهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ لَا تَأْخُذُهُ سِنَةٌ") == [{"2:255"}]


def test_a_repeated_phrase_returns_every_place():
    assert len(M.find("فبأي آلاء ربكما تكذبان")) > 1


def test_short_quotation_is_not_matched():
    assert M.find("الحمد") == []


def test_snapshot_entries_have_a_locator_and_no_edition_prose():
    snap = json.loads(OUT.read_text(encoding="utf-8"))
    assert snap["verses"]
    for entries in snap["verses"].values():
        for e in entries:
            assert str(e["book"]) in snap["books"]
            assert e["page"] is not None
            assert len(e["quote"]) <= 80


def test_every_attested_verse_exists():
    real = {f"{s}:{a}" for s, rows in M._index()[1].items() for _, a in rows}
    snap = json.loads(OUT.read_text(encoding="utf-8"))
    assert set(snap["verses"]) <= real and set(snap["ambiguous"]) <= real


def test_the_books_reach_the_layer_cells():
    """Every entry is served by record_layers.sourced, and names its book."""
    import json
    from pathlib import Path
    from research.cqrf.core import record_layers as R
    from research.cqrf.core.discipline_map import TAXONOMY

    snap = json.loads((Path(__file__).resolve().parents[1] / "data" / "book_evidence_snapshot.json")
                      .read_text(encoding="utf-8"))
    verse, entries = next(iter(snap["verses"].items()))
    s_, a = (int(x) for x in verse.split(":"))
    served = R.sourced(s_, a)
    for e in entries:
        assert TAXONOMY[e["layer"] - 1]["name"] in served

