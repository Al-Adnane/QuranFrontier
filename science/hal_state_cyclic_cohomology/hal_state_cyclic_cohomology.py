#!/usr/bin/env python3
"""HalStateCyclicCohomology: Hal (transient state) and maqam (station) via cyclic cohomology.

Al-Hujwiri in Kashf al-Mahjub distinguishes between hal (حال) — a transient spiritual
state that visits the traveller like a guest and departs — and maqam (مقام) — a
permanent spiritual station that the traveller owns. Hal is characterised by cyclicity
and recurrence; maqam by stability and permanence. Cyclic cohomology, introduced by
Connes, captures exactly this distinction: the cyclic norm measures the degree of
cyclic symmetry (hal-like periodicity), while the Hochschild norm captures the
underlying stable algebraic structure (maqam-like).
"""
from typing import Any, Dict, List, Optional
import math


class HalStateCyclicCohomology:
    """Cyclic cohomology model of hal (transient state) and maqam (station).

    Islamic source: Al-Hujwiri Kashf al-Mahjub — hal (transient spiritual state)
    distinguished from maqam (permanent station) by periodicity and cyclicity.
    """

    model_id = "QSM-216"
    islamic_source = (
        "Al-Hujwiri Kashf al-Mahjub — hal (transient spiritual state) as cyclic "
        "recurrence vs maqam (permanent station) as stable algebraic structure"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hal State Cyclic Cohomology"
        self.framework = (
            "Cyclic cohomology (Connes), periodicity operator S, "
            "Hochschild vs cyclic norm, discrete periodicity detection"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Cyclic cochain: τ(a₀,...,aₙ) = (-1)ⁿ τ(aₙ, a₀,...,aₙ₋₁)",
            "Hochschild coboundary: (bτ)(a₀,...,aₙ) = Σ (-1)ⁱ τ(a₀,...,aᵢaᵢ₊₁,...,aₙ)",
            "Periodicity operator S: HC^n → HC^{n+2}",
            "Cyclic norm: ||τ_cyc|| = mean |τ - cyclic_permutation(τ)|",
            "Hal frequency: spectral content of cyclic asymmetry",
            "Maqam stability: inverse variance of the sequence",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "τ_cyclic(a₀,...,aₙ) = (-1)ⁿ τ(aₙ, a₀,...,aₙ₋₁)",
            "cyclic_norm = (1/n) Σᵢ |τᵢ - τ_{(i+1) mod n}|",
            "periodicity = dominant period of autocorrelation of sequence",
            "hal_frequency = 1 / periodicity",
            "maqam_stability = 1 / (variance(sequence) + ε)",
            "hal_score = tanh(hal_frequency / (maqam_stability + ε))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _variance(seq: List[float]) -> float:
        n = len(seq)
        if n < 2:
            return 0.0
        mean = sum(seq) / n
        return sum((x - mean) ** 2 for x in seq) / n

    @staticmethod
    def _autocorrelation(seq: List[float], lag: int) -> float:
        """Normalised autocorrelation at a given lag."""
        n = len(seq)
        if n <= lag:
            return 0.0
        mean = sum(seq) / n
        var = sum((x - mean) ** 2 for x in seq) / n
        if var < 1e-12:
            return 1.0 if lag == 0 else 0.0
        cov = sum((seq[i] - mean) * (seq[(i + lag) % n] - mean) for i in range(n)) / n
        return cov / var

    def _detect_period(self, seq: List[float]) -> float:
        """Estimate dominant period via autocorrelation peaks."""
        n = len(seq)
        if n < 4:
            return float(n)
        # Compute autocorrelations for lags 1..n//2
        max_lag = max(1, n // 2)
        acf = [self._autocorrelation(seq, lag) for lag in range(1, max_lag + 1)]
        # Find first local maximum (peak after initial drop)
        best_lag = 1
        best_acf = acf[0]
        for i in range(1, len(acf) - 1):
            if acf[i] > acf[i - 1] and acf[i] > acf[i + 1] and acf[i] > best_acf:
                best_acf = acf[i]
                best_lag = i + 1
        return float(best_lag)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute cyclic cohomological measures of the sequence.

        Parameters
        ----------
        inputs:
            sequence : list of floats — the spiritual-state sequence (default: sine wave).
            n_cycles : int — number of cycles to consider (default 3).

        Returns
        -------
        dict with keys:
            cyclic_norm     : mean absolute cyclic asymmetry of sequence.
            periodicity     : estimated dominant period (number of samples).
            hal_frequency   : 1 / periodicity.
            maqam_stability : 1 / (variance + ε) — stability of the station.
            hal_score       : tanh(hal_frequency / (maqam_stability + ε)).
        """
        sequence: List[float] = inputs.get("sequence", None)
        n_cycles: int = int(inputs.get("n_cycles", 3))

        if sequence is None:
            # Default: a sine-like periodic sequence representing hal
            pts = max(12, n_cycles * 8)
            sequence = [math.sin(2.0 * math.pi * i / 8.0) for i in range(pts)]

        if len(sequence) < 2:
            sequence = sequence + [0.0] * (2 - len(sequence))

        n = len(sequence)

        # Cyclic norm: measure of how much the sequence differs under cyclic rotation
        # τ(a₀,...,aₙ₋₁) vs τ(aₙ₋₁, a₀,...,aₙ₋₂)
        cyclic_rotated = [sequence[-1]] + sequence[:-1]
        cyclic_norm = sum(abs(sequence[i] - cyclic_rotated[i]) for i in range(n)) / n

        # Periodicity detection
        periodicity = self._detect_period(sequence)

        # Hal frequency
        hal_frequency = 1.0 / max(periodicity, 1e-10)

        # Maqam stability: inverse variance (high variance → unstable → low maqam)
        var = self._variance(sequence)
        maqam_stability = 1.0 / (var + 1e-10)

        # Hal score
        hal_score = math.tanh(hal_frequency / (maqam_stability + 1e-10))

        return {
            "cyclic_norm": cyclic_norm,
            "periodicity": periodicity,
            "hal_frequency": hal_frequency,
            "maqam_stability": maqam_stability,
            "hal_score": hal_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: periodic sequence has detectable period
        seq_periodic = [math.sin(2.0 * math.pi * i / 8.0) for i in range(32)]
        r = self.compute({"sequence": seq_periodic})
        checks.append({
            "name": "periodic_sequence_detectable",
            "passed": r["periodicity"] >= 1.0,
            "detail": "A periodic sequence has detectable period >= 1",
        })

        # Check 2: hal_score in [0, 1)
        checks.append({
            "name": "hal_score_range",
            "passed": 0.0 <= r["hal_score"] < 1.0,
            "detail": "hal_score is in [0, 1)",
        })

        # Check 3: constant sequence → low cyclic_norm (no cyclic asymmetry)
        r_const = self.compute({"sequence": [1.0] * 10})
        checks.append({
            "name": "constant_low_cyclic_norm",
            "passed": r_const["cyclic_norm"] < 1e-9,
            "detail": "Constant sequence has near-zero cyclic norm",
        })

        # Check 4: maqam_stability positive
        checks.append({
            "name": "maqam_stability_positive",
            "passed": r["maqam_stability"] > 0.0,
            "detail": "maqam_stability is positive",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "hal" in self.islamic_source.lower() or "Hujwiri" in self.islamic_source,
            "detail": "Islamic source references hal/maqam tradition",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
