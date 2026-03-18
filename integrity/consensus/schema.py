"""
Consensus Classification Schema

Defines a 6-level hierarchy for scholarly consensus claims with
validation rules preventing false consensus assertions.
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime


class ConsensusLevel(Enum):
    """
    Six-level consensus hierarchy for Islamic scholarship claims.

    Level 1 (Highest Agreement): ijma_unanimous
    Level 2: scholarly_consensus (>90% agreement)
    Level 3: majority_position (>66% agreement)
    Level 4: valid_minority (accepted but minority)
    Level 5: modern_interpretation (contemporary reading)
    Level 6 (Lowest Authority): scholarly_disagreement (disputed)
    """

    IJMA_UNANIMOUS = "ijma_unanimous"  # Unanimity (ijma)
    SCHOLARLY_CONSENSUS = "scholarly_consensus"  # >90% agreement
    MAJORITY_POSITION = "majority_position"  # >66% agreement
    VALID_MINORITY = "valid_minority"  # Accepted minority view
    MODERN_INTERPRETATION = "modern_interpretation"  # Contemporary reading
    SCHOLARLY_DISAGREEMENT = "scholarly_disagreement"  # Disputed/disagreement


@dataclass
class ConsensusRecord:
    """Structured record for a scholarly consensus claim."""

    claim_id: str
    concept: str  # E.g., "cosmic_expansion", "embryology"
    quranic_reference: str  # E.g., "Q51:47"
    consensus_level: ConsensusLevel
    classical_sources: List[str]  # Scholars/works supporting this claim
    competing_positions: List[str]  # Alternative interpretations
    description: str  # Claim description
    ansari_review_required: bool = True
    ansari_approved: bool = False
    ansari_review_date: Optional[str] = None
    confidence_score: float = 0.0  # 0.0-1.0
    created_date: str = ""
    modified_date: str = ""

    def __post_init__(self):
        if not self.created_date:
            self.created_date = datetime.now().isoformat()
        if not self.modified_date:
            self.modified_date = datetime.now().isoformat()

    def validate(self) -> tuple[bool, List[str]]:
        """
        Validate the consensus record against 6 integrity rules.

        Returns:
            (is_valid, list_of_violations)
        """
        violations = []

        # Rule 1: Can only claim ijma_unanimous if > 99% agreement
        if self.consensus_level == ConsensusLevel.IJMA_UNANIMOUS:
            if not self.classical_sources or len(self.classical_sources) < 10:
                violations.append(
                    "Rule 1: ijma_unanimous requires 10+ classical sources"
                )
            if self.competing_positions:
                violations.append(
                    "Rule 1: ijma_unanimous cannot have competing positions"
                )

        # Rule 2: scholarly_consensus requires documented agreement level
        if self.consensus_level == ConsensusLevel.SCHOLARLY_CONSENSUS:
            if not self.classical_sources or len(self.classical_sources) < 5:
                violations.append(
                    "Rule 2: scholarly_consensus requires 5+ classical sources"
                )

        # Rule 3: Modern claims must NOT be labeled as ijma or consensus
        if "modern" in self.description.lower():
            if self.consensus_level in [
                ConsensusLevel.IJMA_UNANIMOUS,
                ConsensusLevel.SCHOLARLY_CONSENSUS,
            ]:
                violations.append(
                    "Rule 3: Modern interpretations cannot be ijma or consensus"
                )

        # Rule 4: Competing positions must be documented for anything below ijma
        if self.consensus_level != ConsensusLevel.IJMA_UNANIMOUS:
            if not self.competing_positions and self.consensus_level != ConsensusLevel.SCHOLARLY_DISAGREEMENT:
                violations.append(
                    "Rule 4: Non-ijma claims should document competing positions"
                )

        # Rule 5: Claims without Ansari review must be marked for review
        if not self.ansari_approved:
            if not self.ansari_review_required:
                violations.append(
                    "Rule 5: Unapproved claims must be marked for Ansari review"
                )

        # Rule 6: Confidence score must match consensus level
        if self.consensus_level == ConsensusLevel.IJMA_UNANIMOUS and self.confidence_score < 0.99:
            violations.append(
                "Rule 6: ijma_unanimous claims must have confidence >= 0.99"
            )
        elif self.consensus_level == ConsensusLevel.SCHOLARLY_CONSENSUS and self.confidence_score < 0.90:
            violations.append(
                "Rule 6: scholarly_consensus claims must have confidence >= 0.90"
            )
        elif self.consensus_level == ConsensusLevel.MAJORITY_POSITION and self.confidence_score < 0.66:
            violations.append(
                "Rule 6: majority_position claims must have confidence >= 0.66"
            )

        return len(violations) == 0, violations

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'claim_id': self.claim_id,
            'concept': self.concept,
            'quranic_reference': self.quranic_reference,
            'consensus_level': self.consensus_level.value,
            'classical_sources': self.classical_sources,
            'competing_positions': self.competing_positions,
            'description': self.description,
            'ansari_review_required': self.ansari_review_required,
            'ansari_approved': self.ansari_approved,
            'ansari_review_date': self.ansari_review_date,
            'confidence_score': self.confidence_score,
            'created_date': self.created_date,
            'modified_date': self.modified_date,
        }


class ConsensusValidator:
    """Validates consensus records against Islamic scholarship standards."""

    @staticmethod
    def validate_consensus_record(record: ConsensusRecord) -> tuple[bool, List[str]]:
        """
        Validate a consensus record.

        Returns:
            (is_valid, list_of_violations)
        """
        return record.validate()

    @staticmethod
    def validate_and_correct(record: ConsensusRecord) -> tuple[bool, List[str]]:
        """
        Validate and attempt auto-correction where possible.

        Returns:
            (is_valid, list_of_violations)
        """
        is_valid, violations = record.validate()

        # Auto-correct obvious issues
        if not is_valid:
            # If modern claim is labeled as ijma, correct to modern_interpretation
            if "modern" in record.description.lower():
                if record.consensus_level in [
                    ConsensusLevel.IJMA_UNANIMOUS,
                    ConsensusLevel.SCHOLARLY_CONSENSUS,
                ]:
                    record.consensus_level = ConsensusLevel.MODERN_INTERPRETATION
                    violations = [v for v in violations
                                  if "Rule 3" not in v]

        return len(violations) == 0, violations
