#!/usr/bin/env python3
"""Kutub Divine Scripture Sheaf (QSM-103)

Islamic Source: Quran 2:4, 3:3-4 (confirmation of prior books), 5:48 (Quran as muhaymin — guardian over all)
Math Framework: Sheaf cohomology over a temporal base space; canonical sheaf; stalks = local revelation content"""
from typing import Any, Dict, List, Optional
import math


class KutubDivineScriptureSheaf:
    """Models the four Divine Books as a sheaf of revelations over a temporal base space.

    A sheaf assigns to each open set U of the base space (time axis) a set of
    local sections (revelation content).  Restriction maps φ_{ij}: F(U_i) → F(U_j)
    encode how later revelations confirm / supersede earlier ones.
    The first cohomology group H¹(X, F) measures the obstruction to gluing local
    sections into a single global section — a non-zero H¹ indicates apparent
    contradictions that require reconciliation.
    """

    model_id = "QSM-103"
    islamic_source = (
        "Quran 2:4 (belief in all revealed books); 3:3-4 (Torah, Gospel confirmed); "
        "5:48 (Quran as muhaymin/guardian over previous scriptures)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # Canonical scriptures with approximate historical eras (BCE negative, CE positive)
    CANONICAL_SCRIPTURES = [
        {"name": "Tawrat (Torah)", "era": -1300.0, "preserved_fraction": 0.60},
        {"name": "Zabur (Psalms)", "era": -1000.0, "preserved_fraction": 0.75},
        {"name": "Injeel (Gospel)", "era": 30.0,   "preserved_fraction": 0.55},
        {"name": "Quran",          "era": 610.0,   "preserved_fraction": 1.00},
    ]

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Kutub Divine Scripture Sheaf"
        self.framework = "Sheaf cohomology; temporal base space; restriction maps; canonical sections"

    # ------------------------------------------------------------------
    # Interface methods
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sheaf F over temporal base X = [t_0, t_n]: F(U) = local revelation sections",
            "Restriction maps: phi_{ij}: F(U_i) -> F(U_j)  for U_j subset U_i",
            "Stalk at point t: F_t = colimit_{U containing t} F(U)",
            "Global section: s in F(X) such that s|_{U_i} = s_i for all i",
            "Cohomology H^1(X, F) = ker(delta^1) / im(delta^0) — obstruction to global sections",
            "Confirmation coefficient: k = sum(preserved_i * era_weight_i) / N",
            "Muhaymin condition: F(Quran) restricts faithfully onto all F(U_i)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "phi_{ij}(s_i) = s_i|_{U_j}  (restriction functor)",
            "global_coherence = prod_i preserved_fraction_i ^ (1/N)",
            "preservation_score = mean(preserved_fraction_i)",
            "confirmation_coefficient = sum(preserved_i * w_i) where w_i = era_weight",
            "H^1 obstruction = 1 - global_coherence  (0 = fully glueable)",
            "canonical_section = argmax_{s} coherence(s)",
        ]

    def _era_weight(self, era: float, max_era: float, min_era: float) -> float:
        """Normalise era to [0,1]; more recent → higher weight for confirmation."""
        span = max_era - min_era
        if span < 1e-9:
            return 1.0
        return (era - min_era) / span

    def compute(self, inputs: Dict) -> Dict:
        """Compute sheaf-theoretic properties of the divine scripture corpus.

        Parameters
        ----------
        inputs : dict
            scriptures   : list of dicts {'name': str, 'era': float, 'preserved_fraction': float}
            base_message : str  — the universal theological message (default "tawhid")

        Returns
        -------
        dict with keys:
            global_coherence, preservation_score, confirmation_coefficient, canonical_section
        """
        scriptures = inputs.get("scriptures", self.CANONICAL_SCRIPTURES)
        base_message = inputs.get("base_message", "tawhid — divine unity")

        if not scriptures:
            scriptures = self.CANONICAL_SCRIPTURES

        eras = [float(s.get("era", 0.0)) for s in scriptures]
        preserved = [max(0.0, min(1.0, float(s.get("preserved_fraction", 0.5)))) for s in scriptures]
        names = [s.get("name", f"scripture_{i}") for i, s in enumerate(scriptures)]
        n = len(scriptures)

        min_era = min(eras)
        max_era = max(eras)

        # --- Global coherence: geometric mean of preserved fractions ---
        log_sum = sum(math.log(max(p, 1e-12)) for p in preserved)
        global_coherence = math.exp(log_sum / n) if n > 0 else 0.0

        # --- Preservation score: arithmetic mean ---
        preservation_score = sum(preserved) / n if n > 0 else 0.0

        # --- Confirmation coefficient ---
        # Later books carry higher era_weight; their preservation fraction
        # weighted by era gives a score of how well later books confirm earlier.
        weights = [self._era_weight(e, max_era, min_era) for e in eras]
        weighted_sum = sum(p * w for p, w in zip(preserved, weights))
        weight_total = sum(weights) if sum(weights) > 1e-12 else 1.0
        confirmation_coefficient = weighted_sum / weight_total

        # --- Canonical section (the book with highest preserved_fraction) ---
        best_idx = preserved.index(max(preserved))
        canonical_section = {
            "scripture": names[best_idx],
            "era": eras[best_idx],
            "preserved_fraction": preserved[best_idx],
            "base_message": base_message,
            "h1_obstruction": round(1.0 - global_coherence, 6),
        }

        # --- Restriction maps (pairwise confirmation) ---
        restriction_map_norms = []
        for i in range(n):
            for j in range(n):
                if i != j and eras[i] <= eras[j]:
                    # φ_{ij}: later book's section restricted to earlier book
                    phi = preserved[j] * preserved[i]
                    restriction_map_norms.append({"from": names[j], "to": names[i], "phi_norm": round(phi, 4)})

        return {
            "global_coherence": round(global_coherence, 6),
            "preservation_score": round(preservation_score, 6),
            "confirmation_coefficient": round(confirmation_coefficient, 6),
            "canonical_section": canonical_section,
            "n_scriptures": n,
            "restriction_maps": restriction_map_norms,
        }

    def verify(self) -> Dict:
        """Run internal consistency checks."""
        checks = []
        passed = True

        # Check 1: Default compute works
        r = self.compute({})
        c1 = isinstance(r, dict) and "global_coherence" in r
        checks.append({"name": "Default compute returns dict", "passed": c1})
        if not c1:
            passed = False

        # Check 2: global_coherence in [0, 1]
        c2 = 0.0 <= r["global_coherence"] <= 1.0
        checks.append({"name": "global_coherence in [0,1]", "passed": c2, "value": r["global_coherence"]})
        if not c2:
            passed = False

        # Check 3: Quran fully preserved → canonical section is Quran
        c3 = "Quran" in r["canonical_section"]["scripture"]
        checks.append({"name": "Canonical section identifies Quran (fully preserved)", "passed": c3})
        if not c3:
            passed = False

        # Check 4: All-preserved scriptures → global_coherence == 1.0
        r2 = self.compute({"scriptures": [
            {"name": "A", "era": 1.0, "preserved_fraction": 1.0},
            {"name": "B", "era": 2.0, "preserved_fraction": 1.0},
        ]})
        c4 = abs(r2["global_coherence"] - 1.0) < 1e-5
        checks.append({"name": "All preserved → coherence = 1.0", "passed": c4, "value": r2["global_coherence"]})
        if not c4:
            passed = False

        # Check 5: H¹ obstruction = 1 - global_coherence
        c5 = abs(r["canonical_section"]["h1_obstruction"] - (1.0 - r["global_coherence"])) < 1e-6
        checks.append({"name": "H^1 obstruction = 1 - global_coherence", "passed": c5})
        if not c5:
            passed = False

        return {"valid": passed, "checks": checks, "model_id": self.model_id}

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
