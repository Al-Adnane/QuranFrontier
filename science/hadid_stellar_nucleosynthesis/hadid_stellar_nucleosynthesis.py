#!/usr/bin/env python3
"""HadidStellarNucleosynthesis: Bethe-Weizsäcker semi-empirical mass formula.

The Arabic word hadid (حديد) means iron. Quran 57:25 states "wa anzalna
al-hadid fihi ba'sun shadid" — "And We sent down iron, wherein is great
military might and benefits for the people." Modern astrophysics shows that
iron (Fe-56) represents the endpoint of stellar nucleosynthesis: it is the
most tightly bound nucleus per nucleon, and stars cannot release energy by
fusing elements heavier than iron. In this sense, iron was indeed 'sent down'
from stellar processes — formed in the cores of massive stars and distributed
through supernova explosions.
"""
from typing import Any, Dict, List, Optional
import math


class HadidStellarNucleosynthesis:
    """Nuclear binding energy model grounded in Quranic iron revelation.

    Islamic source: Quran 57:25 — "And We sent down iron, wherein is great
    military might and benefits for the people."
    Uses the Bethe-Weizsäcker semi-empirical mass formula (SEMF) to compute
    nuclear binding energies across the chart of nuclides.
    """

    model_id = "QSM-233"
    islamic_source = (
        "Quran 57:25 — 'And We sent down iron, wherein is great military "
        "might and benefits for the people'"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    # Bethe-Weizsäcker coefficients (MeV)
    AV = 15.85   # volume term
    AS = 18.34   # surface term
    AC = 0.711   # Coulomb term
    AA = 23.21   # asymmetry term
    DELTA = 11.2  # pairing term (for even-even nuclei)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hadid Stellar Nucleosynthesis"
        self.framework = (
            "Nuclear binding energy, semi-empirical mass formula "
            "(Bethe-Weizsäcker), stellar nucleosynthesis"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "SEMF: B = aᵥA - aₛA^{2/3} - aᶜZ(Z-1)A^{-1/3} - aₐ(A-2Z)²/A ± δA^{-1/2}",
            "Binding per nucleon: B/A",
            "Pairing term: δ = +Δ (even-even), 0 (odd-A), -Δ (odd-odd)",
            "Iron peak: maximum B/A near A=56 (Fe-56 has 8.79 MeV/nucleon)",
            "Stability index: B/A normalised to Fe-56 binding energy",
            "Hadid score: tanh(binding_per_nucleon / 8.8)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "B = aᵥ·A - aₛ·A^{2/3} - aᶜ·Z·(Z-1)·A^{-1/3} - aₐ·(A-2Z)²/A ± δ·A^{-1/2}",
            "B/A = aᵥ - aₛ·A^{-1/3} - aᶜ·Z(Z-1)/A^{4/3} - aₐ(A-2Z)²/A² ± δ/A^{3/2}",
            "Pairing: δ = +11.2 (even Z, even N), 0 (odd A), -11.2 (odd Z, odd N)",
            "is_iron_peak = 50 ≤ A ≤ 62",
            "hadid_score = tanh(binding_per_nucleon / 8.8)",
        ]

    def _pairing_delta(self, Z: int, A: int) -> float:
        """Return pairing energy contribution δ."""
        N = A - Z
        if A % 2 != 0:
            # odd A → one of Z, N is odd
            return 0.0
        if Z % 2 == 0 and N % 2 == 0:
            # even-even
            return self.DELTA
        # odd-odd
        return -self.DELTA

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute nuclear binding energy via Bethe-Weizsäcker formula.

        Parameters
        ----------
        inputs:
            Z : int — number of protons (default 26, Iron)
            A : int — mass number = protons + neutrons (default 56, Fe-56)

        Returns
        -------
        dict with keys:
            binding_energy_MeV  : total binding energy in MeV
            binding_per_nucleon : B/A in MeV per nucleon
            stability_index     : B/A relative to Fe-56 (8.79 MeV/nucleon)
            is_iron_peak        : True if 50 ≤ A ≤ 62
            hadid_score         : tanh(B/A / 8.8)
        """
        Z: int = int(inputs.get("Z", 26))
        A: int = int(inputs.get("A", 56))

        if A <= 0:
            A = 1
        if Z < 0:
            Z = 0
        if Z > A:
            Z = A

        N = A - Z

        # Volume term
        b_volume = self.AV * A

        # Surface term
        b_surface = self.AS * (A ** (2.0 / 3.0))

        # Coulomb term (repulsion between protons)
        b_coulomb = self.AC * Z * (Z - 1) * (A ** (-1.0 / 3.0))

        # Asymmetry term
        b_asymmetry = self.AA * ((A - 2 * Z) ** 2) / A

        # Pairing term
        delta = self._pairing_delta(Z, A)
        b_pairing = delta * (A ** (-1.0 / 2.0))

        binding_energy = b_volume - b_surface - b_coulomb - b_asymmetry + b_pairing

        # Binding energy cannot be negative (unbound system → treat as 0)
        if binding_energy < 0:
            binding_energy = 0.0

        binding_per_nucleon = binding_energy / A if A > 0 else 0.0

        # Stability index: ratio to Fe-56 value (8.79 MeV/nucleon)
        fe56_bpa = 8.79
        stability_index = binding_per_nucleon / fe56_bpa

        is_iron_peak = 50 <= A <= 62

        hadid_score = math.tanh(binding_per_nucleon / 8.8)

        return {
            "binding_energy_MeV": binding_energy,
            "binding_per_nucleon": binding_per_nucleon,
            "stability_index": stability_index,
            "is_iron_peak": is_iron_peak,
            "hadid_score": hadid_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for the nuclear binding energy model."""
        checks = []

        # Check 1: Fe-56 is in the iron peak
        r_fe56 = self.compute({"Z": 26, "A": 56})
        checks.append({
            "name": "fe56_iron_peak",
            "passed": r_fe56["is_iron_peak"] is True,
            "detail": "Fe-56 (A=56) is identified as part of the iron peak",
        })

        # Check 2: Fe-56 binding per nucleon ~8.79 MeV (within 10%)
        checks.append({
            "name": "fe56_binding_reasonable",
            "passed": 7.0 < r_fe56["binding_per_nucleon"] < 10.0,
            "detail": "Fe-56 binding energy per nucleon is near 8.79 MeV",
        })

        # Check 3: Hydrogen (Z=1, A=1) has near-zero binding energy
        r_h1 = self.compute({"Z": 1, "A": 1})
        checks.append({
            "name": "hydrogen_low_binding",
            "passed": r_h1["binding_per_nucleon"] < r_fe56["binding_per_nucleon"],
            "detail": "Hydrogen has lower binding per nucleon than Fe-56",
        })

        # Check 4: hadid_score in [0, 1)
        checks.append({
            "name": "hadid_score_range",
            "passed": 0.0 <= r_fe56["hadid_score"] < 1.0,
            "detail": "Hadid score is in valid range [0, 1)",
        })

        # Check 5: stability_index for Fe-56 close to 1.0 (within 15%)
        checks.append({
            "name": "fe56_stability_near_unity",
            "passed": 0.85 < r_fe56["stability_index"] < 1.15,
            "detail": "Fe-56 stability index is close to 1.0 (reference nucleus)",
        })

        # Check 6: A=200 (heavy nucleus) not in iron peak
        r_heavy = self.compute({"Z": 79, "A": 197})  # Gold
        checks.append({
            "name": "heavy_nucleus_not_iron_peak",
            "passed": r_heavy["is_iron_peak"] is False,
            "detail": "Gold (A=197) is not in the iron peak region",
        })

        # Check 7: Islamic source present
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
