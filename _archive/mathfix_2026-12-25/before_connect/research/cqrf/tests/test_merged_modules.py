"""The 2026-12-25 merge: one copy each, everything wired, nothing lost (docs/SPEC_MERGE_AND_CLEAN_2026-12-25.md)."""
import importlib
import json
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from research.cqrf.ml import quran_semantic_interlingua as QSI
from research.cqrf.ml.coins import coin_minima

ROOT = Path(__file__).resolve().parents[3]
EXTRACTION = ROOT / "data" / "quran" / "corpus_extraction" / "extraction"
APPLIED = ROOT / "research" / "science" / "applied"


def test_coin_minima_against_exhaustive_search():
    coins, reach = (1, 2, 3, 9, 19), {0: 0}
    for used in range(1, 41):
        for total in [t + c for t, u in reach.items() if u == used - 1 for c in coins]:
            reach.setdefault(total, used)
    assert coin_minima(40, coins) == [reach[d] for d in range(41)]


@pytest.mark.parametrize("module,name,scalar", [
    ("research.cqrf.ml.quran_interlingua", "_coin_minima", False),
    ("research.cqrf.ml.validate_interlingua_surah", "_coin_minima", False),
    ("research.cqrf.ml.quran_math_translator", "_coin_minima", False),
    ("research.cqrf.ml.quran_semantic_interlingua", "_coin_value", True),
    ("research.scripts.baqarah_full_record", "coin_minima", False),
    ("research.scripts.baqarah_math_table", "coin_minima", False),
    ("research.scripts.verify_math_translation", "coin_minima", False),
])
def test_every_coin_caller_agrees(module, name, scalar):
    from research.cqrf.core.abjad import ABJAD_MASHRIQI
    want = coin_minima(3000, sorted({a - 1 for a in ABJAD_MASHRIQI.values()}))
    f = getattr(importlib.import_module(module), name)
    assert ([f(d) for d in range(0, 3001, 150)] == want[::150]) if scalar else (f(3000) == want)


def test_formal_detail_reaches_the_output():
    m = QSI.QuranSemanticInterlinguaModel()
    d = m.predict("2:282")["semanticLayer"]["formalDetail"]
    assert d["equations"] and d["state_machine"]["transitions"] and d["predicates"] and d["entities"]
    assert m.predict("2:261")["semanticLayer"]["formalDetail"]["equations"] == ["7 * 100 = 700"]
    assert "formalDetail" not in m.predict("2:255")["semanticLayer"]


@pytest.mark.parametrize("folder,name", [
    ("models", "verse_concept_mapper"), ("algorithms", "jurisprudence_analyzer"), ("algorithms", "madhab_lookup"),
    ("algorithms", "metaphor_extraction"), ("algorithms", "morphological_analyzer")])
def test_quranic_studies_re_exports_the_one_copy(folder, name):
    here = importlib.import_module(f"research.science.quran.quranic_studies.{folder}.{name}")
    there = importlib.import_module(f"data.quran.corpus_extraction.ontology.{name}")
    names = [k for k, v in vars(here).items() if isinstance(v, type)]
    assert names and all(getattr(here, k) is getattr(there, k) for k in names)


@pytest.fixture
def redis(monkeypatch):
    """The agent only needs a Redis client when it really runs; stand in for it when absent."""
    try:
        import redis  # noqa: F401
    except ImportError:
        monkeypatch.setitem(sys.modules, "redis", MagicMock())


def test_agent_ranges_cover_the_quran_once(redis):
    A = importlib.import_module("data.quran.corpus_extraction.extraction.agent")
    verses = [v for n in range(1, 33) for v in range(A.VERSE_RANGES[n][0], A.VERSE_RANGES[n][1] + 1)]
    assert len(A.VERSE_RANGES) == 32 and verses == list(range(1, 6237))
    assert not list(EXTRACTION.glob("agent_*.py"))


