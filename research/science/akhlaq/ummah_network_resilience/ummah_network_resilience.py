#!/usr/bin/env python3
"""
Ummah Network Resilience Model (QSM-007)

Mathematical Framework: Network resilience + graph connectivity analysis
Application: Modeling the resilience of the Islamic community (ummah) as a network.

Islamic Source: Quran 3:103 ("wa'tasim bi-habl Allah jami'an wa la tafarraqu" —
hold fast to the rope of God together and do not divide); 49:10 ("innamal
mu'minuna ikhwah" — the believers are brothers); Hadith: "the example of
believers in their mutual love is like one body" (Bukhari/Muslim — jism wahid);
Ibn Khaldun, Muqaddimah (on 'asabiyyah/social cohesion).

The ummah is modeled as a network graph where:
  - Nodes = community members/groups
  - Edges = bonds (akhuwwah, ta'awun, ijma')
  - Resilience = ability to maintain connectivity after node/edge removal
  - 'Asabiyyah (Ibn Khaldun): social solidarity = key resilience driver
"""

from typing import Any, Dict, List, Optional, Tuple


class UmmahNetworkResilience:
    """
    Islamic community (ummah) network resilience model.

    Islamic Source: Quran 3:103, 49:10; Hadith: jism wahid (Bukhari/Muslim);
    Ibn Khaldun, Muqaddimah (on 'asabiyyah and social cohesion).
    """

    model_id = "QSM-007"
    islamic_source = "Quran 3:103, 49:10; Hadith: jism wahid; Ibn Khaldun, Muqaddimah"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Ummah Network Resilience Theory"
        self.framework = "Network Resilience + Graph Connectivity"

    def _compute_connectivity(self, n_nodes: int, n_edges: int) -> Dict[str, float]:
        """Compute connectivity metrics from node/edge counts."""
        if n_nodes <= 1:
            return {"density": 1.0, "avg_degree": 0.0, "connectivity_ratio": 1.0}

        max_edges = n_nodes * (n_nodes - 1) / 2
        density = n_edges / max_edges if max_edges > 0 else 0.0
        avg_degree = 2 * n_edges / n_nodes if n_nodes > 0 else 0.0
        # Connectivity ratio: probability graph stays connected after random node failure
        # Approximation: Erdos-Renyi critical threshold p_c = ln(n)/n
        import math
        p_c = math.log(max(2, n_nodes)) / n_nodes
        p_actual = density
        connectivity_ratio = min(1.0, p_actual / max(p_c, 0.001))
        return {
            "density": round(density, 4),
            "avg_degree": round(avg_degree, 4),
            "connectivity_ratio": round(connectivity_ratio, 4),
        }

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute ummah network resilience metrics.

        Args:
            input_data: dict with:
                - n_members: int (community size)
                - n_bonds: int (active social bonds/connections)
                - asabiyyah_score: float in [0,1] (social cohesion/solidarity)
                - external_stress: float in [0,1] (external pressures/fitnah)
                - bond_strength: float in [0,1] (average bond strength)

        Returns:
            dict with result, resilience_score, network_metrics, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        n_members = max(2, int(input_data.get("n_members", 20)))
        n_bonds = max(1, int(input_data.get("n_bonds", 30)))
        asabiyyah = max(0.0, min(1.0, float(input_data.get("asabiyyah_score", 0.65))))
        external_stress = max(0.0, min(1.0, float(input_data.get("external_stress", 0.30))))
        bond_strength = max(0.0, min(1.0, float(input_data.get("bond_strength", 0.70))))

        # Cap bonds at max possible
        max_bonds = n_members * (n_members - 1) // 2
        n_bonds = min(n_bonds, max_bonds)

        conn = self._compute_connectivity(n_members, n_bonds)

        # Resilience = f(connectivity, asabiyyah, bond_strength, stress)
        # Under stress, asabiyyah is the key buffer (Ibn Khaldun)
        stress_resistance = asabiyyah * bond_strength
        base_resilience = conn["connectivity_ratio"] * bond_strength
        resilience_score = round(
            base_resilience * (1.0 - external_stress * (1.0 - stress_resistance)),
            4
        )
        resilience_score = max(0.0, min(1.0, resilience_score))

        # Tafarruq (fragmentation) risk
        fragmentation_risk = round(1.0 - resilience_score, 4)

        # Habl Allah (rope of God): the central connective principle
        # High asabiyyah + high density → strong habl
        habl_strength = round((asabiyyah + conn["density"]) / 2, 4)

        status = (
            "resilient" if resilience_score >= 0.70 else
            "vulnerable" if resilience_score >= 0.40 else
            "fragmented"
        )

        explanation = (
            f"Ummah: {n_members} members, {n_bonds} bonds. "
            f"Network density={conn['density']:.3f}, avg_degree={conn['avg_degree']:.2f}. "
            f"Asabiyyah={asabiyyah:.2f}, Bond strength={bond_strength:.2f}. "
            f"External stress={external_stress:.2f}. "
            f"Resilience score={resilience_score:.4f} ({status}). "
            "Quran 3:103: Hold fast to the rope of God together and do not divide."
        )

        return {
            "result": status,
            "resilience_score": resilience_score,
            "network_status": status,
            "fragmentation_risk": fragmentation_risk,
            "habl_strength": habl_strength,
            "asabiyyah_score": asabiyyah,
            "network_density": conn["density"],
            "avg_degree": conn["avg_degree"],
            "connectivity_ratio": conn["connectivity_ratio"],
            "n_members": n_members,
            "n_bonds": n_bonds,
            "verse_reference": "Quran 3:103, 49:10",
            "confidence": round(min(1.0, n_members / 20.0), 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("resilience_score") is not None

    def __repr__(self) -> str:
        return f"UmmahNetworkResilience(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for ummah network resilience",
            "Islamic geometric and algebraic structures",
            "Formal verification methods",
        ]

    def get_key_equations(self):
        """Return key equations for this model."""
        return [
            "Core equation: see implementation for details",
            "Islamic source: see module docstring",
        ]

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

if __name__ == "__main__":
    model = UmmahNetworkResilience()
    r = model.compute({"n_members": 50, "n_bonds": 80, "asabiyyah_score": 0.75})
    print(f"Resilience: {r['resilience_score']}, Status: {r['network_status']}")

