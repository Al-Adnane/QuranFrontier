"""
Theological Integrity Decorators

Decorators to enforce validation levels on science modules and prevent
misuse of unvalidated research in production contexts.
"""

import os
import logging
from functools import wraps
from typing import Callable, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class PolicyViolationError(Exception):
    """Raised when a module violates theological policy."""
    pass


def _is_production() -> bool:
    """Check if running in production mode."""
    return os.getenv('ENVIRONMENT', 'dev').lower() == 'production'


def _log_policy_event(
    decorator_name: str,
    module_name: str,
    action: str,
    status: str,
    reason: str = ""
) -> None:
    """Log policy enforcement event."""
    timestamp = datetime.now().isoformat()
    log_entry = {
        'timestamp': timestamp,
        'decorator': decorator_name,
        'module': module_name,
        'action': action,
        'status': status,
        'reason': reason,
        'environment': os.getenv('ENVIRONMENT', 'dev'),
    }
    logger.info(f"Policy event: {log_entry}")


def validated(func: Callable) -> Callable:
    """
    @validated decorator for modules that have passed theological review.

    These modules are safe for all contexts (dev, staging, production).
    No restrictions apply.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        _log_policy_event(
            'validated',
            func.__module__,
            'allow',
            'PASS',
            'Module has been reviewed and approved'
        )
        return func(*args, **kwargs)
    wrapper._validation_status = 'validated'
    wrapper._blocked_in_production = False
    return wrapper


def research_only(reason: str = "") -> Callable:
    """
    @research_only decorator for experimental modules.

    These modules are safe for development and research but blocked
    in production environments. Requires environment check.
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            if _is_production():
                error_msg = (
                    f"Module {func.__module__} is marked @research_only "
                    f"and cannot be used in production. "
                    f"Reason: {reason or 'Under active research'}"
                )
                _log_policy_event(
                    'research_only',
                    func.__module__,
                    'block',
                    'DENIED',
                    f"Production execution blocked: {reason}"
                )
                raise PolicyViolationError(error_msg)

            _log_policy_event(
                'research_only',
                func.__module__,
                'allow',
                'PASS',
                f"Allowed in dev/staging: {reason}"
            )
            return func(*args, **kwargs)

        wrapper._validation_status = 'research_only'
        wrapper._blocked_in_production = True
        wrapper._reason = reason
        return wrapper
    return decorator


def speculative(reason: str = "") -> Callable:
    """
    @speculative decorator for unproven conjecture modules.

    These modules propose novel connections that lack peer review or
    Islamic scholarly validation. Blocked in production, logged heavily
    in development, require explicit consent.
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            if _is_production():
                error_msg = (
                    f"Module {func.__module__} contains speculative conjecture "
                    f"and is forbidden in production. "
                    f"Details: {reason or 'Unvalidated theory'}"
                )
                _log_policy_event(
                    'speculative',
                    func.__module__,
                    'block',
                    'DENIED',
                    f"Speculative module blocked in production"
                )
                raise PolicyViolationError(error_msg)

            # In dev/staging, log warning
            logger.warning(
                f"SPECULATIVE MODULE: {func.__module__} "
                f"Reason: {reason or 'Unvalidated conjecture'}"
            )
            _log_policy_event(
                'speculative',
                func.__module__,
                'allow_with_warning',
                'WARN',
                f"Speculative module allowed in dev/staging: {reason}"
            )
            return func(*args, **kwargs)

        wrapper._validation_status = 'speculative'
        wrapper._blocked_in_production = True
        wrapper._reason = reason
        wrapper._requires_consent = True
        return wrapper
    return decorator


def unproven(reason: str = "") -> Callable:
    """
    @unproven decorator for completely unvalidated modules.

    These modules are:
    - Not peer-reviewed mathematically
    - Not theologically grounded
    - Forbidden everywhere except explicit research context
    - Must be explicitly imported with warning acknowledgment

    Strongest restriction.
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Always blocked - requires explicit override
            error_msg = (
                f"Module {func.__module__} is marked @unproven and cannot be used. "
                f"This module is unvalidated and unreviewed. "
                f"Details: {reason or 'No peer review, no Islamic validation'}"
            )

            # Check for explicit override
            override_token = os.getenv(
                f'ALLOW_UNPROVEN_{func.__module__.upper().replace(".", "_")}',
                ""
            )

            if not override_token:
                _log_policy_event(
                    'unproven',
                    func.__module__,
                    'block',
                    'DENIED',
                    "Unproven module - no override token provided"
                )
                raise PolicyViolationError(error_msg)

            _log_policy_event(
                'unproven',
                func.__module__,
                'allow_override',
                'WARN',
                f"Unproven module allowed via explicit override: {reason}"
            )
            return func(*args, **kwargs)

        wrapper._validation_status = 'unproven'
        wrapper._blocked_everywhere = True
        wrapper._requires_explicit_override = True
        wrapper._reason = reason
        return wrapper
    return decorator


class PolicyGate:
    """
    Routes module access based on validation status and environment.

    Enforces the theological integrity policy across the entire system.
    """

    def __init__(self, environment: str = 'dev'):
        self.environment = environment.lower()
        self.allowed_environments = {
            'validated': ['dev', 'staging', 'production'],
            'research_only': ['dev', 'staging'],
            'speculative': ['dev'],
            'unproven': [],  # Never allowed without override
        }

    def check_access(
        self,
        module_name: str,
        validation_status: str,
        require_override: bool = False
    ) -> tuple[bool, str]:
        """
        Check if a module can be accessed in current environment.

        Returns:
            (allowed: bool, reason: str)
        """
        if validation_status not in self.allowed_environments:
            return False, f"Unknown validation status: {validation_status}"

        allowed_envs = self.allowed_environments[validation_status]

        if self.environment not in allowed_envs:
            return False, (
                f"Module '{module_name}' with status '{validation_status}' "
                f"is not allowed in '{self.environment}' environment. "
                f"Allowed in: {', '.join(allowed_envs)}"
            )

        if require_override and validation_status != 'validated':
            return False, (
                f"Module requires explicit override token for '{validation_status}'"
            )

        return True, "Access allowed"

    def enforce(
        self,
        module_name: str,
        validation_status: str,
        require_override: bool = False
    ) -> None:
        """
        Enforce access policy, raising exception if denied.

        Raises:
            PolicyViolationError: If access is denied
        """
        allowed, reason = self.check_access(
            module_name,
            validation_status,
            require_override
        )

        if not allowed:
            _log_policy_event(
                'policy_gate',
                module_name,
                'block',
                'DENIED',
                reason
            )
            raise PolicyViolationError(reason)

        _log_policy_event(
            'policy_gate',
            module_name,
            'allow',
            'PASS',
            reason
        )
