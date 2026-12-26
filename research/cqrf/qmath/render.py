"""The two outputs: symbols only, and the table that says what the symbols stand for."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

from . import layers, store
from .formula import Signature, show
from .kernel import Prover, Verdict, theory
from .model import Sura, graph, idle, omega
from .records import Basis, Force, Status
from .text import READINGS

STATUS = {Status.ATTESTED: "●", Status.SOURCE_SILENT: "○", Status.UNMODELED: "·",
          Status.STRUCTURAL: "□", Status.BASE: "△", Status.NOT_REPRESENTABLE: "⊘"}
FORCE = {Force.ASSERT: "⊦", Force.REQUEST: "⇡", Force.COMMAND: "⇣", Force.PROHIBIT: "⇣¬",
         Force.ASK: "⁇", Force.SWEAR: "⋆", Force.CALL: "⊳"}
VERDICT = {Verdict.PROVED: "⊢", Verdict.REFUTED: "⊢¬", Verdict.OPEN: "⊬,⊬¬", Verdict.UNKNOWN: "⋯"}
BASIS = {Basis.QUOTED: "″", Basis.INFERRED: "′", Basis.ASSUMPTION: "∗"}
_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def sub(n: int) -> str:
    return str(n).translate(_SUB)


class Names:
    """Stable symbols for sources, readings and claims across all suras."""

    def __init__(self, suras: List[Sura]):
        self.sources: Dict[str, str] = {}
        self.claims: Dict[Tuple[int, str], str] = {}
        for s in suras:
            for c in s.claims:
                self.claims[(s.number, c.id)] = f"α{sub(len(self.claims) + 1)}"
                if c.source and c.source not in self.sources:
                    self.sources[c.source] = f"σ{sub(len(self.sources) + 1)}"
        self.readings = {r: f"r{sub(i)}" for i, r in enumerate(READINGS, 1)}

    def rs(self, readings: Any) -> str:
        if len(readings) == len(READINGS):
            return "ℝ"
        return "{" + ",".join(self.readings[r] for r in READINGS if r in readings) + "}"


def _loc(l: str) -> str:
    v, _, w = l.partition("#")
    return "(" + v.replace(":", ",") + ("|" + w.replace("-", "…") if w else "") + ")"


def symbols_only(suras: List[Tuple[Sura, list]], sig: Signature, p: Prover) -> str:
    n = Names([s for s, _ in suras])
    o: List[str] = [f"|Λ| = {len(layers.LAYERS)}", f"|ℝ| = {len(READINGS)}", ""]
    for s, res in suras:
        cid = lambda k: n.claims[(s.number, k)]
        o += ["═" * 24, f"({s.number})", "═" * 24, ""]
        r0 = "asim.hafs"
        o.append("|T| : " + ", ".join(f"{n.readings[r]} ↦ {len(s.text.letters(r))}" for r in READINGS))
        for v in s.variants:
            a, b = s.text.span(r0, v["word"])
            other = next(r for r in READINGS if s.text.subs.get(r, {}).get(v["word"]))
            c, d = s.text.align(r0, other, (a, b))
            o.append(f"{_loc(v['word'])} : {n.readings[r0]}[{a},{b}) ↔ {n.readings[other]}[{c},{d})"
                     f"  {'≢' if v['kind'] == 'lexical' else '≈'}")
        o.append("")
        for u in s.utterances:
            body = show(u.content, sig) if u.content else "·"
            o.append(f"{FORCE[u.force]} {_loc(u.locus)} {n.rs(u.readings)} {BASIS[u.basis]} : {body}")
        o.append("")
        for c in s.claims:
            src = n.sources[c.source] if c.source else "∅"
            o.append(f"{cid(c.id)}{BASIS[c.basis]} {_loc(c.locus)} {n.rs(c.readings)} {src} : "
                     f"{show(c.formula, sig)}")
        o.append("")
        for i, (t, c, r) in enumerate(res, 1):
            S = "{" + ",".join(n.sources[x] for x in c["sources"] if x in n.sources) + "}" if c["sources"] else "∅"
            cores = " | ".join("{" + ",".join(cid(k) for k in sorted(core)) + "}" for core in r.cores)
            mark = "⁼" if r.cores and len(r.cores[0]) == 1 else ""
            o.append(f"τ{sub(i)}{mark} : Θ({n.readings[c['reading']]},{S}) {VERDICT[r.verdict]} "
                     f"{show(t['formula'], sig)}" + (f"  ⟸ {cores}" if r.cores else ""))
        o += ["", "⊙ = {" + ",".join(cid(k) for k in idle(s, res)) + "}", ""]
        for x in s.contexts:
            th = theory(s.claims, x["reading"], x["sources"])
            orb = p.orbits(th)
            S = "{" + ",".join(n.sources[y] for y in x["sources"]) + "}"
            o.append(f"Aut Θ({n.readings[x['reading']]},{S}) ⊇ " + (" , ".join(
                "{" + "≀".join(sig.glyphs[y] for y in g) + "}" for g in orb) or "{1}"))
        o.append("")
        for d in s.disputes:
            G = graph(s, d)
            st = lambda e: "{" + ",".join(cid(k) for k in sorted(e)) + "}"
            o.append(f"{_loc(d['locus'])} : " + ", ".join(
                f"{cid(a.source)} {'⇏' if a.status == 'unmodeled' else '⇒'} ¬{cid(a.target)}" for a in G.attacks))
            o.append(f"    ⋂ = {st(G.grounded())}   max = {' , '.join(st(e) for e in G.preferred())}")
        o.append("")
        verses = list(dict.fromkeys(c.locus for c in s.cells))
        by = {(c.locus, c.layer): c for c in s.cells}
        o.append("Λ×" + " ".join(v.split(":")[1] for v in verses))
        for l in layers.LAYERS:
            o.append(f"λ{sub(int(l.id[1:]))}\t" + " ".join(STATUS[by[(v, l.id)].status] for v in verses))
        o += ["", "Ω = {" + ",".join(f"λ{sub(int(k[1:]))}" for k in omega(s)) + ",…}", ""]
    o += ["═" * 24, "𝔐 ⊨ Θ ∧ 𝔐 ≅ 𝔐′ ⇒ 𝔐′ ⊨ Θ", "Ω ≠ ∅"]
    text = "\n".join(o) + "\n"
    bad = re.findall(r"[A-Za-z]{2,}|[\u0600-\u06FF]+", text.replace("Aut", "").replace("max", ""))
    if bad:
        raise ValueError(f"words in the symbol-only output: {sorted(set(bad))[:5]}")
    return text


def table(suras: List[Tuple[Sura, list]], sig: Signature) -> str:
    n = Names([s for s, _ in suras])
    raw = store.load_json(store.DATA / "signature.json")
    ps = store.passages()
    o = ["# Symbol table", "",
         "What the symbols in `SYMBOLS.txt` stand for. Mathematics fixes the relations between the",
         "symbols, not what they refer to; that information is only in this table.", "",
         "This is an auxiliary index. It is not tafsīr, gives no ruling, and prefers no opinion.",
         "It is not complete and cannot be (18:109).", "", "## Marks", "", "| Mark | Meaning |", "|---|---|"]
    o += [f"| {g} | {k.value} |" for m in (STATUS, FORCE, VERDICT, BASIS) for k, g in m.items()]
    o += ["| ⁼ | follows from one claim alone (immediate) |", "| ⊙ | claims used by no theorem |",
          "| Θ(r,S) | the claims of sources S under reading r, with the modelling assumptions |",
          "| ⟸ | every minimal set of claims that proves it |",
          "| x≀y | formally indistinguishable: swapping them changes nothing. Found by testing swaps and pairs of swaps, so there may be more |",
          "| ⇏ | an attack recorded but not applied: no cited school is on file as admitting its rule |",
          "| ⋂, max | what every position shares; the maximal defensible positions |",
          "| ≢, ≈ | a difference of word; a difference of pronunciation |",
          "| Ω | layers left unmodelled or not representable |", "",
          "`attested` means that a named source discusses the verse under that layer. The three branches of",
          "balāgha share one source, so their marks are not independent.", "",
          "## Terms", "", "| Symbol | Meaning |", "|---|---|"]
    o += [f"| {v['glyph']} | {v['means']} |" for part in ("consts", "preds") for v in raw[part].values()]
    o += ["", "## Grammar", "", "`𝑔(i)` says what word `i` of the verse does in its sentence, from its iʿrāb.",
          f"`√k(i)`: {raw['roots']['means'].partition(': ')[2]} ({raw['roots']['source']}; list in `signature.json`).",
          "", "| Symbol | Meaning |", "|---|---|"]
    o += [f"| {v['glyph']} | {v['means']} |" for v in raw["grammar"].values()]
    o += ["", "## Readings", "", "| Symbol | Reader.transmitter |", "|---|---|"]
    o += [f"| {g} | {r} |" for r, g in n.readings.items()]
    o += ["", "## Sources", "", "| Symbol | Source |", "|---|---|"]
    o += [f"| {g} | `{k}` |" for k, g in n.sources.items()]
    for s, res in suras:
        o += ["", f"## Sura {s.number}: claims", "", "| Symbol | Id | Meaning | Basis | Quotation | Where |",
              "|---|---|---|---|---|---|"]
        for c in s.claims:
            url = f"{ps[c.passage]['work']}, `{c.passage}`" if c.passage else ""
            o.append(f"| {n.claims[(s.number, c.id)]} | {c.id} | {c.meaning} | {c.basis.value} | "
                     f"{c.quotation or ''} | {url} |")
        o += ["", f"## Sura {s.number}: theorems", "", "| Symbol | Id | Meaning | Reading | Sources | Verdict |",
              "|---|---|---|---|---|---|"]
        for i, (t, c, r) in enumerate(res, 1):
            o.append(f"| τ{sub(i)} | {t['id']} | {t['meaning']} | {c['reading']} | "
                     f"{', '.join(c['sources']) or 'none'} | {r.verdict.value} |")
        o += ["", f"Records barred as contradicted: {len(s.barred)}"
              + "".join(f"; `{b['recordId']}`" for b in s.barred) + ".",
              f"Records shown as unverified (number only): {len(s.unverified)}.",
              "School positions: none recorded, because none has a cited passage yet."]
        o += [f"Gap: {g}" for g in s.gaps]
    o += ["", "## Layers", "", "| Symbol | Layer | Type |", "|---|---|---|"]
    o += [f"| λ{sub(int(l.id[1:]))} | {l.name} | {l.kind} |" for l in layers.LAYERS]
    return "\n".join(o) + "\n"
