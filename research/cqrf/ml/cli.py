"""quran-model: the proof model on the command line. It works offline and learns nothing.

    quran-model page [OUT.html]
    quran-model info
    quran-model verse 112:1 [--reading asim.hafs] [--json]
    quran-model translate 2:255 [--all] [--json]
    quran-model layers 112:1 [--all]
    quran-model fatiha [--math] [--reading nafi.warsh]
    quran-model auto 112:1 [--json]          # autonomous QuranML: all stages + refusal + receipt
    quran-model prove "A u:B. un(u) -> u = b1" --sources saadi
    quran-model symbols [TEXT]
    quran-model selftest
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from typing import List, Optional

from research.cqrf.ml import one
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


def _record(verse_key: str):
    try:
        return one.record(verse_key)
    except KeyError:
        print(f"{verse_key}: no such verse")
        return None


def _print_layers(fields, everything: bool) -> None:
    count = collections.Counter(f["status"] for f in fields)
    print("layers: " + "  ".join(f"{k}: {v}" for k, v in sorted(count.items())))
    for f in fields:
        if f["evidence"]:
            print(f"  {f['field']} — {f['status']}: {'; '.join(f['evidence'])}")
        elif everything:
            print(f"  {f['field']} — {f['status']}")


def show_layers(a: argparse.Namespace) -> int:
    """What is on file for a verse in each of the 57 layers. An entry says a named source takes
    up the verse on that subject, not that the verse has the property."""
    r = _record(a.verse)
    if r is None:
        return 1
    print(a.verse)
    _print_layers(r["fieldLayer"], a.all)
    return 0


def translate(a: argparse.Namespace) -> int:
    """The whole answer for one verse: formulas, all 57 layers, and what the trained part estimates."""
    r = _record(a.verse)
    if r is None:
        return 1
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    f = r["formalLayer"]
    print(f"{a.verse}\n{r['textUthmani']}")
    print(f"letters: l = {f['ell']}, a = {f['alpha']}, words = {f['wordCount']}")
    g = r["grammarFormula"]
    print(f"\ngrammar (function of each word, not meaning):\n  {g.get('formula') or '?'}")
    if g.get("unclassified"):
        print(f"  words with no term: {g['unclassified']}")
    m = r["formulas"]
    if m["status"] == "computed":
        print("\nformulas (written from the wording and the commentaries, then proved):")
        for x in [*m["wording"], *m["commentary"]]:
            print(f"  {x.get('force') or x.get('mark')} {x['formula']}" + (f"   [{x['source']}]" if "source" in x else ""))
    else:
        print("\nformulas: none written for this verse yet")
    print()
    _print_layers(r["fieldLayer"], a.all)
    g = r["meaningLayer"]
    print("\nestimates of the trained part (learned from this project's own unreviewed labels, not commentary;\n"
          "on held-out verses about 1 estimate in 4 matched a topic label, and 1 in 5 a concept label):")
    if g["abstained"]:
        print("  none above the threshold")
    for x in [*g["domainProfile"], *g["conceptProfile"]]:
        print(f"  {x.get('domain') or x.get('concept')}: {x['probability']}")
    print("\n" + WARNING)
    return 0


def fatiha(a: argparse.Namespace) -> int:
    """al-Fātiḥa's own model: formulas, sound, pauses, links between verses, and its checks."""
    from research.cqrf.ml import fatiha_master
    return fatiha_master.main(["--reading", a.reading] + (["--math"] if a.math else []))


def auto(a: argparse.Namespace) -> int:
    """Autonomous QuranML: one call returns the whole answer, with refusals and a receipt."""
    from research.cqrf.ml import autonomous
    try:
        out = autonomous.run(a.verse)
    except KeyError:
        print(f"{a.verse}: no such verse")
        return 1
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    aut = out["autonomy"]
    f = out.get("formalLayer") or {}
    print(f"{a.verse}  reading {aut['reading']}")
    print(f"formal : ell={f.get('ell')} alpha={f.get('alpha')} words={f.get('wordCount')}")
    print(f"grammar: {(out.get('grammarFormula') or {}).get('formula') or '?'}")
    fm = out.get("formulas") or {}
    if fm.get("status") == "computed":
        print(f"formulas: {aut['formulaCounts']['wording']} wording, "
              f"{aut['formulaCounts']['commentary']} commentary")
    else:
        print("formulas: none entered for this verse (refused)")
    ls = aut["layersSummary"]
    print("layers : " + "  ".join(f"{k}={v}" for k, v in ls["statusCounts"].items())
          + f"  (fields {ls['fieldCount']})")
    print(f"ml     : abstained={aut['mlTop']['abstained']}  "
          f"top domains={', '.join(aut['mlTop']['domains'])}")
    print(f"autonomy: stages {sum(aut['stages'].values())}/{len(aut['stages'])}  "
          f"refusals {len(aut['refusals'])}  guardrails={'ok' if aut['guardrailsOk'] else 'VIOLATION'}")
    print(f"receipt: {aut['receipt']['digest']}")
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


def page(a: argparse.Namespace) -> int:
    """al-Fatiha as one page in symbols only, for a reader who knows mathematics."""
    built = store.RECORDS / "fatiha_master.html"
    if not built.is_file():                              # in the repository
        built = store.RECORDS.parents[2] / "docs" / "fatiha_master.html"
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(built.read_text(encoding="utf-8"))
        print(a.out)
    else:
        print(built)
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
    from research.cqrf.ml import fatiha_master
    failed = [k for k, ok in fatiha_master.verify(fatiha_master.build()).items() if not ok]
    bad += [f"al-Fatiha: {k}" for k in failed]
    print(f"al-Fatiha checks: {'ok' if not failed else 'failed'}")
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
    t = sub.add_parser("translate")
    t.add_argument("verse")
    t.add_argument("--all", action="store_true", help="also list the layers with nothing on file")
    t.add_argument("--json", action="store_true")
    t.set_defaults(run=translate)
    fa = sub.add_parser("fatiha")
    fa.add_argument("--reading", default="asim.hafs", choices=["asim.hafs", "nafi.warsh"])
    fa.add_argument("--math", action="store_true", help="symbols only")
    fa.set_defaults(run=fatiha)
    au = sub.add_parser("auto", help="autonomous QuranML: one call, all stages, refusals and a receipt")
    au.add_argument("verse")
    au.add_argument("--json", action="store_true")
    au.set_defaults(run=auto)
    ly = sub.add_parser("layers")
    ly.add_argument("verse")
    ly.add_argument("--all", action="store_true", help="also list the layers with nothing on file")
    ly.set_defaults(run=show_layers)
    q = sub.add_parser("prove")
    q.add_argument("formula")
    q.add_argument("--sources", default="saadi")
    q.add_argument("--reading", default="asim.hafs", choices=list(READINGS))
    q.set_defaults(run=prove)
    s = sub.add_parser("symbols")
    s.add_argument("text", nargs="?", default="")
    s.set_defaults(run=symbols)
    pg = sub.add_parser("page")
    pg.add_argument("out", nargs="?", help="save a copy here")
    pg.set_defaults(run=page)
    sub.add_parser("selftest").set_defaults(run=selftest)
    a = ap.parse_args(argv)
    try:
        return a.run(a)
    except (QMathError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
