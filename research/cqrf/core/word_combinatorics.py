"""Word-combinatorics measurements: the open problems our corpus can actually test.

The WORDS-conference register (combinatorics on words) is where this framework has the
strongest contact, because our object *is* a set of words over a 28-letter alphabet.
Several of its open problems make claims about quantities we can compute exactly:

  * **Square conjecture** — a word of length n contains at most n distinct squares.
  * **Runs conjecture** — (stated for binary alphabets) a word of length n has at most
    n runs.
  * **Repetition threshold** (Dejean) — the minimal exponent avoidable over a k-letter
    alphabet.
  * **Factor complexity** p(k) — the number of distinct factors of length k.
  * **Palindromic complexity** — the number of distinct palindromic factors.
  * **Abelian squares** — factors uv with π(u) = π(v) (the Parikh layer in action).

Each measurement is compared against the conjectured bound where one exists. Passing is
**only consistency** — a finite word can refute such a bound with one counterexample and
can never prove it. Where a bound is stated for binary alphabets (runs) our 28-letter
corpus cannot test it, and that is stated rather than glossed.
"""
from __future__ import annotations

import collections
from typing import Any, Dict, Iterable, List, Sequence, Tuple

from .model import nu, pi


def _letters(text: str) -> str:
    return nu(text)


