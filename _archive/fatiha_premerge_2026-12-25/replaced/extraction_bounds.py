"""Extraction error bounds by sampling — the honest replacement for
"3.7M laundering opportunities" rhetoric.

Claims enforced here:
  * No sample checked -> no bound (unbounded=True), whatever the
    population size. A population count without a checked sample
    bounds nothing.
  * Population count not on file -> the report says so on its face;
    the bound applies to the sampling frame only.
  * The bound is one-sided Clopper-Pearson (exact binomial), computed
    by bisection on a log-space binomial CDF. Errors are never
    rounded down.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from research.cqrf.qmath.errors import SpecViolation


def _binom_cdf_le(k: int, n: int, p: float) -> float:
    """P(X <= k) for X ~ Bin(n, p), log-space terms."""
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 1.0 if k >= n else 0.0
    total = 0.0
    lp, lq = math.log(p), math.log1p(-p)
    for i in range(k + 1):
        logpmf = (math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                  + i * lp + (n - i) * lq)
        total += math.exp(logpmf)
    return min(total, 1.0)


def clopper_pearson_upper(errors: int, n: int, confidence: float = 0.95) -> Optional[float]:
    """One-sided upper bound on the true error rate. None if n == 0."""
    if n == 0:
        return None
    if not (0 < errors <= n) and errors != 0:
        raise SpecViolation(f"errors {errors} outside [0, {n}]")
    if errors == 0:
        return 1.0 - (1.0 - confidence) ** (1.0 / n)
    alpha = 1.0 - confidence
    lo, hi = errors / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if _binom_cdf_le(errors, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def required_sample_zero_errors(target_rate: float, confidence: float = 0.95) -> int:
    """n so that 0 errors in n checks bounds the rate at target_rate:
    (1 - p)^n <= 1 - confidence  =>  n >= log(1-conf) / log(1-p)."""
    if not (0 < target_rate < 1):
        raise SpecViolation("target_rate must be in (0, 1)")
    return math.ceil(math.log(1.0 - confidence) / math.log(1.0 - target_rate))


@dataclass(frozen=True)
class BoundReport:
    population_on_file: Optional[int]
    sample_checked: int
    errors_found: int
    confidence: float
    upper_rate: Optional[float]
    unbounded: bool
    statement: str


def certify_by_sampling(population_on_file: Optional[int], sample_checked: int,
                        errors_found: int, confidence: float = 0.95) -> BoundReport:
    if sample_checked < 0 or errors_found < 0 or errors_found > sample_checked:
        raise SpecViolation("errors must satisfy 0 <= errors <= sample_checked")
    if population_on_file is not None and population_on_file < sample_checked:
        raise SpecViolation("population on file smaller than the sample checked")
    upper = clopper_pearson_upper(errors_found, sample_checked, confidence)
    if upper is None:
        return BoundReport(population_on_file, sample_checked, errors_found, confidence,
                           None, True,
                           "no claims checked; no error bound is claimed "
                           "(population size bounds nothing by itself)")
    pop_note = ("population count not on file; bound applies to the sampling "
                "frame that was actually checked" if population_on_file is None
                else f"population on file: {population_on_file}")
    return BoundReport(population_on_file, sample_checked, errors_found, confidence,
                       upper, False,
                       f"{errors_found}/{sample_checked} errors observed; "
                       f"upper bound {upper:.4f} at {confidence:.0%} confidence; {pop_note}")


if __name__ == "__main__":
    print(certify_by_sampling(None, 0, 0).statement)
    print(certify_by_sampling(None, 100, 0).statement)
    print("required n for 1% at 95% with 0 errors:",
          required_sample_zero_errors(0.01))
