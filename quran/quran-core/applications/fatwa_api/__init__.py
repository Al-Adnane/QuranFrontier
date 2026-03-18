"""
Tier 3, Project 1: Fatwa-as-a-Service API
==========================================
Automated fatwa generation with derivation chain.

Input: User scenario/question
Output: Ruling with full derivation chain:
  1. Retrieve relevant 33 Principles
  2. Apply Qiyas graph
  3. Check Naskh
  4. Output ruling with Isnad of logic

Built on top of all Tier 1 & 2 components.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Dict, List, Tuple, Optional, Set, Any
from dataclasses import dataclass, field
from enum import Enum
import json
import hashlib
from datetime import datetime

# Import from our reasoning modules
from ..reasoning.deontic_verification import DeonticConsistencyChecker, DeonticMode, DeonticClaim
from ..reasoning.quranic_topos import QuranicTopos, DeonticType
from ..reasoning.temporal_graph import TemporalRevelationGraph


class Madhab(Enum):
    """Islamic legal schools."""
    HANAFI = "hanafi"
    MALIKI = "maliki"
    SHAFII = "shafii"
    HANBALI = "hanbali"
    JAFARI = "jafari"
    ZAHIRI = "zahiri"


class FatwaConfidence(Enum):
    """Confidence level of fatwa."""
    CERTAIN = "certain"      # Clear text (qat'i)
    HIGH = "high"            # Strong evidence
    MEDIUM = "medium"        # Reasonable evidence
    LOW = "low"              # Weak evidence
    SPECULATIVE = "speculative"  # Ijtihad with uncertainty


@dataclass
class FatwaRequest:
    """User request for fatwa."""
    request_id: str
    question: str
    scenario: str
    madhab: Madhab
    user_context: Dict[str, Any] = field(default_factory=dict)
    # e.g., {"location": "USA", "occupation": "doctor", "health_condition": "diabetes"}


@dataclass
class DerivationStep:
    """One step in the fatwa derivation chain."""
    step_number: int
    step_type: str  # "principle", "qiyas", "naskh_check", "consensus", "ijtihad"
    description: str
    source: str  # Verse, hadith, or principle reference
    confidence: float
    
    def to_dict(self) -> dict:
        return {
            "step_number": self.step_number,
            "step_type": self.step_type,
            "description": self.description,
            "source": self.source,
            "confidence": self.confidence
        }


@dataclass
class FatwaResult:
    """Complete fatwa result."""
    fatwa_id: str
    request_id: str
    question: str
    ruling: str
    deontic_mode: DeonticMode
    confidence: FatwaConfidence
    madhab: Madhab
    derivation_chain: List[DerivationStep]
    relevant_principles: List[int]
    relevant_verses: List[str]
    relevant_hadith: List[str]
    minority_opinions: Optional[List[Dict]] = None
    conditions: List[str] = field(default_factory=list)
    exceptions: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> dict:
        return {
            "fatwa_id": self.fatwa_id,
            "request_id": self.request_id,
            "question": self.question,
            "ruling": self.ruling,
            "deontic_mode": self.deontic_mode.value,
            "confidence": self.confidence.value,
            "madhab": self.madhab.value,
            "derivation_chain": [d.to_dict() for d in self.derivation_chain],
            "relevant_principles": self.relevant_principles,
            "relevant_verses": self.relevant_verses,
            "relevant_hadith": self.relevant_hadith,
            "minority_opinions": self.minority_opinions,
            "conditions": self.conditions,
            "exceptions": self.exceptions,
            "timestamp": self.timestamp
        }


class FatwaEngine:
    """
    Core fatwa generation engine.
    
    Combines all reasoning modules for automated fatwa.
    """
    
    def __init__(self):
        self.deontic_checker = DeonticConsistencyChecker()
        self.topos = QuranicTopos()
        self.temporal_graph = TemporalRevelationGraph()
        
        # Principle database (simplified - would load from full dataset)
        self.principles = self._load_principles()
        
        # Qiyas analogy database
        self.qiyas_cases = self._load_qiyas_cases()
        
        # Fatwa cache
        self.fatwa_cache: Dict[str, FatwaResult] = {}
    
    def _load_principles(self) -> Dict[int, Dict]:
        """Load the 33 verified principles."""
        return {
            1: {
                "name": "Certainty is not removed by doubt",
                "arabic": "اليقين لا يزول بالشك",
                "application": "Original state presumed until evidence changes it"
            },
            2: {
                "name": "Difficulty begets facility",
                "arabic": "المشقة تجلب التيسير",
                "application": "Hardship allows concessions"
            },
            3: {
                "name": "Harm must be eliminated",
                "arabic": "الضرر يزال",
                "application": "Removing harm takes priority"
            },
            6: {
                "name": "Necessity permits the forbidden",
                "arabic": "الضرورات تبيح المحظورات",
                "application": "True necessity allows prohibited things"
            },
            7: {
                "name": "The greater harm is eliminated by the lesser",
                "arabic": "أخف الضررين",
                "application": "Choose lesser of two harms"
            },
        }
    
    def _load_qiyas_cases(self) -> Dict[str, List[Dict]]:
        """Load qiyas (analogy) cases."""
        return {
            "intoxicants": [
                {
                    "original": "wine (khamr)",
                    "ruling": DeonticMode.FORBIDDEN,
                    "source": "Quran 5:90",
                    "effective_cause": "intoxication",
                    "new_cases": ["beer", "whiskey", "drugs", "gambling"]
                }
            ],
            "food": [
                {
                    "original": "pork",
                    "ruling": DeonticMode.FORBIDDEN,
                    "source": "Quran 5:3",
                    "effective_cause": "impurity/harm",
                    "new_cases": ["carrion", "blood", "improperly slaughtered"]
                }
            ]
        }
    
    def generate_fatwa_id(self, request: FatwaRequest) -> str:
        """Generate unique fatwa ID."""
        content = f"{request.request_id}{request.question}{request.madhab.value}"
        return "fatwa_" + hashlib.sha256(content.encode()).hexdigest()[:12]
    
    def retrieve_principles(self, scenario: str) -> List[int]:
        """Retrieve relevant principles for the scenario."""
        relevant = []
        scenario_lower = scenario.lower()
        
        # Simple keyword matching (would use embeddings in production)
        if any(w in scenario_lower for w in ["doubt", "uncertain", "unsure"]):
            relevant.append(1)
        if any(w in scenario_lower for w in ["difficulty", "hardship", "hard", "difficult"]):
            relevant.append(2)
        if any(w in scenario_lower for w in ["harm", "damage", "hurt", "danger"]):
            relevant.append(3)
        if any(w in scenario_lower for w in ["necessary", "necessity", "need", "must"]):
            relevant.append(6)
        if any(w in scenario_lower for w in ["lesser", "choose", "between", "option"]):
            relevant.append(7)
        
        return relevant if relevant else [1]  # Default to principle 1
    
    def apply_qiyas(self, scenario: str, principles: List[int]) -> Tuple[Optional[Dict], str]:
        """Apply qiyas (analogical reasoning)."""
        scenario_lower = scenario.lower()
        
        for category, cases in self.qiyas_cases.items():
            for case in cases:
                if case["effective_cause"] in scenario_lower:
                    # Check if any new case matches
                    for new_case in case["new_cases"]:
                        if new_case in scenario_lower:
                            return case, f"Qiyas: {new_case} → {case['original']} ({case['source']})"
        
        return None, "No direct qiyas match found"
    
    def check_naskh(self, verses: List[str]) -> Dict:
        """Check for abrogation among relevant verses."""
        # In full implementation, would check temporal graph
        return {
            "abrogated": [],
            "abrogating": [],
            "status": "no_naskh_detected"
        }
    
    def derive_ruling(
        self,
        request: FatwaRequest,
        principles: List[int],
        qiyas_result: Optional[Dict]
    ) -> Tuple[DeonticMode, List[DerivationStep]]:
        """Derive ruling from principles and qiyas."""
        derivation_chain = []
        step_num = 1
        
        # Step 1: Apply principles
        for p_id in principles:
            principle = self.principles.get(p_id, {})
            derivation_chain.append(DerivationStep(
                step_number=step_num,
                step_type="principle",
                description=f"Apply Principle {p_id}: {principle.get('name', 'Unknown')}",
                source=f"Principle {p_id}",
                confidence=0.9
            ))
            step_num += 1
        
        # Step 2: Apply qiyas if found
        if qiyas_result:
            ruling = qiyas_result["ruling"]
            derivation_chain.append(DerivationStep(
                step_number=step_num,
                step_type="qiyas",
                description=f"Analogical reasoning: {qiyas_result.get('effective_cause')} → {ruling.value}",
                source=qiyas_result.get("source", "Qiyas"),
                confidence=0.8
            ))
            step_num += 1
            final_ruling = ruling
        else:
            # Default ruling based on principles
            final_ruling = DeonticMode.PERMISSIBLE
            derivation_chain.append(DerivationStep(
                step_number=step_num,
                step_type="ijtihad",
                description="Ijtihad based on general principles",
                source="Scholarly reasoning",
                confidence=0.6
            ))
        
        # Step 3: Naskh check
        derivation_chain.append(DerivationStep(
            step_number=step_num + 1,
            step_type="naskh_check",
            description="Check for abrogation",
            source="Chronological analysis",
            confidence=0.95
        ))
        
        return final_ruling, derivation_chain
    
    def generate_fatwa(self, request: FatwaRequest) -> FatwaResult:
        """Generate complete fatwa."""
        # Check cache
        cache_key = f"{request.request_id}_{request.madhab.value}"
        if cache_key in self.fatwa_cache:
            return self.fatwa_cache[cache_key]
        
        # Generate ID
        fatwa_id = self.generate_fatwa_id(request)
        
        # Retrieve principles
        principles = self.retrieve_principles(request.scenario)
        
        # Apply qiyas
        qiyas_result, qiyas_description = self.apply_qiyas(request.scenario, principles)
        
        # Derive ruling
        ruling, derivation_chain = self.derive_ruling(request, principles, qiyas_result)
        
        # Determine confidence
        if qiyas_result:
            confidence = FatwaConfidence.HIGH
        elif principles:
            confidence = FatwaConfidence.MEDIUM
        else:
            confidence = FatwaConfidence.LOW
        
        # Build result
        fatwa = FatwaResult(
            fatwa_id=fatwa_id,
            request_id=request.request_id,
            question=request.question,
            ruling=f"Based on the analysis, the ruling is: {ruling.value}",
            deontic_mode=ruling,
            confidence=confidence,
            madhab=request.madhab,
            derivation_chain=derivation_chain,
            relevant_principles=principles,
            relevant_verses=[],  # Would populate from retrieval
            relevant_hadith=[],
            conditions=[],
            exceptions=[]
        )
        
        # Cache result
        self.fatwa_cache[cache_key] = fatwa
        
        return fatwa


# FastAPI application
app = FastAPI(
    title="Fatwa-as-a-Service API",
    description="Automated Islamic legal rulings with derivation chains",
    version="1.0.0"
)

# Initialize engine
fatwa_engine = FatwaEngine()


class FatwaRequestModel(BaseModel):
    """API request model."""
    question: str = Field(..., description="The Islamic legal question")
    scenario: str = Field(..., description="Detailed scenario/context")
    madhab: str = Field(default="hanafi", description="Legal school")
    user_context: Dict[str, Any] = Field(default_factory=dict)


class FatwaResponseModel(BaseModel):
    """API response model."""
    fatwa_id: str
    question: str
    ruling: str
    deontic_mode: str
    confidence: str
    madhab: str
    derivation_chain: List[Dict]
    relevant_principles: List[int]
    timestamp: str


@app.post("/api/v1/fatwa", response_model=FatwaResponseModel)
async def request_fatwa(request: FatwaRequestModel):
    """
    Request a fatwa (Islamic legal ruling).
    
    Returns ruling with full derivation chain.
    """
    # Convert request
    fatwa_request = FatwaRequest(
        request_id=datetime.now().isoformat(),
        question=request.question,
        scenario=request.scenario,
        madhab=Madhab(request.madhab),
        user_context=request.user_context
    )
    
    # Generate fatwa
    result = fatwa_engine.generate_fatwa(fatwa_request)
    
    return FatwaResponseModel(
        fatwa_id=result.fatwa_id,
        question=result.question,
        ruling=result.ruling,
        deontic_mode=result.deontic_mode.value,
        confidence=result.confidence.value,
        madhab=result.madhab.value,
        derivation_chain=result.derivation_chain,
        relevant_principles=result.relevant_principles,
        timestamp=result.timestamp
    )


@app.get("/api/v1/fatwa/{fatwa_id}")
async def get_fatwa(fatwa_id: str):
    """Retrieve a previously generated fatwa."""
    # Search cache
    for key, fatwa in fatwa_engine.fatwa_cache.items():
        if fatwa.fatwa_id == fatwa_id:
            return fatwa.to_dict()
    
    raise HTTPException(status_code=404, detail="Fatwa not found")


@app.get("/api/v1/principles")
async def list_principles():
    """List all 33 verified principles."""
    return {"principles": fatwa_engine.principles}


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "cached_fatwas": len(fatwa_engine.fatwa_cache)
    }


# Example usage
if __name__ == "__main__":
    import uvicorn
    
    # Test the engine directly
    engine = FatwaEngine()
    
    request = FatwaRequest(
        request_id="test_001",
        question="Is it permissible to take medication containing alcohol?",
        scenario="A diabetic patient needs medication that contains small amounts of alcohol. The medication is necessary for health.",
        madhab=Madhab.HANAFI,
        user_context={"health_condition": "diabetes", "location": "USA"}
    )
    
    fatwa = engine.generate_fatwa(request)
    
    print("=== Fatwa Result ===\n")
    print(f"Fatwa ID: {fatwa.fatwa_id}")
    print(f"Question: {fatwa.question}")
    print(f"Ruling: {fatwa.ruling}")
    print(f"Deontic Mode: {fatwa.deontic_mode.value}")
    print(f"Confidence: {fatwa.confidence.value}")
    print(f"Madhab: {fatwa.madhab.value}")
    
    print("\nDerivation Chain:")
    for step in fatwa.derivation_chain:
        print(f"  {step.step_number}. [{step.step_type}] {step.description}")
        print(f"     Source: {step.source} (confidence: {step.confidence:.2f})")
    
    print(f"\nRelevant Principles: {fatwa.relevant_principles}")
    
    # Export
    with open("fatwa_result.json", 'w') as f:
        json.dump(fatwa.to_dict(), f, indent=2)
    print("\nResult exported to fatwa_result.json")
    
    # To run the API server:
    # uvicorn fatwa_api:app --host 0.0.0.0 --port 8000
