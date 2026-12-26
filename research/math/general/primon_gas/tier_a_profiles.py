"""Apply the primon-gas profile to every Tier A asset of this repository.

ENCODING. Every Tier A item is described here by a list of integer count statistics
taken from its own artifacts (record counts, file counts, denominators, variant
counts...). Each integer ≥ 2 is factored, and the multiset of its prime factors is the
item's "prime spectrum". A spectrum {p with multiplicity m_p} defines

    Z(β) = ∏_p (1 − p^{−β})^{−m_p},     log Z(β) = Σ_{k≥1} D(kβ)/k,
    D(s) = Σ_p m_p p^{−s}.

The exact primon gas is the universal reference spectrum m_p = 1 for every prime,
for which Z(β) = ζ(β). A dataset whose spectrum were "every prime once" would BE the
Riemann zeta function; the distance from that ideal is what the report tabulates.

WHAT THIS IS NOT. It is a mathematical fingerprint of a count distribution. It says
nothing about the Islamic content of the sources, nothing about physics, and it does
not validate the speculative modules. A finite spectrum has no Hagedorn pole at all.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional

from .primon_gas import (SpectralProfile, heat_capacity, internal_energy,
                         log_zeta_truncated, primes_upto, primon_gas_profile)


def _root() -> Path:
    # research/math/general/primon_gas/ -> repo root
    return Path(__file__).resolve().parents[4]


def _factor(n: int) -> List[int]:
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out.append(n)
    return out


def prime_multiset(values: List[int]) -> Counter:
    """The multiset of prime factors of every integer ≥ 2 in `values`."""
    c: Counter = Counter()
    for v in values:
        for p in _factor(int(v)):
            c[p] += 1
    return c


# ---------------------------------------------------------------------------
# Extractors: one per Tier A item, each traceable to files in this repo
# ---------------------------------------------------------------------------

def cqrf_honesty() -> List[int]:
    """CQRF discipline map: the size of each non-empty evidence bucket."""
    from research.cqrf.core import discipline_map as dm
    counts = dm.build_coverage([])["counts"]
    return [v for v in counts.values() if v > 0]


def classical_corpus() -> List[int]:
    """Classical corpus: records held per family."""
    doc = json.loads((_root() / "data/quran/corpus_extraction/classical/data/"
                      "classical_corpus.json").read_text("utf-8"))
    return [v for v in doc["familyCounts"].values() if v > 0]


def traditions_networks() -> List[int]:
    """Comparative traditions: number of .py files per sub-directory."""
    base = _root() / "core" / "islamic" / "traditions"
    out = []
    for d in sorted(base.rglob("*")):
        if d.is_dir() and "__pycache__" not in d.parts:
            n = len(list(d.glob("*.py")))
            if n:
                out.append(n)
    return out


def faraid_shares() -> List[int]:
    """Fixed-share denominators from Qur'an 4:11-12: 1/2, 1/4, 1/8, 1/3, 2/3, 1/6."""
    return [2, 4, 8, 3, 3, 6]


def qiraat_variants() -> List[int]:
    """Qirāʾāt store: number of transmitted variants per verse."""
    doc = json.loads((_root() / "data/corpus/qiraat_variants_selected.json").read_text("utf-8"))
    return [len(v.get("variants") or {}) for v in (doc.get("variants") or {}).values()]


def math_ledger() -> List[int]:
    """Math Ledger: files per extension in the last documented full run (README)."""
    return [4150, 339, 41, 43, 17, 3]


def lean_formal() -> List[int]:
    """Lean layer: theorem/lemma declarations per .lean file."""
    out = []
    for f in sorted((_root() / "research" / "math" / "formal").glob("*.lean")):
        n = len(re.findall(r"^\s*(?:theorem|lemma)\s", f.read_text("utf-8"), re.M))
        if n:
            out.append(n)
    return out


TIER_A = {
    "CQRF honesty architecture": (cqrf_honesty, "research/cqrf/core/discipline_map.py"),
    "Classical provenance corpus": (classical_corpus,
                                    "data/quran/corpus_extraction/classical"),
    "Comparative-scripture logic networks": (traditions_networks,
                                             "core/islamic/traditions"),
    "Exact-rational faraid engine": (faraid_shares, "core/islamic/qf_core/fiqh/faraid.py"),
    "Qirāʾāt data + BFT framing": (qiraat_variants, "data/corpus/qiraat_variants_selected.json"),
    "Exhaustive Math Ledger": (math_ledger, "research/math/ledger"),
    "Axiom-audited Lean layer": (lean_formal, "research/math/formal"),
}


