"""
Bayesian Fiqh Network
======================
⚠️ TIER 2: NOVEL CONJECTURE - NOT PEER REVIEWED ⚠️

STATUS: Speculative mathematical research with Islamic interpretation
EPISTEMIC LEVEL: Novel conjecture - unproven and unreviewed
THEOLOGICAL REVIEW: NOT CONDUCTED by qualified Islamic scholars
USE CASE: Academic exploration only - NOT for Islamic practice or fatwa

This module proposes a novel mathematical framework applied to Islamic concepts.
The mathematical structures are real; the Islamic correspondence is speculative.
This has NOT been:
- Submitted to peer review
- Verified by Islamic scholars
- Proven mathematically as a valid Islamic framework

RECOMMENDATION: For actual Islamic guidance, consult qualified scholars (ulama).

---

Field: Bayesian probabilistic graphical model over Islamic jurisprudential rulings.
Core object: Bayesian network B = (G, P) where:
  G = DAG of fiqh sources (Quran → Hadith → Ijma → Qiyas → Ruling)
  P = joint probability distribution P(X₁,...,X_n) = Π_i P(X_i | Parents(X_i))
  Each node X_i ∈ {Wajib, Mandub, Mubah, Makruh, Haram} (5 ruling categories)

The Bayesian fiqh network:
  P(Ruling | Evidence) ∝ P(Evidence | Ruling) · P(Ruling)
  Prior P(Ruling) = statistical distribution from historical fiqh corpus
  Likelihood P(Evidence | Ruling) = probability of seeing this evidence given ruling
  Posterior P(Ruling | Evidence) = updated ruling probability after new evidence

Key components:
  Prior: historical ruling distributions per madhab
  Likelihood: source strength (Quran=0.99, Sahih hadith=0.95, Ijma=0.90, Qiyas=0.70)
  Posterior: updated ruling via Bayes' theorem
  MAP estimate: argmax P(Ruling | Evidence) — most likely ruling
  Credible interval: [R_low, R_high] at 95% confidence

Madhab comparison:
  Hanafi, Maliki, Shafi'i, Hanbali — 4 prior distributions
  Bayesian model selects between madhabs via Bayes factor B₁₂ = P(E|M₁)/P(E|M₂)

Central theorem (Fiqh Bernstein-von Mises):
  As number of evidential sources n → ∞,
  the posterior P(Ruling | E₁,...,Eₙ) converges to a Gaussian
  centered at the MLE ruling, regardless of the prior madhab.
  All madhabs converge to the same ruling under sufficient evidence.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.special import softmax


# ──────────────────────────────────────────────
# Ruling categories (5-point scale)
# ──────────────────────────────────────────────

RULINGS = ["Wajib", "Mandub", "Mubah", "Makruh", "Haram"]
N_RULINGS = 5
RULING_IDX = {r: i for i, r in enumerate(RULINGS)}

# Source strengths (reliability weights)
SOURCE_STRENGTH = {
    "Quran_explicit": 0.99,
    "Quran_implicit": 0.90,
    "Hadith_sahih_mutawatir": 0.95,
    "Hadith_sahih_ahad": 0.85,
    "Hadith_hasan": 0.75,
    "Hadith_daif": 0.40,
    "Ijma_qati": 0.95,
    "Ijma_dhanni": 0.75,
    "Qiyas_jali": 0.70,
    "Qiyas_khafi": 0.55,
    "Maslaha": 0.60,
    "Istihsan": 0.55,
    "Urf": 0.50,
}

# Madhab prior distributions P(Ruling) per school
MADHAB_PRIORS = {
    "Hanafi": np.array([0.25, 0.20, 0.30, 0.15, 0.10]),   # More permissive (Mubah high)
    "Maliki": np.array([0.20, 0.20, 0.25, 0.20, 0.15]),   # Balanced
    "Shafi'i": np.array([0.22, 0.22, 0.26, 0.17, 0.13]),  # Moderate
    "Hanbali": np.array([0.28, 0.18, 0.20, 0.18, 0.16]),  # More conservative
}


@dataclass
class FiqhEvidence:
    """A piece of jurisprudential evidence."""
    source_type: str          # Key from SOURCE_STRENGTH
    ruling_indicated: str     # Which ruling this source indicates
    strength: Optional[float] = None  # Override if needed

    def reliability(self) -> float:
        return self.strength if self.strength is not None else SOURCE_STRENGTH.get(self.source_type, 0.5)


class BayesianFiqhModel:
    """
    Bayesian inference model for Islamic legal rulings.
    Updates prior P(Ruling) with evidence to get posterior P(Ruling|Evidence).
    """

    def __init__(self, madhab: str = "Shafi'i"):
        self.madhab = madhab
        self.prior = MADHAB_PRIORS.get(madhab, MADHAB_PRIORS["Shafi'i"]).copy()
        self.prior /= self.prior.sum()
        self.evidence_log: List[FiqhEvidence] = []
        self._posterior = self.prior.copy()

    def likelihood(self, evidence: FiqhEvidence) -> np.ndarray:
        """
        P(Evidence | Ruling) for each ruling.
        If source indicates ruling X with reliability r:
          P(E | X) = r       (evidence is consistent with ruling X)
          P(E | other) = (1-r)/(N-1)  (evidence is inconsistent)
        """
        r = evidence.reliability()
        indicated_idx = RULING_IDX.get(evidence.ruling_indicated, 2)  # default Mubah

        L = np.full(N_RULINGS, (1 - r) / (N_RULINGS - 1))
        L[indicated_idx] = r
        return L

    def update(self, evidence: FiqhEvidence) -> np.ndarray:
        """
        Bayesian update: posterior ∝ likelihood × prior.
        P(Ruling | E) ∝ P(E | Ruling) · P(Ruling)
        """
        L = self.likelihood(evidence)
        self._posterior = self._posterior * L
        normalizer = self._posterior.sum()
        if normalizer > 1e-15:
            self._posterior /= normalizer
        self.evidence_log.append(evidence)
        return self._posterior.copy()

    def update_batch(self, evidences: List[FiqhEvidence]) -> np.ndarray:
        """Update with multiple independent evidence sources."""
        for e in evidences:
            self.update(e)
        return self._posterior.copy()

    def map_ruling(self) -> Tuple[str, float]:
        """MAP estimate: most probable ruling given all evidence."""
        idx = int(np.argmax(self._posterior))
        return RULINGS[idx], float(self._posterior[idx])

    def credible_interval(self, credibility: float = 0.95) -> List[str]:
        """
        95% credible interval: smallest set of rulings whose probability ≥ 0.95.
        Returns list of rulings in the credible set.
        """
        sorted_idx = np.argsort(self._posterior)[::-1]
        cumulative = 0.0
        credible_set = []
        for idx in sorted_idx:
            credible_set.append(RULINGS[idx])
            cumulative += self._posterior[idx]
            if cumulative >= credibility:
                break
        return credible_set

    def entropy(self) -> float:
        """H[Ruling | E] = -Σ P(R|E) log P(R|E) — residual uncertainty."""
        p = self._posterior
        p = p[p > 1e-12]
        return float(-np.sum(p * np.log2(p)))

    def posterior_summary(self) -> Dict:
        """Full summary of current posterior distribution."""
        map_ruling, map_prob = self.map_ruling()
        return {
            "madhab": self.madhab,
            "prior": {r: float(p) for r, p in zip(RULINGS, self.prior)},
            "posterior": {r: float(p) for r, p in zip(RULINGS, self._posterior)},
            "map_ruling": map_ruling,
            "map_probability": map_prob,
            "credible_set_95": self.credible_interval(),
            "posterior_entropy": self.entropy(),
            "n_evidence": len(self.evidence_log),
        }


class MadhabComparison:
    """
    Compare posteriors across all 4 madhabs given the same evidence.
    Bayes factor analysis to select between schools of thought.
    """

    def __init__(self):
        self.models = {m: BayesianFiqhModel(madhab=m) for m in MADHAB_PRIORS}

    def update_all(self, evidences: List[FiqhEvidence]) -> Dict:
        """Apply same evidence to all madhabs."""
        results = {}
        for madhab, model in self.models.items():
            model.update_batch(evidences)
            results[madhab] = model.posterior_summary()
        return results

    def bayes_factor(self, madhab_1: str, madhab_2: str,
                     evidences: List[FiqhEvidence]) -> float:
        """
        B₁₂ = P(E | M₁) / P(E | M₂) (Bayes factor between two madhabs).
        B₁₂ > 1: evidence favors M₁; B₁₂ < 1: evidence favors M₂.
        """
        def marginal_likelihood(madhab: str) -> float:
            """P(E | Madhab) = ∫ P(E | Ruling) P(Ruling | Madhab) dRuling"""
            model = BayesianFiqhModel(madhab=madhab)
            log_ml = 0.0
            prior = model.prior.copy()
            for e in evidences:
                L = model.likelihood(e)
                ml_step = float(np.dot(prior, L))
                log_ml += np.log(max(ml_step, 1e-100))
                posterior = prior * L
                posterior /= posterior.sum()
                prior = posterior
            return float(np.exp(np.clip(log_ml, -500, 500)))

        ml1 = marginal_likelihood(madhab_1)
        ml2 = marginal_likelihood(madhab_2)
        return ml1 / max(ml2, 1e-100)

    def bernstein_von_mises(self, evidences: List[FiqhEvidence], n_copies: int = 20) -> Dict:
        """
        Bernstein-von Mises theorem test:
        With many evidence sources, all madhabs should converge to the same posterior.
        Test by duplicating evidence n_copies times and checking convergence.
        """
        large_evidences = evidences * n_copies
        results = self.update_all(large_evidences)

        posteriors = {m: np.array(list(r["posterior"].values()))
                      for m, r in results.items()}
        madhabs = list(posteriors.keys())

        # Compute pairwise KL divergences
        kl_divergences = {}
        for i, m1 in enumerate(madhabs):
            for m2 in madhabs[i+1:]:
                p1, p2 = posteriors[m1] + 1e-10, posteriors[m2] + 1e-10
                kl = float(np.sum(p1 * np.log(p1 / p2)))
                kl_divergences[f"{m1}||{m2}"] = kl

        max_kl = max(kl_divergences.values())

        return {
            "n_evidence_copies": n_copies,
            "total_evidence": len(large_evidence := evidences * n_copies),
            "kl_divergences": kl_divergences,
            "max_kl": max_kl,
            "converged": max_kl < 0.05,
            "map_rulings": {m: r["map_ruling"] for m, r in results.items()},
            "theorem": "Bernstein-von Mises: all madhabs converge with sufficient evidence",
        }


# ──────────────────────────────────────────────
# Fiqh DAG (Bayesian network structure)
# ──────────────────────────────────────────────

class FiqhDAG:
    """
    Directed acyclic graph of fiqh source dependencies.
    Nodes: Quran → Sunnah → Ijma → Qiyas → Maslaha → Ruling
    Conditional probabilities at each node (CPTs).
    """

    SOURCES = ["Quran", "Sunnah", "Ijma", "Qiyas", "Maslaha"]

    def __init__(self):
        self.cpt = self._build_cpts()

    def _build_cpts(self) -> Dict:
        """Conditional probability tables for each source node."""
        return {
            "Quran": {
                "Explicit": 0.30,
                "Implicit": 0.45,
                "Silent": 0.25,
            },
            "Sunnah": {
                "Confirms_Quran": 0.70,
                "Independent": 0.20,
                "Silent": 0.10,
            },
            "Ijma": {
                "Unanimous": 0.40,
                "Majority": 0.40,
                "Disputed": 0.20,
            },
            "Qiyas": {
                "Jali": 0.35,
                "Khafi": 0.35,
                "Not_applicable": 0.30,
            },
        }

    def joint_probability(self, evidence_state: Dict[str, str]) -> float:
        """P(evidence_state) = Π_i P(node_i = state_i | parents)."""
        prob = 1.0
        for source, state in evidence_state.items():
            cpt = self.cpt.get(source, {})
            prob *= cpt.get(state, 0.1)
        return prob

    def ruling_posterior(self, evidence_state: Dict[str, str]) -> np.ndarray:
        """P(Ruling | evidence_state) via the fiqh DAG."""
        # Simple rule: aggregate source strength → posterior
        strength = 0.0
        for source, state in evidence_state.items():
            if "Explicit" in state or "Confirms" in state or "Unanimous" in state or "Jali" in state:
                strength += 0.9
            elif "Implicit" in state or "Independent" in state or "Majority" in state:
                strength += 0.7
            else:
                strength += 0.3

        avg_strength = strength / max(len(evidence_state), 1)

        # Convert to ruling distribution via softmax
        logits = np.array([
            avg_strength * 1.2,      # Wajib
            avg_strength * 0.8,      # Mandub
            (1 - avg_strength) * 0.5, # Mubah
            -avg_strength * 0.5,     # Makruh
            -avg_strength * 1.0,     # Haram
        ])
        return softmax(logits)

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
    print("BAYESIAN FIQH NETWORK — Demo")
    print("=" * 60)

    # Example: ruling on zakat on cryptocurrency
    evidences = [
        FiqhEvidence("Quran_implicit", "Wajib", strength=0.8),      # "Take from their wealth"
        FiqhEvidence("Hadith_sahih_ahad", "Wajib", strength=0.85),  # Zakat on tradeable goods
        FiqhEvidence("Qiyas_jali", "Wajib", strength=0.75),         # Analogous to gold/silver
        FiqhEvidence("Ijma_dhanni", "Mandub", strength=0.60),       # Contemporary scholars divided
        FiqhEvidence("Maslaha", "Wajib", strength=0.65),            # Public interest in financial inclusion
    ]

    print("\nCase: Zakat on Cryptocurrency")
    print(f"Evidence sources: {len(evidences)}")

    for madhab in MADHAB_PRIORS:
        model = BayesianFiqhModel(madhab=madhab)
        model.update_batch(evidences)
        summary = model.posterior_summary()
        map_r, map_p = summary["map_ruling"], summary["map_probability"]
        entropy = summary["posterior_entropy"]
        print(f"\n  {madhab}:")
        print(f"    MAP ruling: {map_r} (p={map_p:.4f})")
        print(f"    95% credible set: {summary['credible_set_95']}")
        print(f"    Posterior entropy: {entropy:.4f} bits")

    print("\nBayes Factors between madhabs:")
    comp = MadhabComparison()
    bfs = {
        ("Hanafi", "Hanbali"): comp.bayes_factor("Hanafi", "Hanbali", evidences),
        ("Maliki", "Shafi'i"): comp.bayes_factor("Maliki", "Shafi'i", evidences),
        ("Hanafi", "Maliki"): comp.bayes_factor("Hanafi", "Maliki", evidences),
    }
    for (m1, m2), bf in bfs.items():
        print(f"  B({m1}|{m2}) = {bf:.4f} {'→ favors ' + m1 if bf > 1 else '→ favors ' + m2}")

    print("\nBernstein-von Mises theorem (convergence with more evidence):")
    bvm = comp.bernstein_von_mises(evidences, n_copies=10)
    print(f"  Total evidence: {len(evidences)} × 10 = {len(evidences)*10}")
    print(f"  MAP rulings:")
    for m, r in bvm["map_rulings"].items():
        print(f"    {m}: {r}")
    print(f"  Max KL divergence between madhabs: {bvm['max_kl']:.6f}")
    print(f"  Converged: {bvm['converged']}")
    print(f"  Theorem: {bvm['theorem']}")

    print("\nFiqh DAG analysis:")
    dag = FiqhDAG()
    evidence_state = {
        "Quran": "Implicit",
        "Sunnah": "Confirms_Quran",
        "Ijma": "Majority",
        "Qiyas": "Jali",
    }
    p_joint = dag.joint_probability(evidence_state)
    p_ruling = dag.ruling_posterior(evidence_state)
    print(f"  Joint probability of evidence: {p_joint:.4f}")
    print(f"  Ruling posterior: {dict(zip(RULINGS, [round(p,4) for p in p_ruling]))}")

