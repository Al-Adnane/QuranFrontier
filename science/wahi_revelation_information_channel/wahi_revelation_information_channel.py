#!/usr/bin/env python3
"""
Wahi Revelation Information Channel (QSM-076)

Mathematical Framework: Shannon information theory, channel capacity,
noisy channel coding theorem.
Application: Modeling wahi (divine revelation) as an information channel
with theoretically perfect fidelity -- a noiseless channel achieving
maximum capacity per Shannon's theorem.

Islamic Source: Quran 42:51 ("wa ma kana li-bashar an yukallimahu Allah
illa wahyan aw min wara'i hijab aw yursila rasulan fa-yuhiya bi-idhnih
ma yasha'"); Hadith: Jibril came in human form (Bukhari 50) and as a
bell (Bukhari 2); Ibn Hazm, al-Ihkam fi Usul al-Ahkam; al-Razi,
Mafatih al-Ghayb.

Key equations:
  C = B * log2(1 + SNR)  (Shannon-Hartley theorem)
  SNR = signal_power / noise_power
  error_probability ~ exp(-SNR/2) / (sqrt(2*pi*SNR))  (AWGN BER approx)
  divine_fidelity = 1 - error_probability  (-> 1 as noise -> 0)
  transmission_rate = C * (1 - error_probability)
"""

from typing import Any, Dict, List, Optional
import math


class WahiRevelationInformationChannel:
    """
    Wahi (divine revelation) modeled as a Shannon information channel.

    Islamic Source: Quran 42:51 (modes of wahi); Hadith on Jibril
    (Bukhari 50, 2); Ibn Hazm, al-Ihkam; al-Razi, Mafatih al-Ghayb.
    """

    model_id = "QSM-076"
    islamic_source = (
        "Quran 42:51 (modes of wahi: direct, veil, messenger); "
        "Hadith: Jibril in human form and as bell (Bukhari 50, 2); "
        "Ibn Hazm, al-Ihkam fi Usul al-Ahkam; al-Razi, Mafatih al-Ghayb"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    DIVINE_NOISE_FLOOR = 1e-10

    def __init__(self, config=None):
        self.config = config or {}
        self.name = "Wahi Revelation Information Channel"
        self.framework = "Shannon information theory, channel capacity, noisy channel coding"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Discrete memoryless channel (X, p(y|x), Y)",
            "Signal-to-noise ratio SNR = P_s / P_n",
            "Channel capacity C = B * log2(1 + SNR) [bits/s]",
            "Shannon entropy H(X) = -sum p(x) log2(p(x))",
            "Mutual information I(X;Y) = H(X) - H(X|Y)",
            "Q-function: Q(x) approx exp(-x^2/2)/(x*sqrt(2*pi))",
            "Shannon-Hartley theorem for AWGN channel",
            "Noisy channel coding theorem: R < C for reliable transmission",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "SNR = P_signal / P_noise  (signal-to-noise ratio)",
            "C = B * log2(1 + SNR)  (Shannon-Hartley channel capacity)",
            "BER ~ Q(sqrt(2*SNR)) ~ exp(-SNR/2)/(sqrt(2*pi*SNR))  (AWGN BPSK)",
            "divine_fidelity = 1 - BER  (-> 1 as noise -> 0, Quran 42:51)",
            "transmission_rate = C * (1 - BER)  (effective throughput)",
            "lim_{P_n->0} C = +infinity  (perfect noiseless divine channel)",
            "I(X;Y) = C when channel is capacity-achieving",
        ]

    def _q_approx(self, x: float) -> float:
        """Q(x) approx for x >= 0. Uses saddle-point approximation."""
        if x <= 0:
            return 0.5
        if x > 30:
            return 0.0
        try:
            val = math.exp(-x * x / 2) / (x * math.sqrt(2.0 * math.pi))
        except (OverflowError, ZeroDivisionError):
            val = 0.0
        return min(0.5, max(0.0, val))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute wahi channel capacity and fidelity.

        Args:
            inputs: dict with
                - signal_power: float (default 1.0)
                - noise_power: float (default 0.1)
                - bandwidth: float in Hz (default 1.0)

        Returns:
            dict with 'channel_capacity', 'transmission_rate',
            'error_probability', 'divine_fidelity'
        """
        if not isinstance(inputs, dict):
            inputs = {}

        signal_power = max(1e-12, float(inputs.get("signal_power", 1.0)))
        noise_power = max(self.DIVINE_NOISE_FLOOR, float(inputs.get("noise_power", 0.1)))
        bandwidth = max(1e-6, float(inputs.get("bandwidth", 1.0)))

        snr = signal_power / noise_power
        channel_capacity = bandwidth * math.log2(1.0 + snr)

        error_probability = self._q_approx(math.sqrt(2.0 * snr))
        error_probability = max(0.0, min(1.0, error_probability))

        divine_fidelity = 1.0 - error_probability
        transmission_rate = channel_capacity * divine_fidelity

        snr_db = 10.0 * math.log10(snr)

        divine_channel_cap = bandwidth * math.log2(1.0 + signal_power / self.DIVINE_NOISE_FLOOR)

        explanation = (
            "SNR={:.2f} ({:.1f} dB), C={:.4f} bits/s, "
            "BER={:.2e}, fidelity={:.8f}. "
            "Divine limit (noise->0): C->{:.2f} bits/s. "
            "Reference: Quran 42:51.".format(
                snr, snr_db, channel_capacity,
                error_probability, divine_fidelity, divine_channel_cap
            )
        )

        return {
            "channel_capacity": round(channel_capacity, 6),
            "transmission_rate": round(transmission_rate, 6),
            "error_probability": round(error_probability, 10),
            "divine_fidelity": round(divine_fidelity, 10),
            "snr": round(snr, 6),
            "snr_db": round(snr_db, 4),
            "divine_channel_limit": round(divine_channel_cap, 2),
            "verse_reference": "Quran 42:51",
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Shannon formula: B=1, SNR=1 -> C = log2(2) = 1.0
        r1 = self.compute({"signal_power": 1.0, "noise_power": 1.0, "bandwidth": 1.0})
        checks.append(abs(r1["channel_capacity"] - 1.0) < 1e-4)

        # Higher SNR -> higher capacity
        r2 = self.compute({"signal_power": 100.0, "noise_power": 1.0, "bandwidth": 1.0})
        checks.append(r2["channel_capacity"] > r1["channel_capacity"])

        # Near-zero noise -> fidelity near 1
        r3 = self.compute({"signal_power": 1.0, "noise_power": 1e-9, "bandwidth": 1.0})
        checks.append(r3["divine_fidelity"] > 0.9999)

        # Error probability in [0,1]
        checks.append(0.0 <= r1["error_probability"] <= 1.0)

        return {"valid": all(checks), "checks": checks, "n_checks": len(checks)}

    def __repr__(self) -> str:
        return f"WahiRevelationInformationChannel(model_id={self.model_id})"


if __name__ == "__main__":
    model = WahiRevelationInformationChannel()
    result = model.compute({"signal_power": 10.0, "noise_power": 0.01, "bandwidth": 4.0})
    print("Capacity:", result["channel_capacity"], "bits/s")
    print("Divine fidelity:", result["divine_fidelity"])
    print("Verify:", model.verify())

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
