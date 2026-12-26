"""
Information Geometry of Iman (Faith)
======================================
⚠️ TIER 1: ESTABLISHED MATH, NOVEL ISLAMIC APPLICATION - NOT VALIDATED ⚠️

STATUS: Novel mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Speculative — mathematical connection unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Riemannian geometry of the statistical manifold of belief distributions.
Core object: The Iman manifold (M, g_F) where:
  M = {P_θ : θ ∈ Θ} = family of faith/belief probability distributions
  g_F = Fisher-Rao metric tensor on M:
        g_F_ij(θ) = E_θ[∂_i log P_θ · ∂_j log P_θ]
  ∇ and ∇* = dual affine connections (e-connection and m-connection)
  Dually flat structure: Bregman divergence as divergence function

The information geometry of faith:
  Each belief state θ ∈ Θ parameterizes a distribution over theological propositions
  The Fisher information metric measures the "precision" of faith
  Geodesics on (M, g_F) = optimal paths between belief states
  KL divergence D_KL(P_θ || P_φ) = information distance between beliefs
  Exponential family: Islamic beliefs form an exponential family distribution

Key structures:
  e-geodesic (mixture family): path of changing beliefs (mixture of old/new)
  m-geodesic (exponential family): path of certainty change
  α-geodesic interpolates between them
  Statistical curvature: how "curved" the belief manifold is

Central theorem (Cramér-Rao for Faith):
  The variance of any estimator of θ (faith parameter) satisfies:
  Var(θ̂) ≥ (Fisher information)^{-1}
  → There is a fundamental precision limit on quantifying faith.
  The minimum uncertainty in measuring faith = 1/I(θ).
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.linalg import inv


# ──────────────────────────────────────────────
# Faith belief distributions
# ──────────────────────────────────────────────

# Iman parameters: [tawhid, prophethood, afterlife, angels, books, decree]
# θ_i ∈ [0,1] = strength of belief in i-th pillar of faith
# Six pillars of Iman (arkan al-iman) from the Hadith of Jibril (Sahih Muslim 8):
# "Tell me about iman" — the Prophet replied: "Believe in Allah, His angels,
# His books, His messengers, the Last Day, and divine decree."
PILLARS_OF_FAITH = [
    "Belief in Allah (Tawhid)",
    "Belief in the Angels (Mala'ika)",
    "Belief in the Revealed Books (Kutub)",
    "Belief in the Messengers (Rusul)",
    "Belief in the Last Day (Akhirah)",
    "Belief in Divine Decree (Qadar)",
]
N_PILLARS = len(PILLARS_OF_FAITH)


class ImanExponentialFamily:
    """
    Faith beliefs as an exponential family distribution.
    P_θ(x) = exp(θ · T(x) - ψ(θ)) · h(x)
    θ = natural parameters (faith intensities)
    T(x) = sufficient statistics (observed theological adherence)
    ψ(θ) = log-partition function (normalizer)
    """

    def __init__(self, n_pillars: int = N_PILLARS):
        self.n = n_pillars

    def log_partition(self, theta: np.ndarray) -> float:
        """ψ(θ) = log Σ_x exp(θ · T(x)) for discrete x ∈ {0,1}^n."""
        # For Bernoulli product family: ψ(θ) = Σ_i log(1 + exp(θ_i))
        return float(np.sum(np.log1p(np.exp(np.clip(theta, -100, 100)))))

    def mean_parameters(self, theta: np.ndarray) -> np.ndarray:
        """μ_i = E_θ[T_i(x)] = ∇ψ(θ) = sigmoid(θ_i)."""
        return 1.0 / (1.0 + np.exp(-np.clip(theta, -100, 100)))

    def natural_to_mean(self, theta: np.ndarray) -> np.ndarray:
        """θ (natural) → μ (mean parameters). μ = σ(θ) for Bernoulli."""
        return self.mean_parameters(theta)

    def mean_to_natural(self, mu: np.ndarray) -> np.ndarray:
        """μ (mean) → θ (natural). θ = logit(μ) for Bernoulli."""
        mu_clipped = np.clip(mu, 1e-7, 1 - 1e-7)
        return np.log(mu_clipped / (1 - mu_clipped))

    def entropy(self, theta: np.ndarray) -> float:
        """H(P_θ) = ψ(θ) - θ · ∇ψ(θ) (for exponential family)."""
        mu = self.mean_parameters(theta)
        psi = self.log_partition(theta)
        return float(psi - np.dot(theta, mu))

    def kl_divergence(self, theta1: np.ndarray, theta2: np.ndarray) -> float:
        """D_KL(P_θ₁ || P_θ₂) = ψ(θ₂) - ψ(θ₁) - ∇ψ(θ₁) · (θ₂ - θ₁)."""
        psi1 = self.log_partition(theta1)
        psi2 = self.log_partition(theta2)
        mu1 = self.mean_parameters(theta1)
        return float(psi2 - psi1 - np.dot(mu1, theta2 - theta1))


class FisherRaoManifold:
    """
    The Iman manifold (M, g_F) with Fisher-Rao metric.
    g_F_ij(θ) = E_θ[∂_i log P_θ · ∂_j log P_θ] = ∇² ψ(θ) (for exp. family).
    """

    def __init__(self, family: ImanExponentialFamily):
        self.family = family

    def fisher_information_matrix(self, theta: np.ndarray) -> np.ndarray:
        """
        I(θ) = ∇²ψ(θ) = diag(σ(θ_i) · (1 - σ(θ_i))) for Bernoulli product.
        (Diagonal since pillars are independent in this model.)
        """
        mu = self.family.mean_parameters(theta)
        return np.diag(mu * (1 - mu))

    def geodesic_distance(self, theta1: np.ndarray, theta2: np.ndarray,
                          n_steps: int = 100) -> float:
        """
        Fisher-Rao geodesic distance:
        d(P_θ₁, P_θ₂) = 2 arccos(Σ_i √(p₁_i p₂_i))  for product Bernoulli
        (Hellinger angle)
        """
        mu1 = self.family.mean_parameters(theta1)
        mu2 = self.family.mean_parameters(theta2)

        # Bhattacharyya coefficient
        BC = 0.0
        for i in range(self.family.n):
            p1_0, p1_1 = 1 - mu1[i], mu1[i]
            p2_0, p2_1 = 1 - mu2[i], mu2[i]
            BC += np.sqrt(p1_0 * p2_0) + np.sqrt(p1_1 * p2_1)
        BC /= self.family.n

        BC = np.clip(BC, 0, 1)
        return float(2 * np.arccos(BC))

    def cramer_rao_bound(self, theta: np.ndarray) -> np.ndarray:
        """
        Cramér-Rao bound: Var(θ̂_i) ≥ [I(θ)^{-1}]_{ii}
        Minimum variance of any unbiased estimator of faith parameter θ_i.
        """
        I = self.fisher_information_matrix(theta)
        I_inv = np.diag(1.0 / np.maximum(np.diag(I), 1e-10))
        return np.diag(I_inv)

    def alpha_geodesic(self, theta1: np.ndarray, theta2: np.ndarray,
                       alpha: float = 0.0, n_points: int = 10) -> np.ndarray:
        """
        α-geodesic between θ₁ and θ₂:
        α=0: mixture geodesic (interpolate mean parameters)
        α=±1: exponential geodesic (interpolate natural parameters)
        """
        if alpha == 0:
            # m-geodesic: μ(t) = (1-t)μ₁ + t·μ₂
            mu1 = self.family.natural_to_mean(theta1)
            mu2 = self.family.natural_to_mean(theta2)
            path_mu = np.array([(1-t)*mu1 + t*mu2 for t in np.linspace(0,1,n_points)])
            return np.array([self.family.mean_to_natural(mu) for mu in path_mu])
        else:
            # α-geodesic: linear interpolation in natural parameters (α=1 case)
            return np.array([
                (1-t)*theta1 + t*theta2
                for t in np.linspace(0, 1, n_points)
            ])

    def sectional_curvature(self, theta: np.ndarray) -> float:
        """
        Scalar curvature of the statistical manifold.
        For exponential family: curvature related to skewness of distribution.
        R = (1/6) Σ_{ij} (∂_i ∂_j log g_{kk} - ...) — numerical estimate.
        """
        eps = 0.01
        I = self.fisher_information_matrix(theta)
        log_det = np.log(max(np.linalg.det(I), 1e-100))

        # Approximate curvature via second variation of log det I
        curvatures = []
        for k in range(self.family.n):
            e_k = np.zeros(self.family.n); e_k[k] = eps
            I_p = self.fisher_information_matrix(theta + e_k)
            I_m = self.fisher_information_matrix(theta - e_k)
            log_det_p = np.log(max(np.linalg.det(I_p), 1e-100))
            log_det_m = np.log(max(np.linalg.det(I_m), 1e-100))
            d2 = (log_det_p + log_det_m - 2 * log_det) / eps**2
            curvatures.append(d2)

        return float(-np.mean(curvatures))

    def belief_manifold_analysis(self, theta: np.ndarray) -> Dict:
        """Full geometric analysis of a belief state θ."""
        I = self.fisher_information_matrix(theta)
        mu = self.family.natural_to_mean(theta)
        crb = self.cramer_rao_bound(theta)
        H = self.family.entropy(theta)
        R = self.sectional_curvature(theta)

        return {
            "belief_state": {PILLARS_OF_FAITH[i]: float(mu[i]) for i in range(self.family.n)},
            "fisher_info_diagonal": np.diag(I).tolist(),
            "cramer_rao_bounds": {PILLARS_OF_FAITH[i]: float(crb[i]) for i in range(self.family.n)},
            "belief_entropy": H,
            "sectional_curvature": R,
            "total_faith_intensity": float(mu.sum()),
        }


class ImanGeodesics:
    """
    Geodesic paths between different faith states.
    Models belief change as geodesic motion on (M, g_F).
    """

    def __init__(self, manifold: FisherRaoManifold):
        self.M = manifold
        self.family = manifold.family

    def convert_path(self, from_state: str, to_state: str) -> Dict:
        """
        Compute the geodesic distance and path between two faith states.
        """
        states = {
            "atheist": np.array([-5, -5, -5, -5, -5, -5]),       # θ very negative
            "agnostic": np.array([0, 0, 0, 0, 0, 0]),              # θ=0, μ=0.5
            "nominal_muslim": np.array([2, 2, 1, 1, 1, 1]),        # mild belief
            "practicing_muslim": np.array([4, 4, 3, 3, 3, 3]),    # strong belief
            "yaqin": np.array([8, 8, 7, 7, 7, 7]),                 # near-certainty
        }
        theta1 = states.get(from_state, states["agnostic"])
        theta2 = states.get(to_state, states["practicing_muslim"])

        d = self.M.geodesic_distance(theta1, theta2)
        kl = self.family.kl_divergence(theta1, theta2)
        path = self.M.alpha_geodesic(theta1, theta2, alpha=0, n_points=5)

        path_entropy = [float(self.family.entropy(theta)) for theta in path]

        return {
            "from": from_state,
            "to": to_state,
            "fisher_rao_distance": d,
            "kl_divergence": kl,
            "path_length": len(path),
            "entropy_along_path": path_entropy,
            "entropy_monotone": all(
                path_entropy[i] >= path_entropy[i+1] for i in range(len(path_entropy)-1)
            ) or all(
                path_entropy[i] <= path_entropy[i+1] for i in range(len(path_entropy)-1)
            ),
        }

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
    print("=" * 60)
    print("INFORMATION GEOMETRY OF IMAN — Demo")
    print("=" * 60)

    family = ImanExponentialFamily()
    manifold = FisherRaoManifold(family)
    geodesics = ImanGeodesics(manifold)

    # Analyze a practicing Muslim's belief state
    theta_mu = np.array([4.0, 3.5, 3.0, 2.5, 3.0, 2.0])  # strong but varied belief
    analysis = manifold.belief_manifold_analysis(theta_mu)

    print("\nBelief state (practicing Muslim):")
    for pillar, mu in analysis["belief_state"].items():
        crb = analysis["cramer_rao_bounds"][pillar]
        print(f"  {pillar[:25]:25s}: μ={mu:.4f}, CRB≥{crb:.6f}")

    print(f"\nFaith entropy: {analysis['belief_entropy']:.4f} bits")
    print(f"Sectional curvature: {analysis['sectional_curvature']:.4f}")
    print(f"Total faith intensity: {analysis['total_faith_intensity']:.4f}")

    print("\nGeodesic distances between faith states:")
    paths = [
        ("atheist", "agnostic"),
        ("agnostic", "nominal_muslim"),
        ("nominal_muslim", "practicing_muslim"),
        ("practicing_muslim", "yaqin"),
        ("atheist", "yaqin"),
    ]
    for from_s, to_s in paths:
        result = geodesics.convert_path(from_s, to_s)
        print(f"  {from_s:20s} → {to_s:20s}: d_FR={result['fisher_rao_distance']:.4f}, KL={result['kl_divergence']:.4f}")

    print("\nCramér-Rao bound for Tawhid (uncertainty in measuring belief):")
    theta_tawhid = np.array([3.0, 2.0, 2.0, 2.0, 2.0, 2.0])
    crb = manifold.cramer_rao_bound(theta_tawhid)
    print(f"  Var(θ̂_tawhid) ≥ {crb[0]:.6f}")
    print(f"  → Minimum std. deviation in measuring Tawhid belief: {np.sqrt(crb[0]):.4f}")

    print("\nKL divergences between belief states:")
    theta_weak = np.array([1.0, 1.0, 0.5, 0.5, 0.5, 0.5])
    theta_strong = np.array([6.0, 5.0, 5.0, 4.0, 5.0, 4.0])
    kl_ws = family.kl_divergence(theta_weak, theta_strong)
    kl_sw = family.kl_divergence(theta_strong, theta_weak)
    print(f"  D_KL(weak || strong) = {kl_ws:.4f}")
    print(f"  D_KL(strong || weak) = {kl_sw:.4f}")
    print(f"  KL is asymmetric: {abs(kl_ws - kl_sw) > 0.1}")

