"""quran-model: the proof model on the command line. It works offline and learns nothing.

    quran-model info
    quran-model verse 112:1 [--reading asim.hafs] [--json]
    quran-model prove "A u:B. un(u) -> u = b1" --sources saadi
    quran-model symbols [TEXT]
    quran-model selftest
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from research.cqrf.qmath import audit, model, store, verse
from research.cqrf.qmath.errors import QMathError
from research.cqrf.qmath.formula import check
from research.cqrf.qmath.kernel import Inconsistent, Prover, theory
from research.cqrf.qmath.text import READINGS

WARNING = ("Formulas were written by a machine from the named commentaries. Every quotation is checked word for "
           "word and every listed theorem is proved, but no person has reviewed whether a formula says what "
           "its commentator meant. This is not tafsir and issues no ruling.")


def _claims():
    sig = model.signature()
    return sig, [(n, model.load(n, sig)) for n in model.available()]


def info(_: argparse.Namespace) -> int:
    _, suras = _claims()
    sources = sorted({c.source for _, s in suras for c in s.claims if c.source})
    print(f"suras encoded : {', '.join(str(n) for n, _ in suras)}")
    print(f"claims        : {sum(len(s.claims) for _, s in suras)}")
    print(f"theorems      : {sum(len(s.theorems) for _, s in suras)}")
    print(f"sources       : {', '.join(sources)}")
    print(WARNING)
    return 0


def show_verse(a: argparse.Namespace) -> int:
    out = verse.meaning(a.verse, a.reading)
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    if out["status"] != "computed":
        print(f"{a.verse}: not encoded ({out['reason']})")
        return 1
    n = int(a.verse.partition(":")[0])
    plain = {r["id"].split(".", 1)[1]: r["plain"]
             for r in audit.review_rows(n, model.signature())} if a.plain else {}
    print(f"{a.verse}  reading {a.reading}")
    for w in out["wording"]:
        print(f"  {w['force']} {w['formula']}")
    for c in out["commentary"]:
        print(f"\n  [{c['id']}] {c['source']}  {c['formula']}")
        print(f"      means: {plain.get(c['id'], c['means'])}")
        print(f"      from : {c['quotation']}")
    for title, rows in (("proved and checked", out["proved"]), ("left open", out["open"])):
        if rows:
            print(f"\n  {title}:")
            for r in rows:
                print(f"    {r.get('mark', '')} {r['formula']}  [{', '.join(r['sources'])}]  {r['means']}")
    print("\n" + WARNING)
    return 0


def prove(a: argparse.Namespace) -> int:
    from research.cqrf.tools.draft_to_sura import parse
    formula = parse(a.formula)
    sig, suras = _claims()
    check(formula, sig)
    sources = [s for s in a.sources.split(",") if s]
    known = {c.source for _, s in suras for c in s.claims if c.source}
    if set(sources) - known:
        print(f"unknown sources {sorted(set(sources) - known)}; known: {sorted(known)}")
        return 2
    joint = {f"{n}.{k}": f for n, s in suras for k, f in theory(s.claims, a.reading, sources).items()}
    try:
        r = Prover(sig).prove(joint, formula)
    except Inconsistent as e:
        by_id = {f"{n}.{c.id}": c for n, s in suras for c in s.claims}
        print("The chosen sources disagree, so they cannot be held together:")
        for c in (by_id[k] for k in str(e).split(", ") if k in by_id):
            print(f"  {c.source} at {c.locus}: {c.quotation}")
        print("Choose one of them to prove from it alone.")
        return 1
    print(f"verdict: {r.verdict.value}   (sources: {', '.join(sources)})")
    print("checked: by the Z3 solver only; this answer has not been checked by Lean")
    for core in r.cores:
        print(f"from   : {', '.join(sorted(core))}")
    return 0


def symbols(a: argparse.Namespace) -> int:
    sig = store.load_json(store.DATA / "signature.json")
    for part in ("consts", "preds"):
        for name, v in sig[part].items():
            line = f"{name:10} {v.get('glyph', ''):6} {v.get('means', '')}"
            if a.text.lower() in line.lower():
                print(line)
    return 0


def selftest(_: argparse.Namespace) -> int:
    """Load every sura (each quotation is checked word for word) and prove every theorem again."""
    sig = model.signature()
    p = Prover(sig)
    bad = []
    for n in model.available():
        s = model.load(n, sig)
        for t, c, r in model.results(s, p):
            want = c.get("expect")
            if want and r.verdict.value != want:
                bad.append(f"{n}.{t['id']} {c['sources']}: expected {want}, got {r.verdict.value}")
        print(f"sura {n:3}  {len(s.claims):4} claims  {len(s.theorems):2} theorems  ok" if not bad else f"sura {n:3}  checked",
              flush=True)
    for b in bad:
        print("FAIL", b)
    print("self-test passed" if not bad else f"self-test FAILED: {len(bad)}")
    return 1 if bad else 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="quran-model", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("info").set_defaults(run=info)
    v = sub.add_parser("verse")
    v.add_argument("verse")
    v.add_argument("--reading", default="asim.hafs", choices=list(READINGS))
    v.add_argument("--json", action="store_true")
    v.add_argument("--plain", action="store_true", help="spell each formula out in words")
    v.set_defaults(run=show_verse)
    q = sub.add_parser("prove")
    q.add_argument("formula")
    q.add_argument("--sources", default="saadi")
    q.add_argument("--reading", default="asim.hafs", choices=list(READINGS))
    q.set_defaults(run=prove)
    s = sub.add_parser("symbols")
    s.add_argument("text", nargs="?", default="")
    s.set_defaults(run=symbols)
    sub.add_parser("selftest").set_defaults(run=selftest)
    a = ap.parse_args(argv)
    try:
        return a.run(a)
    except (QMathError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
