"""The meaning formulas of one verse, and proof over every sura entered so far.

A verse with no formula on file is reported as such ("?"). Nothing is ever guessed for it.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, Iterable, List, Tuple

from . import model, store
from .formula import Signature, check, show
from .kernel import Prover, Result, Verdict, theory
from .records import Force
from .render import BASIS, FORCE, VERDICT
from .text import READINGS, expand


@lru_cache(maxsize=1)
def _kernel() -> Tuple[Signature, Prover]:
    sig = model.signature()
    return sig, Prover(sig)


@lru_cache(maxsize=None)
def _sura(n: int) -> Tuple[model.Sura, list]:
    sig, p = _kernel()
    s = model.load(n, sig)
    return s, model.results(s, p)


def _said(s: model.Sura, verse: str, reading: str) -> List[Dict[str, Any]]:
    """What the wording itself states or asks: the data file's `wording`, else its utterances."""
    d = store.load_json(store.DATA / f"sura_{s.number:03d}.json")
    if d.get("wording"):
        return [{"force": Force(x["force"]), "words": x["words"], "tree": x["formula"]}
                for x in d["wording"] if x["verse"] == verse and reading in expand(x["readings"], d["readingGroups"])]
    return [{"force": u.force, "words": u.locus.partition("#")[2] or None, "tree": u.content}
            for u in s.utterances if u.locus.partition("#")[0] == verse and u.content and reading in u.readings]


def meaning(verse: str, reading: str = "asim.hafs") -> Dict[str, Any]:
    """The formulas of the wording, the commentators' formulas, and what is proved from them."""
    if reading not in READINGS:
        raise ValueError(f"unknown reading {reading!r}")
    n = int(verse.partition(":")[0])
    if n not in model.available():
        return {"status": "absent", "value": "?", "reason": "no meaning formula entered for this surah yet"}
    sig, _ = _kernel()
    s, res = _sura(n)
    ps = store.passages()
    claims = [c for c in s.claims if c.locus.partition("#")[0] == verse and reading in c.readings]
    ids = {c.id for c in claims}
    touched = {t["id"] for t, _, r in res if any(core & ids for core in r.cores)}
    out = {
        "status": "computed", "reading": reading,
        "wording": [{"force": FORCE[x["force"]], "words": x["words"], "formula": show(x["tree"], sig)}
                    for x in _said(s, verse, reading)],
        "commentary": [{"id": c.id, "formula": show(c.formula, sig), "basis": c.basis.value,
                        "mark": BASIS[c.basis], "means": c.meaning, "source": c.source,
                        "work": f"{ps[c.passage]['author']}, {ps[c.passage]['work']}" if c.passage else None,
                        "quotation": c.quotation} for c in claims],
        "proved": [{"formula": show(t["formula"], sig), "means": t["meaning"], "reading": x["reading"],
                    "sources": x["sources"], "verdict": r.verdict.value, "mark": VERDICT[r.verdict],
                    "from": [sorted(core) for core in r.cores if core & ids]}
                   for t, x, r in res if any(core & ids for core in r.cores)],
        "open": [{"formula": show(t["formula"], sig), "means": t["meaning"], "reading": x["reading"],
                  "sources": x["sources"]}
                 for t, x, r in res if r.verdict is Verdict.OPEN and t["id"] in touched],
        "note": "written from the wording and the named commentaries, then proved; not learned, not tafsīr",
    }
    if not (out["wording"] or claims):
        return {"status": "absent", "value": "?", "reason": "no meaning formula entered for this verse"}
    review = store.load_json(store.DATA / f"sura_{n:03d}.json").get("review")
    if review:
        out["review"] = review
    return out


def prove(formula: Any, sources: Iterable[str], reading: str = "asim.hafs") -> Result:
    """Prove over all suras entered, together. Raises Inconsistent, naming the claims, when the
    chosen sources contradict each other. Claims are named `sura.id`."""
    sig, p = _kernel()
    if reading not in READINGS:
        raise ValueError(f"unknown reading {reading!r}")
    check(formula, sig)
    sources = list(sources)
    known = {c.source for n in model.available() for c in _sura(n)[0].claims if c.source}
    if set(sources) - known:
        raise ValueError(f"unknown sources {sorted(set(sources) - known)}; known: {sorted(known)}")
    joint = {f"{n}.{k}": f for n in model.available()
             for k, f in theory(_sura(n)[0].claims, reading, sources).items()}
    return p.prove(joint, formula)
