#!/usr/bin/env python3
"""AsbabZaynabSocialNormOverride: Social norm evolution model (QSM-750).

Occasion of Revelation: Al-Ahzab 33:37. The Prophet's marriage to Zaynab
(may Allah be pleased with her) after her divorce from Zayd abolished the
pre-Islamic custom of treating adopted sons as biological sons (tabanni).
Modelled as a social norm transition from an old equilibrium (adoption taboo)
to a new divinely-established equilibrium, driven by divine override.
"""
from typing import Any, Dict, List, Optional


class AsbabZaynabSocialNormOverride:
    """Social norm evolution model: adoption custom abolished by divine decree.

    Islamic source: أسباب نزول الأحزاب:٣٧ — زواج النبي ﷺ من زينب وإبطال
    التبني — أسباب النزول للواحدي.
    """

    model_id = "QSM-750"
    islamic_source = (
        "أسباب نزول الأحزاب:٣٧ — زواج النبي ﷺ من زينب وإبطال التبني "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Zaynab Social Norm Override"
        self.framework = (
            "Social norm evolution: old equilibrium (adoption taboo) replaced by new equilibrium"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Norm state space: N = [0, 1] (old norm → new norm strength)",
            "Divine override operator: D: N_old → N_new = 1.0",
            "Norm delta: ΔN = N_new - N_old",
            "Social resistance attenuation: ¬divine_override → N_new = N_old × (1 - resistance)",
            "Equilibrium stability: divinely_established equilibrium is globally stable",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "new_norm_strength = 1.0 if divine_override else old_norm_strength * (1 - social_resistance)",
            "norm_delta = new_norm_strength - old_norm_strength",
            "adoption_ban = divine_override",
            "equilibrium_type = 'divinely_established' if divine_override else 'social_convention'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute social norm transition metrics.

        Parameters
        ----------
        inputs:
            old_norm_strength : float — strength of the pre-Islamic adoption norm [0, 1].
            divine_override   : bool  — whether divine revelation abolished the old norm.
            social_resistance : float — community resistance to norm change [0, 1].

        Returns
        -------
        dict with keys:
            new_norm_strength : float — strength of the post-revelation norm.
            norm_delta        : float — change in norm strength.
            adoption_ban      : bool  — whether adoption-as-parenthood is prohibited.
            equilibrium_type  : str   — 'divinely_established' or 'social_convention'.
        """
        old_norm_strength: float = float(inputs.get("old_norm_strength", 0.8))
        divine_override: bool = bool(inputs.get("divine_override", True))
        social_resistance: float = float(inputs.get("social_resistance", 0.5))

        old_norm_strength = max(0.0, min(1.0, old_norm_strength))
        social_resistance = max(0.0, min(1.0, social_resistance))

        if divine_override:
            new_norm_strength = 1.0
            adoption_ban = True
            equilibrium_type = "divinely_established"
        else:
            new_norm_strength = old_norm_strength * (1.0 - social_resistance)
            adoption_ban = False
            equilibrium_type = "social_convention"

        norm_delta = new_norm_strength - old_norm_strength

        return {
            "new_norm_strength": new_norm_strength,
            "norm_delta": norm_delta,
            "adoption_ban": adoption_ban,
            "equilibrium_type": equilibrium_type,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_divine = self.compute({"old_norm_strength": 0.8, "divine_override": True})
        r_human = self.compute({"old_norm_strength": 0.8, "divine_override": False,
                                "social_resistance": 0.3})

        # Check 1: divine override → new_norm_strength = 1.0
        checks.append({
            "name": "divine_max_norm",
            "passed": r_divine["new_norm_strength"] == 1.0,
            "detail": "Divine override establishes norm at full strength",
        })

        # Check 2: adoption_ban = True with divine override
        checks.append({
            "name": "adoption_ban_with_divine",
            "passed": r_divine["adoption_ban"] is True,
            "detail": "Divine override bans adoption-as-parenthood",
        })

        # Check 3: equilibrium type is divinely_established
        checks.append({
            "name": "equilibrium_divine",
            "passed": r_divine["equilibrium_type"] == "divinely_established",
            "detail": "Divine equilibrium type is correctly labelled",
        })

        # Check 4: norm_delta = new - old
        checks.append({
            "name": "norm_delta_correct",
            "passed": abs(r_divine["norm_delta"] - (1.0 - 0.8)) < 1e-9,
            "detail": "Norm delta is the difference between new and old norm strength",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'asbab': cc.get_asbab(verse_key)}
            return {'asbab': {}}
        except Exception:
            return {}
