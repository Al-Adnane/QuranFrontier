#!/usr/bin/env python3
"""PolysemyFatrDerivationalGraph: Root derivational graph for Quranic fatr/fitra.

The root f-t-r (فطر) in Lisan al-Arab means: create (خلق), split/crack (شق),
break the fast (أفطر), to split apart (تفطّر). Derivations include fitra (innate
nature), iftaar (breaking fast), and tafattur (splitting). This module models
the semantic graph using shortest-path distance from the proto-meaning.
"""
from typing import Any, Dict, List, Optional


class PolysemyFatrDerivationalGraph:
    """Root derivational graph model for fatr with etymological branching.

    Islamic source: فِطْرَتَ اللَّهِ الَّتِي فَطَرَ النَّاسَ عَلَيْهَا (الروم:٣٠) — لسان العرب: فطر: خلق، شق، أفطر، تفطّر
    """

    model_id = "QSM-726"
    islamic_source = "فِطْرَتَ اللَّهِ الَّتِي فَطَرَ النَّاسَ عَلَيْهَا (الروم:٣٠) — لسان العرب: فطر: خلق، شق، أفطر، تفطّر"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Derivational graph: form → (root_meaning, derived_meaning, semantic_path, distance)
    DERIVATION_MAP = {
        "fatr":      ("create",  "create/originate",    ["proto-fatr", "create"],                                   0.0),
        "fitra":     ("create",  "innate_nature",        ["proto-fatr", "create", "innate-disposition", "fitra"],    1.0),
        "iftaar":    ("split",   "fast-breaking",        ["proto-fatr", "split", "break-seal", "iftaar"],            2.0),
        "tafattur":  ("split",   "splitting_apart",      ["proto-fatr", "split", "crack", "tafattur"],               2.0),
        "fatara":    ("create",  "to_create",            ["proto-fatr", "create", "fatara"],                         0.5),
        "infatar":   ("split",   "splitting_open",       ["proto-fatr", "split", "infatar"],                         1.5),
    }

    # Context hint → preferred form
    CONTEXT_FORM_MAP = {
        "nature":   "fitra",
        "innate":   "fitra",
        "fast":     "iftaar",
        "ramadan":  "iftaar",
        "crack":    "tafattur",
        "split":    "tafattur",
        "create":   "fatr",
        "origin":   "fatr",
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Fatr Derivational Graph"
        self.framework = "Root derivational graph; shortest path = semantic distance; etymological branching"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Derivational graph G = (V, E) where V = derived forms, E = morphological steps",
            "Root node: proto-fatr (create/split duality at origin)",
            "Shortest path d(root, form) = semantic distance",
            "Semantic path: sequence of morphological/semantic transformations",
            "Etymological branching: two main branches — CREATE and SPLIT",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "distance(form) = steps from proto-meaning to derived meaning",
            "fatr (root) → distance 0; fitra → distance 1; iftaar/tafattur → distance 2",
            "semantic_path = [proto-fatr, ..., derived_form]",
            "root_meaning = proto-meaning of the form (create or split)",
            "derived_meaning = specific contextual meaning of the form",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute derivational graph analysis for fatr/fitra.

        Parameters
        ----------
        inputs:
            derived_form : str — the specific Quranic form (fatr/fitra/iftaar/tafattur).
            context      : str — surrounding context for form detection.

        Returns
        -------
        dict with keys:
            root_meaning  : str   — proto-meaning (create or split).
            derived_meaning: str  — specific meaning of this form.
            semantic_path : list  — sequence of nodes from root to derived form.
            distance      : float — number of steps from proto-meaning.
        """
        derived_form: str = inputs.get("derived_form", "fatr")
        context: str = inputs.get("context", "")

        # Context-based form detection
        if derived_form not in self.DERIVATION_MAP:
            ctx_lower = context.lower()
            detected = "fatr"
            for hint, form in self.CONTEXT_FORM_MAP.items():
                if hint in ctx_lower:
                    detected = form
                    break
            derived_form = detected

        root_meaning, derived_meaning, semantic_path, distance = self.DERIVATION_MAP[derived_form]

        return {
            "root_meaning": root_meaning,
            "derived_meaning": derived_meaning,
            "semantic_path": semantic_path,
            "distance": distance,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: fatr → distance 0 (proto-meaning)
        r = self.compute({"derived_form": "fatr"})
        checks.append({
            "name": "fatr_distance_zero",
            "passed": r["distance"] == 0.0,
            "detail": "Fatr (root form) should have distance 0 from proto-meaning",
        })

        # Check 2: fitra → distance 1
        r2 = self.compute({"derived_form": "fitra"})
        checks.append({
            "name": "fitra_distance_one",
            "passed": r2["distance"] == 1.0,
            "detail": "Fitra should have distance 1 from proto-meaning",
        })

        # Check 3: iftaar → innate_nature is wrong; iftaar → fast-breaking, distance 2
        r3 = self.compute({"derived_form": "iftaar"})
        checks.append({
            "name": "iftaar_distance_two",
            "passed": r3["distance"] == 2.0 and r3["derived_meaning"] == "fast-breaking",
            "detail": "Iftaar should have distance 2 and mean fast-breaking",
        })

        # Check 4: semantic_path is a list
        checks.append({
            "name": "semantic_path_is_list",
            "passed": isinstance(r2["semantic_path"], list) and len(r2["semantic_path"]) > 0,
            "detail": "Semantic path must be a non-empty list",
        })

        # Check 5: distance monotone (fatr < fitra < iftaar)
        checks.append({
            "name": "distance_monotone",
            "passed": r["distance"] < r2["distance"] < r3["distance"],
            "detail": "Distance must increase with derivational depth",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الروم" in self.islamic_source,
            "detail": "Surah Al-Rum reference is declared",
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
            src = getattr(self, 'islamic_source', '')
            root = getattr(self, 'root_trilateral', getattr(self, 'root_code', ''))
            results = cc.search_arabic(root) if root else cc.search_arabic(src[:10])
            return {'search_results': results, 'root': root}
        except Exception:
            return {}
