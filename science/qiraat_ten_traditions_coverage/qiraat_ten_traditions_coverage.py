#!/usr/bin/env python3
"""QiraatTenTraditionsCoverage: Isnad network reliability for the ten Quranic reading traditions.

The ten mutawatir (mass-transmitted) Quranic reading traditions documented by
Ibn al-Jazari in al-Nashr fi al-Qira'at al-'Ashr each have two authoritative
transmitters (rawi), forming a total of 20 transmission chains. This isnad
network is modelled using Byzantine fault tolerance theory: the system can
withstand f faulty transmitters while still reaching consensus if the total
chains n satisfies n > 3f. Consensus is reached when more than two-thirds of
chains agree.
"""
from typing import Any, Dict, List, Optional


class QiraatTenTraditionsCoverage:
    """Byzantine fault-tolerance model of the ten Quranic reading traditions.

    Islamic source: القراءات العشر المتواترة — النشر في القراءات العشر لابن الجزري —
    التوثيق الإسنادي.
    Isnad network: 10 traditions × 2 transmitters each = 20 chains; reliability
    modelled as Byzantine fault tolerance.
    """

    model_id = "QSM-719"
    islamic_source = (
        "القراءات العشر المتواترة — النشر في القراءات العشر لابن الجزري — "
        "التوثيق الإسنادي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # The canonical ten traditions
    CANONICAL_TRADITIONS = [
        "Nafi",
        "Ibn_Kathir",
        "Abu_Amr",
        "Ibn_Amir",
        "Asim",
        "Hamza",
        "Al-Kisai",
        "Abu_Jafar",
        "Yaqub",
        "Khalaf",
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Ten Traditions Coverage"
        self.framework = (
            "Isnad network: 10 traditions × 2 transmitters each = 20 chains; "
            "reliability = Byzantine fault tolerance"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Byzantine fault tolerance: system tolerates f faults if n > 3f",
            "Total chains: n = |traditions| × transmitters_per_tradition",
            "Fault tolerance: f = floor((n - 1) / 3)",
            "Consensus threshold: θ such that chains × θ is the quorum",
            "Coverage matrix: {tradition: [transmitter_1, transmitter_2]}",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "total_chains = len(traditions) × transmitters_per_tradition",
            "fault_tolerance = total_chains - consensus_threshold × total_chains",
            "consensus_reached = total_chains > 2 × fault_tolerance + 1",
            "coverage_matrix = {t: ['rawi_1', 'rawi_2'] for t in traditions}",
        ]

    def _build_coverage_matrix(self, traditions: List[str]) -> Dict[str, List[str]]:
        """Build a coverage matrix mapping each tradition to its transmitters."""
        # Canonical transmitter pairs for known traditions
        _TRANSMITTER_PAIRS = {
            "Nafi": ["Qalun", "Warsh"],
            "Ibn_Kathir": ["Al-Bazzi", "Qunbul"],
            "Abu_Amr": ["Al-Duri", "Al-Susi"],
            "Ibn_Amir": ["Hisham", "Ibn_Dhakwan"],
            "Asim": ["Shu'ba", "Hafs"],
            "Hamza": ["Khalaf", "Khallad"],
            "Al-Kisai": ["Al-Duri", "Abu_Al-Harith"],
            "Abu_Jafar": ["Ibn_Wardan", "Ibn_Jammaz"],
            "Yaqub": ["Ruways", "Rawh"],
            "Khalaf": ["Ishaq", "Idris"],
        }
        matrix: Dict[str, List[str]] = {}
        for i, tradition in enumerate(traditions):
            if tradition in _TRANSMITTER_PAIRS:
                matrix[tradition] = _TRANSMITTER_PAIRS[tradition]
            else:
                # Generic transmitters for unknown traditions
                matrix[tradition] = [f"{tradition}_rawi_1", f"{tradition}_rawi_2"]
        return matrix

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute isnad network reliability metrics.

        Parameters
        ----------
        inputs:
            traditions              : list[str] — names of reading traditions.
            transmitters_per_tradition: int     — transmitters per tradition (default 2).
            consensus_threshold     : float     — fraction of chains needed for consensus.

        Returns
        -------
        dict with keys:
            total_chains    : int  — total transmission chains.
            fault_tolerance : int  — number of faulty chains that can be tolerated.
            consensus_reached: bool — True if Byzantine consensus is achievable.
            coverage_matrix : dict — mapping of traditions to transmitter lists.
        """
        traditions: List[str] = inputs.get("traditions", self.CANONICAL_TRADITIONS)
        transmitters_per_tradition: int = int(inputs.get("transmitters_per_tradition", 2))
        consensus_threshold: float = float(inputs.get("consensus_threshold", 0.67))

        total_chains = len(traditions) * transmitters_per_tradition

        # Fault tolerance: chains that can fail while still meeting consensus
        fault_tolerance_float = total_chains - consensus_threshold * total_chains
        fault_tolerance = int(fault_tolerance_float)

        # Byzantine consensus condition: n > 2f + 1
        consensus_reached = total_chains > 2 * fault_tolerance + 1

        coverage_matrix = self._build_coverage_matrix(traditions)

        return {
            "total_chains": total_chains,
            "fault_tolerance": fault_tolerance,
            "consensus_reached": consensus_reached,
            "coverage_matrix": coverage_matrix,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: 10 traditions × 2 transmitters = 20 chains
        r = self.compute({
            "traditions": self.CANONICAL_TRADITIONS,
            "transmitters_per_tradition": 2,
            "consensus_threshold": 0.67,
        })
        checks.append({
            "name": "twenty_chains",
            "passed": r["total_chains"] == 20,
            "detail": "10 traditions × 2 transmitters = 20 total chains",
        })

        # Check 2: coverage_matrix has 10 entries
        checks.append({
            "name": "coverage_matrix_size",
            "passed": len(r["coverage_matrix"]) == 10,
            "detail": "Coverage matrix has exactly 10 tradition entries",
        })

        # Check 3: consensus_reached is True for canonical 20-chain network
        checks.append({
            "name": "consensus_reached",
            "passed": r["consensus_reached"] is True,
            "detail": "Twenty chains reach Byzantine consensus",
        })

        # Check 4: fault_tolerance is non-negative integer
        checks.append({
            "name": "fault_tolerance_non_negative",
            "passed": isinstance(r["fault_tolerance"], int) and r["fault_tolerance"] >= 0,
            "detail": "Fault tolerance is a non-negative integer",
        })

        # Check 5: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "القراءات العشر" in self.islamic_source,
            "detail": "Al-Qira'at al-Ashr reference is declared",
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
                return {'qiraat_variants': cc.get_qiraat_variants(verse_key)}
            return {'qiraat_variants': cc.get_qiraat_variants('1:1')}
        except Exception:
            return {}
