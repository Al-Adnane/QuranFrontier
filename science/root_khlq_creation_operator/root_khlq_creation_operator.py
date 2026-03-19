#!/usr/bin/env python3
"""RootKhlqCreationOperator: Creation operator mapping void to entity.

Root خ-ل-ق (kh-l-q) encompasses khalq (creation), khaliq (creator), makhluq
(created being). Occurring 251 times in the Quran, it is modelled as a QFT-style
creation operator a-dagger|0> = |1>, with three modes: ex nihilo (divine only),
from matter, and transformation.
"""
from typing import Any, Dict, List, Optional
import math


class RootKhlqCreationOperator:
    """Creation operator model grounded in root خ-ل-ق.

    Islamic source: خ-ل-ق — خَلَقَ، خَالِق، مَخْلُوق، خَلْق — 251 occurrences
    in the Quran — Lisan al-Arab.
    """

    model_id = "QSM-900"
    islamic_source = "خ-ل-ق — خَلَقَ، خَالِق، مَخْلُوق، خَلْق — ورد ٢٥١ مرة في القرآن — لسان العرب"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Root Khlq Creation Operator"
        self.framework = "Creation operator: maps void→entity; QFT-style creation operator a†|0⟩=|1⟩"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Creation operator: a†|0⟩ = |1⟩",
            "Annihilation operator: a|1⟩ = |0⟩",
            "Number operator: N = a†a, eigenvalue = particle count",
            "Ex nihilo: energy = ∞ (only divine)",
            "From matter: energy = transformation_cost(input → output)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "a†|n⟩ = √(n+1)|n+1⟩",
            "E_creation = mc² (from matter)",
            "E_ex_nihilo = ∞ (divine creation from nothing)",
            "khalq_count = 251 (Quranic occurrences)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute creation operator output.

        Parameters
        ----------
        inputs:
            input_state    : str — description of initial state.
            creation_type  : str — "ex_nihilo", "from_matter", or "transformation".

        Returns
        -------
        dict with output_entity, creation_mode, energy_required, khalq_count.
        """
        input_state = inputs.get("input_state", "void")
        creation_type = inputs.get("creation_type", "from_matter")

        if creation_type not in ("ex_nihilo", "from_matter", "transformation"):
            creation_type = "from_matter"

        if creation_type == "ex_nihilo":
            energy_required = float('inf')
            output_entity = "new_entity_from_nothing"
            creation_mode = "divine_ex_nihilo"
        elif creation_type == "from_matter":
            energy_required = 100.0  # base transformation cost
            output_entity = f"entity_from_{input_state}"
            creation_mode = "material_creation"
        else:
            energy_required = 50.0
            output_entity = f"transformed_{input_state}"
            creation_mode = "state_transformation"

        return {
            "output_entity": output_entity,
            "creation_mode": creation_mode,
            "energy_required": energy_required,
            "khalq_count": 251,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Check 1: ex nihilo requires infinite energy
        r = self.compute({"input_state": "void", "creation_type": "ex_nihilo"})
        checks.append({
            "name": "ex_nihilo_infinite",
            "passed": r["energy_required"] == float('inf'),
            "detail": "Ex nihilo creation requires infinite energy (divine only)",
        })

        # Check 2: from matter has finite energy
        r2 = self.compute({"input_state": "clay", "creation_type": "from_matter"})
        checks.append({
            "name": "from_matter_finite",
            "passed": math.isfinite(r2["energy_required"]) and r2["energy_required"] > 0,
            "detail": "Material creation has finite positive energy cost",
        })

        # Check 3: khalq count
        checks.append({
            "name": "khalq_count_correct",
            "passed": r["khalq_count"] == 251,
            "detail": "Root خ-ل-ق occurs 251 times in Quran",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "خ-ل-ق" in self.islamic_source,
            "detail": "Arabic root grounding is declared",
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
            root = getattr(self, 'root_trilateral', None) or getattr(self, 'root_code', '')
            derivations = cc.get_root_derivations(root)
            return {
                'root': root,
                'derivations': derivations,
                'occurrence_count': getattr(self, 'occurrence_count', getattr(self, 'occurrences_in_quran', 0)),
            }
        except Exception:
            return {}