def test_agent_saves_where_the_coordinator_looks(tmp_path, monkeypatch, redis):
    """One whole agent run and one whole coordinator run, with no network, Redis or real output."""
    A = importlib.import_module("data.quran.corpus_extraction.extraction.agent")
    P = importlib.import_module("data.quran.corpus_extraction.phase3_coordinator")
    c = P.Phase3Coordinator()
    assert Path(c.output_dir) == A.OUTPUT_DIR and Path(c.base_path) == EXTRACTION

    class Verse:
        def __init__(self, s, a):
            self.k = f"{s}:{a}"

        def to_dict(self):
            return {"verse_key": self.k}

    class Fake:
        def get_checkpoint(self, _):
            return None

        def save_checkpoint(self, *_):
            return True

        def extract_verse_complete(self, s, a):
            return Verse(s, a)

    def run(n, script):
        assert Path(script).name == "agent.py" and Path(script).is_file()
        g = object.__new__(A.AgentProcessor)
        g.agent_num, g.AGENT_ID = n, f"agent_{n}"
        g.VERSE_START, g.VERSE_END = A.VERSE_RANGES[n]
        g.checkpoint_mgr = g.verse_extractor = Fake()
        g.verse_mapper = A.VerseMapper()
        g.output_file = str(tmp_path / f"corpus_{n}.json")
        return g.process()

    monkeypatch.setattr(c, "output_dir", str(tmp_path))
    monkeypatch.setattr(c, "_run_agent", run)
    r = c.execute_all_agents(max_workers=4)
    assert (r["agents_successful"], r["total_verses_extracted"]) == (32, 6236)
    assert json.loads((tmp_path / "corpus_32.json").read_text("utf-8"))[-1]["verse_key"] == "114:6"


def test_both_verse_tables_agree_on_every_verse():
    from data.quran.corpus_extraction.extraction.verse_mapping import VerseMapper
    from data.quran.verse_extraction.verse_mapping import VERSE_COUNTS, index_to_verse_key
    m = VerseMapper()
    assert m.SURAH_AYAH_COUNTS == VERSE_COUNTS and m.get_total_verses() == 6236
    assert all(m.get_surah_ayah(n) == index_to_verse_key(n) for n in range(1, 6237))


def test_agent_refuses_a_wrong_verse_table(redis):
    A = importlib.import_module("data.quran.corpus_extraction.extraction.agent")
    table = MagicMock()
    table.get_total_verses.return_value = 6302
    with pytest.raises(ValueError, match="6302"):
        A.check_verse_table(table)
    table.get_total_verses.return_value = 6236
    A.check_verse_table(table)


def test_coordinator_passes_the_agent_number(monkeypatch):
    P = importlib.import_module("data.quran.corpus_extraction.phase3_coordinator")
    seen = []

    class Done:
        returncode, stdout, stderr = 0, "", ""

    monkeypatch.setattr(P.subprocess, "run", lambda args, **_: seen.append(args) or Done())
    assert P.Phase3Coordinator()._run_agent(7, "agent.py")["status"] == "success"
    assert seen == [[sys.executable, "agent.py", "7"]]


def test_applied_aggregators_report_what_really_ran():
    ran, ready, reasons = 0, set(), []
    for f in sorted(APPLIED.glob("*/*.py")):
        if "relevant_modules" not in f.read_text("utf-8"):
            continue
        m = importlib.import_module(f"research.science.applied.{f.parent.name}.{f.stem}")
        c = next(v for v in vars(m).values() if isinstance(v, type) and hasattr(v, "relevant_modules"))
        o = c().compute({})
        assert o["integration_ready"] == (o["modules_executed"] > 0)
        ran += o["modules_executed"]
        ready |= {c.domain} if o["integration_ready"] else set()
        reasons += [str(v["error"]) for v in o["module_results"].values() if "error" in v]
    assert ran == 18 and len(ready) == 8
    assert all("archived as pseudoscience" in r or "not in research/science" in r for r in reasons)


def test_analyse_command(capsys):
    from research.cqrf.core import layers
    from research.cqrf.tools import cqrf_cli
    if not layers.DB.is_file():
        pytest.skip("local store absent")
    assert cqrf_cli.main(["analyse", "2:183"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["frameworks"]["total"] == 17 and out["taxonomy"]["counts"] and out["computableLayers"]
    assert cqrf_cli.main(["analyse", "2:999"]) == 1