# --------------------------------------------------------------------------
def distinct_squares(w: str) -> Dict[str, Any]:
    """Distinct factors of the form xx (Square conjecture: ≤ |w|)."""
    n = len(w)
    seen = set()
    for length in range(1, n // 2 + 1):
        for i in range(0, n - 2 * length + 1):
            block = w[i:i + length]
            if w[i + length:i + 2 * length] == block:
                seen.add(block)
    return {"n": n, "distinctSquares": len(seen), "bound": n,
            "withinBound": len(seen) <= n}


def _minimal_period(factor: str) -> int:
    """Smallest p such that the factor has period p (p = len(factor) if aperiodic)."""
    n = len(factor)
    for p in range(1, n):
        if all(factor[k] == factor[k + p] for k in range(n - p)):
            return p
    return n


def runs(w: str) -> Dict[str, Any]:
    """Maximal repetitions with MINIMAL period p and length ≥ 2p, maximal both ways.

    A run's period must be minimal: 'aaaa' has one run (p=1), not two. An earlier
    version counted p=1 and p=2 separately and reported 2 — the period of a
    repetition is its smallest, and every non-minimal period is the same occurrence
    seen twice.
    """
    n = len(w)
    found = set()
    for p in range(1, n // 2 + 1):
        i = 0
        while i + 2 * p <= n:
            j = i + p
            while j < n and w[j] == w[j - p]:
                j += 1
            if j - i >= 2 * p:
                if not (i > 0 and w[i - 1] == w[i - 1 + p]):
                    factor = w[i:j]
                    if _minimal_period(factor) == p:
                        found.add((i, j - i, p))
            i = max(i + 1, j - p + 1)
    return {"n": n, "runs": len(found), "bound": n, "withinBound": len(found) <= n,
            "note": "bound is conjectured for binary alphabets; reported for reference"}


def factor_complexity(w: str, up_to: int = 10) -> Dict[str, Any]:
    """p(k) = number of distinct factors of length k, for k = 1..up_to."""
    n = len(w)
    p = {}
    for k in range(1, min(up_to, n) + 1):
        p[k] = len({w[i:i + k] for i in range(n - k + 1)})
    ratios = {k: round(p[k] / k, 3) for k in p}
    return {"n": n, "p": p, "pOverK": ratios,
            "maxPOverK": max(ratios.values()) if ratios else None}


def palindromic_complexity(w: str) -> Dict[str, Any]:
    """Distinct palindromic factors (bounded by |w|)."""
    n = len(w)
    pals = set()
    for i in range(n):
        for j in range(i + 1, n + 1):
            f = w[i:j]
            if f == f[::-1]:
                pals.add(f)
    return {"n": n, "distinctPalindromes": len(pals), "bound": n,
            "withinBound": len(pals) <= n}


def _parikh_local(s: str) -> tuple:
    """Parikh of a (already normalised) factor, without re-normalising.

    ``model.pi`` runs the full Σ₂₈ normalisation on every call. In the O(n²) loops
    below that is called ~330k times per 100 verses and dominated the profile (59 s of
    62 s). This counts the characters present directly — correct for the equality test
    (abelian equivalence over whatever alphabet the factor uses) and alphabet-agnostic,
    so the pure functions still work on Latin test strings.
    """
    return tuple(sorted(collections.Counter(s).items()))


def abelian_squares(w: str) -> Dict[str, Any]:
    """Factors uv with π(u) = π(v) — the Parikh layer in action."""
    n = len(w)
    count = 0
    for i in range(n):
        for length in range(1, (n - i) // 2 + 1):
            if _parikh_local(w[i:i + length]) == _parikh_local(w[i + length:i + 2 * length]):
                count += 1
    return {"n": n, "abelianSquares": count}


def max_exponent(w: str) -> float:
    """Largest e such that some factor is a power of exponent e."""
    n = len(w)
    best = 1.0
    for p in range(1, n // 2 + 1):
        i = 0
        while i + 2 * p <= n:
            j = i + p
            while j < n and w[j] == w[j - p]:
                j += 1
            if j - i >= 2 * p:
                best = max(best, (j - i) / p)
            i = max(i + 1, j - p + 1)
    return round(best, 4)


# --------------------------------------------------------------------------
ORDER_SENSITIVE = ("distinctSquares", "runs", "maxExponent", "distinctPalindromes",
                   "abelianSquares")


def _stats(s: str) -> Dict[str, float]:
    """The order-sensitive word statistics of a word, in one pass."""
    return {
        "distinctSquares": distinct_squares(s)["distinctSquares"],
        "runs": runs(s)["runs"],
        "maxExponent": max_exponent(s),
        "distinctPalindromes": palindromic_complexity(s)["distinctPalindromes"],
        "abelianSquares": abelian_squares(s)["abelianSquares"],
    }


def word_profile(text: str) -> Dict[str, Any]:
    """The raw word-combinatorics statistics of one verse (cheap; no null)."""
    w = nu(text)
    if len(w) < 4:
        return {"defined": False, "reason": "too short", "n": len(w)}
    st = _stats(w)
    return {"defined": True, "n": len(w), **st,
            "note": "order-sensitive statistics; a permutation null is the right contrast "
                    "because every one of them changes when the letters are shuffled"}


def word_profile_contrast(texts: Sequence[str], *, sample: int = 200,
                          n_samples: int = 30, seed: int = 0) -> Dict[str, Any]:
    """Corpus-level: are the word statistics DISCRIMINATING against a permutation null?

    Each statistic is order-sensitive, so shuffling a verse's own letters destroys it.
    If the observed value sat at the null mean for every verse, the statistic would be
    a constant and useless — the v4.7 failure. Reported per statistic with the z-score
    spread, so a degenerate statistic is visible rather than shipped.
    """
    import random
    import statistics as _st

    pairs = list(texts)
    if sample < len(pairs):
        step = max(1, len(pairs) // sample)
        pairs = pairs[::step][:sample]

    z: Dict[str, List[float]] = {k: [] for k in ORDER_SENSITIVE}
    obs_out: Dict[str, List[float]] = {k: [] for k in ORDER_SENSITIVE}
    for i, t in enumerate(pairs):
        w = nu(t)
        if len(w) < 4:
            continue
        o = _stats(w)
        rng = random.Random(seed + i)
        pool = list(w)
        sims: Dict[str, List[float]] = {k: [] for k in ORDER_SENSITIVE}
        for _ in range(n_samples):
            rng.shuffle(pool)
            s = _stats("".join(pool))
            for k in ORDER_SENSITIVE:
                sims[k].append(s[k])
        for k in ORDER_SENSITIVE:
            vals = sims[k]
            m = sum(vals) / len(vals)
            sd = (_st.pstdev(vals) if len(vals) > 1 else 0.0)
            obs_out[k].append(o[k])
            if sd:
                z[k].append((o[k] - m) / sd)

    out: Dict[str, Any] = {"versesSampled": len(pairs), "nullSamples": n_samples}
    for k in ORDER_SENSITIVE:
        zs = z[k]
        if not zs:
            out[k] = {"defined": False}
            continue
        out[k] = {
            "nullMeanOfObserved": round(sum(obs_out[k]) / len(obs_out[k]), 3),
            "zMedian": round(_st.median(zs), 3),
            "zMin": round(min(zs), 3), "zMax": round(max(zs), 3),
            "distinctZTo0.1": len({round(v, 1) for v in zs}),
            "discriminates": (max(zs) - min(zs)) > 1.0,
        }
    out["note"] = ("Every statistic here is order-sensitive, so the permutation null is "
                   "the right contrast. `discriminates` is False when a statistic's "
                   "z-score is effectively constant — a tautology, not a measurement.")
    out["disclaimer"] = "Descriptive contrast only — not evidence of design or miracle."
    return out


def measure(texts: Sequence[str], labels: Sequence[str] | None = None,
            sample: int | None = None) -> Dict[str, Any]:
    """Run the measurements over a corpus (all of it, or a fixed sample)."""
    labels = list(labels or [str(i) for i in range(len(texts))])
    pairs = list(zip(labels, texts))
    if sample is not None and sample < len(pairs):
        step = max(1, len(pairs) // sample)
        pairs = pairs[::step][:sample]

    sq_viol, run_viol, pal_viol = [], [], []
    max_over_k, max_exp, tot_sq, tot_runs = 0.0, 0.0, 0, 0
    worst_sq = worst_run = None
    for lab, t in pairs:
        w = _letters(t)
        if len(w) < 4:
            continue
        s = distinct_squares(w)
        r = runs(w)
        fc = factor_complexity(w, 10)
        pc = palindromic_complexity(w)
        me = max_exponent(w)
        tot_sq += s["distinctSquares"]
        tot_runs += r["runs"]
        max_over_k = max(max_over_k, fc["maxPOverK"] or 0)
        max_exp = max(max_exp, me)
        if not s["withinBound"]:
            sq_viol.append({"label": lab, "n": s["n"], "squares": s["distinctSquares"]})
        if not r["withinBound"]:
            run_viol.append({"label": lab, "n": r["n"], "runs": r["runs"]})
        if not pc["withinBound"]:
            pal_viol.append({"label": lab, "n": pc["n"], "palindromes": pc["distinctPalindromes"]})
        if worst_sq is None or s["distinctSquares"] / max(1, s["n"]) > worst_sq[2]:
            worst_sq = (lab, s["n"], s["distinctSquares"] / max(1, s["n"]))
        if worst_run is None or r["runs"] / max(1, r["n"]) > worst_run[2]:
            worst_run = (lab, r["n"], r["runs"] / max(1, r["n"]))

    return {
        "wordsMeasured": len(pairs),
        "sampled": sample is not None and sample < len(texts),
        "squareConjecture": {
            "claim": "at most n distinct squares in a word of length n",
            "violations": len(sq_viol), "worstRatio": round(worst_sq[2], 4) if worst_sq else None,
            "worstWord": worst_sq[0] if worst_sq else None,
            "examples": sq_viol[:3],
        },
        "runsConjecture": {
            "claim": "at most n runs (stated for binary alphabets)",
            "violations": len(run_viol), "worstRatio": round(worst_run[2], 4) if worst_run else None,
            "testableHere": False,
            "note": "our alphabet is up to 28 letters, so this cannot test the binary claim",
            "examples": run_viol[:3],
        },
        "palindromicBound": {
            "claim": "at most n distinct palindromic factors",
            "violations": len(pal_viol), "examples": pal_viol[:3],
        },
        "factorComplexity": {"maxPOverK": round(max_over_k, 4)},
        "maxExponent": {"max": max_exp},
        "disclaimer": ("Measurements of a finite corpus. Passing a bound is consistency, "
                       "not proof; a single counterexample would refute it."),
    }
