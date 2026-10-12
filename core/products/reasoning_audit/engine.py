"""
Reasoning Audit Engine
-----------------------
Takes any LLM output + its reasoning steps.
Scores each step independently.
Overall confidence = product of all steps (weakest link determines chain).
Identifies exact failure point + improvement recommendation.

EU AI Act Article 12 compliance: structured, queryable per-decision audit trail.
"""

import hashlib
import json
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum


class StepType(Enum):
    SOURCE_LOOKUP    = "source_lookup"      # Find authoritative source
    EXTRACTION       = "extraction"         # Extract principle from source
    INFERENCE        = "inference"          # Apply principle to question
    VERIFICATION     = "verification"       # Check against constraints
    SYNTHESIS        = "synthesis"          # Combine multiple findings
    JUDGMENT         = "judgment"           # Subjective / expert call


@dataclass
class ReasoningStep:
    step_number: int
    step_type: str
    description: str
    result: str
    confidence: float           # 0.0–1.0
    source_ref: Optional[str]   # Citation if applicable
    flags: List[str] = field(default_factory=list)


@dataclass
class ReasoningAuditResult:
    audit_id: str
    timestamp: str
    question: str
    llm_answer: str
    steps: List[ReasoningStep]
    overall_confidence: float       # product of all step confidences
    chain_confidence: float         # same — explicit label for EU AI Act
    weakest_step: ReasoningStep
    weakest_step_number: int
    improvement_recommendation: str
    verdict: str                    # "TRUSTWORTHY" / "REVIEW" / "REJECT"
    compliance_flags: List[str]     # EU AI Act Article 12 risk signals
    audit_hash: str

    def to_dict(self) -> Dict:
        return asdict(self)


class ReasoningAuditEngine:
    """
    Decomposes an LLM answer into explicit reasoning steps.
    Scores each step. Multiplies for chain confidence.
    Flags exact failure point.
    """

    def audit(
        self,
        question: str,
        llm_answer: str,
        steps: List[Dict],          # [{description, result, confidence, step_type, source_ref?}]
        context: Optional[str] = None,
    ) -> ReasoningAuditResult:
        """
        steps: caller-supplied reasoning decomposition.
        Each step has at minimum: description, result, confidence.
        """
        if not steps:
            raise ValueError("At least one reasoning step required")

        scored_steps = []
        for i, s in enumerate(steps):
            conf = float(s.get("confidence", 0.5))
            flags = []
            if conf < 0.50:
                flags.append(f"Low confidence step ({conf:.0%}) — verify manually")
            if not s.get("source_ref"):
                flags.append("No source reference — inference not grounded")
            if s.get("step_type") == StepType.JUDGMENT.value:
                flags.append("Expert judgment required — cannot be automated")

            scored_steps.append(ReasoningStep(
                step_number=i + 1,
                step_type=s.get("step_type", StepType.INFERENCE.value),
                description=s["description"],
                result=s["result"],
                confidence=round(conf, 4),
                source_ref=s.get("source_ref"),
                flags=flags,
            ))

        # Chain confidence = product (weakest link principle)
        chain_conf = 1.0
        for step in scored_steps:
            chain_conf *= step.confidence
        chain_conf = round(chain_conf, 4)

        weakest = min(scored_steps, key=lambda s: s.confidence)

        # Verdict
        if chain_conf >= 0.70:
            verdict = "TRUSTWORTHY"
        elif chain_conf >= 0.40:
            verdict = "REVIEW"
        else:
            verdict = "REJECT"

        # Improvement recommendation
        recommendation = (
            f"Overall chain confidence: {chain_conf:.1%}. "
            f"Weakest link: step {weakest.step_number} "
            f"('{weakest.description}', confidence {weakest.confidence:.1%}). "
            f"Improve by: {self._improvement_hint(weakest)}"
        )

        # EU AI Act Article 12 compliance flags
        compliance_flags = []
        if chain_conf < 0.50:
            compliance_flags.append("EU AI Act: high-risk decision below 50% chain confidence — human review required")
        if any(not s.source_ref for s in scored_steps):
            compliance_flags.append("EU AI Act: ungrounded steps present — traceability requirement not met")
        if verdict == "REJECT":
            compliance_flags.append("EU AI Act: output rejected — do not use for regulated decisions")

        audit_id = hashlib.md5(
            f"{question}{llm_answer}{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:12]

        result_payload = {
            "audit_id": audit_id,
            "question": question,
            "verdict": verdict,
            "chain_confidence": chain_conf,
        }
        audit_hash = hashlib.sha256(
            json.dumps(result_payload, sort_keys=True).encode()
        ).hexdigest()

        return ReasoningAuditResult(
            audit_id=audit_id,
            timestamp=datetime.utcnow().isoformat(),
            question=question,
            llm_answer=llm_answer,
            steps=scored_steps,
            overall_confidence=chain_conf,
            chain_confidence=chain_conf,
            weakest_step=weakest,
            weakest_step_number=weakest.step_number,
            improvement_recommendation=recommendation,
            verdict=verdict,
            compliance_flags=compliance_flags,
            audit_hash=audit_hash,
        )

    def _improvement_hint(self, step: ReasoningStep) -> str:
        hints = {
            StepType.SOURCE_LOOKUP.value:    "Find a higher-authority source or add corroborating sources",
            StepType.EXTRACTION.value:       "Use more precise extraction — ambiguous interpretation detected",
            StepType.INFERENCE.value:        "Add intermediate reasoning steps or verify inference rule",
            StepType.VERIFICATION.value:     "Run additional constraint checks or domain validation",
            StepType.SYNTHESIS.value:        "Resolve conflict between inputs before synthesizing",
            StepType.JUDGMENT.value:         "Escalate to domain expert — automated confidence insufficient",
        }
        return hints.get(step.step_type, "Review this step manually and add source reference")
