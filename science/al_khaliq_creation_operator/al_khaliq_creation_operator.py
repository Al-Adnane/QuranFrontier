#!/usr/bin/env python3
"""AlKhaliqCreationOperator: Al-Khaliq as creation operator in quantum field theory.

Al-Khaliq (الخالق) — The Creator — appears in Al-Hashr:24. Al-Baqarah:117 states
"badi' al-samawati wa al-ard" (Originator of the heavens and earth). This model
formalises Al-Khaliq as the creation (raising) operator a† in QFT, which raises the
occupation number: a†|n> = sqrt(n+1)|n+1>. Creation from vacuum corresponds to
a†|0> = |1>. Energy levels: E_n = hbar*omega*(n + 1/2).
"""
from typing import Any, Dict, List, Optional
import math


class AlKhaliqCreationOperator:
    """Creation operator model of Al-Khaliq (The Creator).

    Islamic source: Quran Al-Hashr:24; Al-Baqarah:117
    ('Al-Khaliq Al-Bari Al-Musawwir'; 'badi' al-samawati wa al-ard').
    """

    model_id = "QSM-582"
    islamic_source = "Quran Al-Hashr:24; Al-Baqarah:117 ('Al-Khaliq Al-Bari Al-Musawwir')"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    HBAR = 1.0545718e-34  # J·s

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Khaliq Creation Operator"
        self.framework = "Quantum field theory, creation operator, Fock space, harmonic oscillator"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Creation operator: a^dagger |n> = sqrt(n+1) |n+1>",
            "Annihilation operator: a |n> = sqrt(n) |n-1>",
            "Number operator: N = a^dagger * a; N|n> = n|n>",
            "Vacuum: a|0> = 0; a^dagger|0> = |1>  (creation from nothing)",
            "Energy: E_n = hbar*omega*(n + 0.5)  (zero-point energy at n=0)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "a^dagger |n> = sqrt(n+1) |n+1>",
            "a |n> = sqrt(n) |n-1>",
            "[a, a^dagger] = 1  (canonical commutation)",
            "E_n = hbar * omega * (n + 0.5)",
            "khalq: a^dagger acting on vacuum |0> -> |1>",
        ]

    def _creation_amplitude(self, n: int) -> float:
        """Matrix element <n+1|a†|n> = sqrt(n+1)."""
        if n < 0:
            return 0.0
        return math.sqrt(n + 1)

    def _annihilation_amplitude(self, n: int) -> float:
        """Matrix element <n-1|a|n> = sqrt(n)."""
        if n <= 0:
            return 0.0
        return math.sqrt(n)

    def _energy_level(self, n: int, omega: float = 1.0) -> float:
        """Energy E_n = hbar*omega*(n + 0.5) in units where hbar=1."""
        return omega * (n + 0.5)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute creation operator metrics.

        Parameters
        ----------
        inputs:
            n     : int   — initial occupation number (default 0 = vacuum).
            omega : float — angular frequency in natural units (default 1.0).

        Returns
        -------
        dict with keys:
            n_initial        : initial Fock state n.
            n_after_creation : n+1 after applying a†.
            creation_amplitude: sqrt(n+1).
            energy_n         : E_n = hbar*omega*(n+0.5).
            energy_n_plus_1  : E_{n+1}.
            zero_point_energy: E_0 = omega/2.
        """
        n: int = int(inputs.get("n", 0))
        omega: float = float(inputs.get("omega", 1.0))

        if n < 0:
            n = 0

        amp = self._creation_amplitude(n)
        e_n = self._energy_level(n, omega)
        e_n1 = self._energy_level(n + 1, omega)
        e_0 = self._energy_level(0, omega)

        return {
            "n_initial": n,
            "n_after_creation": n + 1,
            "creation_amplitude": amp,
            "energy_n": e_n,
            "energy_n_plus_1": e_n1,
            "zero_point_energy": e_0,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r0 = self.compute({"n": 0, "omega": 1.0})
        checks.append({
            "name": "vacuum_creation",
            "passed": r0["n_after_creation"] == 1,
            "detail": "a†|0> = |1>: creation from vacuum gives occupation 1",
        })
        checks.append({
            "name": "creation_amplitude_vacuum",
            "passed": abs(r0["creation_amplitude"] - 1.0) < 1e-9,
            "detail": "<1|a†|0> = sqrt(1) = 1",
        })
        checks.append({
            "name": "zero_point_energy",
            "passed": abs(r0["zero_point_energy"] - 0.5) < 1e-9,
            "detail": "E_0 = omega/2 = 0.5 for omega=1",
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
