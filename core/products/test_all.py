"""
Smoke tests for all 5 products. Run with: python -m products.test_all
"""

import sys
import traceback


def test_claim_provenance():
    from core.products.claim_provenance.engine import ClaimProvenanceEngine, Source
    engine = ClaimProvenanceEngine()
    sources = [
        Source(id="src1", text="Studies show aspirin reduces fever.", authority=0.92,
               recency_score=0.90, domain="healthcare", verified=True),
        Source(id="src2", text="Clinical trials confirm aspirin antipyretic effect.", authority=0.85,
               recency_score=0.80, domain="healthcare"),
    ]
    result = engine.score("Aspirin reduces fever", sources)
    assert result.verdict in ("HIGH", "MEDIUM", "LOW", "UNSUPPORTED")
    assert 0.0 <= result.avg_confidence <= 1.0
    assert result.audit_hash
    print(f"  [claim_provenance] verdict={result.verdict} avg={result.avg_confidence:.3f} ✓")


def test_reasoning_audit():
    from core.products.reasoning_audit.engine import ReasoningAuditEngine
    engine = ReasoningAuditEngine()
    steps = [
        {"description": "Find source", "result": "FDA guideline 21 CFR 314",
         "confidence": 0.95, "step_type": "source_lookup", "source_ref": "21 CFR 314"},
        {"description": "Extract dosing rule", "result": "Max 4g/day for adults",
         "confidence": 0.88, "step_type": "extraction", "source_ref": "21 CFR 314 §4.2"},
        {"description": "Apply to patient weight", "result": "60mg/kg → 3.6g/day",
         "confidence": 0.70, "step_type": "inference"},
        {"description": "Check renal function adjustment", "result": "eGFR > 60 — no adjustment",
         "confidence": 0.55, "step_type": "verification"},
    ]
    result = engine.audit("What is the correct dose?", "3.6g/day is safe", steps)
    assert result.verdict in ("TRUSTWORTHY", "REVIEW", "REJECT")
    assert result.weakest_step_number > 0
    print(f"  [reasoning_audit] verdict={result.verdict} chain={result.chain_confidence:.3f} "
          f"weakest=step{result.weakest_step_number} ✓")


def test_interpretation_scanner():
    from core.products.interpretation_scanner.engine import InterpretationScannerEngine
    engine = InterpretationScannerEngine()
    interpretations = [
        {"reading": "Clause applies to all digital assets", "confidence": 0.82,
         "supporting_conditions": ["asset is digital", "transfer is electronic"],
         "supporting_sources": ["Case A v B 2023"], "contradicting_sources": []},
        {"reading": "Clause applies only to registered securities", "confidence": 0.65,
         "supporting_conditions": ["asset is SEC-registered"],
         "supporting_sources": ["Reg D §230.501"], "contradicting_sources": ["Case A v B 2023"]},
        {"reading": "Clause excludes crypto-assets", "confidence": 0.45,
         "supporting_conditions": ["jurisdiction is EU"],
         "supporting_sources": ["MiCA Art. 3"], "contradicting_sources": []},
    ]
    result = engine.scan(
        input_text="The transfer restrictions apply to all covered financial instruments.",
        interpretations=interpretations,
        domain="legal",
        parameters=["counterparty is EU-based", "asset is a stablecoin"],
    )
    assert result.num_valid_readings >= 1
    assert result.consensus_strength in ("STRONG", "MODERATE", "WEAK", "CONTESTED")
    print(f"  [interpretation_scanner] consensus={result.consensus_strength} "
          f"readings={result.num_valid_readings} disagreement={result.disagreement_score:.3f} ✓")


def test_arabic_nlp():
    from core.products.arabic_nlp.engine import ArabicMorphologicalEngine
    engine = ArabicMorphologicalEngine()
    words = [
        {"word": "دين",   "meaning": "religion / obligation"},
        {"word": "ديان",  "meaning": "creditor"},
        {"word": "مديون", "meaning": "debtor"},
        {"word": "كتاب",  "meaning": "book / decree"},
        {"word": "كاتب",  "meaning": "writer / scribe"},
        {"word": "كتابة", "meaning": "writing / documentation"},
        {"word": "مكتوب", "meaning": "letter / what is written"},
    ]
    result = engine.analyze(words)
    assert result.corpus_size == len(words)
    assert result.unique_roots >= 1
    print(f"  [arabic_nlp] corpus={result.corpus_size} roots={result.unique_roots} "
          f"insights={len(result.structural_insights)} ✓")


def test_analogy_engine():
    from core.products.analogy_engine.engine import (
        StructuralAnalogyEngine, DomainGraph, GraphNode, GraphEdge
    )
    engine = StructuralAnalogyEngine()

    property_graph = DomainGraph(
        name="property_theft",
        domain="property_law",
        nodes=[
            GraphNode(id="owner",  label="Owner",  role="agent"),
            GraphNode(id="object", label="Property", role="object"),
            GraphNode(id="thief",  label="Thief",  role="agent"),
        ],
        edges=[
            GraphEdge(from_node="owner",  to_node="object", relation="owns"),
            GraphEdge(from_node="thief",  to_node="object", relation="takes"),
            GraphEdge(from_node="thief",  to_node="owner",  relation="harms"),
        ],
        source_rule="Taking Owner's Property without consent is theft",
    )

    reputation_graph = DomainGraph(
        name="reputation_slander",
        domain="defamation_law",
        nodes=[
            GraphNode(id="person",     label="Person",     role="agent"),
            GraphNode(id="reputation", label="Reputation", role="object"),
            GraphNode(id="slanderer",  label="Slanderer",  role="agent"),
        ],
        edges=[
            GraphEdge(from_node="person",    to_node="reputation", relation="owns"),
            GraphEdge(from_node="slanderer", to_node="reputation", relation="takes"),
            GraphEdge(from_node="slanderer", to_node="person",     relation="harms"),
        ],
        source_rule="Damaging Person's Reputation without consent is slander",
    )

    result = engine.find_analogies(property_graph, reputation_graph, min_similarity=0.40)
    assert result.num_matches >= 1
    best = result.best_match
    print(f"  [analogy_engine] matches={result.num_matches} "
          f"best_sim={best.structural_similarity:.3f} "
          f"analog='{best.analog_rule}' ✓")


TESTS = [
    ("Claim Provenance",          test_claim_provenance),
    ("Reasoning Audit",           test_reasoning_audit),
    ("Interpretation Scanner",    test_interpretation_scanner),
    ("Arabic NLP",                test_arabic_nlp),
    ("Structural Analogy Engine", test_analogy_engine),
]


if __name__ == "__main__":
    print("\n=== Running all product smoke tests ===\n")
    passed = 0
    failed = 0
    for name, fn in TESTS:
        print(f"[{name}]")
        try:
            fn()
            passed += 1
        except Exception:
            traceback.print_exc()
            failed += 1
        print()

    print(f"=== Results: {passed}/{len(TESTS)} passed ===")
    sys.exit(0 if failed == 0 else 1)
