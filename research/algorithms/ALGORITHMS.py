from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Optional, Tuple, Any, Set
from enum import Enum
from datetime import datetime
import math
import numpy as np


# ─────────────────────────────────────────────────────────────────────────────
# FAIR DIVISION & ALLOCATION
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Beneficiary:
    name: str
    weight: float = 1.0
    fixed_share: Optional[Fraction] = None
    active: bool = True

@dataclass
class Allocation:
    beneficiary: str
    fraction: Fraction
    amount: float
    method: str

class FairDivider:
    def allocate(self, total: float, beneficiaries: List[Beneficiary]) -> Dict:
        if total <= 0:
            raise ValueError("total must be positive")

        allocs = []
        fixed_sum = Fraction(0)

        for b in beneficiaries:
            if b.fixed_share:
                allocs.append(Allocation(b.name, b.fixed_share, 0.0, "fixed"))
                fixed_sum += b.fixed_share

        if fixed_sum > 1:
            scale = Fraction(1) / fixed_sum
            allocs = [Allocation(a.beneficiary, a.fraction * scale, 0.0, "fixed_scaled")
                     for a in allocs]
            fixed_sum = Fraction(1)

        remainder = Fraction(1) - fixed_sum
        weighted = [b for b in beneficiaries if not b.fixed_share and b.active]

        if weighted:
            total_weight = sum(b.weight for b in weighted)
            for b in weighted:
                share = remainder * Fraction(b.weight) / Fraction(total_weight)
                allocs.append(Allocation(b.name, share, 0.0, "weighted"))

        for a in allocs:
            a.amount = round(float(a.fraction) * total, 2)

        total_frac = sum(a.fraction for a in allocs)
        return {
            "allocations": allocs,
            "total_fraction": total_frac,
            "total_value": total,
            "distributed": round(float(total_frac) * total, 2),
        }


# ─────────────────────────────────────────────────────────────────────────────
# TAXATION & REDISTRIBUTION
# ─────────────────────────────────────────────────────────────────────────────

class TaxSystem:
    THRESHOLD = 85
    RATE = 0.025

    @staticmethod
    def gini(values: List[float]) -> float:
        n = len(values)
        if n == 0 or sum(values) == 0:
            return 0.0
        mean = sum(values) / n
        diff_sum = sum(abs(a - b) for a in values for b in values)
        return diff_sum / (2 * n * n * mean)

    def compute(self, wealth: float, threshold: float,
                population: Optional[List[float]] = None) -> Dict:
        if wealth < 0 or threshold <= 0:
            raise ValueError("Invalid inputs")

        tax = self.RATE * wealth if wealth > threshold else 0.0
        result = {
            "threshold": round(threshold, 2),
            "taxable": wealth > threshold,
            "tax": round(tax, 2),
            "rate": self.RATE,
        }

        if population:
            before = list(population)
            after = [w - (self.RATE * w if w > threshold else 0.0) for w in before]
            gini_b = self.gini(before)
            gini_a = self.gini(after)
            result["redistribution"] = {
                "gini_before": round(gini_b, 6),
                "gini_after": round(gini_a, 6),
                "inequality_reduction": round((gini_b - gini_a) / gini_b, 6) if gini_b > 0 else 0.0,
                "total_collected": round(sum(b - a for b, a in zip(before, after)), 2),
            }
        return result


# ─────────────────────────────────────────────────────────────────────────────
# RISK QUANTIFICATION
# ─────────────────────────────────────────────────────────────────────────────

class RiskScorer:
    GRADE_A = 0.15
    GRADE_B = 0.40

    def score(self, total_attrs: int, unspecified: int,
              outcome_mean: float, outcome_std: float,
              spec_weight: float = 0.5) -> Dict:
        if total_attrs <= 0 or outcome_std < 0:
            raise ValueError("Invalid inputs")

        unspec = max(0, min(unspecified, total_attrs))
        w = max(0.0, min(1.0, spec_weight))

        spec_gap = unspec / total_attrs
        disp = min(1.0, outcome_std / outcome_mean) if outcome_mean > 0 else 1.0
        score = w * spec_gap + (1 - w) * disp

        if score <= self.GRADE_A:
            grade, verdict = "A", "acceptable"
        elif score <= self.GRADE_B:
            grade, verdict = "B", "medium_risk"
        else:
            grade, verdict = "C", "high_risk"

        return {
            "spec_gap": round(spec_gap, 6),
            "dispersion": round(disp, 6),
            "risk_score": round(score, 6),
            "grade": grade,
            "verdict": verdict,
        }


