"""
Policy Gate - Theological Validation Enforcement

Routes module access based on validation status and maintains
an immutable audit trail of all policy decisions.
"""

import logging
import json
from typing import Dict, Tuple, Optional, List
from datetime import datetime
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


class EnvironmentMode(Enum):
    """Execution environment modes."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class PolicyDecision(Enum):
    """Policy enforcement decision."""
    ALLOW = "allow"
    BLOCK = "block"
    REQUIRE_OVERRIDE = "require_override"
    WARN = "warn"


class AuditEntry:
    """Immutable audit trail entry."""

    def __init__(
        self,
        timestamp: str,
        module_name: str,
        validation_status: str,
        environment: str,
        decision: str,
        reason: str,
        user_id: Optional[str] = None,
    ):
        self.timestamp = timestamp
        self.module_name = module_name
        self.validation_status = validation_status
        self.environment = environment
        self.decision = decision
        self.reason = reason
        self.user_id = user_id
        # Make entry immutable after creation
        self._frozen = True

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'timestamp': self.timestamp,
            'module_name': self.module_name,
            'validation_status': self.validation_status,
            'environment': self.environment,
            'decision': self.decision,
            'reason': self.reason,
            'user_id': self.user_id,
        }

    def __setattr__(self, name, value):
        """Prevent modification after creation (immutability)."""
        if hasattr(self, '_frozen') and self._frozen:
            raise AttributeError(f"Cannot modify immutable audit entry field: {name}")
        super().__setattr__(name, value)


class PolicyGate:
    """
    Enforces theological validation policy for science modules.

    Rules:
    - @validated modules: Allowed everywhere (dev, staging, prod)
    - @research_only modules: Allowed in dev/staging, blocked in prod
    - @speculative modules: Allowed only in dev
    - @unproven modules: Blocked everywhere (requires explicit override)
    """

    def __init__(
        self,
        environment: EnvironmentMode = EnvironmentMode.DEVELOPMENT,
        audit_file: Optional[str] = None,
    ):
        self.environment = environment
        self.audit_file = audit_file
        self.audit_trail: List[AuditEntry] = []
        self._load_audit_trail()

    def check_access(
        self,
        module_name: str,
        validation_status: str,
    ) -> Tuple[PolicyDecision, str]:
        """
        Check if module access is allowed.

        Args:
            module_name: Name of the module
            validation_status: Module's validation tier

        Returns:
            (decision, reason_text)
        """
        status_lower = validation_status.lower()

        # Validated modules: Always allowed
        if status_lower == "validated":
            return PolicyDecision.ALLOW, "Module is validated"

        # Research-only modules: Blocked in production
        if status_lower == "research_only":
            if self.environment == EnvironmentMode.PRODUCTION:
                return (
                    PolicyDecision.BLOCK,
                    "Research-only modules not allowed in production"
                )
            return PolicyDecision.ALLOW, "Research-only allowed in dev/staging"

        # Speculative modules: Only dev
        if status_lower == "speculative":
            if self.environment in [EnvironmentMode.STAGING, EnvironmentMode.PRODUCTION]:
                return (
                    PolicyDecision.BLOCK,
                    "Speculative modules only allowed in development"
                )
            return PolicyDecision.WARN, "Speculative module - use with caution"

        # Unproven modules: Always require override
        if status_lower == "unproven":
            return (
                PolicyDecision.REQUIRE_OVERRIDE,
                "Unproven modules require explicit override token"
            )

        return (
            PolicyDecision.BLOCK,
            f"Unknown validation status: {validation_status}"
        )

    def enforce(
        self,
        module_name: str,
        validation_status: str,
    ) -> None:
        """
        Enforce policy, raising exception if access denied.

        Raises:
            PolicyViolationError: If access is denied
        """
        from .decorators import PolicyViolationError

        decision, reason = self.check_access(module_name, validation_status)

        # Log decision
        self._log_decision(module_name, validation_status, decision, reason)

        # Enforce
        if decision == PolicyDecision.BLOCK:
            raise PolicyViolationError(
                f"Access denied to {module_name}: {reason}"
            )

        if decision == PolicyDecision.REQUIRE_OVERRIDE:
            raise PolicyViolationError(
                f"Module {module_name} requires explicit override: {reason}"
            )

    def allow_with_warning(
        self,
        module_name: str,
        validation_status: str,
    ) -> str:
        """
        Allow access but return warning message.

        For speculative modules in dev - access allowed but logged.
        """
        decision, reason = self.check_access(module_name, validation_status)
        self._log_decision(module_name, validation_status, decision, reason)

        if decision == PolicyDecision.WARN:
            warning = (
                f"WARNING: Accessing speculative module '{module_name}'. "
                f"This module is unvalidated and unreviewed. {reason}"
            )
            logger.warning(warning)
            return warning

        return ""

    def _log_decision(
        self,
        module_name: str,
        validation_status: str,
        decision: PolicyDecision,
        reason: str,
        user_id: Optional[str] = None,
    ) -> None:
        """Log policy decision to audit trail."""
        entry = AuditEntry(
            timestamp=datetime.now().isoformat(),
            module_name=module_name,
            validation_status=validation_status,
            environment=self.environment.value,
            decision=decision.value,
            reason=reason,
            user_id=user_id,
        )
        self.audit_trail.append(entry)
        logger.info(f"Policy decision: {decision.value} for {module_name}")

    def save_audit_trail(self, filepath: str) -> None:
        """
        Save immutable audit trail to file.

        This creates a timestamped record of all policy enforcement decisions.
        """
        data = {
            'timestamp': datetime.now().isoformat(),
            'environment': self.environment.value,
            'total_decisions': len(self.audit_trail),
            'decisions': [entry.to_dict() for entry in self.audit_trail],
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"Audit trail saved to {filepath}")

    def _load_audit_trail(self) -> None:
        """Load audit trail from file if it exists."""
        if not self.audit_file or not Path(self.audit_file).exists():
            return

        try:
            with open(self.audit_file, 'r') as f:
                data = json.load(f)
            for entry_dict in data.get('decisions', []):
                entry = AuditEntry(**entry_dict)
                self.audit_trail.append(entry)
        except Exception as e:
            logger.warning(f"Could not load audit trail: {e}")

    def get_audit_summary(self) -> Dict:
        """Get summary statistics of policy decisions."""
        decisions = {}
        for entry in self.audit_trail:
            d = entry.decision
            decisions[d] = decisions.get(d, 0) + 1

        return {
            'total_decisions': len(self.audit_trail),
            'by_decision': decisions,
            'blocked_count': decisions.get('block', 0),
            'allowed_count': decisions.get('allow', 0),
            'warnings': decisions.get('warn', 0),
        }
