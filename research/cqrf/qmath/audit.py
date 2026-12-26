"""Checks for machine-written suras (those whose data file carries `review`).

A quotation that matches and a theory that is consistent are weak evidence on their own, so a
machine-written sura must also pass these, or the build refuses it:

  A1  no claim is a tautology (true whatever the symbols mean);
  A2  no claim follows from the other claims of the same source in the same sura;
  A3  every theorem is proved, from a non-empty core, and at least one theorem of the sura
      needs two or more claims together;
  A4  the claims of each source, over every sura entered, can all hold at once (Z3 must answer
      sat: unknown is a failure, not a pass).

`plain` reads a formula back through the signature's `means`, for a person comparing it with
the quotation. It never enters the symbols-only output.
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping

from . import model, store
from .formula import Signature, show
from .kernel import Prover, Verdict, theory


def machine_written() -> List[int]:
    return [n for n in model.available()
            if store.load_json(store.DATA / f"sura_{n:03d}.json").get("review")]


def audit(n: int, sig: Signature, p: Prover) -> Dict[str, Any]:
    s = model.load(n, sig)
    problems: List[str] = []
    for c in s.claims:
        if p.sat([["~", c.formula]]) is False:
            problems.append(f"A1 {n}.{c.id} is a tautology")
        for r in sorted(c.readings):
            others = {k: f for k, f in theory(s.claims, r, [c.source]).items() if k != c.id}
            if others and p.entails(others, c.formula):
                problems.append(f"A2 {n}.{c.id} follows from {sorted(others)} ({r})")
            break
    res = model.results(s, p)
    joint = False
    for t, ctx, r in res:
        if r.verdict is not Verdict.PROVED:
            problems.append(f"A3 {n}.{t['id']} is {r.verdict.value} under {ctx['sources']}")
        elif not r.cores or any(not core for core in r.cores):
            problems.append(f"A3 {n}.{t['id']} holds without any claim")
        elif any(len(core) >= 2 for core in r.cores):
            joint = True
    if not joint:
        problems.append(f"A3 sura {n}: no theorem needs two claims together")
    return {"sura": n, "claims": len(s.claims), "theorems": len(s.theorems),
            "idle": model.idle(s, res), "problems": problems}


def source_consistency(sig: Signature, p: Prover) -> Dict[str, Any]:
    """A4 over every sura entered: for each source, can all its claims hold together?"""
    by_source: Dict[str, List[Any]] = {}
    for n in model.available():
        for c in model.load(n, sig).claims:
            if c.source:
                by_source.setdefault(c.source, []).append(c.formula)
    return {src: p.sat(fs) for src, fs in sorted(by_source.items())}


def plain(f: Any, means: Mapping[str, str]) -> str:
    op, args = f[0], f[1:]
    m = lambda t: f"[{means[t]}]" if t in means else t
    if op in ("all", "ex"):
        q = "for every" if op == "all" else "there is"
        return f"{q} {', '.join(n for n, _ in args[0])}: {plain(args[1], means)}"
    if op in ("->", "<->", "&", "|"):
        word = {"->": " then ", "<->": " exactly when ", "&": " and ", "|": " or "}[op]
        inner = word.join(plain(a, means) for a in args)
        return f"(if {inner})" if op == "->" else f"({inner})"
    if op == "~":
        return f"not {plain(args[0], means)}"
    if op in ("=", "!="):
        return f"{m(args[0])} {'is' if op == '=' else 'is not'} {m(args[1])}"
    return f"{m(op)}({', '.join(m(a) for a in args)})"


def review_rows(n: int, sig: Signature) -> List[Dict[str, str]]:
    raw = store.load_json(store.DATA / "signature.json")
    means = {k: v["means"] for part in ("consts", "preds") for k, v in raw[part].items()}
    d = store.load_json(store.DATA / f"sura_{n:03d}.json")
    return [{"id": f"{n}.{c['id']}", "verse": c["locus"], "passage": c["passage"],
             "quotation": c["quotation"], "formula": show(c["formula"], sig),
             "plain": plain(c["formula"], means), "meaning": c["meaning"]} for c in d["claims"]]
