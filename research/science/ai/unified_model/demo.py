#!/usr/bin/env python3
"""Runnable demonstration and verifier for the unified mathematical model.

Run:

    python3 -m unified_model.demo

It prints (1) the primitive proofs, (2) the base-space inventory, (3) a full
evaluation across all domains with its audit trail, and (4) a worked example
that mirrors real subsystems (a faraid awl case, a qiraat BFT case, a zakat
redistribution, a provenance chain), then asserts the model's theorems.
"""

from __future__ import annotations

from fractions import Fraction

from research.science.ai.unified_model.primitives import verify_all, PRIMITIVE_REGISTRY
from research.science.ai.unified_model import UnifiedMathModel


def _hr(title: str) -> None:
    print("\n" + "=" * 64)
    print(title)
    print("=" * 64)


def main() -> int:
    _hr("1. PRIMITIVE PROOFS (layer 2)")
    proofs = verify_all()
    for name, passed in proofs.items():
        dim = PRIMITIVE_REGISTRY[name].dimension
        print(f"  [{'OK' if passed else 'FAIL'}] {name:<26} ({dim})")
    assert all(proofs.values()), "a primitive proof failed"

    model = UnifiedMathModel()
    _hr("2. BASE SPACE (layer 1)")
    print(model.report())

    _hr("3. WORKED CROSS-DOMAIN EVALUATION (layer 4)")
    context = {
        # faraid: husband + 2 sisters + mother -> awl case (shares exceed 1)
        "shares": [Fraction(1, 2), Fraction(2, 3), Fraction(1, 6)],
        # zakat: heterogeneous wealth, full 2.5% applied above nisab 0
        "before": [1_000, 10_000, 100_000, 1_000_000],
        # qiraat: 20 independent chains, 3 dissenters (within f=6)
        "n": 20, "faults": 3,
        # provenance: three sources of decreasing authority
        "weights": [0.95, 0.85, 0.80],
        # reasoning audit: four steps
        "steps": [0.95, 0.90, 0.85, 0.80],
        # homology: triangle boundary -> chi = 0 -> balance 1
        "simplex_dims": [0, 0, 0, 1, 1, 1],
        # dhikr: tightly clustered phases -> high coherence
        "phases": [0.0, 0.05, 0.10, 0.15, 0.07],
        # interpretation: one dominant reading
        "probabilities": [0.85, 0.10, 0.05],
        # analogy: two relational vectors
        "source": [1.0, 0.0, 1.0], "target": [1.0, 1.0, 0.0],
    }
    result = model.evaluate(context)
    for line in result.trace():
        print("  " + line)
    print(f"\n  fused_score = {result.fused_score}")
    print(f"  coverage    = {result.coverage}")
    print(f"  layers_used = {result.layers_used}")
    print(f"  audit_hash  = {result.audit_hash[:24]}...")

    _hr("4. THEOREM CHECKS")
    assert 0.0 <= result.fused_score <= 1.0, "boundedness (Thm 4.1)"
    print("  [OK] Theorem 4.1 boundedness: 0 <= fused_score <= 1")

    zero = UnifiedMathModel(domains=["claim_provenance"], repo=model.repo)
    z = zero.evaluate({"weights": [0.9, 0.0, 0.7]})
    assert z.fused_score == 0.0, "weakest-link (Thm 4.2)"
    print("  [OK] Theorem 4.2 weakest-link: a zero step zeroes the score")

    assert model.verify(), "model self-verification"
    print("  [OK] RepositoryModel.verify: layer measures partition total bytes")

    m = UnifiedMathModel(domains=["claim_provenance"], repo=model.repo)
    a = m.evaluate({"weights": [0.9, 0.85]}).audit_hash
    b = m.evaluate({"weights": [0.9, 0.85]}).audit_hash
    c = m.evaluate({"weights": [0.9, 0.84]}).audit_hash
    assert a == b and a != c, "audit hash determinism"
    print("  [OK] audit hash is deterministic and change-sensitive")

    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())