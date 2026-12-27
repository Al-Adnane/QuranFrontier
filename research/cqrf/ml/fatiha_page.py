"""The al-Fātiḥa model as one page with no word of any human language.

    python -m research.cqrf.ml.fatiha_page          # writes docs/fatiha_master.html

The page teaches its own signs by example, then shows the model. Every example's truth value is
computed here, and every picture is drawn from WORLD, a small finite example in which all the
formulas are evaluated. WORLD is one of many worlds that fit; it is not a claim about the text.
What formulas cannot convey, the reference of each symbol, is listed on the page as unknown.
"""
from __future__ import annotations

import json
import re
from html import escape
from itertools import product
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from research.cqrf.ml import one
from research.cqrf.qmath import model as qmodel, store, verse as qverse
from research.cqrf.qmath.formula import show
from research.cqrf.qmath.kernel import theory

from . import fatiha_master
from .fatiha_master import READINGS, Syllable

OUT = Path(__file__).resolve().parents[3] / "docs" / "fatiha_master.html"
T, F = "⊤", "⊥"
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
SORT = {"B": "𝔹", "D": "𝔻", "P": "ℙ", "M": "𝕄", "O": "𝕆"}

DOMAIN = {"B": ["b1", "b2", "b3", "b4", "b5"], "D": ["d1"], "P": ["p1"], "M": ["m1"], "O": ["o1", "o2", "truth"]}
_REST = DOMAIN["B"][1:]
WORLD: Dict[str, set] = {
    "eta": {("b2", "b1")}, "e1": {("b1",)}, "e2": {("b1",)}, "chi": {("b1",)},
    "xi": {(u,) for u in _REST},
    **{r: {("b1", u) for u in _REST} for r in ("rho1", "rho2", "rho3", "rho4")},
    "mu1": {("b1", u) for u in DOMAIN["B"]}, "mu2": {("b1", "b3")}, "beta": {("b3",)},
    "Xi": {("b1", "d1")}, "Sg": {("b1", "d1")},
    "ze": {("b2",)}, "om1": {("m1", "b2", "b1")}, "om2": {("m1", "b2", "b1")},
    "Pi": {("p1",)}, "ga": {("b1", "b2", "p1")}, "pi": {("b3", "p1")}, "de": {("b1", "b3")},
    "al": {("b1", u, "d1") for u in _REST}, "si": {(u,) for u in _REST}, "th1": {("b4",)}, "th2": {("b5",)}, "ka1": {("b3",), ("b4",)}, "ka2": {("b3",)},
    # the basic symbols: the defined ones above must come out of these (check_world)
    "does": {(u, "o1") for u in DOMAIN["B"]}, "gives": {("b1", "o2", u) for u in _REST}, "good": {("o2",)},
    "for": {("o2", "o1")}, "on_day": {("o2", "d1")}, "knows": {("b3", "truth"), ("b4", "truth")},
    "keeps": {("b3", "truth")}, "anger": {("b1", "b4")},
}


def holds(f: Any, world: Dict[str, set] = WORLD, env: Optional[Dict[str, str]] = None) -> bool:
    """Evaluate a formula in a finite world."""
    env = env or {}
    op, args = f[0], f[1:]
    ev = lambda g: holds(g, world, env)
    if op in ("all", "ex"):
        names = [n for n, _ in args[0]]
        rows = (holds(args[1], world, {**env, **dict(zip(names, vals))})
                for vals in product(*(DOMAIN[s] for _, s in args[0])))
        return all(rows) if op == "all" else any(rows)
    if op == "&":
        return all(map(ev, args))
    if op == "|":
        return any(map(ev, args))
    if op == "~":
        return not ev(args[0])
    if op == "->":
        return not ev(args[0]) or ev(args[1])
    if op == "<->":
        return ev(args[0]) == ev(args[1])
    vals = tuple(env.get(a, a) for a in args)
    if op == "=":
        return vals[0] == vals[1]
    if op == "!=":
        return vals[0] != vals[1]
    return vals in world[op]


# -- small pieces of the page ------------------------------------------------

_GLYPH = re.compile(r"[𝔊𝔄ℨ𝔎𝔖𝔇𝔉ℑ𝔥]|[bdpmΔ][₀-₉]|[αεθκρωμβγδζηξπχτισΞΣΠ][₀-₉]?")


def sym(text: str) -> str:
    """Escape a formula and mark each named symbol, so that equal symbols can light up together."""
    def mark(m: "re.Match[str]") -> str:
        g = m.group()
        return f'<b class="{"c" if g[0] in "bdpm𝔥" else "p"}" data-g="{g}">{g}</b>'
    return _GLYPH.sub(mark, escape(text, quote=False))


def val(b: bool) -> str:
    return f'<i class="{"t" if b else "f"}">{T if b else F}</i>'


def line(text: str, b: Optional[bool] = None) -> str:
    return f'<p class="m"><span>{sym(text)}</span>{"" if b is None else val(b)}</p>'