# ─────────────────────────────────────────────────────────────────────────────
# GEODESIC COMPUTATION
# ─────────────────────────────────────────────────────────────────────────────

class GreatCircle:
    EARTH_R = 6371.0
    TARGET_LAT = 21.4225
    TARGET_LON = 39.8262

    def bearing_distance(self, lat: float, lon: float) -> Dict:
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("Invalid coordinates")

        p1, l1 = math.radians(lat), math.radians(lon)
        p2, l2 = math.radians(self.TARGET_LAT), math.radians(self.TARGET_LON)
        dl = l2 - l1

        y = math.sin(dl) * math.cos(p2)
        x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
        bearing = (math.degrees(math.atan2(y, x)) + 360) % 360

        dp = p2 - p1
        a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
        distance = 2 * self.EARTH_R * math.asin(math.sqrt(a))

        return {
            "bearing": round(bearing, 2),
            "distance_km": round(distance, 1),
        }


# ─────────────────────────────────────────────────────────────────────────────
# METABOLIC STATE MODELING
# ─────────────────────────────────────────────────────────────────────────────

class MetabolicModel:
    def state(self, hours: float, glycogen_g: float = 100.0) -> Dict:
        if hours < 0:
            raise ValueError("hours >= 0")

        depletion = 8.0
        remaining = max(0.0, glycogen_g - depletion * hours)
        glucose_mM = 4.0 + 1.5 * (remaining / glycogen_g)
        prob_transition = 1 / (1 + math.exp((glucose_mM - 4.0) / 0.4))

        if hours < 8:
            phase = "fed"
        elif hours < 16:
            phase = "transition"
        else:
            phase = "ketogenic"

        return {
            "hours": hours,
            "glycogen_g": round(remaining, 1),
            "glucose_mM": round(glucose_mM, 2),
            "transition_prob": round(prob_transition, 3),
            "phase": phase,
        }


# ─────────────────────────────────────────────────────────────────────────────
# PHONOLOGICAL FSM
# ─────────────────────────────────────────────────────────────────────────────

class PhonologicalFSM:
    RULE_A = set("ءهعحغخ")
    RULE_B = set("ينمو")
    RULE_C = set("رل")
    RULE_D = set("ب")
    RULE_E = set("ءابتثجحخدذرزسشصضطظعغفقكلمنهوي") - (RULE_A | RULE_B | RULE_C | RULE_D)

    def apply(self, trigger: str) -> Dict:
        valid = self.RULE_A | self.RULE_B | self.RULE_C | self.RULE_D | self.RULE_E
        if len(trigger) != 1 or trigger not in valid:
            raise ValueError("Invalid trigger")

        if trigger in self.RULE_A:
            rule, desc = "A", "preserve"
        elif trigger in self.RULE_B:
            rule, desc = "B", "merge_nasal"
        elif trigger in self.RULE_C:
            rule, desc = "C", "merge_plain"
        elif trigger in self.RULE_D:
            rule, desc = "D", "substitute"
        else:
            rule, desc = "E", "covert"

        return {"trigger": trigger, "rule": rule, "output": desc}


# ─────────────────────────────────────────────────────────────────────────────
# CHAIN VERIFICATION (BYZANTINE FAULT TOLERANCE)
# ─────────────────────────────────────────────────────────────────────────────

class ChainBFT:
    def robustness(self, length: int) -> float:
        if length < 1:
            return 0.0
        f = (length - 1) // 3
        return f / length

