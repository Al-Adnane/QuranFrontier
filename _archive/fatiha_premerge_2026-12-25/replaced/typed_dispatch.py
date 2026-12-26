"""Typed dispatch: five codomains, category errors rejected.

Layer kinds exist (qmath/layers.py, fatiha_model domains) but nothing
enforced that a value written into a cell matches the layer's codomain
— that is how a rhetorical-form layer ends up routed to AUTOMATA.
Here dispatch is a typed table: each layer id has exactly one codomain,
validate() raises SpecViolation on any mismatch, and unknown codomain
names (e.g. "AUTOMATA") are rejected at lookup, not silently accepted.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet, Tuple

from research.cqrf.qmath.errors import SpecViolation

from . import fatiha_model


class Codomain(Enum):
    PROPOSITIONAL = "propositional"    # {⊤, ⊥, ?, ∅}
    STRUCTURAL = "structural"          # edge set between loci
    PHONETIC = "phonetic"              # interval classification
    AESTHETIC = "aesthetic"            # effect typology (closed vocabulary)
    ALLUSIVE = "allusive_open"         # deliberately open; refuses truth verdicts


@dataclass(frozen=True)
class Interval:
    low: float
    high: float
    klass: str

    def __post_init__(self) -> None:
        if self.low > self.high:
            raise SpecViolation(f"inverted interval {(self.low, self.high)}")


PROPOSITIONAL_VALUES = frozenset({"⊤", "⊥", "?", "∅"})
AESTHETIC_VOCAB = frozenset({"concision", "imagery", "emphasis", "harmony", "none_named"})

_DOMAIN_MAP = {
    fatiha_model.LOGIC: Codomain.PROPOSITIONAL,
    fatiha_model.LINKS: Codomain.STRUCTURAL,
    fatiha_model.FORM: Codomain.PHONETIC,
    fatiha_model.OPEN: Codomain.ALLUSIVE,
}
# Declared overrides: rhetorical/aesthetic layers are not phonetic intervals,
# and i'jaz is an effect typology, not a truth value admitted by default.
_OVERRIDES = {"badi": Codomain.AESTHETIC, "ijaz": Codomain.AESTHETIC,
              "rasm": Codomain.STRUCTURAL}


def codomain_of(layer_id: str) -> Codomain:
    for name, domain, _rows, _b, _i in fatiha_model.LAYERS:
        if name == layer_id:
            return _OVERRIDES.get(name, _DOMAIN_MAP[domain])
    raise SpecViolation(f"unknown layer {layer_id!r}: no codomain declared")


def validate(layer_id: str, value: object) -> Codomain:
    """Return the codomain iff value is well-typed for the layer."""
    cod = codomain_of(layer_id)
    ok = False
    if cod is Codomain.PROPOSITIONAL:
        ok = isinstance(value, str) and value in PROPOSITIONAL_VALUES
    elif cod is Codomain.STRUCTURAL:
        ok = isinstance(value, frozenset) and all(
            isinstance(e, tuple) and len(e) == 2 and all(isinstance(x, str) for x in e)
            for e in value)
    elif cod is Codomain.PHONETIC:
        ok = isinstance(value, Interval)
    elif cod is Codomain.AESTHETIC:
        ok = isinstance(value, str) and value in AESTHETIC_VOCAB
    elif cod is Codomain.ALLUSIVE:
        # Allusive cells refuse truth verdicts by construction.
        ok = value == "OPEN"
    if not ok:
        raise SpecViolation(
            f"category error: layer {layer_id!r} ({cod.value}) cannot hold {value!r}")
    return cod


def dispatch(layer_id: str, codomain_name: str) -> Codomain:
    """Look up a codomain by name; unknown names (AUTOMATA, TRUTH, ...) raise."""
    try:
        cod = Codomain[codomain_name.upper()]
    except KeyError:
        raise SpecViolation(f"unknown codomain {codomain_name!r}: "
                            f"declared codomains are {[c.name for c in Codomain]}")
    declared = codomain_of(layer_id)
    if cod is not declared:
        raise SpecViolation(f"layer {layer_id!r} is {declared.value}, not {cod.value}")
    return cod


if __name__ == "__main__":
    for name, domain, *_ in fatiha_model.LAYERS:
        print(f"{name}: {codomain_of(name).value}")
