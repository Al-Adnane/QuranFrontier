"""Every failure is raised. `assert` is not used: `python -O` strips it."""


class QMathError(Exception):
    """Base class."""


class SpecViolation(QMathError):
    """A record breaks a rule of the specification."""


class FormulaError(QMathError):
    """A formula is ill-formed or ill-typed."""


class ProverMissing(QMathError):
    """Z3 or Lean is not installed. Never converted into a pass."""


class StoreMissing(QMathError):
    """A source file is absent. Never converted into evidence of absence."""
