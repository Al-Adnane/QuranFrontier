#!/usr/bin/env python3
"""AlBasitDilationOperator: Al-Basit as dilation operator, inverse of Al-Qabid.

Al-Basit (الباسط, The Expander) is modelled as a dilation mapping f(x) = lambda*x
with |lambda| > 1. Together with Al-Qabid (contraction), they form an inverse pair:
basit * qabid = identity when their lambda values are reciprocals. This formalises
the Quranic teaching that Allah expands and constricts provision in perfect balance.
"""
from typing import Any, Dict, List, Optional
import math


class AlBasitDilationOperator:
    """Dilation mapping model grounded in Al-Basit (The Expander).

    Islamic source: Quran Al-Baqarah:245 — Allah expands provision for whom He wills.
    Al-Basit is formalised as f(x) = lambda*x with |lambda| > 1, the inverse of the
    Al-Qabid contraction. basit * qabid = identity when lambda_basit = 1/lambda_qabid.
    """

    model_id = "QSM-590"
    islamic_source = "Quran Al-Baqarah:245 (Allah expands — Al-Basit, complement of Al-Qabid)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Basit Dilation Operator"
        self.framework = "Dilation mapping, inverse pair with Al-Qabid, expansion in phase space"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Dilation mapping: f(x) = lambda*x, |lambda| > 1",
            "Inverse pair: basit(qabid(x)) = x when lambda_basit = 1/lambda_qabid",
            "Expansion factor: |lambda| > 1 → magnification",
            "Composition identity: f_basit ∘ f_qabid = identity",
            "Scale group: {lambda^n : n in Z} forms multiplicative group",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f_basit(x) = lambda_b * x,  |lambda_b| > 1",
            "f_qabid(x) = lambda_q * x,  |lambda_q| < 1",
            "basit * qabid = identity: lambda_b * lambda_q = 1",
            "expansion after n steps: x_n = lambda_b^n * x_0",
            "scale ratio: lambda_b = 1 / lambda_q",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply dilation mapping and check inverse-pair property.

        Parameters
        ----------
        inputs:
            lambda_basit : float — dilation factor, should satisfy |lambda_basit| > 1 (default 2.0).
            lambda_qabid : float — contraction factor for pair check (default 0.5).
            x0           : float — initial value (default 1.0).
            n_steps      : int   — number of iterations (default 5).

        Returns
        -------
        dict with keys:
            lambda_basit     : dilation factor.
            x_final          : value after n_steps dilations.
            is_dilation      : bool, True if |lambda_basit| > 1.
            inverse_pair_err : |lambda_basit * lambda_qabid - 1|, measures identity.
            expansion_ratio  : x_final / x0.
        """
        lambda_b = float(inputs.get("lambda_basit", 2.0))
        lambda_q = float(inputs.get("lambda_qabid", 0.5))
        x0 = float(inputs.get("x0", 1.0))
        n_steps = int(inputs.get("n_steps", 5))

        is_dilation = abs(lambda_b) > 1.0
        x_final = (lambda_b ** n_steps) * x0
        inverse_pair_err = abs(lambda_b * lambda_q - 1.0)
        expansion_ratio = x_final / x0 if x0 != 0 else float("inf")

        return {
            "lambda_basit": lambda_b,
            "x_final": x_final,
            "is_dilation": is_dilation,
            "inverse_pair_err": inverse_pair_err,
            "expansion_ratio": expansion_ratio,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"lambda_basit": 2.0, "lambda_qabid": 0.5, "x0": 1.0, "n_steps": 5})
        checks.append({
            "name": "is_dilation_flag",
            "passed": r["is_dilation"] is True,
            "detail": "|lambda| > 1 correctly identified as dilation",
        })

        checks.append({
            "name": "inverse_pair_identity",
            "passed": r["inverse_pair_err"] < 1e-10,
            "detail": "basit * qabid = identity when lambda_b = 1/lambda_q",
        })

        checks.append({
            "name": "expansion_grows",
            "passed": r["x_final"] > 1.0,
            "detail": "Dilation expands the initial value",
        })

        r_contract = self.compute({"lambda_basit": 0.5, "lambda_qabid": 2.0})
        checks.append({
            "name": "contraction_not_dilation",
            "passed": r_contract["is_dilation"] is False,
            "detail": "|lambda| < 1 correctly identified as non-dilation",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
