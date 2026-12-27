"""al-Fātiḥa's symbols, built from basic ones: the definitions are well formed, change no verdict and are on the page."""
import re

from research.cqrf.ml import fatiha_page as fp
from research.cqrf.qmath import model, store
from research.cqrf.qmath.formula import check, show, symbols, unfold
from research.cqrf.qmath.kernel import Prover, theory

RAW = store.load_json(store.DATA / "signature.json")
DEFS = RAW["definitions"]
SURA = store.load_json(store.DATA / "sura_001.json")


def _trees():
    return [x["formula"] for k in ("wording", "claims", "theorems") for x in SURA[k]]


def test_every_definition_is_typed_supported_and_ends_in_basic_symbols():
    sig = model.signature()
    for name, d in DEFS.items():
        assert d["support"].strip()
        assert [s for _, s in d["vars"]] == list(sig.preds[name])
        check(d["body"], sig, dict(d["vars"]))
        assert not symbols(unfold(d["body"], DEFS), sig) & set(DEFS)


BASIC_PREDS = set("""Pi Sg Xi anger beta chi de does e1 e2 eta for ga gives good keeps knows mu1 mu2 om1 om2
    on_day pi rho1 rho2 rho4 si th2 xi ze""".split())
BASIC_CONSTS = set("b1 b2 b3 b4 b5 d1 m1 p1 truth".split())


def test_the_basic_symbols_of_al_fatiha_are_exactly_these():
    sig = model.signature()
    used = set().union(*(symbols(unfold(f, DEFS), sig) for f in _trees()))
    assert not used & set(DEFS)
    assert used & set(sig.preds) == BASIC_PREDS
    assert used & set(sig.consts) == BASIC_CONSTS


def test_definitions_prove_nothing_by_themselves():
    """An unfolded theorem must not become true from the definitions alone."""
    p = Prover(model.signature())
    for t in SURA["theorems"]:
        if p.prove({}, t["formula"]).verdict.value != "proved":
            assert p.prove({}, unfold(t["formula"], DEFS)).verdict.value != "proved", t["id"]


def test_writing_the_symbols_out_changes_no_verdict():
    sig = model.signature()
    p = Prover(sig)
    claims = model.load(1, sig).claims
    said = {f"w{i}": w["formula"] for i, w in enumerate(SURA["wording"]) if w["force"] == "⊦" or w["force"] == "assert"}
    for reading in ("asim.hafs", "nafi.warsh"):
        for source in ("saadi", "baghawi", "katheer"):
            th = {**said, **theory(claims, reading, [source])}
            out = {k: unfold(f, DEFS) for k, f in th.items()}
            for t in SURA["theorems"]:
                assert p.prove(th, t["formula"]).verdict == p.prove(out, unfold(t["formula"], DEFS)).verdict, \
                    (reading, source, t["id"])


def test_the_page_shows_every_definition():
    sig = model.signature()
    flat = re.sub(r"\s|<[^>]+>", "", fp.OUT.read_text(encoding="utf-8"))
    sig_used = set().union(*(symbols(f, sig) for f in _trees()))
    for name, d in DEFS.items():
        if name not in sig_used:
            continue
        assert re.sub(r"\s", "", show(fp.definition(name, d), sig)) in flat, name


def test_the_definitions_of_99_and_103_change_no_verdict():
    sig = model.signature()
    p = Prover(sig)
    for n in (99, 103):
        sura = store.load_json(store.DATA / f"sura_{n:03d}.json")
        claims = model.load(n, sig).claims
        for source in sorted({c.source for c in claims if c.source}):
            th = theory(claims, "asim.hafs", [source])
            out = {k: unfold(f, DEFS) for k, f in th.items()}
            for t in sura["theorems"]:
                assert p.prove(th, t["formula"]).verdict == p.prove(out, unfold(t["formula"], DEFS)).verdict, \
                    (n, source, t["id"])
