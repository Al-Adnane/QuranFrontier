#!/usr/bin/env python3
"""ShaytanAdversarialOptimization: Shaytan as adversarial GAN discriminator.

Shaytan (شيطان) — mentioned in Al-Baqarah:168-169 and Al-A'raf:11-18. Modelled
as an adversarial optimiser (GAN discriminator) maximising human error, while
iman (faith) acts as the generator resisting adversarial perturbation.
"""
from typing import Any, Dict, List, Optional
import math


class ShaytanAdversarialOptimization:
    """GAN-inspired adversarial optimisation model.

    Islamic source: Al-Baqarah:168-169; Al-A'raf:11-18.
    Framework: GAN minimax game, adversarial loss, robustness under attack.
    """

    model_id = "QSM-657"
    islamic_source = "Quran Al-Baqarah:168-169; Al-A'raf:11-18"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Shaytan Adversarial Optimization"
        self.framework = "GAN adversarial game, minimax optimisation, adversarial robustness"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "GAN: min_G max_D V(D,G) = E[log D(x)] + E[log(1-D(G(z)))]",
            "D (shaytan): maximises log D(x_real) + log(1 - D(G(z)))",
            "G (iman): minimises log(1 - D(G(z))) => max D(G(z))",
            "Nash equilibrium: D(x) = 0.5 everywhere",
            "Adversarial example: x' = x + epsilon*sign(gradient)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V(D,G) = E[log D(x)] + E[log(1 - D(G(z)))]",
            "Optimal D*: D*(x) = p_data(x) / (p_data(x) + p_G(x))",
            "Min_G: Jensen-Shannon divergence D_JS(p_data || p_G)",
            "Convergence: D_JS -> 0 when p_G = p_data",
            "Robustness: epsilon-ball around true data",
        ]

    def discriminator_loss(self, p_real: float, p_fake: float) -> float:
        """Discriminator loss: -log(D(real)) - log(1 - D(fake))."""
        p_real = max(min(p_real, 1 - 1e-15), 1e-15)
        p_fake = max(min(p_fake, 1 - 1e-15), 1e-15)
        return -math.log(p_real) - math.log(1.0 - p_fake)

    def generator_loss(self, p_fake: float) -> float:
        """Generator loss: -log(D(G(z))) [non-saturating]."""
        p_fake = max(min(p_fake, 1 - 1e-15), 1e-15)
        return -math.log(p_fake)

    def optimal_discriminator(self, p_data: float, p_gen: float) -> float:
        """D*(x) = p_data / (p_data + p_gen)."""
        return p_data / max(p_data + p_gen, 1e-15)

    def jensen_shannon_divergence(self, p: float, q: float) -> float:
        """JSD(p || q) = 0.5*KL(p||m) + 0.5*KL(q||m), m = 0.5*(p+q).
        Scalar version for single-point distributions."""
        p = max(p, 1e-15)
        q = max(q, 1e-15)
        m = 0.5 * (p + q)
        return 0.5 * (p * math.log(p / m) + q * math.log(q / m))

    def adversarial_robustness(self, accuracy_clean: float,
                                 accuracy_adv: float) -> float:
        """Robustness ratio = accuracy_adv / accuracy_clean."""
        return accuracy_adv / max(accuracy_clean, 1e-9)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute adversarial game parameters.

        Parameters
        ----------
        inputs:
            p_real : float — discriminator score on real data (default 0.8)
            p_fake : float — discriminator score on fake data (default 0.3)
            p_data : float — true data density (default 0.6)
            p_gen  : float — generator density (default 0.4)

        Returns
        -------
        dict with discriminator_loss, generator_loss, optimal_D, jsd.
        """
        p_r = float(inputs.get("p_real", 0.8))
        p_f = float(inputs.get("p_fake", 0.3))
        p_data = float(inputs.get("p_data", 0.6))
        p_gen = float(inputs.get("p_gen", 0.4))

        D_loss = self.discriminator_loss(p_r, p_f)
        G_loss = self.generator_loss(p_f)
        D_opt = self.optimal_discriminator(p_data, p_gen)
        jsd = self.jensen_shannon_divergence(p_data, p_gen)

        return {
            "discriminator_loss": D_loss,
            "generator_loss": G_loss,
            "optimal_D": D_opt,
            "jsd": jsd,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # At Nash eq: D*(x) = 0.5 when p_data = p_gen
        D_opt = self.optimal_discriminator(0.5, 0.5)
        checks.append({
            "name": "nash_eq_half",
            "passed": abs(D_opt - 0.5) < 1e-10,
            "detail": "Optimal discriminator = 0.5 at Nash equilibrium",
        })

        # JSD non-negative
        jsd = self.jensen_shannon_divergence(0.6, 0.4)
        checks.append({
            "name": "jsd_non_negative",
            "passed": jsd >= 0,
            "detail": "Jensen-Shannon divergence is non-negative",
        })

        # JSD = 0 when p = q
        jsd_zero = self.jensen_shannon_divergence(0.5, 0.5)
        checks.append({
            "name": "jsd_zero_equal",
            "passed": abs(jsd_zero) < 1e-10,
            "detail": "JSD = 0 when distributions match",
        })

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