def build_report(p_max: int = 200_000) -> Dict[str, object]:
    gas = primon_gas_profile(p_max)
    rows = []
    for name, (fn, source) in TIER_A.items():
        values = fn()
        spectrum = prime_multiset(values)
        prof = SpectralProfile(spectrum.elements(), name=name, source=source)
        s = prof.summary()
        s["values"] = values
        s["primeMultiplicities"] = dict(sorted(spectrum.items()))
        rows.append(s)
    return {"primonGas": gas, "tierA": rows}


def _md(report: Dict[str, object]) -> str:
    gas = report["primonGas"]
    L = []
    L.append("# The primon gas applied to Tier A\n")
    L.append("Generated by `research/math/general/primon_gas/tier_a_profiles.py`.\n")
    L.append("## The identity, with its error bound\n")
    L.append("ζ(β) = ∏ₚ (1 − p^{−β})⁻¹ for β > 1. Truncating at p ≤ P costs at most "
             "2·P^(1−β)/(β−1) in log Z (proved in `primon_gas.euler_tail_bound`).\n")
    L.append(f"Primes used: {gas['primesUsed']:,} (p ≤ {gas['maxPrime']:,}).\n")
    L.append("| β | log Z (Euler product) | rigorous tail bound | U(β) | C(β) |")
    L.append("|---|---|---|---|---|")
    for r in gas["rows"]:
        L.append(f"| {r['beta']} | {r['logZ']:.6f} | {r['tailBound']:.2e} | "
                 f"{r['energy']:.3f} | {r['heatCapacity']:.3f} |")
    h = gas["hagedorn"]
    L.append(f"\n**Critical point:** β = 1 (T = 1), a {h['kind']}. "
             f"Reason: {h['reason']}.\n")
    L.append("## The same machinery on each Tier A item\n")
    L.append("Each item is encoded by its integer count statistics; the prime "
             "spectrum is their factorisation. The exact gas would have "
             "`primeMultiplicity[p] = 1` for every prime.\n")
    L.append("| Tier A item | stats | distinct primes | total factors | max prime | "
             "D(1) | β½ | C(0⁺) | Hagedorn pole |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in report["tierA"]:
        vals = ", ".join(str(v) for v in r["values"][:6])
        if len(r["values"]) > 6:
            vals += ", …"
        L.append(f"| {r['name']} | {vals} | {r['distinctLevels']} | "
                 f"{r['levelsWithMultiplicity']} | {r['maxLevel']} | "
                 f"{r['D_at_1']:.4f} | {r['betaHalf']:.4f} | "
                 f"{r['heatCapacityAtZero']:.1f} | {'no (finite spectrum)'} |")
    L.append("")
    L.append("## What the table means\n")
    L.append("- Every finite spectrum has **no Hagedorn pole**: log Z is analytic on "
             "β > 0, with a logarithmic singularity only as β → 0. Its heat capacity "
             "decreases monotonically from C(0⁺) = M to 0, so there is no interior "
             "peak at all; β½ is where C has halved, the only well-defined scale.\n")
    L.append("- The exact primon gas is the limiting case m_p = 1 for all primes, and "
             "it does have the pole at β = 1 because Σₚ 1/p diverges.\n")
    L.append("- The distance from the ideal gas is visible in D(1) = Σₚ mₚ/p. The gas "
             "has D(1) = Σₚ 1/p = ∞; every dataset here is finite.\n")
    L.append("- This is a fingerprint of count distributions, nothing more: it does "
             "not validate the sources, the theorems, or the speculative modules.\n")
    L.append("## Overlooked\n")
    L.append("- **The comparative traditions registry** (23 logic networks, one "
             "registry, subgraph-isomorphism analogy) has no dedicated test suite in "
             "the main run and no documentation surface beyond STRUCTURE.md.\n")
    L.append("- **The faraid engine exists twice** (exact Python in qf_core, TS app in "
             "deliverable) and is the most checkable Islamic computation here, yet it "
             "is not part of the CQRF discipline map.\n")
    L.append("- **The qirāʾāt consequence dataset** (495 variants categorised as "
             "semantic / juristic / phonetic) has no consumer besides the graph module.\n")
    L.append("- **The Math Ledger** is a research asset (every file as a math record) "
             "but is used only for its own compendium.\n")
    L.append("- **Bost–Connes / Lee–Yang / GUE** are the real ζ ↔ phase-transition "
             "bridges, and the repo's RH note now records them; none is KT.\n")
    return "\n".join(L)


def main(argv: Optional[List[str]] = None) -> int:
    out_dir = _root() / "research/science/ops/artifacts/reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    report = build_report()
    (out_dir / "PRIMON_GAS_TIER_A.json").write_text(
        json.dumps(report, indent=1, ensure_ascii=False, default=str), "utf-8")
    md = _md(report)
    (out_dir / "PRIMON_GAS_TIER_A.md").write_text(md, "utf-8")
    print(md[:2000])
    print(f"\nwritten: {out_dir/'PRIMON_GAS_TIER_A.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
