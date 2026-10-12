"""Qiraat transmission — consensus strength as fault tolerance.

VERIFY. The ten mutawatir readings are each transmitted through multiple
independent narrator chains. Treating certification as a Byzantine
agreement problem quantifies how much independent corroboration a
reading has: how many chains could be corrupt while the reading remains
certain. This is an original framing of an existing isnad system.
"""
from typing import Dict


class QiraatTransmission:
    kind = "VERIFY"
    source = "Mutawatir qiraat isnad system; Byzantine fault tolerance"

    def compute(self, traditions: int, transmitters_per_tradition: int,
                agreeing_chains: int | None = None) -> Dict:
        if traditions <= 0 or transmitters_per_tradition <= 0:
            raise ValueError("traditions and transmitters must be positive")

        total_chains = traditions * transmitters_per_tradition
        # BFT: to tolerate f faults you need n > 3f  =>  f_max = floor((n-1)/3)
        f_tolerable = (total_chains - 1) // 3

        if agreeing_chains is None:
            agreeing_chains = total_chains
        agreeing_chains = min(agreeing_chains, total_chains)
        dissenting = total_chains - agreeing_chains

        certified = dissenting <= f_tolerable
        return {
            "total_chains": total_chains,
            "faults_tolerable": f_tolerable,
            "dissenting_chains": dissenting,
            "certified_mutawatir": certified,
            "consensus_ratio": round(agreeing_chains / total_chains, 4),
            "source": self.source,
        }

    def verify(self) -> bool:
        # 10 traditions x 2 transmitters (the standard rawi pair) = 20 chains
        r = self.compute(10, 2)
        assert r["total_chains"] == 20 and r["faults_tolerable"] == 6
        assert r["certified_mutawatir"]
        # Too many dissenting chains breaks certification
        r = self.compute(10, 2, agreeing_chains=12)
        assert not r["certified_mutawatir"]
        return True
