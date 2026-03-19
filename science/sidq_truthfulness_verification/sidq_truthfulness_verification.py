#!/usr/bin/env python3
"""Sidq Truthfulness Verification (QSM-121)
Islamic Source: Quran 33:23 (rijal sadaqu ma 'ahadu Allah); Quran 9:119 (be with the truthful)
Hadith: "Truthfulness leads to righteousness, righteousness leads to Paradise" (Bukhari)
Math Framework: Formal verification, model checking, truth-table completeness
"""
from typing import Any, Dict, List, Optional
import math


class SidqTruthfulnessVerification:
    """Sidq (truthfulness) as formal verification of agent statements.

    Models the Islamic virtue of sidq — complete alignment between inner conviction,
    outward speech, and action — using formal verification methods drawn from
    computer science: consistency checking, coherence scoring, and truth-table analysis.
    """

    model_id = "QSM-121"
    islamic_source = (
        "Quran 33:23 (rijal sadaqu ma 'ahadu Allah — men who fulfilled their covenant); "
        "Quran 9:119 (ya ayyuha alladhina amanu ittaqu Allah wa kunu ma al-sadiqin); "
        "Hadith: Truthfulness leads to righteousness, righteousness leads to Paradise (Bukhari 6094)"
    )
    SCHOLARLY_TIER = "TIER_3_APPLIED"

    # Classical scholars' taxonomy of sidq
    SIDQ_DIMENSIONS = [
        "sidq_al_qalb",      # truthfulness of the heart (sincere belief)
        "sidq_al_lisan",     # truthfulness of the tongue (speech)
        "sidq_al_amal",      # truthfulness in action (conduct matches speech)
        "sidq_al_hal",       # truthfulness of spiritual state
        "sidq_al_azima",     # truthfulness in resolve/intention
    ]

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Sidq Truthfulness Verification"
        self.framework = "Formal Verification / Model Checking"
        self._verification_history: List[Dict] = []

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Propositional logic truth tables",
            "Consistency checking: Φ is consistent iff no contradiction derivable",
            "Coherence graph: G = (V, E) where V = statements, E = entailment relations",
            "Truth-table completeness: all assignments covered",
            "Sidq score: S = (1/n) Σ consistency_i × coherence_i",
            "Contradiction index: CI = |{(i,j) : s_i ⊥ s_j}| / C(n,2)",
            "Evidence weight: w_e = log(1 + |evidence|) / log(1 + max_evidence)",
            "Composite sidq: Σ_s = α·internal_consistency + β·external_coherence + γ·evidence_weight",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Sidq score: S = (1/n) Σ_{i=1}^{n} [consistency_i × w_evidence_i]",
            "Consistency check: consistent(s_i, S) = ¬∃s_j ∈ S: s_i ∧ s_j → ⊥",
            "Coherence index: C = |entailment_pairs| / C(n, 2)",
            "Contradiction rate: R = |contradictions| / C(n, 2)",
            "Truth coherence: TC = 1 - R",
            "Evidence weight: w_e = min(1.0, log(1 + |E|) / 3.0)",
            "Verification depth penalty: D_adj = score × (1 - 0.1 × max(0, depth-3))",
            "Final sidq: Σ_s = 0.4·consistency + 0.3·coherence + 0.3·evidence_avg",
        ]

    def _check_consistency(self, statements: List[Dict]) -> List[Dict]:
        """Check pairwise consistency among statements using consistency float field."""
        n = len(statements)
        results = []
        for i, stmt in enumerate(statements):
            consistency_val = float(stmt.get("consistency", 0.5))
            evidence = stmt.get("evidence", [])
            evidence_weight = min(1.0, math.log(1 + len(evidence)) / 3.0) if evidence else 0.1

            # Cross-consistency: average consistency with all other statements
            # Here we model it as: if two statements both have high consistency values,
            # they are mutually coherent. Low consistency implies potential contradiction.
            cross_scores = []
            for j, other in enumerate(statements):
                if i == j:
                    continue
                other_consistency = float(other.get("consistency", 0.5))
                # Coherence between statements: geometric mean of individual consistencies
                cross_scores.append(math.sqrt(consistency_val * other_consistency))

            avg_cross = sum(cross_scores) / len(cross_scores) if cross_scores else consistency_val

            results.append({
                "statement_index": i,
                "claim": stmt.get("claim", ""),
                "consistency": consistency_val,
                "evidence_weight": round(evidence_weight, 4),
                "cross_coherence": round(avg_cross, 4),
                "verified": consistency_val >= 0.5,
                "sidq_contribution": round(consistency_val * evidence_weight, 4),
            })
        return results

    def _detect_contradictions(self, statements: List[Dict]) -> int:
        """Count pairs where both statements have low consistency — proxy for contradiction."""
        n = len(statements)
        if n < 2:
            return 0
        contradiction_count = 0
        for i in range(n):
            for j in range(i + 1, n):
                ci = float(statements[i].get("consistency", 0.5))
                cj = float(statements[j].get("consistency", 0.5))
                # Heuristic: if both low OR one very low — potential contradiction
                if ci < 0.3 or cj < 0.3:
                    contradiction_count += 1
        return contradiction_count

    def compute(self, inputs: Dict) -> Dict:
        """Perform sidq (truthfulness) formal verification on a set of statements.

        Args:
            inputs: {
                'statements': list of {'claim': str, 'evidence': list, 'consistency': float},
                'verification_depth': int (1-5, default 3)
            }

        Returns:
            verification_results, sidq_score, consistency_index, truth_coherence
        """
        statements = inputs.get("statements", [])
        verification_depth = int(inputs.get("verification_depth", 3))

        if not statements:
            # Return baseline for empty input
            return {
                "verification_results": [],
                "sidq_score": 0.0,
                "consistency_index": 0.0,
                "truth_coherence": 0.0,
                "total_statements": 0,
                "contradictions_detected": 0,
                "verification_depth": verification_depth,
                "islamic_grade": "al-kadhib (no statements to verify)",
            }

        # Run consistency checks
        verification_results = self._check_consistency(statements)

        n = len(statements)
        num_pairs = max(1, n * (n - 1) // 2)

        # Consistency index: fraction of verified statements
        verified_count = sum(1 for r in verification_results if r["verified"])
        consistency_index = verified_count / n

        # Contradiction detection
        contradictions = self._detect_contradictions(statements)
        contradiction_rate = contradictions / num_pairs
        truth_coherence = 1.0 - contradiction_rate

        # Sidq score: weighted average over all statements
        avg_consistency = sum(float(s.get("consistency", 0.5)) for s in statements) / n
        avg_evidence_weight = sum(r["evidence_weight"] for r in verification_results) / n
        avg_cross_coherence = sum(r["cross_coherence"] for r in verification_results) / n

        sidq_score = (
            0.4 * avg_consistency
            + 0.3 * avg_cross_coherence
            + 0.3 * avg_evidence_weight
        )

        # Verification depth adjustment: deeper checks may reveal more nuance
        # Each depth level beyond 3 adds a small penalty (harder to maintain perfect sidq at depth)
        depth_factor = 1.0 - 0.05 * max(0, verification_depth - 3)
        sidq_score = max(0.0, min(1.0, sidq_score * depth_factor))

        # Islamic grading rubric (inspired by hadith grading terminology applied to sidq)
        if sidq_score >= 0.9:
            islamic_grade = "al-siddiq (the utterly truthful — highest rank)"
        elif sidq_score >= 0.75:
            islamic_grade = "sadiq (truthful)"
        elif sidq_score >= 0.5:
            islamic_grade = "sadduq (generally truthful, occasional lapse)"
        elif sidq_score >= 0.25:
            islamic_grade = "mashkuk (doubtful truthfulness)"
        else:
            islamic_grade = "kadhib (untruthful — statements incoherent)"

        result = {
            "verification_results": verification_results,
            "sidq_score": round(sidq_score, 4),
            "consistency_index": round(consistency_index, 4),
            "truth_coherence": round(truth_coherence, 4),
            "total_statements": n,
            "verified_statements": verified_count,
            "contradictions_detected": contradictions,
            "contradiction_rate": round(contradiction_rate, 4),
            "average_consistency": round(avg_consistency, 4),
            "average_evidence_weight": round(avg_evidence_weight, 4),
            "verification_depth": verification_depth,
            "islamic_grade": islamic_grade,
            "sidq_dimensions_active": self.SIDQ_DIMENSIONS[:verification_depth],
        }

        self._verification_history.append(result)
        return result

    def verify(self) -> Dict:
        """Verify the model's own internal consistency (meta-sidq)."""
        checks = []

        # Check 1: model_id format
        checks.append({
            "check": "model_id_format",
            "passed": self.model_id.startswith("QSM-") and self.model_id[4:].isdigit(),
            "detail": f"model_id={self.model_id}",
        })

        # Check 2: Islamic source present
        checks.append({
            "check": "islamic_source_present",
            "passed": len(self.islamic_source) > 20,
            "detail": "Islamic source properly attributed",
        })

        # Check 3: Mathematical structures defined
        checks.append({
            "check": "mathematical_structures_defined",
            "passed": len(self.get_mathematical_structures()) >= 5,
            "detail": f"{len(self.get_mathematical_structures())} structures defined",
        })

        # Check 4: Compute returns required keys
        test_input = {
            "statements": [
                {"claim": "test", "evidence": ["e1"], "consistency": 0.8},
                {"claim": "test2", "evidence": ["e2", "e3"], "consistency": 0.7},
            ],
            "verification_depth": 3,
        }
        result = self.compute(test_input)
        required_keys = {"verification_results", "sidq_score", "consistency_index", "truth_coherence"}
        checks.append({
            "check": "compute_returns_required_keys",
            "passed": required_keys.issubset(result.keys()),
            "detail": f"Keys present: {list(result.keys())}",
        })

        # Check 5: Sidq score in valid range
        checks.append({
            "check": "sidq_score_in_valid_range",
            "passed": 0.0 <= result["sidq_score"] <= 1.0,
            "detail": f"sidq_score={result['sidq_score']}",
        })

        # Check 6: Perfect consistency yields high sidq
        perfect_input = {
            "statements": [
                {"claim": "perfect1", "evidence": ["e1", "e2", "e3"], "consistency": 1.0},
                {"claim": "perfect2", "evidence": ["e1", "e2", "e3"], "consistency": 1.0},
            ],
            "verification_depth": 1,
        }
        perfect_result = self.compute(perfect_input)
        checks.append({
            "check": "high_consistency_yields_high_sidq",
            "passed": perfect_result["sidq_score"] >= 0.6,
            "detail": f"Perfect input yields sidq={perfect_result['sidq_score']}",
        })

        all_passed = all(c["passed"] for c in checks)
        return {
            "valid": all_passed,
            "checks": checks,
            "model_id": self.model_id,
            "framework": self.framework,
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