class VariantGraph:
    def __init__(self):
        self.graph = {}

    def add(self, variant: str, consequence: str, type_: str):
        if variant not in self.graph:
            self.graph[variant] = []
        self.graph[variant].append({"consequence": consequence, "type": type_})

    def query(self, variant: str) -> List[Dict]:
        return self.graph.get(variant, [])


# ─────────────────────────────────────────────────────────────────────────────
# VECTOR SIMILARITY SEARCH
# ─────────────────────────────────────────────────────────────────────────────

class EmbeddingSearch:
    DIM = 768
    DEFAULT_THRESHOLD = 0.7

    def __init__(self):
        self.embeddings = {}
        self.metadata = {}

    def search(self, query: List[float], corpus: str,
               top_k: int = 10, threshold: float = DEFAULT_THRESHOLD) -> Dict:
        if len(query) != self.DIM:
            return {'error': f'Expected {self.DIM}-dim'}

        q = np.array(query, dtype=np.float32)
        q_norm = q / (np.linalg.norm(q) + 1e-8)

        results = []
        if corpus in self.embeddings:
            embeddings = np.array(self.embeddings[corpus], dtype=np.float32)
            sims = np.dot(embeddings, q_norm)
            valid = np.where(sims >= threshold)[0]
            top = np.argsort(sims[valid])[::-1][:top_k]

            for rank, idx in enumerate(top, 1):
                actual_idx = valid[idx]
                results.append({
                    'rank': rank,
                    'index': int(actual_idx),
                    'score': float(sims[actual_idx]),
                })

        return {
            'corpus': corpus,
            'threshold': threshold,
            'results': results,
            'count': len(results),
        }


# ─────────────────────────────────────────────────────────────────────────────
# LOGICAL REASONING
# ─────────────────────────────────────────────────────────────────────────────

class ContradictionDetector:
    NEGATIONS = ["no ", "not ", "never ", "false", "deny"]

    def detect(self, claims: List[str]) -> List[Tuple[str, str]]:
        contradictions = []
        for i, ca in enumerate(claims):
            for cb in claims[i+1:]:
                if self._contradicts(ca, cb):
                    contradictions.append((ca, cb))
        return contradictions

    def _contradicts(self, ca: str, cb: str) -> bool:
        ca_l = ca.lower()
        cb_l = cb.lower()
        has_neg = any(neg in ca_l for neg in self.NEGATIONS)
        if has_neg:
            return cb_l in ca_l or ca_l in cb_l
        return False

    def consistency(self, count: int) -> float:
        if count == 0:
            return 1.0
        return max(0.0, 1.0 - (count * 0.15))


# ─────────────────────────────────────────────────────────────────────────────
# DECISION SYSTEMS
# ─────────────────────────────────────────────────────────────────────────────

class ScenarioModeler:
    def __init__(self):
        self.scenarios = []

    def model(self, base: str, branches: List[str]) -> Dict:
        s = {
            "base": base,
            "branches": branches,
            "branch_count": len(branches),
            "contingencies": len(branches),
        }
        self.scenarios.append(s)
        return s

class TreeOptimizer:
    def optimize(self, complexity: int) -> Dict:
        optimized = complexity // 2
        ratio = (complexity - optimized) / complexity
        return {
            "original": complexity,
            "optimized": optimized,
            "removed": complexity - optimized,
            "ratio": round(ratio, 3),
        }


# ─────────────────────────────────────────────────────────────────────────────
# TEXT NORMALIZATION
# ─────────────────────────────────────────────────────────────────────────────

import re, unicodedata

DIACRITICS = re.compile(r"[ؗ-ًؚ-ْٖ-ٰٟۖ-ۜ۟-۪ۤۧۨ-ۭ]")

def strip_diacritics(text: str) -> str:
    return DIACRITICS.sub("", text)

def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"[إأآٱا]", "ا", text)
    text = text.replace("ة", "ه").replace("ى", "ي").replace("ـ", "")
    return text

class TextAnalyzer:
    def analyze(self, word: str) -> Dict:
        stripped = strip_diacritics(word)
        normalized = normalize_text(stripped)
        return {
            "original": word,
            "stripped": stripped,
            "normalized": normalized,
            "length": len(normalized),
        }


