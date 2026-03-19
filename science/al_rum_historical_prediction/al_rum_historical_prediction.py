#!/usr/bin/env python3
"""AlRumHistoricalPrediction: AR(p) autoregressive time series forecasting.

Quran 30:2-4 records a prophecy: "The Romans have been defeated in the
nearest land — but after their defeat they will be victorious within three
to nine years." This was fulfilled when the Byzantines defeated the Sassanid
Persians at the Battle of Nineveh (627 CE). The module models this as a
time series prediction problem using a simple AR(p) model, echoing the
Quranic assertion that historical patterns can be predicted.
"""
from typing import Any, Dict, List, Optional
import math


class AlRumHistoricalPrediction:
    """Autoregressive AR(p) model for historical time series.

    Islamic source: Quran 30:2-4 — prediction that Romans will defeat Persians within 3-9 years.
    """

    model_id = "QSM-330"
    islamic_source = "Quran 30:2-4 — Romans defeated but will be victorious within 3-9 years"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Rum Historical Prediction"
        self.framework = "Time series prediction, ARIMA-like autoregressive model"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "AR(p): X_t = Σ_{i=1}^p φ_i * X_{t-i} + ε_t",
            "Yule-Walker equations: Γ φ = γ",
            "Autocorrelation: r_k = Cov(X_t, X_{t-k}) / Var(X_t)",
            "Forecast: X_{t+h} = Σ φ_i * X_{t+h-i}",
            "Prediction error: RMSE = sqrt(mean((y_hat - y)²))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "X_t = Σ φ_i*X_{t-i} + ε_t",
            "φ = Γ^{-1} γ  [Yule-Walker]",
            "RMSE = sqrt(mean((X_hat - X)²))",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _mean(self, data):
        return sum(data) / len(data) if data else 0.0

    def _autocov(self, data, lag):
        """Sample autocovariance at given lag."""
        n = len(data)
        mu = self._mean(data)
        if n <= lag:
            return 0.0
        return sum((data[i] - mu) * (data[i - lag] - mu) for i in range(lag, n)) / n

    def _yule_walker(self, data, p):
        """Solve Yule-Walker for AR(p) coefficients using Gaussian elimination."""
        # Build autocorrelation matrix
        r = [self._autocov(data, k) for k in range(p + 1)]
        if r[0] == 0:
            return [0.0] * p

        # Normalise to correlation
        rho = [r[k] / (r[0] + 1e-300) for k in range(p + 1)]

        # Toeplitz system: R * phi = rho[1..p]
        # R[i,j] = rho[|i-j|]
        size = p
        A = [[rho[abs(i - j)] for j in range(size)] for i in range(size)]
        b = [rho[i + 1] for i in range(size)]

        # Gaussian elimination with partial pivoting
        for col in range(size):
            # Find pivot
            max_row = max(range(col, size), key=lambda r_: abs(A[r_][col]))
            A[col], A[max_row] = A[max_row], A[col]
            b[col], b[max_row] = b[max_row], b[col]

            if abs(A[col][col]) < 1e-15:
                continue

            for row in range(col + 1, size):
                factor = A[row][col] / A[col][col]
                for c in range(col, size):
                    A[row][c] -= factor * A[col][c]
                b[row] -= factor * b[col]

        # Back substitution
        phi = [0.0] * size
        for i in range(size - 1, -1, -1):
            if abs(A[i][i]) < 1e-15:
                phi[i] = 0.0
            else:
                phi[i] = (b[i] - sum(A[i][j] * phi[j] for j in range(i + 1, size))) / A[i][i]

        return phi

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Fit AR(p) model and generate forecast.

        Parameters
        ----------
        inputs:
            history        : list of floats — observed time series.
            forecast_steps : int — steps ahead to forecast (default 5).

        Returns
        -------
        dict: forecast, ar_coefficients, prediction_error, rum_score.
        """
        history = list(inputs.get("history", [100, 90, 85, 95, 100, 105, 98, 102]))
        forecast_steps = int(inputs.get("forecast_steps", 5))

        if not history:
            history = [1.0, 1.0]

        history = [float(x) for x in history]
        forecast_steps = max(1, forecast_steps)

        # AR order: min(3, len//3)
        p = max(1, min(3, len(history) // 3))

        # Mean-centre before fitting; add mean back after forecasting
        mu_hist = self._mean(history)
        centred = [x - mu_hist for x in history]

        phi = self._yule_walker(centred, p)

        # Generate forecast on centred series, then add mean back
        window = list(centred[-p:])
        forecast = []
        for _ in range(forecast_steps):
            val = sum(phi[i] * window[-(i + 1)] for i in range(p))
            forecast.append(val + mu_hist)
            window.append(val)

        # One-step in-sample prediction error (on original scale)
        if len(centred) > p:
            preds_in = []
            actuals = []
            for t in range(p, len(centred)):
                pred = sum(phi[i] * centred[t - 1 - i] for i in range(p)) + mu_hist
                preds_in.append(pred)
                actuals.append(history[t])
            rmse = math.sqrt(sum((a - p_) ** 2 for a, p_ in zip(actuals, preds_in)) / len(actuals))
        else:
            rmse = 0.0

        # Rum score: predictability (low RMSE relative to std of history)
        std_hist = math.sqrt(sum((x - self._mean(history))**2 for x in history) / len(history)) + 1e-9
        rum_score = math.exp(-rmse / std_hist)

        return {
            "forecast": forecast,
            "ar_coefficients": phi,
            "prediction_error": rmse,
            "rum_score": rum_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"history": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0], "forecast_steps": 3})

        checks.append({
            "name": "forecast_length",
            "passed": len(r["forecast"]) == 3,
            "detail": "Forecast has correct number of steps",
        })
        checks.append({
            "name": "ar_coefficients_list",
            "passed": isinstance(r["ar_coefficients"], list) and len(r["ar_coefficients"]) >= 1,
            "detail": "AR coefficients returned as list",
        })
        checks.append({
            "name": "rum_score_range",
            "passed": 0.0 <= r["rum_score"] <= 1.0,
            "detail": "Rum score in [0,1]",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
