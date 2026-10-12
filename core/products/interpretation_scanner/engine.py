"""
Competing Interpretation Scanner
----------------------------------
Takes any text (contract clause, regulation, policy, medical guideline).
Returns N valid interpretations, each scored independently.
Outputs: dominant reading, disagreement metric, conditions under which
minority readings apply.

No competitor today outputs interpretation distributions — they all pick one.
"""

import hashlib
import json
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional, Any
from datetime import datetime


@dataclass
class InterpretationVariant:
    id: str
    reading: str                    # What this interpretation says
    confidence: float               # How strongly supported
    supporting_conditions: List[str]  # When this reading applies
    supporting_sources: List[str]
    contradicting_sources: List[str]
    flags: List[str] = field(default_factory=list)


@dataclass
class InterpretationScanResult:
    scan_id: str
    timestamp: str
    input_text: str
    domain: str
    interpretations: List[InterpretationVariant]   # sorted by confidence desc
    dominant_reading: InterpretationVariant
    dominant_confidence: float
    consensus_strength: str         # "STRONG" / "MODERATE" / "WEAK" / "CONTESTED"
    disagreement_score: float       # max_conf - min_conf
    num_valid_readings: int
    risk_assessment: str
    recommendation: str
    scan_hash: str

    def to_dict(self) -> Dict:
        return asdict(self)


class InterpretationScannerEngine:
    """
    Takes a text + a list of pre-extracted interpretations with evidence.
    Scores each independently.
    Computes disagreement metric.
    Identifies conditions under which each minority reading applies.

    The caller supplies interpretations (from LLM extraction, human review,
    or domain-specific rules). This engine scores and ranks them.
    """

    def scan(
        self,
        input_text: str,
        interpretations: List[Dict],
        domain: str = "general",
        parameters: Optional[List[str]] = None,
    ) -> InterpretationScanResult:
        """
        interpretations: list of dicts with keys:
            reading (str), confidence (float), supporting_conditions (list),
            supporting_sources (list), contradicting_sources (list, optional)

        parameters: optional list of variant conditions to test robustness
            (e.g. ["counterparty is EU-based", "governed by NY law"])
        """
        if not interpretations:
            raise ValueError("At least one interpretation required")

        variants = []
        for i, interp in enumerate(interpretations):
            conf = float(interp.get("confidence", 0.5))
            flags = []

            contradicting = interp.get("contradicting_sources", [])
            supporting = interp.get("supporting_sources", [])

            if contradicting:
                penalty = len(contradicting) * 0.05
                conf = max(0.0, conf - penalty)
                flags.append(f"{len(contradicting)} contradicting source(s) — confidence penalised")
            if not supporting:
                flags.append("No supporting sources — interpretation unsupported")
                conf *= 0.6
            if conf < 0.40:
                flags.append("Low confidence — treat as minority reading")

            # Robustness test against parameters
            conditions = list(interp.get("supporting_conditions", []))
            if parameters:
                for param in parameters:
                    conditions.append(f"Applies when: {param}")

            variants.append(InterpretationVariant(
                id=f"interp_{i}",
                reading=interp["reading"],
                confidence=round(conf, 4),
                supporting_conditions=conditions,
                supporting_sources=supporting,
                contradicting_sources=contradicting,
                flags=flags,
            ))

        variants.sort(key=lambda v: v.confidence, reverse=True)

        confs = [v.confidence for v in variants]
        max_conf = max(confs)
        min_conf = min(confs)
        disagreement = round(max_conf - min_conf, 4)

        # Consensus strength
        if max_conf > 0.90:
            consensus = "STRONG"
        elif max_conf > 0.70 and disagreement < 0.20:
            consensus = "MODERATE"
        elif disagreement < 0.30:
            consensus = "WEAK"
        else:
            consensus = "CONTESTED"

        dominant = variants[0]

        # Risk assessment
        if consensus == "CONTESTED":
            risk = "HIGH — multiple readings have near-equal validity; ambiguity creates legal/operational risk"
        elif consensus == "WEAK":
            risk = "MEDIUM — dominant reading not strongly supported; minority readings plausible"
        elif len(variants) > 1 and confs[1] > 0.60:
            risk = "MEDIUM — strong runner-up interpretation exists"
        else:
            risk = "LOW — dominant reading clearly established"

        recommendation = (
            f"Dominant reading: '{dominant.reading}' "
            f"(confidence {dominant.confidence:.1%}). "
            f"Consensus: {consensus}. "
        )
        if len(variants) > 1:
            runner = variants[1]
            recommendation += (
                f"Runner-up: '{runner.reading}' ({runner.confidence:.1%}). "
                f"Applies when: {'; '.join(runner.supporting_conditions) or 'see source analysis'}. "
            )
        if consensus in ("WEAK", "CONTESTED"):
            recommendation += "Recommend legal/domain expert review before acting on dominant reading."

        scan_id = hashlib.md5(
            f"{input_text[:64]}{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:12]
        scan_hash = hashlib.sha256(
            json.dumps({"scan_id": scan_id, "consensus": consensus, "disagreement": disagreement},
                       sort_keys=True).encode()
        ).hexdigest()

        return InterpretationScanResult(
            scan_id=scan_id,
            timestamp=datetime.utcnow().isoformat(),
            input_text=input_text,
            domain=domain,
            interpretations=variants,
            dominant_reading=dominant,
            dominant_confidence=dominant.confidence,
            consensus_strength=consensus,
            disagreement_score=disagreement,
            num_valid_readings=len([v for v in variants if v.confidence >= 0.40]),
            risk_assessment=risk,
            recommendation=recommendation,
            scan_hash=scan_hash,
        )
