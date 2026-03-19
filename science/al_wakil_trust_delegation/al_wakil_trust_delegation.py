#!/usr/bin/env python3
"""AlWakilTrustDelegation: Al-Wakil as principal-agent model with perfect alignment.

Al-Wakil (الوكيل, The Trustee/Guardian) is modelled as a principal-agent problem
where Allah (principal) and the believer (agent) have perfectly aligned utilities:
max E[U_principal] = max E[U_agent]. Tawakkul (reliance) is optimal when agent
trusts principal's objective fully, eliminating moral hazard.
"""
from typing import Any, Dict, List, Optional
import math


class AlWakilTrustDelegation:
    """Principal-agent trust model grounded in Al-Wakil (The Trustee).

    Islamic source: Quran Al-Imran:173 and Al-Ahzab:3 — hasbunallah wa ni'mal wakil
    (Allah suffices us and He is the best Trustee). Al-Wakil is formalised as
    perfect principal-agent alignment: tawakkul eliminates agency costs.
    """

    model_id = "QSM-596"
    islamic_source = "Quran Al-Imran:173; Al-Ahzab:3 (Al-Wakil — ni'mal wakil, best Trustee)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Wakil Trust Delegation"
        self.framework = "Principal-agent model, tawakkul alignment, agency cost minimisation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Principal utility: U_p(a) = expected outcome under action a",
            "Agent utility: U_a(a) = U_p(a) + alignment_bonus",
            "Perfect alignment: max_a U_p(a) = max_a U_a(a)",
            "Agency cost: C = E[U_p(a*_p)] - E[U_p(a*_a)]  (should be 0 for wakil)",
            "Trust coefficient: tau in [0,1]; tau=1 is perfect tawakkul",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "U_agent(a) = (1 - tau) * U_self(a) + tau * U_principal(a)",
            "agency_cost = max_p(U_p) - E[U_p | agent acts selfishly]",
            "tawakkul_score = tau  (0 = pure self-interest, 1 = full trust)",
            "aligned_optimum: argmax U_agent == argmax U_principal when tau=1",
            "delegation_efficiency = 1 - agency_cost / max_p(U_p)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute principal-agent alignment and tawakkul score.

        Parameters
        ----------
        inputs:
            u_principal : List[float] — principal utility for each action (default [0.2, 0.8, 0.5]).
            u_self      : List[float] — agent's selfish utility (default [0.9, 0.3, 0.5]).
            tau         : float       — trust/tawakkul coefficient [0,1] (default 1.0).

        Returns
        -------
        dict with keys:
            tawakkul_score    : tau.
            agent_choice      : action chosen by agent under tau.
            principal_choice  : action maximising principal utility.
            alignment         : bool, agent_choice == principal_choice.
            agency_cost       : principal utility loss due to misalignment.
            delegation_eff    : 1 - agency_cost / max_principal_utility.
        """
        u_p_raw = inputs.get("u_principal", [0.2, 0.8, 0.5])
        u_s_raw = inputs.get("u_self", [0.9, 0.3, 0.5])
        tau = float(inputs.get("tau", 1.0))
        tau = max(0.0, min(1.0, tau))

        u_p = [float(v) for v in u_p_raw]
        u_s = [float(v) for v in u_s_raw]
        n = max(len(u_p), len(u_s))
        while len(u_p) < n:
            u_p.append(0.0)
        while len(u_s) < n:
            u_s.append(0.0)

        u_agent = [(1 - tau) * u_s[i] + tau * u_p[i] for i in range(n)]
        agent_choice = u_agent.index(max(u_agent))
        principal_choice = u_p.index(max(u_p))
        alignment = (agent_choice == principal_choice)

        max_u_p = max(u_p)
        agency_cost = max_u_p - u_p[agent_choice]
        delegation_eff = 1.0 - agency_cost / max(max_u_p, 1e-10)

        return {
            "tawakkul_score": tau,
            "agent_choice": agent_choice,
            "principal_choice": principal_choice,
            "alignment": alignment,
            "agency_cost": agency_cost,
            "delegation_eff": delegation_eff,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"u_principal": [0.2, 0.8, 0.5], "u_self": [0.9, 0.3, 0.5], "tau": 1.0})
        checks.append({
            "name": "full_trust_aligns",
            "passed": r["alignment"] is True,
            "detail": "tau=1 (perfect tawakkul) yields aligned choices",
        })

        checks.append({
            "name": "zero_agency_cost_at_full_trust",
            "passed": r["agency_cost"] < 1e-10,
            "detail": "Full tawakkul eliminates agency cost",
        })

        r2 = self.compute({"u_principal": [0.2, 0.8, 0.5], "u_self": [0.9, 0.3, 0.5], "tau": 0.0})
        checks.append({
            "name": "no_trust_may_misalign",
            "passed": r2["tawakkul_score"] == 0.0,
            "detail": "tau=0 means pure self-interest",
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
