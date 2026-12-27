"""One formula, one syntax tree, rendered to Z3, to Lean and to symbols.

The displayed formula and the checked formula are the same object, so they cannot drift.

Syntax (JSON lists): ["all", [["u","B"]], F], ["ex", [...], F], ["->", F, G],
["<->", F, G], ["&", F, ...], ["|", F, ...], ["~", F], ["=", s, t], ["!=", s, t],
and [predicate, term, ...].
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, FrozenSet, Mapping, Tuple

from .errors import FormulaError, ProverMissing

_BIN = {"->": ("→", 1), "<->": ("↔", 1)}
_NARY = {"&": "∧", "|": "∨"}


@dataclass(frozen=True)
class Signature:
    sorts: Tuple[str, ...]
    consts: Mapping[str, str]                 # name -> sort
    preds: Mapping[str, Tuple[str, ...]]      # name -> argument sorts
    glyphs: Mapping[str, str]                 # name -> displayed symbol

    @staticmethod
    def load(d: Mapping[str, Any]) -> "Signature":
        sig = Signature(tuple(d["sorts"]),
                        {k: v["sort"] for k, v in d["consts"].items()},
                        {k: tuple(v["args"]) for k, v in d["preds"].items()},
                        {k: v["glyph"] for part in ("consts", "preds") for k, v in d[part].items()})
        for s in list(sig.consts.values()) + [a for p in sig.preds.values() for a in p]:
            if s not in sig.sorts:
                raise FormulaError(f"unknown sort {s!r}")
        shown = [*sig.glyphs.values(), *(g["glyph"] for g in d.get("grammar", {}).values())]
        if len(set(shown)) != len(shown):
            raise FormulaError("two symbols share one glyph")
        return sig


def check(f: Any, sig: Signature, env: Mapping[str, str] | None = None) -> None:
    """Raise FormulaError unless ``f`` is well-formed and well-typed."""
    env = dict(env or {})
    if not isinstance(f, (list, tuple)) or not f:
        raise FormulaError(f"not a formula: {f!r}")
    op, args = f[0], f[1:]
    if op in ("all", "ex"):
        if len(args) != 2 or not args[0]:
            raise FormulaError(f"bad quantifier: {f!r}")
        for name, sort in args[0]:
            if sort not in sig.sorts:
                raise FormulaError(f"unknown sort {sort!r}")
            if name in sig.consts or name in env:
                raise FormulaError(f"variable {name!r} shadows another name")
            env[name] = sort
        return check(args[1], sig, env)
    if op in _BIN:
        if len(args) != 2:
            raise FormulaError(f"{op} takes two formulas")
    elif op in _NARY:
        if len(args) < 2:
            raise FormulaError(f"{op} takes at least two formulas")
    elif op == "~":
        if len(args) != 1:
            raise FormulaError("~ takes one formula")
    elif op in ("=", "!="):
        if len(args) != 2 or _sort(args[0], sig, env) != _sort(args[1], sig, env):
            raise FormulaError(f"ill-typed equality: {f!r}")
        return None
    elif op in sig.preds:
        got = tuple(_sort(a, sig, env) for a in args)
        if got != tuple(sig.preds[op]):
            raise FormulaError(f"{op} expects {sig.preds[op]}, got {got}")
        return None
    else:
        raise FormulaError(f"unknown operator or predicate {op!r}")
    for a in args:
        check(a, sig, env)
    return None


def _sort(t: Any, sig: Signature, env: Mapping[str, str]) -> str:
    if isinstance(t, str) and t in env:
        return env[t]
    if isinstance(t, str) and t in sig.consts:
        return sig.consts[t]
    raise FormulaError(f"unbound term {t!r}")


def symbols(f: Any, sig: Signature) -> FrozenSet[str]:
    """Constants and predicates occurring in ``f``."""
    if isinstance(f, str):
        return frozenset({f}) if (f in sig.consts or f in sig.preds) else frozenset()
    out: FrozenSet[str] = frozenset()
    for x in f:
        out |= symbols(x, sig)
    return out


def rename(f: Any, m: Mapping[str, str]) -> Any:
    if isinstance(f, str):
        return m.get(f, f)
    return [rename(x, m) for x in f]


def show(f: Any, sig: Signature, env: Mapping[str, str] | None = None, top: bool = True) -> str:
    """Symbols only: no word of any natural language."""
    op, args = f[0], f[1:]
    g = lambda t: sig.glyphs.get(t, t)
    wrap = lambda s: s if top else f"({s})"
    if op in ("all", "ex"):
        q = "∀" if op == "all" else "∃"
        vs = ",".join(f"{n}∈{sig.glyphs.get(s, _SORT[s])}" for n, s in args[0])
        return wrap(f"{q}{vs}: {show(args[1], sig, env)}")
    if op in _BIN:
        return wrap(f" {_BIN[op][0]} ".join(show(a, sig, env, False) for a in args))
    if op in _NARY:
        return wrap(f" {_NARY[op]} ".join(show(a, sig, env, False) for a in args))
    if op == "~":
        return "¬" + show(args[0], sig, env, False)
    if op == "=":
        return f"{g(args[0])} = {g(args[1])}"
    if op == "!=":
        return f"{g(args[0])} ≠ {g(args[1])}"
    return f"{g(op)}({','.join(map(g, args))})"


_SORT = {"B": "𝔹", "D": "𝔻", "P": "ℙ", "M": "𝕄", "V": "𝕍", "O": "𝕆", "L": "𝕃"}


def to_lean(f: Any, sig: Signature, top: bool = True) -> str:
    op, args = f[0], f[1:]
    wrap = lambda s: s if top else f"({s})"
    if op in ("all", "ex"):
        q = "∀" if op == "all" else "∃"
        bs = " ".join(f"({n} : {s})" for n, s in args[0])
        return wrap(f"{q} {bs}, {to_lean(args[1], sig)}")
    if op in _BIN:
        return wrap(f" {_BIN[op][0]} ".join(to_lean(a, sig, False) for a in args))
    if op in _NARY:
        return wrap(f" {_NARY[op]} ".join(to_lean(a, sig, False) for a in args))
    if op == "~":
        return "¬" + to_lean(args[0], sig, False)
    if op in ("=", "!="):
        return wrap(f"{args[0]} {'=' if op == '=' else '≠'} {args[1]}")
    return wrap(" ".join([op, *args]))


class Z3Context:
    """Z3 sorts, functions and constants for one signature. Raises if Z3 is absent."""

    def __init__(self, sig: Signature):
        try:
            import z3
        except ImportError as e:
            raise ProverMissing("Z3 is required; install z3-solver") from e
        self.z3, self.sig = z3, sig
        self.sorts = {s: z3.DeclareSort(s) for s in sig.sorts}
        self.consts = {c: z3.Const(c, self.sorts[s]) for c, s in sig.consts.items()}
        self.preds = {p: z3.Function(p, *[self.sorts[a] for a in args], z3.BoolSort())
                      for p, args in sig.preds.items()}

    def tr(self, f: Any, env: Dict[str, Any] | None = None) -> Any:
        z3, env = self.z3, dict(env or {})
        op, args = f[0], f[1:]
        t = lambda x: env[x] if x in env else self.consts[x]
        if op in ("all", "ex"):
            vs = []
            for n, s in args[0]:
                env[n] = z3.Const(f"?{n}", self.sorts[s])
                vs.append(env[n])
            return (z3.ForAll if op == "all" else z3.Exists)(vs, self.tr(args[1], env))
        if op == "->":
            return z3.Implies(self.tr(args[0], env), self.tr(args[1], env))
        if op == "<->":
            return self.tr(args[0], env) == self.tr(args[1], env)
        if op == "&":
            return z3.And(*[self.tr(a, env) for a in args])
        if op == "|":
            return z3.Or(*[self.tr(a, env) for a in args])
        if op == "~":
            return z3.Not(self.tr(args[0], env))
        if op == "=":
            return t(args[0]) == t(args[1])
        if op == "!=":
            return t(args[0]) != t(args[1])
        return self.preds[op](*[t(a) for a in args])


def substitute(f: Any, env: Mapping[str, str]) -> Any:
    """``f`` with each free term named in ``env`` replaced."""
    if isinstance(f, str):
        return env.get(f, f)
    if f[0] in ("all", "ex"):
        bound = {n for n, _ in f[1]}
        if bound & set(env.values()):
            raise FormulaError(f"a definition's variable would capture a term: {sorted(bound & set(env.values()))}")
        return [f[0], f[1], substitute(f[2], {k: v for k, v in env.items() if k not in bound})]
    return [f[0], *(substitute(x, env) for x in f[1:])]


def unfold(f: Any, definitions: Mapping[str, Any]) -> Any:
    """``f`` written out in basic symbols only: every defined predicate is replaced by its definition."""
    if isinstance(f, str):
        return f
    if f[0] in ("all", "ex"):
        return [f[0], f[1], unfold(f[2], definitions)]
    if f[0] in definitions:
        d = definitions[f[0]]
        return unfold(substitute(d["body"], {name: arg for (name, _), arg in zip(d["vars"], f[1:])}), definitions)
    return [f[0], *(unfold(x, definitions) for x in f[1:])]
