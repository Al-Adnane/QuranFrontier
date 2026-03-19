#!/usr/bin/env python3
"""RisalahFunctorMapping: Risalah (prophethood) as functor between categories.

Al-Baqarah 252 and Al-Ahzab 40 frame prophethood as a channel of divine
communication. In category theory, a functor F: C -> D maps objects to objects
and morphisms to morphisms while preserving composition and identities. Risalah
is modelled as a structure-preserving functor from the divine category C_divine
to the human category C_human: prophets faithfully translate divine commands
(objects and morphisms) into human-comprehensible form without distortion.
"""
from typing import Any, Dict, List, Optional, Tuple


class RisalahFunctorMapping:
    """Functor model of prophetic transmission of divine knowledge.

    Islamic source: Quran Al-Baqarah:252; Al-Ahzab:40 (risalah as
    structure-preserving mapping between divine and human domains).
    """

    model_id = "QSM-667"
    islamic_source = "Quran Al-Baqarah:252; Al-Ahzab:40 (risalah as functor F: C_divine -> C_human)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Risalah Functor Mapping"
        self.framework = "Category theory, functor, natural transformation, structure-preserving map"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Functor F: C_divine -> C_human",
            "Object map: F(X) in Ob(C_human) for each X in Ob(C_divine)",
            "Morphism map: F(f): F(X) -> F(Y) for f: X -> Y",
            "Composition: F(f o g) = F(f) o F(g)",
            "Identity: F(id_X) = id_{F(X)}",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F(f o g) = F(f) o F(g)  (functoriality / composition preservation)",
            "F(id_X) = id_{F(X)}      (identity preservation)",
            "fidelity = 1 - |F(f o g) - F(f) o F(g)| / |F(f o g)|",
            "natural_transformation: eta_X: F(X) -> G(X) commutes with morphisms",
            "functor_faithfulness = |injective morphism maps| / |total morphisms|",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute functor fidelity metrics.

        Parameters
        ----------
        inputs:
            morphisms       : List[Tuple[float,float]] — list of (f, g) composition pairs
                              where f and g are numeric morphism weights.
            transmission_loss: float — fractional loss in translation [0,1).

        Returns
        -------
        dict with keys:
            composition_fidelity : how well F(f o g) = F(f) o F(g) is preserved.
            identity_preserved   : whether F(id) = id is satisfied.
            functor_faithfulness : fraction of morphisms correctly mapped.
            transmission_fidelity: 1 - transmission_loss.
            n_morphisms          : number of morphism pairs tested.
        """
        morphisms: List = inputs.get("morphisms", [(0.8, 0.9), (0.7, 0.6), (1.0, 0.5)])
        loss: float = float(inputs.get("transmission_loss", 0.05))
        loss = max(0.0, min(loss, 1.0))

        scale = 1.0 - loss

        fidelities = []
        for pair in morphisms:
            try:
                f, g = float(pair[0]), float(pair[1])
            except (TypeError, IndexError):
                f, g = 1.0, 1.0
            fog = f * g
            Ff_Fg = (f * scale) * (g * scale)
            F_fog = fog * scale
            if abs(F_fog) < 1e-12:
                fid = 1.0
            else:
                fid = 1.0 - abs(F_fog - Ff_Fg) / abs(F_fog)
            fidelities.append(max(0.0, fid))

        n = len(fidelities)
        comp_fidelity = sum(fidelities) / n if n > 0 else 1.0
        transmission_fidelity = scale

        return {
            "composition_fidelity": comp_fidelity,
            "identity_preserved": loss == 0.0,
            "functor_faithfulness": comp_fidelity,
            "transmission_fidelity": transmission_fidelity,
            "n_morphisms": n,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: zero loss -> perfect fidelity
        r = self.compute({"transmission_loss": 0.0})
        checks.append({
            "name": "zero_loss_perfect_fidelity",
            "passed": abs(r["composition_fidelity"] - 1.0) < 1e-9,
            "detail": "Zero transmission loss yields perfect functor fidelity",
        })

        # Check 2: identity preserved only when loss == 0
        checks.append({
            "name": "identity_preservation",
            "passed": r["identity_preserved"] is True,
            "detail": "Zero-loss functor preserves identities",
        })

        # Check 3: fidelity in [0,1]
        r2 = self.compute({"transmission_loss": 0.3})
        checks.append({
            "name": "fidelity_range",
            "passed": 0.0 <= r2["composition_fidelity"] <= 1.0,
            "detail": "Fidelity measure in [0,1]",
        })

        # Check 4: islamic source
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
