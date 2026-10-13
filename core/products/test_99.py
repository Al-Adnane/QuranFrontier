"""
Smoke test all 99 generated products.
python3 -m products.test_99
"""

import sys, traceback, importlib
from .catalog import PRODUCTS

# ── minimal stub payloads per engine ────────────────────────────────────────

CLAIM_PAYLOAD = {
    "claim": "This is a test claim",
    "sources": [
        {"id": "s1", "text": "Source text A", "authority": 0.85,
         "recency_score": 0.90, "domain": "test", "verified": True},
        {"id": "s2", "text": "Source text B", "authority": 0.70,
         "recency_score": 0.80, "domain": "test"},
    ],
}

AUDIT_PAYLOAD = {
    "question": "Is this claim valid?",
    "answer": "Yes it is valid",
    "steps": [
        {"description": "Find source", "result": "Found ref A",
         "confidence": 0.90, "step_type": "source_lookup", "source_ref": "Ref A"},
        {"description": "Apply rule", "result": "Rule applies",
         "confidence": 0.75, "step_type": "inference"},
        {"description": "Verify", "result": "Verified",
         "confidence": 0.60, "step_type": "verification"},
    ],
}

SCAN_PAYLOAD = {
    "input_text": "The provision applies to all covered entities.",
    "interpretations": [
        {"reading": "Broad application to all entities", "confidence": 0.80,
         "supporting_conditions": ["entity is covered"], "supporting_sources": ["Source A"]},
        {"reading": "Narrow application to registered entities only", "confidence": 0.60,
         "supporting_conditions": ["entity is registered"], "supporting_sources": ["Source B"],
         "contradicting_sources": ["Source A"]},
    ],
    "parameters": ["entity is non-profit", "jurisdiction is EU"],
}

ARABIC_PAYLOAD = {
    "words": [
        {"word": "كتاب", "meaning": "book"},
        {"word": "كاتب", "meaning": "writer"},
        {"word": "مكتوب", "meaning": "written/letter"},
        {"word": "دين", "meaning": "religion/debt"},
        {"word": "ديان", "meaning": "creditor"},
    ],
}

ANALOGY_PAYLOAD = {
    "source_graph": {
        "name": "source", "domain": "test",
        "nodes": [
            {"id": "a", "label": "Owner",  "role": "agent", "attributes": {}},
            {"id": "b", "label": "Object", "role": "object", "attributes": {}},
        ],
        "edges": [{"from_node": "a", "to_node": "b", "relation": "owns", "weight": 1.0}],
        "source_rule": "Owner owns Object",
    },
    "target_graph": {
        "name": "target", "domain": "test",
        "nodes": [
            {"id": "x", "label": "Person",     "role": "agent", "attributes": {}},
            {"id": "y", "label": "Reputation", "role": "object", "attributes": {}},
        ],
        "edges": [{"from_node": "x", "to_node": "y", "relation": "owns", "weight": 1.0}],
        "source_rule": "Person owns Reputation",
    },
    "min_similarity": 0.40,
}

ENGINE_PAYLOADS = {
    "claim_provenance":       CLAIM_PAYLOAD,
    "reasoning_audit":        AUDIT_PAYLOAD,
    "interpretation_scanner": SCAN_PAYLOAD,
    "arabic_nlp":             ARABIC_PAYLOAD,
    "analogy_engine":         ANALOGY_PAYLOAD,
}

REQUIRED_KEYS = {
    "claim_provenance":       {"verdict", "avg_confidence", "audit_hash"},
    "reasoning_audit":        {"verdict", "chain_confidence", "weakest_step_number"},
    "interpretation_scanner": {"consensus_strength", "disagreement_score"},
    "arabic_nlp":             {"unique_roots", "clusters"},
    "analogy_engine":         {"num_matches", "recommendation"},
}


def check_product(p: dict) -> tuple:
    slug = p["slug"]
    engine = p["engine"]
    try:
        mod = importlib.import_module(f"core.products.{slug}.product_engine")
        payload = ENGINE_PAYLOADS[engine]
        result = mod.run(**payload)
        for key in REQUIRED_KEYS[engine]:
            assert key in result, f"Missing key '{key}' in result"
        return (slug, True, None)
    except Exception as e:
        return (slug, False, traceback.format_exc())


if __name__ == "__main__":
    print(f"\n=== Smoke testing all {len(PRODUCTS)} products ===\n")
    passed = []
    failed = []
    for p in PRODUCTS:
        slug, ok, err = check_product(p)
        if ok:
            passed.append(slug)
            print(f"  ✓ {slug}")
        else:
            failed.append((slug, err))
            print(f"  ✗ {slug}")

    print(f"\n=== {len(passed)}/{len(PRODUCTS)} passed ===")
    if failed:
        print("\nFailed products:")
        for slug, err in failed:
            print(f"\n--- {slug} ---")
            print(err)
    sys.exit(0 if not failed else 1)
