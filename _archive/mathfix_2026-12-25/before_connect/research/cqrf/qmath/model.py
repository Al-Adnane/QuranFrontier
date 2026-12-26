"""Assemble one sura from data. The code is the same for every sura."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple

from . import layers, store
from .dispute import Attack, Graph
from .errors import SpecViolation, StoreMissing
from .formula import Signature, check
from .kernel import Prover, Result, theory
from .records import Basis, Cell, Claim, Force, Grade, Status, Utterance
from .text import SuraText, expand


@dataclass
class Sura:
    number: int
    text: SuraText
    utterances: List[Utterance]
    claims: List[Claim]
    theorems: List[Dict[str, Any]]
    disputes: List[Dict[str, Any]]
    contexts: List[Dict[str, Any]]
    variants: List[Dict[str, Any]]
    cells: List[Cell]
    barred: List[Dict[str, Any]]            # contradicted records, reported and never used
    unverified: List[Dict[str, Any]]        # number_only records, reported as such
    gaps: List[str] = field(default_factory=list)


def signature() -> Signature:
    return Signature.load(store.load_json(store.DATA / "signature.json"))


def available() -> Tuple[int, ...]:
    return tuple(sorted(int(p.stem.split("_")[1]) for p in store.DATA.glob("sura_*.json")))


def _evidence(e: str, by_verse: Dict[str, Any], uid: str, basis: Basis) -> None:
    if basis is Basis.ASSUMPTION:
        if e:
            raise SpecViolation(f"{uid}: an assumption cannot cite evidence")
        return
    kind, sura, rest, quote = e.split(":", 3)
    ayah, word = rest.split("#")
    parsed = by_verse[f"{sura}:{ayah}"]["wordSciences"][kind][word]
    if store.fold(quote) not in store.fold(parsed):
        raise SpecViolation(f"{uid}: evidence not found in {kind} {sura}:{rest}")


def load(sura: int, sig: Signature) -> Sura:
    d = store.load_json(store.DATA / f"sura_{sura:03d}.json")
    recs = store.sura_records(sura)
    by_verse = {r["verseKey"]: r for r in recs}
    g = d["readingGroups"]
    text = SuraText(recs, d["variants"], g)

    utterances = []
    for u in d["utterances"]:
        basis = Basis(u["basis"])
        _evidence(u["evidence"], by_verse, u["id"], basis)
        if u["content"] is not None:
            check(u["content"], sig)
        utterances.append(Utterance(u["id"], u["locus"], expand(u["readings"], g),
                                    Force(u["force"]), u["content"], basis, u["evidence"]))

    claims, claimed = [], {v: {} for v in by_verse}
    for c in d["claims"]:
        if c["layer"] not in layers.BY_NAME:
            raise SpecViolation(f"{c['id']}: unknown layer {c['layer']}")
        layer = layers.BY_NAME[c["layer"]]
        if layer.kind != layers.PROPOSITIONAL:
            raise SpecViolation(f"{c['id']}: layer {layer.name} holds no propositions")
        check(c["formula"], sig)
        claim = Claim(c["id"], c["locus"], expand(c["readings"], g), layer.id, c["formula"],
                      c["source"], c["passage"], c["quotation"], c["school"],
                      Grade(c["transmission"], c["indication"], Basis(c["basis"])), c["meaning"])
        text.span(min(claim.readings), claim.locus)
        if claim.basis is not Basis.ASSUMPTION:
            store.verify_quotation(claim.passage, claim.quotation)
            claimed[claim.locus.partition("#")[0]].setdefault(layer.id, []).append(claim.id)
        claims.append(claim)
    if len({c.id for c in claims}) != len(claims):
        raise SpecViolation("duplicate claim id")
    for u in utterances:
        text.span(min(u.readings), u.locus)

    gaps: List[str] = []
    try:
        naskh = store.naskh_records(sura)
    except StoreMissing as e:
        naskh = []
        gaps.append(f"naskh store missing: {e}")
    cells = [c for v, r in by_verse.items() for c in layers.cells(v, r, claimed[v])]
    return Sura(sura, text, utterances, claims, d["theorems"], d["disputes"], d["theoryContexts"],
                d["variants"], cells,
                [n for n in naskh if n["grade"] == "contradicted"],
                [n for n in naskh if n["grade"] == "number_only"], gaps)


def results(s: Sura, p: Prover) -> List[Tuple[Dict[str, Any], Dict[str, Any], Result]]:
    """Every theorem in every declared context."""
    return [(t, c, p.prove(theory(s.claims, c["reading"], c["sources"]), t["formula"]))
            for t in s.theorems for c in t["contexts"]]


def idle(s: Sura, res: List[Tuple[Dict[str, Any], Dict[str, Any], Result]]) -> List[str]:
    """Claims in no minimal core of any theorem."""
    used = {k for _, _, r in res for core in r.cores for k in core}
    return [c.id for c in s.claims if c.id not in used]


def graph(s: Sura, d: Dict[str, Any]) -> Graph:
    known = {c.id for c in s.claims}
    if not set(d["arguments"]) <= known:
        raise SpecViolation(f"{d['id']}: unknown claims in dispute")
    return Graph(d["arguments"], [Attack(**a) for a in d["attacks"]],
                 [tuple(x) for x in d["preferences"]])


def omega(s: Sura) -> Dict[str, List[str]]:
    """Ω by name: the layers left unmodelled or not representable, with their verses."""
    out: Dict[str, List[str]] = {}
    for c in s.cells:
        if c.status in (Status.UNMODELED, Status.NOT_REPRESENTABLE):
            out.setdefault(c.layer, []).append(c.locus)
    if not out:
        raise SpecViolation("Ω cannot be empty")
    return out