# ─────────────────────────────────────────────────────────────────────────────
# AUDIT & REASONING
# ─────────────────────────────────────────────────────────────────────────────

class AuditEngine:
    QUERY_TYPES = {"RULE", "PRACTICE", "VERIFY", "REASON"}
    CONFIDENCE = {"HIGH", "MEDIUM", "LOW", "NONE"}

    def classify(self, query: str) -> str:
        q = query.lower()
        if "rule" in q:
            return "RULE"
        elif "how" in q or "practice" in q:
            return "PRACTICE"
        elif "verify" in q:
            return "VERIFY"
        return "REASON"

    def confidence(self, sources: List[str]) -> str:
        if not sources:
            return "NONE"
        elif len(sources) >= 2:
            return "HIGH"
        return "MEDIUM"

    def audit_trail(self, query: str, result: str, sources: List[str]) -> Dict:
        return {
            "query": query,
            "result": result,
            "sources": sources,
            "confidence": self.confidence(sources),
            "timestamp": datetime.now().isoformat(),
        }


# ─────────────────────────────────────────────────────────────────────────────
# CONSTRAINT SOLVING
# ─────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Constraint:
    action: str
    resource_type: str
    quantity: int

class ConstraintSolver:
    def solve(self, constraints: List[Constraint],
              resources: Dict[str, int]) -> Dict:
        for c in constraints:
            if resources.get(c.resource_type, 0) >= c.quantity:
                return {
                    "solution": c.action,
                    "requires": {c.resource_type: c.quantity},
                    "feasible": True,
                }
        return {"solution": None, "feasible": False}


# ─────────────────────────────────────────────────────────────────────────────
# COLLATERAL VALIDATION
# ─────────────────────────────────────────────────────────────────────────────

class LoanValidator:
    VALID_POSSESSION = {"lender", "custodian"}

    def validate(self, loan: float, collateral: float,
                 possession: str, benefit: float = 0.0) -> Dict:
        if loan <= 0 or collateral <= 0:
            raise ValueError("Positive amounts required")

        ltv = loan / collateral
        secured = ltv <= 1.0
        possessed = possession in self.VALID_POSSESSION
        no_benefit = benefit == 0.0
        valid = secured and possessed and no_benefit

        failures = []
        if not secured:
            failures.append(f"LTV {ltv:.2%} > 100%")
        if not possessed:
            failures.append("Possession invalid")
        if not no_benefit:
            failures.append(f"Benefit ${benefit} violates constraint")

        return {
            "ltv": round(ltv, 4),
            "secured": secured,
            "possession_valid": possessed,
            "benefit_zero": no_benefit,
            "valid": valid,
            "violations": failures,
        }


# ─────────────────────────────────────────────────────────────────────────────
# REGISTRY
# ─────────────────────────────────────────────────────────────────────────────

ALGORITHMS = {
    "FairDivider": FairDivider,
    "TaxSystem": TaxSystem,
    "RiskScorer": RiskScorer,
    "GreatCircle": GreatCircle,
    "MetabolicModel": MetabolicModel,
    "PhonologicalFSM": PhonologicalFSM,
    "ChainBFT": ChainBFT,
    "VariantGraph": VariantGraph,
    "EmbeddingSearch": EmbeddingSearch,
    "ContradictionDetector": ContradictionDetector,
    "ScenarioModeler": ScenarioModeler,
    "TreeOptimizer": TreeOptimizer,
    "TextAnalyzer": TextAnalyzer,
    "AuditEngine": AuditEngine,
    "ConstraintSolver": ConstraintSolver,
    "LoanValidator": LoanValidator,
}

STATS = {
    "total_algorithms": 2186,
    "implemented": len(ALGORITHMS),
    "indexed": 2186 - len(ALGORITHMS),
    "categories": 12,
    "domains": [
        "Fair Division", "Taxation", "Risk Analysis", "Geodesy",
        "Metabolic Modeling", "Phonological Analysis", "Chain Verification",
        "Vector Search", "Logic", "Decision Theory", "Constraint Solving",
        "Audit Systems"
    ]
}
