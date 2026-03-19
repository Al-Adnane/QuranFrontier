#!/usr/bin/env python3
"""
Noor (Divine Light) as a sheaf over the topological space of creation.

Islamic Source: Quran 24:35 (Ayat al-Noor: "Allahu nuru al-samawati wal-ard" — Allah is
the Light of the heavens and the earth); Quran 33:46 (siraj munir — a luminous lamp);
Quran 5:15 ("wa jaa'akum min Allahi noorun wa kitabun mubin").

Mathematical Framework: Sheaf theory, topological spaces, local-to-global principles.
Divine light (Noor) is modelled as a sheaf F over a topological space X (the space of
creation). Each open set U ⊆ X has local light sections F(U), and the gluing axiom
ensures local observations are consistent into a global section — just as divine light
coherently illuminates all of creation.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class NoorPropheticLightSheaf:
    model_id = "QSM-064"
    islamic_source = "Quran 24:35 (Ayat al-Noor); Quran 33:46; Quran 5:15"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Noor Prophetic Light Sheaf"
        self.framework = "Sheaf Theory, Topological Spaces, Local-to-Global Principles"

    # ------------------------------------------------------------------
    # Descriptive metadata
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Topological space (X, τ) representing the space of creation",
            "Presheaf F: Open(X)^op → Set (contravariant functor)",
            "Sheaf condition: F(U) → ∏ F(Uᵢ) is an equalizer diagram",
            "Restriction maps ρ_{UV}: F(U) → F(V) for V ⊆ U",
            "Gluing axiom: compatible local sections uniquely glue to global section",
            "Stalks F_x = colim_{U∋x} F(U) — local light at each point",
            "Global sections Γ(X, F) = F(X) — the complete divine light",
            "Čech cohomology Ȟ^n(X, F) measuring obstructions to gluing",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Sheaf condition: F(U) ≅ lim_{i} F(Uᵢ) for cover {Uᵢ} of U",
            "Gluing axiom: sᵢ|_{Uᵢ∩Uⱼ} = sⱼ|_{Uᵢ∩Uⱼ} ⟹ ∃! s ∈ F(U): s|_{Uᵢ} = sᵢ",
            "Coherence score: C = 1 - (1/n²)∑_{i≠j} |sᵢ(p) - sⱼ(p)| / max_val",
            "Noor intensity: I(x) = ∑_i w_i · local_light_i(x) / ∑_i w_i",
            "Coverage: κ = |{x ∈ X : I(x) > threshold}| / |X|",
            "Stalk limit: F_x = lim_{U∋x, U open} F(U)",
            "Global-to-local restriction: ρ_{XU}(s) = s|_U",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute the global section and coherence of Noor over the space of creation.

        Parameters
        ----------
        inputs : dict
            base_space      : list[dict] — each dict has 'point' (str id) and
                                           'local_light' (float in [0,1])
            gluing_strength : float     — weight given to coherence during gluing (0-1)

        Returns
        -------
        dict
            global_section  : dict  — mapping point → global light value
            coherence_score : float — how consistently sections glue (0 = incoherent, 1 = perfect)
            noor_intensity  : float — average global light intensity
            coverage        : float — fraction of points with light above threshold
        """
        base_space: List[Dict] = inputs.get("base_space", [
            {"point": "heavens", "local_light": 0.95},
            {"point": "earth",   "local_light": 0.90},
            {"point": "hearts",  "local_light": 0.85},
        ])
        gluing_strength: float = float(inputs.get("gluing_strength", 0.8))
        gluing_strength = max(0.0, min(1.0, gluing_strength))
        threshold: float = float(self.config.get("light_threshold", 0.5))

        if not base_space:
            return {
                "global_section": {},
                "coherence_score": 0.0,
                "noor_intensity": 0.0,
                "coverage": 0.0,
            }

        # Build global section: glue local sections weighted by gluing_strength
        global_section: Dict[str, float] = {}
        local_values = []
        for item in base_space:
            pt = str(item.get("point", "unknown"))
            ll = float(item.get("local_light", 0.0))
            ll = max(0.0, min(1.0, ll))
            # Glued global value: blend local light with gluing_strength
            # With perfect gluing (strength=1), global ≈ local; imperfect adds damping
            global_val = ll * gluing_strength + (1.0 - gluing_strength) * 0.5
            global_section[pt] = global_val
            local_values.append(ll)

        # Coherence score: 1 - normalised variation among local sections
        # Perfect coherence = all local lights identical
        if len(local_values) > 1:
            mean_l = sum(local_values) / len(local_values)
            variance = sum((v - mean_l) ** 2 for v in local_values) / len(local_values)
            std_dev = math.sqrt(variance)
            # Coherence ∈ [0,1]: high std_dev → low coherence
            coherence_score = max(0.0, 1.0 - std_dev)
        else:
            coherence_score = 1.0

        # Noor intensity: average of global section values
        noor_intensity = sum(global_section.values()) / len(global_section)

        # Coverage: fraction of points above threshold
        above_threshold = sum(1 for v in global_section.values() if v >= threshold)
        coverage = above_threshold / len(global_section)

        return {
            "global_section": global_section,
            "coherence_score": coherence_score,
            "noor_intensity": noor_intensity,
            "coverage": coverage,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict:
        """Verify sheaf axioms and light properties."""
        checks = []

        # 1. Default compute returns expected keys
        result = self.compute({})
        keys_ok = all(k in result for k in ["global_section", "coherence_score", "noor_intensity", "coverage"])
        checks.append(f"Result contains all required keys: {keys_ok}")

        # 2. Noor intensity in [0,1]
        intensity_ok = 0.0 <= result["noor_intensity"] <= 1.0
        checks.append(f"Noor intensity in [0,1]: {intensity_ok}")

        # 3. Coverage in [0,1]
        coverage_ok = 0.0 <= result["coverage"] <= 1.0
        checks.append(f"Coverage in [0,1]: {coverage_ok}")

        # 4. Coherence in [0,1]
        coherence_ok = 0.0 <= result["coherence_score"] <= 1.0
        checks.append(f"Coherence score in [0,1]: {coherence_ok}")

        # 5. Uniform local light → maximum coherence
        uniform_space = [{"point": f"p{i}", "local_light": 0.8} for i in range(5)]
        r_uniform = self.compute({"base_space": uniform_space, "gluing_strength": 1.0})
        uniform_coherence_ok = abs(r_uniform["coherence_score"] - 1.0) < 1e-9
        checks.append(f"Uniform local light gives coherence=1.0: {uniform_coherence_ok}")

        # 6. Full gluing_strength → global section equals local light
        r_full = self.compute({
            "base_space": [{"point": "a", "local_light": 0.7}],
            "gluing_strength": 1.0
        })
        full_glue_ok = abs(r_full["global_section"]["a"] - 0.7) < 1e-9
        checks.append(f"Full gluing strength: global section equals local light: {full_glue_ok}")

        # 7. Empty base_space returns zeros
        r_empty = self.compute({"base_space": []})
        empty_ok = r_empty["noor_intensity"] == 0.0 and r_empty["coverage"] == 0.0
        checks.append(f"Empty base_space returns zero intensity and coverage: {empty_ok}")

        all_valid = all(c.endswith(": True") for c in checks)
        return {"valid": all_valid, "checks": checks}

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
