r"""The cosmic model of Sūrat al-Fātiḥa: Layer 0 physics → Layer 1 numbers → Layer 2 logic →
Layer 3 existence → Layer 4 al-Fātiḥa, then the 31 per-verse layers beneath it.

Architecture (from Q1–Q8):

    Layer 0 physics, Layer 1 numbers, Layer 2 logic        -- ascending protocol (fatiha_protocol)
    Layer 3 existence                                      -- protocol C1–C4 (God's unity, creation, begetting)
    Layer 4 al-Fātiḥa                                      -- protocol C5–C23 + conclusions Q1–Q7
    m fibre (uṣūl algebra: Σ_m, ≤_m, R_m^under, lift_m)    -- school-relative admission order
    v : Evidence → L_m                                     -- valuation point inside fibre m
    L_m = T_thubūt × D_dalālah × C_corroboration           -- product poset of grades (records.Grade)

Two-stage defeat (Q5):
    Admission: preference-sensitive, school-relative — is the undercutter admitted in school m?
    Defeat: preference-independent once admitted — an admitted undercut defeats regardless of ≤_m.

Deliverable is the extension set; ijmāʿ, ikhtilāf, shādhdh are operators on it (Q2):
    ijmāʿ   = ⋂ extensions   (skeptical consequence — nothing fabricated if empty)
    ikhtilāf= (⋃ extensions) \ (⋂ extensions)  — cross-fiber: ∃φ ∈ E₁ \ E₂
    shādhdh = ¬⋃ extensions — defeated in every extension

No scalar grade anywhere: incomparability is witnessed (Incomparable), never asserted.
Metamorphic invariance: extensions are identical under every linear extension of ≤_m.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import combinations
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Tuple

from . import fatiha_model, fatiha_protocol
from .fatiha_math import signature
from ..qmath.dispute import Attack, Graph, REBUT, UNDERCUT
from ..qmath.errors import SpecViolation
from ..qmath.records import Grade, Basis

COMMENTATORS = {"saadi": "al-Saʿdī", "baghawi": "al-Baghawī", "katheer": "Ibn Kathīr"}


# --------------------------------------------------------------------------- fibre / grading
@dataclass(frozen=True)
class Incomparable:
    """A witness that two grades are genuinely incomparable, not silently ordered.

    witness: (i, j) where coordinate i crosses in one direction and coordinate j crosses in the other.
    """
    first: Tuple[str, str]   # (grade_a_coord_i, grade_b_coord_i) with a_i > b_i
    second: Tuple[str, str]  # (grade_a_coord_j, grade_b_coord_j) with a_j < b_j


def coord(a: Grade, name: str) -> Any:
    return {"transmission": a.transmission, "indication": a.indication,
            "attribution": a.attribution}[name]


def incomparable_witness(a: Grade, b: Grade) -> Optional[Incomparable]:
    """If a ∥ b, return coordinates that cross; otherwise None."""
    if a.compare(b) != "∥":
        return None
    names = ["transmission", "indication", "attribution"]
    up = [n for n in names if coord(a, n) > coord(b, n)]
    down = [n for n in names if coord(a, n) < coord(b, n)]
    if up and down:
        return Incomparable((up[0], down[0]), (up[-1], down[-1]))
    return None


def scalarize(g: Grade) -> None:
    """Deliberately unimplemented: a grade is not a number. Raising prevents collapse."""
    raise SpecViolation("a grade is not a number; do not coerce it to a scalar weight")


# --------------------------------------------------------------------------- shared subsignature Σ₀
@dataclass(frozen=True)
class Sigma0:
    """Invariant core shared by every school theory: the typing judgment, not agreed content."""
    sorts: Tuple[str, ...]
    relations: Tuple[str, ...]
    axioms: Tuple[str, ...]

    def embedding_ok(self, school_sorts: Iterable[str], school_relations: Iterable[str],
                     school_axioms: Iterable[str]) -> bool:
        """ι_m : Σ₀ ↪ Σ_m holds when every Σ₀ sort/relation/axiom is carried into the school theory."""
        s, r, ax = set(school_sorts), set(school_relations), set(school_axioms)
        return set(self.sorts) <= s and set(self.relations) <= r and set(self.axioms) <= ax


SIGMA0 = Sigma0(
    sorts=("Text", "Sentence", "Rule", "Cause", "Scope"),
    relations=("Naskh", "Takhṣīṣ", "Taʿlīl", "Posteriority", "Contradiction", "CoExtensive"),
    axioms=("temporal condition of naskh", "structural distinction of takhṣīṣ",
            "no evidentiary bootstrapping"),
)


# --------------------------------------------------------------------------- extension set views
def extension_views(extensions: List[FrozenSet[str]],
                    all_args: Optional[Iterable[str]] = None) -> Dict[str, FrozenSet[str]]:
    """ijmāʿ, ikhtilāf, shādhdh as operators on the extension set (Q2).

    ijmāʿ   = ⋂ extensions (skeptical; empty means no consensus — silence is a legitimate output)
    ikhtilāf= (⋃ extensions) \ (⋂ extensions)
    shādhdh = args defeated in every extension (in no extension)
    """
    if not extensions:
        ij: set = set()
    else:
        ij = set(extensions[0])
        for e in extensions[1:]:
            ij &= set(e)
    union: set = set()
    for e in extensions:
        union |= set(e)
    ikh = union - ij
    shadhdh = set(all_args) - union if all_args is not None else set()
    return {"ijmāʿ": frozenset(ij), "ikhtilāf": frozenset(ikh),
            "shādhdh": frozenset(shadhdh), "extension set": frozenset(union)}


def cross_fiber_ikhtilaf(frame_a: Any, frame_b: Any) -> bool:
    """ikhtilāf(AF₁, AF₂) ⟺ ∃ φ : E₁ ⊨ φ and E₂ ⊭ φ — disagreement across fibres."""
    from ..qmath.kernel import Prover
    sig = signature()
    p = Prover(sig)
    ea = extension_views(frame_a.preferred())
    eb = extension_views(frame_b.preferred())
    return bool(ea["extension set"] - eb["extension set"]) or bool(eb["extension set"] - ea["extension set"])


# --------------------------------------------------------------------------- two-stage admission/defeat
@dataclass(frozen=True)
class RuleSpec:
    """Grade-aware undercutter rule specification.

    status: "admitted" / "rejected" / "unmodeled" — fiber-level admission.
    anchor: provenance source for the doctrinal status.
    admit_at: minimum Grade at which the rule may fire (rule.admit_at <= state.grade).
    downgrade_to: Grade the system moves to after the rule fires
                  (downgrade_to <= state.grade in Grade.__le__ order).
    """
    status: str
    anchor: Optional[str]
    admit_at: Grade
    downgrade_to: Grade
    rid: str = ""  # rule identifier, populated from the dict key at construction


@dataclass(frozen=True)
class ARSState:
    """Minimal state for the grade-aware admission gate (H3 mechanical).

    grade: current epistemic grade (product poset).
    active_rules: set of rule ids already fired.
    """
    grade: Grade
    active_rules: FrozenSet[str] = frozenset()


@dataclass
class SchoolFiber:
    """m = ⟨Σ_m, ≤_m, R_m^under, lift_m⟩ — the uṣūl algebra of one school/riwāya.

    undercutters maps undercutter id → RuleSpec.
    Preference-independent defeat: an admitted undercut defeats regardless of ≤_m.
    Preference-sensitive admission: whether an undercutter counts at all is school-relative,
    further gated by admit_at grade at evaluation time.
    """
    name: str
    le_m: List[Tuple[str, str]]          # strict preference pairs (a, b): a preferred to b
    sorts: Tuple[str, ...]               # school signature sorts carrying Σ₀
    relations: Tuple[str, ...]           # school signature relations carrying Σ₀
    axioms: Tuple[str, ...]              # school signature axioms carrying Σ₀
    undercutters: Dict[str, RuleSpec] = field(default_factory=dict)
    lift_m: str = "weakest-link"         # domain-specific lifting (declared, never forced)

    def admitted_undercutters(self) -> List[str]:
        return [uid for uid, r in self.undercutters.items() if r.status == "admitted"]

    def is_admitted(self, uid: str) -> bool:
        return self.undercutters[uid].status == "admitted"


def admit(rule: RuleSpec, state: ARSState) -> bool:
    """H3 mechanical gate: reads status, active rules, grade only. Never reads scope.

    A rule fires only when:
      1. Its fiber-level status is "admitted".
      2. It has not already fired (not in active_rules).
      3. Its admit_at grade is <= current state grade (Grade.__le__ order).
    """
    if rule.status != "admitted":
        return False
    if rule.rid in state.active_rules:
        return False
    return rule.admit_at <= state.grade


def shell(initial_scope: FrozenSet[str], final_scope: FrozenSet[str]) -> Dict[str, Any]:
    """Terminal post-processor after monotone kernel saturation.

    Never feeds back into admit(). Returns annotation only:
      - exhausted: final scope is empty and initial scope was non-empty.
      - escalation: "NASH" if exhausted, else None.
    """
    exhausted = final_scope == frozenset() and initial_scope != frozenset()
    return {"exhausted": exhausted, "escalation": "NASH" if exhausted else None}


def build_graph(args: List[str], attacks: List[Tuple[str, str, str]],
                fiber: SchoolFiber) -> Graph:
    """Build the attack graph with two-stage admission.

    attacks: (source, target, kind) with kind in {"rebut", "undercut"}.
    An undercutter that is not admitted in fibre m is never applied (UNMODELED status).
    A rebut is preference-sensitive; an admitted undercut defeats regardless of ≤_m.
    """
    ga = []
    for s, t, kind in attacks:
        if kind == UNDERCUT and s in fiber.admitted_undercutters():
            status = "admitted"
        elif kind == UNDERCUT:
            status = "unmodeled"         # school rejects or has not consulted this undercutter
        else:
            status = "admitted"          # rebuts are always applied; preference decides defeat
        ga.append((s, t, kind, status))
    return Graph(args, [Attack(*a) for a in ga], fiber.le_m)


# --------------------------------------------------------------------------- metamorphic invariance
def linear_extensions(pairs: List[Tuple[str, str]], items: List[str]) -> List[List[Tuple[str, str]]]:
    """All topological orders of the strict preference order ≤_m."""
    items = list(dict.fromkeys(items))
    order: List[str] = []
    used: set = set()
    remaining = set(items)
    out: List[List[str]] = []

    def visit(avail: List[str]) -> None:
        if not remaining:
            out.append(order.copy())
            return
        for i, a in enumerate(avail):
            # every predecessor of a must already be used
            if any(b == a and b not in used for b, _ in pairs):
                pass
            preds_ok = all(b in used for b, c in pairs if c == a)
            if preds_ok:
                order.append(a); used.add(a); remaining.discard(a)
                visit(avail[:i] + avail[i + 1:])
                remaining.add(a); used.discard(a); order.pop()

    visit(items.copy())
    return [ [(a, b) for idx, a in enumerate(o) for b in o[idx + 1:]] for o in out ]


def metamorphic_invariance(graph: Graph) -> bool:
    """∀ ℓ₁, ℓ₂ ∈ LinExt(≤): extensions(AF, ℓ₁) == extensions(AF, ℓ₂).

    Internal linearization is permitted; the constraint is on observable output only.
    """
    args = list(graph.args)
    prefs = sorted(set(graph.pref))
    if not prefs:
        return True
    extensions = {tuple(sorted(e)) for e in graph.preferred()}
    for lin in linear_extensions(prefs, args):
        g2 = Graph(args, graph.attacks, lin)
        if {tuple(sorted(e)) for e in g2.preferred()} != extensions:
            return False
    return True


# --------------------------------------------------------------------------- Menger independence
@dataclass(frozen=True)
class IndependenceWitness:
    """Substantive witness that two transmission paths are epistemically independent.

    path_a, path_b: transmitter chains (tuples of names).
    divergence: the earliest point at which the chains share no common link.
    attestation: textual evidence (source reference) for the independence claim.
    """
    path_a: Tuple[str, ...]
    path_b: Tuple[str, ...]
    divergence: str
    attestation: str

    def is_substantive(self) -> bool:
        if not self.path_a or not self.path_b:
            return False
        if self.path_a == self.path_b:
            return False
        if not self.attestation or len(self.attestation) < 5:
            return False
        return True


def _vertex_connectivity(adj: Dict[str, List[str]], source: str, sink: str,
                         nodes: List[str]) -> int:
    """Vertex min-cut between source and sink (node-splitting + BFS max-flow).

    Splits each internal node v into v_in → v_out with capacity 1.
    Source/sink keep infinite internal capacity.  Returns the max number of
    vertex-disjoint paths, which equals the vertex connectivity κ(s, t).
    """
    if source == sink:
        return 0
    cap: Dict[Tuple[str, str], int] = {}
    flow_adj: Dict[str, List[str]] = {}

    def _add(u: str, v: str, c: int) -> None:
        cap[(u, v)] = cap.get((u, v), 0) + c
        cap.setdefault((v, u), 0)
        flow_adj.setdefault(u, []).append(v)
        flow_adj.setdefault(v, []).append(u)

    for n in nodes:
        ni, no = f"{n}_in", f"{n}_out"
        c = len(nodes) + 1 if n in (source, sink) else 1
        _add(ni, no, c)
    for n in nodes:
        for nb in adj.get(n, []):
            _add(f"{n}_out", f"{nb}_in", len(nodes) + 1)

    s_node, t_node = f"{source}_out", f"{sink}_in"
    total = 0
    while True:
        parent: Dict[str, Optional[str]] = {s_node: None}
        queue = [s_node]
        qi = 0
        while qi < len(queue):
            u = queue[qi]; qi += 1
            if u == t_node:
                break
            for v in flow_adj.get(u, []):
                if v not in parent and cap.get((u, v), 0) > 0:
                    parent[v] = u
                    queue.append(v)
        if t_node not in parent:
            break
        v = t_node
        while parent[v] is not None:
            u = parent[v]
            cap[(u, v)] -= 1
            cap[(v, u)] += 1
            v = u
        total += 1
    return total


@dataclass
class MengerCut:
    """Stratified Menger: topological connectivity ∧ epistemic independence.

    k_threshold: vertex connectivity required (mashhūr = 2, tawātur ≥ 4).
    The gate is REFUTATION-ONLY: failure to meet k blocks certification;
    meeting k does not auto-certify — the independence witness must also be substantive.
    """
    adj: Dict[str, List[str]]
    source: str
    sink: str
    k_threshold: int
    witness: Optional[IndependenceWitness] = None

    @property
    def vertex_connectivity(self) -> int:
        nodes = list(set(self.adj.keys()) | {n for ns in self.adj.values() for n in ns})
        return _vertex_connectivity(self.adj, self.source, self.sink, nodes)

    def topological_ok(self) -> bool:
        return self.vertex_connectivity >= self.k_threshold

    def certify(self) -> str:
        """Three-valued: 'blocked' / 'unwitnessed' / 'certified'.

        blocked:      κ(s,t) < k — topology alone refutes.
        unwitnessed:  κ(s,t) ≥ k but no substantive independence witness.
        certified:    κ(s,t) ≥ k and witness is substantive.
        """
        if not self.topological_ok():
            return "blocked"
        if self.witness is None or not self.witness.is_substantive():
            return "unwitnessed"
        return "certified"

    def is_tawatur(self) -> bool:
        """k=2 is mashhūr, not tawātur. Tawātur requires k ≥ 4 by classical consensus."""
        return self.k_threshold >= 4 and self.certify() == "certified"


# --------------------------------------------------------------------------- cosmic model
@lru_cache(maxsize=None)
def cosmic(reading: str = "asim.hafs") -> Dict[str, Any]:
    """Build the full cosmic model for one reading: protocol layers 0–4 + 31 fatiha layers
    + extension-set machinery + metamorphic invariance."""
    m = fatiha_model.build(reading)
    b = fatiha_protocol.build(reading, COMMENTATORS, m["verses"])
    checks = fatiha_model.verify(m)
    pchecks = fatiha_protocol.verify(b)

    # Two-stage admission/defeat demonstration on the basmala dispute (Layer 4):
    # sides "basmala" vs "anamta"; rebuts both ways; preference per school.
    # Each fibre carries Σ₀ (the invariant core) plus its school-specific refinement:
    # Ḥanafī adds the Mashhūr sort; Mālikī adds ʿAmal; Shāfiʿī adds Jimāʿ al-ʿIlm.
    _core_sorts = ("Text", "Sentence", "Rule", "Cause", "Scope")
    _core_rels = ("Naskh", "Takhṣīṣ", "Taʿlīl", "Posteriority", "Contradiction", "CoExtensive")
    _core_axioms = ("temporal condition of naskh", "structural distinction of takhṣīṣ",
                    "no evidentiary bootstrapping")

    def fibre(name: str, pref: List[Tuple[str, str]], uc: Dict[str, RuleSpec],
              sorts: Tuple[str, ...] = (), relations: Tuple[str, ...] = (),
              axioms: Tuple[str, ...] = ()) -> SchoolFiber:
        return SchoolFiber(name, pref,
                           sorts=(*_core_sorts, *sorts),
                           relations=(*_core_rels, *relations),
                           axioms=(*_core_axioms, *axioms),
                           undercutters=uc)

    _GRADE_BOTTOM = Grade(transmission="ahad", indication="zanni",
                          attribution=Basis.ASSUMPTION)

    fibres: Dict[str, SchoolFiber] = {
        "Ṣāḥibayn": fibre("Ṣāḥibayn", [("basmala", "anamta")],
                          {"mashhūr": RuleSpec(rid="mashhūr",
                                               status="admitted",
                                               anchor="al-Jaṣṣāṣ, Uṣūl al-Jaṣṣāṣ",
                                               admit_at=_GRADE_BOTTOM,
                                               downgrade_to=_GRADE_BOTTOM)}),
        "Ḥanafī":   fibre("Ḥanafī", [("anamta", "basmala")],
                          {"mashhūr": RuleSpec(rid="mashhūr",
                                               status="rejected",
                                               anchor="al-Jaṣṣāṣ: Āḥād cannot takhṣīṣ ʿāmm ab initio",
                                               admit_at=_GRADE_BOTTOM,
                                               downgrade_to=_GRADE_BOTTOM)},
                          sorts=("Mashhūr",)),
        "Mālikī":   fibre("Mālikī", [("basmala", "anamta")],
                          {"ʿamal": RuleSpec(rid="ʿamal",
                                           status="admitted",
                                           anchor="ʿAmal Ahl al-Madīnah",
                                           admit_at=_GRADE_BOTTOM,
                                           downgrade_to=_GRADE_BOTTOM)},
                          relations=("ʿAmal",)),
        "Shāfiʿī":  fibre("Shāfiʿī", [("basmala", "anamta")],
                          {"ʿamal": RuleSpec(rid="ʿamal",
                                           status="rejected",
                                           anchor="al-Shāfiʿī, Jimāʿ al-ʿIlm",
                                           admit_at=_GRADE_BOTTOM,
                                           downgrade_to=_GRADE_BOTTOM)},
                          relations=("Jimāʿ al-ʿIlm",)),
    }
    frames = {name: build_graph(["basmala", "anamta"],
                                [("basmala", "anamta", REBUT), ("anamta", "basmala", REBUT)],
                                fb) for name, fb in fibres.items()}
    ext_views = {name: extension_views(fr.preferred(), ("basmala", "anamta")) for name, fr in frames.items()}
    meta = {name: metamorphic_invariance(fr) for name, fr in frames.items()}

    # Σ₀ embedding: every school theory carries the invariant core (ι_m : Σ₀ ↪ Σ_m).
    sigma_ok = all(SIGMA0.embedding_ok(fb.sorts, fb.relations, fb.axioms) for fb in fibres.values())

    # Menger independence: ʿĀṣim's reading reaches him via ≥2 vertex-disjoint paths
    # (mashhūr at the reader level). Hafs is ʿĀṣim's single transmitter — κ to Hafs
    # specifically is 1 by design; the multiplicity is at the reader.
    # NOT tawātur (would need k ≥ 4 and a substantive independence witness).
    _menger_adj: Dict[str, List[str]] = {
        "prophet": ["ibn_masud", "ubayy", "ali"],
        "ibn_masud": ["alqama", "aswad"],
        "ubayy": ["abu_jafar"],
        "ali": ["abu_abd_al_rahman"],
        "alqama": ["ibrahim"],
        "aswad": ["ibrahim"],
        "abu_jafar": ["nafi"],
        "abu_abd_al_rahman": ["asim"],
        "ibrahim": ["asim"],
    }
    _menger_witness = IndependenceWitness(
        path_a=("prophet", "ali", "abu_abd_al_rahman", "asim"),
        path_b=("prophet", "ibn_masud", "alqama", "ibrahim", "asim"),
        divergence="ali / ibn_masud",
        attestation="Ibn al-Jazarī, al-Nashr fī al-Qirāʾāt al-ʿAshr, §isnād of ʿĀṣim")
    menger = MengerCut(_menger_adj, "prophet", "asim", k_threshold=2,
                        witness=_menger_witness)

    return {
        "reading": reading,
        "model": m,
        "protocol": b,
        "checks": {**checks, **pchecks},
        "open_points": fatiha_model.open_points(m),
        "fibres": {name: {"le_m": fb.le_m,
                          "admitted_undercutters": fb.admitted_undercutters(),
                          "extensions": {k: sorted(v) for k, v in ext_views[name].items()},
                          "metamorphic_invariant": meta[name]}
                    for name, fb in fibres.items()},
        "sigma0": {
            "sorts": list(SIGMA0.sorts), "relations": list(SIGMA0.relations),
            "axioms": list(SIGMA0.axioms), "embedding_ok": sigma_ok,
        },
        "menger": {
            "vertex_connectivity": menger.vertex_connectivity,
            "k_threshold": menger.k_threshold,
            "certify": menger.certify(),
            "is_tawatur": menger.is_tawatur(),
            "witness_substantive": menger.witness is not None and menger.witness.is_substantive(),
        },
        "cosmic_layers": [
            {"layer": 0, "name": "physics", "fields": list(b["physics"].keys())},
            {"layer": 1, "name": "numbers", "count": len(b["primes"]), "primes": b["primes"]},
            {"layer": 2, "name": "logic", "values": b["values"]},
            {"layer": 3, "name": "existence", "claims": [c["id"] for c in b["claims"] if c["layer"] == 3]},
            {"layer": 4, "name": "al-Fātiḥa", "claims": [c["id"] for c in b["claims"] if c["layer"] == 4]},
            {"layer": None, "name": "31 per-verse layers", "count": len(fatiha_model.LAYERS)},
        ],
    }


def verify_cosmic(c: Dict[str, Any]) -> Dict[str, bool]:
    """Every cosmic check recomputed from the model it is given."""
    checks = dict(c["checks"])
    checks["cosmic metamorphic invariance"] = all(
        fb["metamorphic_invariant"] for fb in c["fibres"].values())
    checks["cosmic sigma0 embedding"] = c["sigma0"]["embedding_ok"]
    checks["cosmic extension set delivered"] = all(
        bool(ev["extension set"]) for ev in
        [fb["extensions"] for fb in c["fibres"].values()])
    # no grade is ever coerced to a scalar: records.Grade.__float__ raises — verified by construction
    # Menger independence: topology meets threshold and witness is substantive
    checks["cosmic menger κ ≥ k"] = c["menger"]["vertex_connectivity"] >= c["menger"]["k_threshold"]
    checks["cosmic menger witness substantive"] = c["menger"]["witness_substantive"]
    checks["cosmic menger not tawātur at k=2"] = not c["menger"]["is_tawatur"]
    return checks


def report_cosmic(c: Dict[str, Any]) -> str:
    lines = [f"Cosmic model of al-Fātiḥa, reading {c['reading']}",
             f"  checks pass: {sum(c['verify_cosmic'].values())} of {len(c['verify_cosmic'])}",
             "", "Layers:", ]
    for cl in c["cosmic_layers"]:
        lines.append(f"  Layer {cl['layer']}: {cl['name']}")
    lines.append("")
    lines.append("Extension sets (two-stage admission/defeat):")
    for name, fb in c["fibres"].items():
        lines.append(f"  {name}: {fb['extensions']}  metamorphic={fb['metamorphic_invariant']}")
    lines.append("")
    lines.append("Σ₀ subsignature: " + ", ".join(c["sigma0"]["sorts"]) +
                 " / relations: " + ", ".join(c["sigma0"]["relations"]) +
                 f"  embedding_ok={c['sigma0']['embedding_ok']}")
    lines.append("")
    mg = c["menger"]
    lines.append(f"Menger independence: κ={mg['vertex_connectivity']}, k={mg['k_threshold']}, "
                 f"certify={mg['certify']}, tawātur={mg['is_tawatur']}")
    lines.append("")
    lines.append("Open points:")
    for x in c["open_points"]:
        lines.append(f"  open  {x}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Build and verify the cosmic al-Fātiḥa model.")
    ap.add_argument("--reading", default="asim.hafs")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    c = cosmic(a.reading)
    c["verify_cosmic"] = verify_cosmic(c)
    print(json.dumps(c, ensure_ascii=False, indent=1) if a.json else report_cosmic(c))
    return 0 if all(c["verify_cosmic"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
