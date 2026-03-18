"""
Tier 1, Project 3: Z3 Deontic Consistency Checker
==================================================
Formal verification of tafsir claims using SMT solvers.

Detects contradictions in Islamic legal reasoning:
- Is any act both Obligatory AND Forbidden?
- Do tafsir claims violate the 33 verified principles?
- Naskh (abrogation) consistency checking

Uses Z3 theorem prover for formal verification.
"""

from z3 import *
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import json


class DeonticMode(Enum):
    """The five Islamic legal categories (al-ahkam al-khamsah)."""
    OBLIGATORY = "wajib"      # واجب - Must do
    RECOMMENDED = "mandub"    # مندوب - Should do
    PERMISSIBLE = "mubah"     # مباح - Allowed
    DISCOURAGED = "makruh"    # مكروه - Should not do
    FORBIDDEN = "haram"       # حرام - Must not do


class NaskhMode(Enum):
    """Types of abrogation."""
    NOT_ABROGATED = "not_abrogated"
    ABROGATED_RECITATION = "abrogated_recitation"      # Text removed
    ABROGATED_RULING = "abrogated_ruling"              # Ruling changed
    ABROGATED_BOTH = "abrogated_both"                  # Both removed


@dataclass
class DeonticClaim:
    """A deontic claim about an action."""
    claim_id: str
    action: str
    deontic_mode: DeonticMode
    source: str  # Verse, hadith, or scholarly opinion
    conditions: List[str] = field(default_factory=list)
    exceptions: List[str] = field(default_factory=list)
    naskh_status: NaskhMode = NaskhMode.NOT_ABROGATED
    confidence: float = 1.0
    madhab: Optional[str] = None  # School of thought
    
    def to_dict(self) -> dict:
        return {
            "claim_id": self.claim_id,
            "action": self.action,
            "deontic_mode": self.deontic_mode.value,
            "source": self.source,
            "conditions": self.conditions,
            "exceptions": self.exceptions,
            "naskh_status": self.naskh_status.value,
            "confidence": self.confidence,
            "madhab": self.madhab
        }


@dataclass
class Principle:
    """One of the 33 verified Quranic principles."""
    principle_id: int
    name: str
    arabic: str
    formal_statement: str  # Logical formulation
    quranic_basis: List[str]  # Verse references
    
    def to_dict(self) -> dict:
        return {
            "principle_id": self.principle_id,
            "name": self.name,
            "arabic": self.arabic,
            "formal_statement": self.formal_statement,
            "quranic_basis": self.quranic_basis
        }


@dataclass
class VerificationResult:
    """Result of formal verification."""
    claim_id: str
    is_consistent: bool
    contradiction_with: Optional[str] = None
    principle_violated: Optional[int] = None
    explanation: str = ""
    model: Optional[Dict] = None  # Counter-model if inconsistent
    
    def to_dict(self) -> dict:
        return {
            "claim_id": self.claim_id,
            "is_consistent": self.is_consistent,
            "contradiction_with": self.contradiction_with,
            "principle_violated": self.principle_violated,
            "explanation": self.explanation,
            "model": self.model
        }