def dots(n: int) -> str:
    if n == 0:
        return '<span class="d"></span>'
    tens = "".join('<span class="ten">' + "<u></u>" * 10 + "</span>" for _ in range(n // 10))
    return f'<span class="d">{tens}{"<u></u>" * (n % 10)}</span>'


def card(body: str, cls: str = "") -> str:
    return f'<div class="card {cls}">{body}</div>'


# -- the primer --------------------------------------------------------------

def facts() -> List[List[Tuple[str, bool]]]:
    """Worked examples. The truth value is computed, never typed in."""
    n, b = [1, 2, 3], [True, False]
    g = lambda x: T if x else F
    return [
        [("1 = 1", 1 == 1), ("1 = 2", 1 == 2), ("3 = 3", 3 == 3), ("3 = 2", 3 == 2)],
        [("1 ≠ 2", 1 != 2), ("2 ≠ 2", 2 != 2), ("1 < 2", 1 < 2), ("3 < 2", 3 < 2)],
        [("1 + 2 = 3", 1 + 2 == 3), ("2 + 2 = 4", 2 + 2 == 4), ("2 + 2 = 3", 2 + 2 == 3)],
        [(f"¬{g(x)}", not x) for x in b] + [("¬(1 = 2)", not 1 == 2), ("¬(2 = 2)", not 2 == 2)],
        [(f"{g(x)} ∧ {g(y)}", x and y) for x in b for y in b],
        [(f"{g(x)} ∨ {g(y)}", x or y) for x in b for y in b],
        [(f"{g(x)} → {g(y)}", (not x) or y) for x in b for y in b],
        [(f"{g(x)} ↔ {g(y)}", x == y) for x in b for y in b],
        [("1 ∈ {1,2,3}", 1 in n), ("3 ∈ {1,2,3}", 3 in n), ("4 ∈ {1,2,3}", 4 in n)],
        [("∀u∈{1,2,3}: u < 4", all(u < 4 for u in n)), ("∀u∈{1,2,3}: u < 3", all(u < 3 for u in n)),
         ("∀u∈{1,2,3}: u = u", all(u == u for u in n))],
        [("∃u∈{1,2,3}: u = 2", any(u == 2 for u in n)), ("∃u∈{1,2,3}: u = 4", any(u == 4 for u in n)),
         ("∃u∈{1,2,3}: u < 2", any(u < 2 for u in n))],
        [("{1,2} ∪ {2,3} = {1,2,3}", {1, 2} | {2, 3} == {1, 2, 3}), ("{1,2} ∩ {2,3} = {2}", {1, 2} & {2, 3} == {2}),
         ("{1,2} ∖ {2,3} = {1}", {1, 2} - {2, 3} == {1}), ("{1,2} ∩ {2,3} = {3}", {1, 2} & {2, 3} == {3}),
         ("|{1,2,3}| = 3", len({1, 2, 3}) == 3), ("|∅| = 0", len(set()) == 0)],
        [("2 × 3 = 6", 2 * 3 == 6), ("6/2 = 3", 6 / 2 == 3), ("6/3 = 3", 6 / 3 == 3), ("1/2 + 1/2 = 1", 1 / 2 + 1 / 2 == 1)],
        [("1/10 = 0.1", 1 / 10 == 0.1), ("1/100 = 0.01", 1 / 100 == 0.01), ("1/2 = 0.5", 1 / 2 == 0.5),
         ("1/4 = 0.25", 1 / 4 == 0.25), ("1/2 = 0.2", 1 / 2 == 0.2), ("10 × 10 = 100", 10 * 10 == 100)],
        [("∃!u∈{1,2,3}: u = 2", sum(u == 2 for u in n) == 1), ("∃!u∈{1,2,3}: u < 3", sum(u < 3 for u in n) == 1)],
    ]


ARROWS = {(1, 2), (1, 3)}


def _arrow_facts() -> List[Tuple[str, bool]]:
    n = [1, 2, 3]
    return [(f"φ({x},{y})", (x, y) in ARROWS) for x, y in ((1, 2), (1, 3), (2, 1), (2, 3))] + [
        ("∀u∈{2,3}: φ(1,u)", all((1, u) in ARROWS for u in (2, 3))),
        ("∀u∈{1,2,3}: φ(1,u)", all((1, u) in ARROWS for u in n)),
        ("∃u∈{1,2,3}: φ(u,1)", any((u, 1) in ARROWS for u in n))]


def primer() -> str:
    count = "".join(f'<span class="n">{dots(n)}<b>{n}</b></span>' for n in [*range(13), 20, 21, 42])
    small = ('<svg viewBox="0 0 200 110" class="w"><defs>' + _HEAD + "</defs>"
             + _edge((100, 24), (40, 88), "φ") + _edge((100, 24), (160, 88), "φ")
             + "".join(_node(x, y, g) for x, y, g in ((100, 24, "1"), (40, 88, "2"), (160, 88, "3"))) + "</svg>")
    known = card(line("φ ∈ {⊤,⊥}") + line("? ∈ {⊤,⊥}") + line("Ω ∉ {⊤,⊥}"))
    force = card(line("⊦ φ  :  φ = ⊤") + line("⇡ φ  :  φ = ?  ⟶  φ = ⊤"))
    prove = card(line("{φ, φ → ψ}  ⊢  ψ") + line("{φ ∧ ψ}  ⊢  φ") + line("{φ → ψ}  ⊬  φ") + line("{φ ∨ ψ}  ⊬  φ"))
    return (f'<div class="count">{count}</div><div class="grid">'
            + "".join(card("".join(line(*x) for x in f)) for f in facts())
            + card(small + "".join(line(*x) for x in _arrow_facts()), "tall") + known + force + prove + "</div>")


def _set(x: frozenset) -> str:
    return "{" + ", ".join(_set(y) for y in sorted(x, key=len)) + "}" if x else "∅"


def _atom(x: float, spin: int) -> str:
    """Hydrogen: one heavy particle, one light one, and the way each spins."""
    arrow = lambda cx, up: f'<path class="e" d="M{cx} {62 if up else 38}V{39 if up else 61}" marker-end="url(#h)"/>'
    return (f'<circle cx="{x}" cy="50" r="34" class="orbit"/><circle cx="{x}" cy="50" r="7" class="full"/>'
            f'<circle cx="{x+34}" cy="50" r="3.5" class="full"/>{arrow(x-14, True)}{arrow(x+46, spin > 0)}')


def cut(x: float) -> str:
    """Eight decimals, cut and not rounded, because "…" follows."""
    return f"{int(x * 10 ** 8) / 10 ** 8:.8f}…"


def anchor(b: Dict[str, Any]) -> str:
    """Layers 0 and 1: hydrogen's own wave as the unit, the circle, e, numbers from the empty set, primes."""
    wave = "M250 50" + "".join(f"q12.5 {-24 if i % 2 else 24} 25 0" for i in range(6))
    hydrogen = (f'<svg viewBox="0 0 560 104" class="w wave"><defs>{_HEAD}</defs>{_atom(50, 1)}'
                f'<path class="e" d="M122 50H232" marker-end="url(#h)"/><path class="e" d="{wave}"/>'
                f'<path class="e" d="M250 88H300M250 82V94M300 82V94"/><text x="275" y="80">1</text>{_atom(470, -1)}</svg>')
    circle = ('<svg viewBox="0 0 120 96" class="w ring"><circle cx="60" cy="48" r="40"/><path class="e" d="M20 48H100"/>'
              '<text x="60" y="42">1</text></svg>') + line(f"◯ = {cut(b['physics']['pi'])}")
    growth = line("1 + 1/1 + 1/(1×2) + 1/(1×2×3) + … = " + cut(b['physics']['e']))
    sets = "".join(line(f"{i} = {_set(x)}") for i, x in enumerate(fatiha_master.numbers()[:4])) + line("x + 1 = x ∪ {x}")
    sums = "".join(map(line, ("x + 0 = x", "x + (y + 1) = (x + y) + 1", "x × 0 = 0", "x × (y + 1) = (x × y) + x")))
    prime = "".join(f'<span class="n">{dots(p)}<b>{p}</b></span>' for p in b["primes"])
    return (f'{card(hydrogen, "wide")}<div class="grid">{card(circle)}{card(growth + sums)}{card(sets)}</div>'
            f'<div class="count primes">{prime}</div>')


def protocol(b: Dict[str, Any]) -> str:
    """Layers 3 and 4: the protocol's own lines and what they prove."""
    name = lambda k: k[0] + k[1:].translate(SUB)
    rows = lambda n: "".join(
        f'<p class="m {"ask" if c["force"] == "⇡" else ""}"><em>{name(c["id"])}</em><span><i class="force">{c["force"]}</i> '
        f'{sym(c["formula"])}</span></p>' for c in b["claims"] if c["layer"] == n)
    proved = "".join(card("".join(f'<p class="m from"><span>{{{", ".join(map(name, k))}}}  ⊢</span></p>' for k in c["from"])
                          + f'<p class="m big"><span>{sym(c["formula"])}</span></p>') for c in b["conclusions"])
    return card(rows(3), "wide") + card(rows(4), "wide") + f'<div class="grid">{proved}</div>'


# -- pictures of the example world -------------------------------------------

_HEAD = ('<marker id="h" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" '
         'orient="auto-start-reverse"><path d="M0 0 8 4 0 8z"/></marker>')
AT = {"b1": (190, 38), "b2": (50, 180), "b3": (143, 180), "b4": (237, 180), "b5": (330, 180),
      "d1": (330, 60), "p1": (50, 60)}


def _node(x: float, y: float, g: str, on: bool = True, box: bool = False, marks: str = "") -> str:
    shape = (f'<rect x="{x-17}" y="{y-17}" width="34" height="34" rx="5"/>' if box
             else f'<circle cx="{x}" cy="{y}" r="18"/>')
    under = f'<text class="k" x="{x}" y="{y-24 if box else y+34}">{marks}</text>' if marks else ""
    return f'<g class="{"on" if on else "off"}" data-g="{g}">{shape}<text x="{x}" y="{y+5}">{g}</text></g>{under}'


def _edge(a: Tuple[float, float], b: Tuple[float, float], g: str, bend: float = 0, at: float = .5) -> str:
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = (dx * dx + dy * dy) ** .5
    ux, uy = dx / n, dy / n
    s, e = (a[0] + ux * 20, a[1] + uy * 20), (b[0] - ux * 21, b[1] - uy * 21)
    c = ((s[0] + e[0]) / 2 - uy * bend, (s[1] + e[1]) / 2 + ux * bend)
    lx, ly = ((1 - at) ** 2 * p + 2 * at * (1 - at) * q + at * at * r for p, q, r in zip(s, c, e))
    return (f'<path class="e" d="M{s[0]:.1f} {s[1]:.1f}Q{c[0]:.1f} {c[1]:.1f} {e[0]:.1f} {e[1]:.1f}" marker-end="url(#h)"/>'
            f'<text class="l" data-g="{g}" x="{lx:.1f}" y="{ly+5:.1f}">{g}</text>')


def _preds(f: Any) -> List[str]:
    if not isinstance(f, list) or not f:
        return []
    out = [f[0]] if isinstance(f[0], str) and f[0] in WORLD else []
    for x in f[1:]:
        out += _preds(x)
    return list(dict.fromkeys(out))


def picture(lines: List[Dict[str, Any]]) -> str:
    """Only the relations these formulas mention, as they stand in WORLD. What is asked for is dashed."""
    glyph = fatiha_master.signature().glyphs
    trees = [l["tree"] for l in lines]
    ask = {p for l in lines if l["force"] == "⇡" for p in _preds(l["tree"]) if p != "ze"}
    used = list(dict.fromkeys(p for t in trees for p in _preds(t)))
    marks: Dict[str, List[str]] = {}
    edges, seen, bends = [], set(), {}
    for p in used:
        for row in sorted(WORLD[p]):
            row = tuple(x for x in row if x != "m1")
            seen |= set(row)
            if len(row) == 1:
                marks.setdefault(row[0], []).append(glyph[p])
                continue
            for a, b in zip(row, row[1:]):
                k = bends[(a, b)] = bends.get((a, b), -1) + 1
                twin = sum((a, b) in {tuple(y for y in r if y != "m1") for r in WORLD[q]} for q in used) > 1
                drawn = _edge(AT[a], AT[b], glyph[p], (-26 if k else 26) if twin else 0)
                edges.append(drawn.replace('class="e"', 'class="e ask"') if p in ask else drawn)
    if ask:
        edges.append(_edge(AT["b2"], AT["b1"], "⇡", -34).replace('class="e"', 'class="e ask"'))
    nodes = "".join(_node(*AT[k], glyph[k], k in seen, k[0] != "b", " ".join(marks.get(k, []))) for k in AT)
    whose = f'<text class="who" x="14" y="18">{_number("saadi")}</text>'    # the premises WORLD satisfies
    return f'<svg viewBox="0 0 380 226" class="w"><defs>{_HEAD}</defs>{"".join(edges)}{nodes}{whose}</svg>'


# -- sound -------------------------------------------------------------------

RHYME = {"m": "▲", "n": "●"}


def bars(v: Dict[str, Any]) -> str:
    out = []
    for part, total in (("joined", "weightJoined"), ("paused", "weightPaused")):
        ws = [Syllable(s).weight for s in v["sound"][part]]
        out.append('<div class="bars">' + "".join(f'<u style="--h:{w}"></u>' for w in ws)
                   + (f'<s>{RHYME[v["sound"]["coda"]]}</s>' if part == "paused" else "")
                   + f'<b>{v["sound"][total]}</b></div>')
    words = len(v["text"].split())
    at = {p["afterWord"]: p["glyph"] for p in v["pauses"]}
    rests = "".join(f"<u></u><em>{at.get(i, '')}</em>" for i in range(1, words + 1))
    return f'<div class="sound">{"".join(out)}<div class="rest">{rests}</div></div>'


def _numbering(m: Dict[str, Any]) -> List[Tuple[str, List[str]]]:
    """Each verse key and the numbers the second counting gives its sound. No key is changed."""
    parts = [p["joined"] for p in m["endings"]["anamta"]]
    out, at = [], 0
    for v in m["verses"]:
        sura = v["verseKey"].split(":")[0]
        heard: List[str] = []
        take = next((n for n in range(1, len(parts) - at + 1)
                     if [x for p in parts[at:at + n] for x in p] == v["sound"]["joined"]), 0)
        for _ in range(take):
            at += 1
            heard.append(f"({sura},{at})")
        out.append((f"({v['verseKey'].replace(':', ',')})", heard))
    if at != len(parts):
        raise ValueError("the second counting does not fit the verses")
    return out


def countings(m: Dict[str, Any]) -> str:
    out = []
    first = len(m["endings"]["basmala"][0]["joined"])
    for i, k in enumerate(("basmala", "anamta"), 1):
        e = m["endings"][k]
        skip = f'<span class="void" style="flex:{first}"></span>' if k == "anamta" else ""
        out.append(f'<div class="cut"><b>|N{str(i).translate(SUB)}| = {len(e)}</b><div>{skip}' + "".join(
            f'<span style="flex:{len(x["joined"])}">{RHYME[x["coda"]]}</span>' for x in e) + "</div></div>")
    if m["reading"] == READINGS[1]:       # the Medinan readers hold the second counting, and Nāfiʿ is theirs
        out += [f'<p class="m"><em>N₂</em><span>{key} ↦ {", ".join(heard) or "∅"}</span></p>'
                for key, heard in _numbering(m)]
    return "".join(out) + line("N₁ ∨ N₂") + line("N₁ = ?") + line("N₂ = ?")


# -- the page ----------------------------------------------------------------

SOURCES = "①②③④⑤⑥⑦⑧"


def _grammar(key: str) -> str:
    """The function of each word, as the one model holds it."""
    return f'<p class="m gram"><span>{sym(one.record(key)["grammarFormula"]["formula"])}</span></p>'


def _number(source: Optional[str]) -> str:
    """The one number a source has everywhere on the page."""
    order = sorted({c.source for c in qmodel.load(1, qmodel.signature()).claims if c.source})
    return SOURCES[order.index(source)] if source in order else "?"


def _commentary(key: str, reading: str) -> str:
    """What the commentators say, each formula under its source's number."""
    rows = qverse.meaning(key, reading)["commentary"]
    return "".join(f'<p class="m from"><em>{_number(x["source"])}</em>'
                   f'<span>{x["mark"]} {sym(x["formula"])}</span></p>' for x in rows)


def _verse(v: Dict[str, Any], reading: str) -> str:
    key = v["verseKey"].replace(":", ",")
    rows = "".join(
        f'<p class="m big {"ask" if l["force"] == "⇡" else ""}"><em>{str(i).translate(SUB)}</em>'
        f'<span><i class="force">{l["force"]}</i> {sym(l["formula"])}</span></p>'
        for i, l in enumerate(v["math"]["lines"], 1))
    return (f'<article><h2>({key})</h2><div class="two"><div>{rows}{_grammar(v["verseKey"])}{bars(v)}</div>'
            f'{picture(v["math"]["lines"])}</div>{_commentary(v["verseKey"], reading)}</article>')


#: One letter for each family of premise names.
FAMILY = {"A": "A", "BG": "B", "IK": "I", "E": "E"}


def _name(k: str) -> str:
    if ":" in k:
        v, i = k.split(".")
        return f"({v.replace(':', ',')}){i.translate(SUB)}"
    family, rest = re.fullmatch(r"([A-Z]+)(.*)", k).groups()
    return FAMILY[family] + rest.translate(SUB)


def _proofs(m: Dict[str, Any]) -> str:
    """Each source apart: its own premises, its own S, its own verdict on every conclusion."""
    sig = fatiha_master.signature()
    claims = {c.id: c for c in qmodel.load(1, qmodel.signature()).claims}
    lines = {v["verseKey"]: v["math"]["lines"] for v in m["verses"]}
    sources = sorted(fatiha_master.COMMENTATORS, key=_number)
    named = {src: "S" + str(SOURCES.index(_number(src)) + 1).translate(SUB) for src in sources}
    unsourced = lambda k: k in claims and not claims[k].source
    premises = ""
    for src in sources:
        keys = list(fatiha_master._premises(lines, m["reading"], src))      # exactly what the prover used
        rows = "".join(f'<p class="m"><em>{_name(k)}</em><span>{sym(show(claims[k].formula, sig))}</span>'
                       f'{"<i class=q>?</i>" if unsourced(k) else ""}</p>' for k in keys if k in claims)
        whole = line(f"{named[src]} = {{" + ", ".join(map(_name, keys)) + "}")
        premises += card(f'<p class="m from"><em>{_number(src)}</em></p>{rows}{whole}', "wide")
    concl = ""
    for x in m["conclusions"]:
        rows = []
        for src in sources:
            by, head = x["by"][src], f'<p class="m from"><em>{_number(src)}</em><span>'
            if by["verdict"] == "open":
                rows.append(f"{head}{named[src]}  ⊬</span></p>")
                continue
            # a refuted conclusion's premises prove its negation, so the negation is written out
            no = " " + sym(show(["~", x["tree"]], sig)) if by["verdict"] == "refuted" else ""
            rows += [f'{head}{{{", ".join(map(_name, c))}}}  ⊢{no}</span>'
                     f'{"<i class=q>?</i>" if any(map(unsourced, c)) else ""}</p>' for c in by["from"]]
        proved = any(x["by"][src]["verdict"] == "proved" for src in sources)
        concl += card("".join(rows) + f'<p class="m big"><span>{sym(x["formula"])}</span></p>', "" if proved else "no")
    return f'{premises}<div class="grid">{concl}</div>'


def rulings(r: Dict[str, Any]) -> str:
    """Four questions, four schools. Where all four give one value, that is computed and shown."""
    n = lambda i: str(i).translate(SUB)
    rows = [x["holds"] for x in r["rows"]]
    table = ("<table><tr><td></td>" + "".join(f"<th>h{n(i)}</th>" for i in range(1, 5)) + "</tr>"
             + "".join(f"<tr><th>q{n(i)}</th>" + "".join(f"<td>{val(x)}</td>" for x in row) + "</tr>" for i, row in enumerate(rows, 1)) + "</table>")
    same = [line(f"∀h: q{n(i)}(h) = {T if row[0] else F}") for i, row in enumerate(rows, 1) if len(set(row)) == 1]
    return table + line("q₁ ↔ N₁") + "".join(same) + "".join(line(f"⟦q{n(i)}⟧ = ?") for i in range(2, 5)) + line("⟦h₁⟧, ⟦h₂⟧, ⟦h₃⟧, ⟦h₄⟧ = ?")


def _links(m: Dict[str, Any]) -> str:
    k = lambda v: "(" + v.replace(":", ",").replace("#", ",") + ")"
    a = "".join(line(f"{k(x['from'])} ∩ {k(x['to'])} ∖ {{b₁}} = {{{', '.join(x['shared'])}}}") for x in m["links"])
    word = lambda w: f"({w.split('#')[0].replace(':', ',')})" + "⁰¹²³⁴⁵⁶⁷⁸⁹"[int(w.split("#")[1])]
    b = "".join(line(f"{word(q['word'])} ↦ {word(q['of'])}") for q in m["grammar"])
    return f'<div class="grid">{card(a)}{card(b)}{card(countings(m))}{card(rulings(m["rulings"]))}</div>'


CELL = {"⊤": "■", "·": "□"}
MARK = {"attested": "⊤", "structural": "⊤", "base": "·", "source silent": "∅", "unmodeled": "?",
        "not representable": "Ω"}


def _layers(m: Dict[str, Any]) -> str:
    """The 57 layers of the one model, a row each, a column per verse."""
    columns = [one.record(v["verseKey"])["fieldLayer"] for v in m["verses"]]
    out = '<table><tr><td></td>' + "".join(f"<th>{i}</th>" for i in range(1, len(columns) + 1)) + "</tr>"
    for n, row in enumerate(zip(*columns), 1):
        cells = [MARK[c["status"]] for c in row]
        out += (f'<tr class="g{row[0]["layer"]}"><th>λ{str(n).translate(SUB)}</th>'
                + "".join(f'<td class="x{"⊤·∅?Ω".index(g)}">{CELL.get(g, g)}</td>' for g in cells) + "</tr>")
    key = "".join(map(line, ("■ : |E| > 0", "□ : |Δ| = 0", "∅ : |E| = 0", "? : |E| = ?", "Ω ∉ {⊤,⊥}")))
    return f'<div class="lay"><div class="scroll">{out}</table></div>{card(key)}</div>'


def definition(name: str, d: Dict[str, Any]) -> list:
    """A definition as a formula the primer already teaches: for all arguments, head if and only if body."""
    return ["all", d["vars"], ["<->", [name, *(v for v, _ in d["vars"])], d["body"]]]


def _definitions(shown: set) -> Tuple[str, set, set]:
    """Every symbol on the page that is built from basic ones: its lines, their heads, what they use."""
    raw, sig = fatiha_master._raw(), fatiha_master.signature()
    glyph = {k: x["glyph"] for part in ("consts", "preds") for k, x in raw[part].items()}
    lines, heads, used = [], set(), set()
    for name, d in raw["definitions"].items():
        if glyph[name] not in shown:
            continue
        lines.append(line(show(definition(name, d), sig)))
        heads.add(glyph[name])
        used |= {g for g in glyph.values() if g in show(d["body"], sig) and _GLYPH.fullmatch(g)}
    return "".join(lines), heads, used


def _unknown(above: str) -> str:
    """Types are given; what each symbol refers to is not, and the page says so."""
    raw = fatiha_master._raw()
    shown = set(re.findall(r'<b class="[cp]" data-g="([^"]+)"', above))
    built, heads, used = _definitions(shown)
    shown = (shown | used) - heads
    a = "".join(line(f"⟦{c['glyph']}⟧ = ?   {c['glyph']} ∈ {SORT[c['sort']]}")
                for c in raw["consts"].values() if c["glyph"] in shown)
    b = "".join(line(f"⟦{p['glyph']}⟧ = ?   {p['glyph']} : {' × '.join(SORT[s] for s in p['args'])} → {{⊤,⊥}}")
                for p in raw["preds"].values() if p["glyph"] in shown)
    grammar = sorted(set(re.findall(r"(𝑔[₀-₉]+|√[₀-₉]+)", above)),
                     key=lambda g: (g[0] != "𝑔", int(g[1:].translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")))))
    c = "".join(line(f"⟦{g}⟧ = ?   {g} : ℕ → {{⊤,⊥}}") for g in grammar)
    return f'{card(built, "wide")}<div class="grid">{card(a, "un")}{card(b, "un")}{card(c, "un")}</div>'


def check_world(m: Dict[str, Any]) -> None:
    """Every formula and every al-Saʿdī premise must be true in the pictured world."""
    trees = {f"{v['verseKey']}.{i}": l["tree"] for v in m["verses"] for i, l in enumerate(v["math"]["lines"], 1)}
    trees.update(theory(qmodel.load(1, qmodel.signature()).claims, m["reading"], ["saadi"]))
    bad = [k for k, t in trees.items() if not holds(t)]
    for name, d in fatiha_master._raw()["definitions"].items():
        if name not in WORLD:                 # a definition other suras use
            continue
        for row in product(*(DOMAIN[s] for _, s in d["vars"])):
            env = {v: x for (v, _), x in zip(d["vars"], row)}
            if (row in WORLD[name]) != holds(d["body"], env=env):
                bad.append(name)
                break
    if bad:
        raise ValueError("the example world breaks " + ", ".join(bad))


#: One reading for each way 1:4 is read: owner of the Day, king of the Day.


def _sections(m: Dict[str, Any]) -> List[List[str]]:
    check_world(m)
    out = [[primer()], [anchor(m["protocol"])], [_verse(v, m["reading"]) for v in m["verses"]], [protocol(m["protocol"])],
           [_proofs(m)], [_links(m)], [_layers(m)]]
    out.insert(2, [_unknown("".join(map("".join, out)))])
    return out


def page(m: Dict[str, Any]) -> str:
    """What the two readings share is written once; what differs is written twice, one shown at a time."""
    pair = [m if r == m["reading"] else json.loads(fatiha_master._built(r)) for r in READINGS]
    both = lambda a, b: a if a == b else f'<div class="r1">{a}</div><div class="r2">{b}</div>'
    sections = ["".join(map(both, a, b)) for a, b in zip(*map(_sections, pair))]
    switch = "".join(f'<button data-r="{i}">{sym(x["verses"][3]["math"]["lines"][0]["formula"])}</button>'
                     for i, x in enumerate(pair, 1))
    body = "".join(f'<section><div class="no">{dots(i)}</div>{s}</section>' for i, s in enumerate(sections, 1))
    return HTML.replace("@BODY@", f"<nav>{switch}</nav>{body}")


HTML = """<!doctype html>
<html lang="zxx"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>⊦ ⇡ ⊢</title><style>
:root{--bg:#f5f6f3;--card:#fff;--fg:#1d2624;--dim:#6b7673;--line:#d8ddd8;--c:#0b6e64;--p:#9a4a12;--ask:#5b45a8;--t:#1c7a43;--f:#b3323b;--hi:#ffe9a8}
@media(prefers-color-scheme:dark){:root{--bg:#111716;--card:#1a2220;--fg:#e4eae7;--dim:#93a09b;--line:#2f3b37;--c:#62cdbf;--p:#eba46d;--ask:#b5a4f5;--t:#6fd397;--f:#f08c92;--hi:#5a4a12;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 "STIX Two Math","Cambria Math","STIXGeneral",Georgia,serif}
main{max-width:1080px;margin:auto;padding:28px 18px 80px}section{padding:34px 0;border-top:1px solid var(--line)}section:first-child{border:0}
.no{margin-bottom:20px}.no u{background:var(--fg)!important;width:11px!important;height:11px!important}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px}section:first-child .grid{align-items:start}.e.ask{stroke-dasharray:5 5;stroke:var(--ask)}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 16px;min-width:0}.wide{margin-bottom:14px}.card.no{margin:0;border-style:dashed}
.m{margin:0;padding:3px 0;display:flex;gap:12px;align-items:baseline;justify-content:space-between;white-space:pre-wrap;overflow-wrap:anywhere}.m>span{flex:1;min-width:0}.m em{font-style:normal;color:var(--dim);min-width:26px}
.big{font-size:20px}.gram{font-size:14px;color:var(--dim)}.from{color:var(--dim);font-size:15px}.ask .force{color:var(--ask)}.force{font-style:normal;font-weight:700}
b{font-weight:600}b.c,b.p{cursor:pointer;border-radius:3px}b.c{color:var(--c)}b.p{color:var(--p)}.lit{background:var(--hi)}
i.t,i.f,i.q{font-style:normal;font-weight:700}i.t{color:var(--t)}i.f{color:var(--f)}i.q{color:var(--ask)}
u{text-decoration:none;display:inline-block}.d{display:inline-flex;flex-wrap:wrap;gap:3px;min-height:8px;justify-content:center}.d u{width:8px;height:8px;border-radius:50%;background:var(--c)}
.ten{display:inline-grid;grid-template-columns:repeat(5,8px);gap:2px;padding:3px;border:1px solid var(--dim);border-radius:4px}
.count{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:18px}.n{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:6px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-width:48px;max-width:150px}
article{padding:22px 0;border-top:1px solid var(--line)}article:first-of-type{border:0;padding-top:0}h2{font-size:18px;color:var(--dim);font-weight:400;margin:0 0 8px}
.two{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:24px;align-items:center}@media(max-width:760px){.two{grid-template-columns:minmax(0,1fr)}}
svg.w{width:100%;max-width:440px;display:block;margin:auto}svg text{text-anchor:middle;font-size:15px;fill:var(--fg)}svg circle,svg rect{fill:var(--card);stroke:var(--c);stroke-width:1.6}
svg .off{opacity:.28}svg .k{fill:var(--p)}svg .who{fill:var(--dim)}svg .l{fill:var(--p);paint-order:stroke;stroke:var(--bg);stroke-width:6px}.card svg .l{stroke:var(--card)}.e{fill:none;stroke:var(--dim);stroke-width:1.4}marker path{fill:var(--dim)}
svg.wave{max-width:640px}svg.ring{max-width:150px}svg .orbit{fill:none;stroke-dasharray:3 4}svg .full{fill:var(--c)}.primes{margin-top:18px}
g.lit circle,g.lit rect{fill:var(--hi)}svg text.lit{stroke:var(--hi)!important}
.sound{margin-top:16px;color:var(--dim)}.bars{display:flex;align-items:flex-end;gap:3px;height:34px;margin-bottom:6px}.bars u{flex:0 1 13px;height:calc(var(--h)*10px);background:var(--dim);opacity:.65;border-radius:2px}.bars s{text-decoration:none;line-height:1;margin-left:4px;color:var(--p)}.bars b{margin-left:8px;line-height:1}
.rest{display:flex;align-items:center;gap:5px;min-height:22px}.rest u{width:16px;height:3px;background:var(--dim)}.rest em{font-style:normal;min-width:4px;color:var(--fg)}
.cut{margin-bottom:10px}.cut>div{display:flex;gap:2px}.cut span{background:var(--line);text-align:right;padding:0 5px;border-radius:3px;font-size:12px;min-width:0}.cut .void{background:none;border:1px dashed var(--line)}
.lay{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,220px);gap:20px;align-items:start}@media(max-width:560px){.lay{grid-template-columns:minmax(0,1fr)}}.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%}th{font-weight:400;color:var(--dim);font-size:14px}td{text-align:center;padding:1px 6px;line-height:1.35}.x0{color:var(--c)}.x1,.x2{color:var(--dim)}.x3{color:var(--f)}.x4{color:var(--ask)}.g1+.g2 td,.g1+.g2 th,.g2+.g3 td,.g2+.g3 th,.g3+.g4 td,.g3+.g4 th{border-top:1px solid var(--dim)}
nav{position:sticky;top:0;z-index:2;display:flex;justify-content:flex-end;gap:6px;padding:8px 0;pointer-events:none}
nav button{pointer-events:auto;font:inherit;color:var(--fg);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:5px 12px;cursor:pointer;opacity:.75}
nav b{pointer-events:none}body:not(.two2) [data-r="1"],.two2 [data-r="2"]{border:2px solid var(--c);opacity:1}body:not(.two2) .r2,.two2 .r1{display:none}
</style></head><body><main>@BODY@</main><script>
document.addEventListener("click",function(e){var r=e.target.closest("[data-r]");if(r){document.body.classList.toggle("two2",r.dataset.r==="2");return}
var x=e.target.closest("[data-g]"),g=x&&x.dataset.g,on=x&&!x.classList.contains("lit");
document.querySelectorAll(".lit").forEach(function(n){n.classList.remove("lit")});
if(on)document.querySelectorAll("[data-g]").forEach(function(n){if(n.dataset.g===g)n.classList.add("lit")})});
</script></body></html>
"""


def main() -> int:
    m = fatiha_master.build()
    if not all(fatiha_master.verify(m).values()):
        raise SystemExit("the model fails its own checks; page not written")
    OUT.write_text(page(m), encoding="utf-8")
    print(OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