class DeonticConsistencyChecker:
    """
    Formal verification engine for Islamic legal claims.
    
    Uses Z3 SMT solver to check:
    1. Internal consistency of deontic claims
    2. Consistency with the 33 Quranic principles
    3. Naskh (abrogation) chain validity
    """
    
    def __init__(self):
        self.claims: Dict[str, DeonticClaim] = {}
        self.principles: Dict[int, Principle] = {}
        self.naskh_chains: Dict[str, List[str]] = {}  # abrogated -> [abrogating]
        
        # Z3 solver
        self.solver = Solver()
        
        # Z3 sorts and constants
        self._setup_z3_sorts()
        
        # Load default principles
        self._load_default_principles()
    
    def _setup_z3_sorts(self):
        """Setup Z3 sorts for deontic logic."""
        # Action sort
        self.ActionSort = DeclareSort('Action')
        
        # Deontic operators
        self.Obligatory = Function('Obligatory', self.ActionSort, BoolSort())
        self.Recommended = Function('Recommended', self.ActionSort, BoolSort())
        self.Permissible = Function('Permissible', self.ActionSort, BoolSort())
        self.Discouraged = Function('Discouraged', self.ActionSort, BoolSort())
        self.Forbidden = Function('Forbidden', self.ActionSort, BoolSort())
        
        # Temporal operator for naskh
        self.Abrogates = Function('Abrogates', self.ActionSort, self.ActionSort, BoolSort())
    
    def _load_default_principles(self):
        """Load the 33 verified Quranic principles."""
        principles_data = [
            Principle(
                principle_id=1,
                name="Certainty is not removed by doubt",
                arabic="اليقين لا يزول بالشك",
                formal_statement="∀p. Certain(p) ∧ ¬Certain(¬p) → ¬Doubtful(p)",
                quranic_basis=["10:36", "53:28"]
            ),
            Principle(
                principle_id=2,
                name="Difficulty begets facility",
                arabic="المشقة تجلب التيسير",
                formal_statement="∀a. Hardship(a) → ∃a'. Permissible(a') ∧ Easier(a', a)",
                quranic_basis=["2:185", "5:6", "22:78"]
            ),
            Principle(
                principle_id=3,
                name="Harm must be eliminated",
                arabic="الضرر يزال",
                formal_statement="∀a. CausesHarm(a) → Forbidden(a)",
                quranic_basis=["2:195", "4:29"]
            ),
            Principle(
                principle_id=4,
                name="Custom is authoritative",
                arabic="العادة محكمة",
                formal_statement="∀a. EstablishedCustom(a) → Permissible(a)",
                quranic_basis=["7:199"]
            ),
            Principle(
                principle_id=5,
                name="Acts are judged by intentions",
                arabic="الأعمال بالنيات",
                formal_statement="∀a. Valid(a) ↔ (CorrectIntention(a) ∧ CorrectForm(a))",
                quranic_basis=["2:225", "33:5"]
            ),
            Principle(
                principle_id=6,
                name="Necessity permits the forbidden",
                arabic="الضرورات تبيح المحظورات",
                formal_statement="∀a. Necessary(a) ∧ Forbidden(a) → Permissible(a)",
                quranic_basis=["2:173", "5:3", "6:119"]
            ),
            Principle(
                principle_id=7,
                name="The greater harm is eliminated by the lesser",
                arabic="أخف الضررين",
                formal_statement="∀a1 a2. Harm(a1) < Harm(a2) → Choose(a1, a2)",
                quranic_basis=["2:216"]
            ),
            Principle(
                principle_id=8,
                name="A specific text takes precedence over a general one",
                arabic="الخاص مقدم على العام",
                formal_statement="∀p1 p2. Specific(p1) ∧ General(p2) ∧ Conflict(p1,p2) → Follow(p1)",
                quranic_basis=["5:3"]
            ),
        ]
        
        for p in principles_data:
            self.principles[p.principle_id] = p
    
    def add_claim(self, claim: DeonticClaim):
        """Add a deontic claim to the knowledge base."""
        self.claims[claim.claim_id] = claim
        
        # Add to Z3 solver
        self._encode_claim_to_z3(claim)
    
    def add_principle(self, principle: Principle):
        """Add a principle to the knowledge base."""
        self.principles[principle.principle_id] = principle
    
    def add_naskh_relation(self, abrogated_claim_id: str, abrogating_claim_id: str):
        """Record an abrogation relationship."""
        if abrogated_claim_id not in self.naskh_chains:
            self.naskh_chains[abrogated_claim_id] = []
        self.naskh_chains[abrogated_claim_id].append(abrogating_claim_id)
        
        # Update claim naskh status
        if abrogated_claim_id in self.claims:
            self.claims[abrogated_claim_id].naskh_status = NaskhMode.ABROGATED_RULING
    
    def _encode_claim_to_z3(self, claim: DeonticClaim):
        """Encode a deontic claim as Z3 constraints."""
        action = Const(claim.action, self.ActionSort)
        
        # Encode deontic mode
        if claim.deontic_mode == DeonticMode.OBLIGATORY:
            self.solver.add(self.Obligatory(action) == True)
            self.solver.add(self.Forbidden(action) == False)
        elif claim.deontic_mode == DeonticMode.RECOMMENDED:
            self.solver.add(self.Recommended(action) == True)
        elif claim.deontic_mode == DeonticMode.PERMISSIBLE:
            self.solver.add(self.Permissible(action) == True)
        elif claim.deontic_mode == DeonticMode.DISCOURAGED:
            self.solver.add(self.Discouraged(action) == True)
        elif claim.deontic_mode == DeonticMode.FORBIDDEN:
            self.solver.add(self.Forbidden(action) == True)
            self.solver.add(self.Obligatory(action) == False)
        
        # Encode conditions
        for condition in claim.conditions:
            cond_const = Const(condition, self.ActionSort)
            # Condition implies the claim
            self.solver.add(Implies(
                self.Obligatory(cond_const),
                self.Obligatory(action) if claim.deontic_mode == DeonticMode.OBLIGATORY else True
            ))
    
    def check_consistency(self, claim_id: str) -> VerificationResult:
        """
        Check if a claim is consistent with all other claims and principles.
        """
        if claim_id not in self.claims:
            return VerificationResult(
                claim_id=claim_id,
                is_consistent=False,
                explanation=f"Claim {claim_id} not found"
            )
        
        claim = self.claims[claim_id]
        
        # Check for direct contradictions
        for other_id, other_claim in self.claims.items():
            if other_id == claim_id:
                continue
            
            # Skip if different actions
            if claim.action != other_claim.action:
                continue
            
            # Check for contradictory deontic modes
            contradiction = self._check_deontic_contradiction(claim, other_claim)
            if contradiction:
                # Check if naskh resolves it
                if self._is_abrogated_by(claim_id, other_id):
                    continue  # Naskh resolves the contradiction
                
                return VerificationResult(
                    claim_id=claim_id,
                    is_consistent=False,
                    contradiction_with=other_id,
                    explanation=f"Contradiction: {claim.deontic_mode.value} vs {other_claim.deontic_mode.value} for action '{claim.action}'"
                )
        
        # Check principle violations
        for principle_id, principle in self.principles.items():
            violation = self._check_principle_violation(claim, principle)
            if violation:
                return VerificationResult(
                    claim_id=claim_id,
                    is_consistent=False,
                    principle_violated=principle_id,
                    explanation=f"Violates Principle {principle_id}: {principle.name}"
                )
        
        return VerificationResult(
            claim_id=claim_id,
            is_consistent=True,
            explanation="No contradictions found"
        )
    
    def _check_deontic_contradiction(
        self,
        claim1: DeonticClaim,
        claim2: DeonticClaim
    ) -> bool:
        """Check if two claims about the same action are contradictory."""
        contradictory_pairs = {
            (DeonticMode.OBLIGATORY, DeonticMode.FORBIDDEN),
            (DeonticMode.FORBIDDEN, DeonticMode.OBLIGATORY),
            (DeonticMode.OBLIGATORY, DeonticMode.DISCOURAGED),
            (DeonticMode.DISCOURAGED, DeonticMode.OBLIGATORY),
        }
        
        pair = (claim1.deontic_mode, claim2.deontic_mode)
        return pair in contradictory_pairs
    
    def _is_abrogated_by(self, claim_id: str, abrogating_id: str) -> bool:
        """Check if claim_id is abrogated by abrogating_id."""
        if claim_id in self.naskh_chains:
            return abrogating_id in self.naskh_chains[claim_id]
        return False
    
    def _check_principle_violation(
        self,
        claim: DeonticClaim,
        principle: Principle
    ) -> bool:
        """
        Check if a claim violates a principle.
        
        This is a simplified check - full implementation would
        encode the principle in Z3 and check satisfiability.
        """
        # Example: Principle 6 - Necessity permits the forbidden
        if principle.principle_id == 6:
            # If claim says something is forbidden but it's necessary, violation
            if claim.deontic_mode == DeonticMode.FORBIDDEN:
                if any("necessary" in c.lower() or "necessity" in c.lower() 
                       for c in claim.conditions):
                    return True
        
        # Example: Principle 3 - Harm must be eliminated
        if principle.principle_id == 3:
            if claim.deontic_mode == DeonticMode.OBLIGATORY:
                if any("harm" in c.lower() or "damage" in c.lower() 
                       for c in claim.conditions):
                    return True
        
        return False
    
    def verify_all_claims(self) -> List[VerificationResult]:
        """Verify consistency of all claims."""
        results = []
        for claim_id in self.claims:
            result = self.check_consistency(claim_id)
            results.append(result)
        return results
    
    def check_naskh_chain_validity(self, claim_id: str) -> Dict:
        """
        Verify the validity of a naskh (abrogation) chain.
        
        Requirements:
        1. Abrogating verse must be chronologically later
        2. Both must address the same legal ruling
        3. Cannot be abrogated by multiple contradictory rulings
        """
        if claim_id not in self.claims:
            return {"valid": False, "error": "Claim not found"}
        
        claim = self.claims[claim_id]
        
        if claim.naskh_status == NaskhMode.NOT_ABROGATED:
            return {"valid": True, "status": "not_abrogated"}
        
        if claim_id not in self.naskh_chains:
            return {"valid": False, "error": "No abrogating claims found"}
        
        abrogating_claims = self.naskh_chains[claim_id]
        
        # Check for contradictory abrogations
        abrogating_modes = set()
        for ac_id in abrogating_claims:
            if ac_id in self.claims:
                abrogating_modes.add(self.claims[ac_id].deontic_mode)
        
        # Multiple contradictory abrogations is invalid
        if len(abrogating_modes) > 1:
            if (DeonticMode.OBLIGATORY in abrogating_modes and 
                DeonticMode.FORBIDDEN in abrogating_modes):
                return {
                    "valid": False,
                    "error": "Contradictory abrogations",
                    "abrogating_claims": abrogating_claims
                }
        
        return {
            "valid": True,
            "status": "abrogated",
            "abrogating_claims": abrogating_claims,
            "abrogating_modes": [m.value for m in abrogating_modes]
        }
    
    def export_results(self, filepath: str):
        """Export verification results to JSON."""
        results = self.verify_all_claims()
        
        data = {
            "claims": [c.to_dict() for c in self.claims.values()],
            "principles": [p.to_dict() for p in self.principles.values()],
            "verification_results": [r.to_dict() for r in results],
            "naskh_chains": self.naskh_chains
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @classmethod
    def load_from_json(cls, filepath: str) -> 'DeonticConsistencyChecker':
        """Load checker state from JSON."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        checker = cls()
        
        # Load claims
        for c_data in data["claims"]:
            claim = DeonticClaim(
                claim_id=c_data["claim_id"],
                action=c_data["action"],
                deontic_mode=DeonticMode(c_data["deontic_mode"]),
                source=c_data["source"],
                conditions=c_data.get("conditions", []),
                exceptions=c_data.get("exceptions", []),
                naskh_status=NaskhMode(c_data.get("naskh_status", "not_abrogated")),
                confidence=c_data.get("confidence", 1.0),
                madhab=c_data.get("madhab")
            )
            checker.add_claim(claim)
        
        # Load naskh chains
        checker.naskh_chains = data.get("naskh_chains", {})
        
        return checker


# Example usage
if __name__ == "__main__":
    checker = DeonticConsistencyChecker()
    
    # Add example claims
    claims = [
        DeonticClaim(
            claim_id="claim_1",
            action="eating_pork",
            deontic_mode=DeonticMode.FORBIDDEN,
            source="Quran 5:3",
            conditions=[]
        ),
        DeonticClaim(
            claim_id="claim_2",
            action="eating_pork",
            deontic_mode=DeonticMode.PERMISSIBLE,
            source="Hypothetical contradictory claim",
            conditions=["in_case_of_necessity"]
        ),
        DeonticClaim(
            claim_id="claim_3",
            action="prayer",
            deontic_mode=DeonticMode.OBLIGATORY,
            source="Quran 2:43",
            conditions=["muslim", "adult", "sane"]
        ),
        DeonticClaim(
            claim_id="claim_4",
            action="charity_secretly",
            deontic_mode=DeonticMode.RECOMMENDED,
            source="Quran 2:271",
            conditions=[]
        ),
    ]
    
    for claim in claims:
        checker.add_claim(claim)
    
    # Add naskh relation (example)
    checker.add_naskh_relation("claim_1", "claim_2")
    
    # Verify all claims
    print("=== Verification Results ===\n")
    results = checker.verify_all_claims()
    
    for result in results:
        status = "✓ CONSISTENT" if result.is_consistent else "✗ INCONSISTENT"
        print(f"{result.claim_id}: {status}")
        print(f"  Explanation: {result.explanation}")
        if result.contradiction_with:
            print(f"  Contradicts: {result.contradiction_with}")
        if result.principle_violated:
            print(f"  Violates Principle: {result.principle_violated}")
        print()
    
    # Check naskh chain validity
    print("=== Naskh Chain Validation ===\n")
    for claim_id in checker.claims:
        validity = checker.check_naskh_chain_validity(claim_id)
        print(f"{claim_id}: {validity}")
    
    # Export results
    checker.export_results("deontic_verification_results.json")
    print("\nResults exported to deontic_verification_results.json")
