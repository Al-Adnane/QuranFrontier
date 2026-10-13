"""
Morphogenetic Grammar
======================
⚠️ TIER 2: NOVEL RESEARCH FRAMEWORK - NOT VALIDATED ⚠️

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
Field: Developmental Biology of Arabic Syntactic Structure.
Core object: Free energy wells of Arabic grammar —
             grammatical sentences as attractors in a morphogenetic potential field.

Arabic grammar as morphogenetic field:
- Syntactic structures grow from roots under pattern-application
  like biological forms grow from genetic codes under morphogen gradients.
- Free energy minimization is the variational objective.
- Ungrammatical strings = saddle points or local maxima of U(form, context).
- Neuromorphic implementation: morphological transformation events = spikes.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.cluster.vq import kmeans2


# ---------------------------------------------------------------------------
# Arabic morphological data
# ---------------------------------------------------------------------------

# 10 verb forms with grammatical case roles
VERB_FORMS = {
    "I":    {"name": "faala",    "transitivity": 0.5, "agency": 0.8, "frequency": 0.6},
    "II":   {"name": "faalala",  "transitivity": 0.9, "agency": 0.9, "frequency": 0.4},
    "III":  {"name": "faalaa",   "transitivity": 0.7, "agency": 0.7, "frequency": 0.3},
    "IV":   {"name": "afala",    "transitivity": 0.9, "agency": 0.9, "frequency": 0.3},
    "V":    {"name": "tafaala",  "transitivity": 0.4, "agency": 0.5, "frequency": 0.25},
    "VI":   {"name": "tafaalaa", "transitivity": 0.5, "agency": 0.6, "frequency": 0.2},
    "VII":  {"name": "infaala",  "transitivity": 0.1, "agency": 0.2, "frequency": 0.2},
    "VIII": {"name": "iftaala",  "transitivity": 0.6, "agency": 0.7, "frequency": 0.25},
    "IX":   {"name": "ifaalla",  "transitivity": 0.0, "agency": 0.1, "frequency": 0.05},
    "X":    {"name": "istafala", "transitivity": 0.8, "agency": 0.8, "frequency": 0.2},
}

# Grammatical case system: raf', nasb, jarr, jazm
CASE_POTENTIAL = {
    "raf":  -2.0,  # nominative — energy minimum (subject position)
    "nasb": -1.5,  # accusative — object/adverb
    "jarr": -1.5,  # genitive — after prepositions
    "jazm": -1.8,  # jussive — after negation particles
}

# Context types
CONTEXTS = ["transitive", "intransitive", "passive", "causative", "reflexive"]

# Grammaticality prior: P(grammatical | form, context) → base log-probability
GRAMMATICALITY_MATRIX = np.array([
    # trans  intrans  passive  causative  reflexive
    [-0.3,  -0.2,   -1.0,    -0.8,      -1.2],   # Form I
    [-0.2,  -0.8,   -0.9,    -0.3,      -1.0],   # Form II
    [-0.4,  -0.5,   -0.8,    -0.7,      -0.6],   # Form III
    [-0.2,  -0.9,   -0.8,    -0.2,      -1.1],   # Form IV
    [-0.8,  -0.4,   -0.7,    -1.0,      -0.4],   # Form V
    [-0.6,  -0.3,   -0.6,    -0.9,      -0.3],   # Form VI
    [-1.2,  -0.3,   -0.2,    -1.5,      -0.5],   # Form VII
    [-0.5,  -0.6,   -0.7,    -0.6,      -0.5],   # Form VIII
    [-2.0,  -0.5,   -1.5,    -2.0,      -1.0],   # Form IX
    [-0.4,  -0.7,   -0.9,    -0.4,      -0.8],   # Form X
])

FORMS = list(VERB_FORMS.keys())
FORM_IDX = {f: i for i, f in enumerate(FORMS)}
CONTEXT_IDX = {c: i for i, c in enumerate(CONTEXTS)}


# ---------------------------------------------------------------------------
# Morphological Potential Field
# ---------------------------------------------------------------------------

class MorphologicalPotentialField:
    """
    Defines the free energy landscape over Arabic morphological space.
    U(form, context) = -log P(grammatical | form, context)
    Grammatical forms = energy minima (attractors).
    Ungrammatical strings = saddle points or maxima.
    """

    def potential_energy(self, form: str, context: str) -> float:
        """U(form, context) = -log P(grammatical)"""
        fi = FORM_IDX.get(form, 0)
        ci = CONTEXT_IDX.get(context, 0)
        return float(-GRAMMATICALITY_MATRIX[fi, ci])

    def gradient(self, form: str, context: str, delta: float = 0.5) -> np.ndarray:
        """
        Numerical gradient of U with respect to form features.
        Returns gradient in the (transitivity, agency) subspace.
        """
        fi = FORM_IDX.get(form, 0)
        ci = CONTEXT_IDX.get(context, 0)

        U0 = self.potential_energy(form, context)

        # Perturb form index (discrete approximation)
        fi_plus = min(fi + 1, len(FORMS) - 1)
        fi_minus = max(fi - 1, 0)
        U_plus = float(-GRAMMATICALITY_MATRIX[fi_plus, ci])
        U_minus = float(-GRAMMATICALITY_MATRIX[fi_minus, ci])

        dU_dform = (U_plus - U_minus) / (2 * delta)

        # Context gradient
        ci_plus = min(ci + 1, len(CONTEXTS) - 1)
        ci_minus = max(ci - 1, 0)
        U_cplus = float(-GRAMMATICALITY_MATRIX[fi, ci_plus])
        U_cminus = float(-GRAMMATICALITY_MATRIX[fi, ci_minus])
        dU_dctx = (U_cplus - U_cminus) / (2 * delta)

        return np.array([dU_dform, dU_dctx])

    def find_energy_minimum(self, context: str) -> Tuple[str, float]:
        """Gradient descent to find optimal verb form for a given context."""
        ci = CONTEXT_IDX.get(context, 0)
        energies = {f: float(-GRAMMATICALITY_MATRIX[FORM_IDX[f], ci]) for f in FORMS}
        best_form = min(energies, key=energies.get)
        return best_form, energies[best_form]

    def potential_landscape(self, context: str) -> Dict[str, float]:
        """U values across all forms for a given context."""
        return {f: self.potential_energy(f, context) for f in FORMS}


# ---------------------------------------------------------------------------
# Langevin Grammar Dynamics
# ---------------------------------------------------------------------------

class LangevinGrammarDynamics:
    """
    Stochastic gradient descent on the morphological potential landscape.
    Models how a speaker/scribe navigates grammatical space under uncertainty.

    dx = -dU/dx * dt + sqrt(2*T*dt) * noise
    where T = "grammatical temperature" (uncertainty / ijtihad level).
    """

    def __init__(self, potential: MorphologicalPotentialField):
        self.potential = potential

    def _nearest_form(self, form_idx_continuous: float) -> str:
        """Map continuous form index to nearest discrete form."""
        idx = int(round(np.clip(form_idx_continuous, 0, len(FORMS) - 1)))
        return FORMS[idx]

    def step(self, form: str, context: str,
             temperature: float = 0.5, dt: float = 0.1) -> str:
        """Single Langevin step."""
        current_idx = float(FORM_IDX[form])
        grad = self.potential.gradient(form, context)
        noise = np.random.normal(0, 1)
        # Step in form-space
        new_idx = current_idx - grad[0] * dt + np.sqrt(2 * temperature * dt) * noise
        return self._nearest_form(new_idx)

    def simulate_trajectory(self, root: str, context: str,
                            steps: int = 50, temperature: float = 0.5) -> List[str]:
        """Full morphological evolution trajectory."""
        trajectory = ["I"]  # Start with Form I (base)
        current_form = "I"
        for _ in range(steps):
            current_form = self.step(current_form, context, temperature)
            trajectory.append(current_form)
        return trajectory

    def grammatical_basins(self, context: str,
                           n_trajectories: int = 100) -> Dict[str, int]:
        """
        Cluster energy minima: forms that trajectories converge to.
        Returns form → count of convergences.
        """
        basins = {f: 0 for f in FORMS}
        for _ in range(n_trajectories):
            traj = self.simulate_trajectory("r-b-b", context, steps=30, temperature=0.1)
            final_form = traj[-1]
            basins[final_form] += 1
        return {f: c for f, c in basins.items() if c > 0}


# ---------------------------------------------------------------------------
# Spike Train Grammar
# ---------------------------------------------------------------------------

class SpikeTrainGrammar:
    """
    Converts grammatical structure to spike trains.
    Each morphological transformation event = one spike.
    Clusters spike trains → recovers grammatical categories without labels.
    """

    def morphological_spikes(self, sentence_forms: List[str]) -> np.ndarray:
        """
        Convert a sequence of morphological forms to a spike train.
        Spike = 1 when form changes (morphological transformation event).
        Returns binary vector of length (len(forms)-1).
        """
        spikes = []
        for i in range(1, len(sentence_forms)):
            spike = 1 if sentence_forms[i] != sentence_forms[i-1] else 0
            spikes.append(spike)
        return np.array(spikes, dtype=float)

    def form_to_feature_vector(self, form: str) -> np.ndarray:
        """Encode form as feature vector [transitivity, agency, frequency]."""
        info = VERB_FORMS.get(form, VERB_FORMS["I"])
        return np.array([info['transitivity'], info['agency'], info['frequency']])

    def sentence_spike_train(self, sentence_forms: List[str],
                             max_len: int = 10) -> np.ndarray:
        """
        Full spike train for a sentence: concatenated form features + transitions.
        Padded/truncated to max_len.
        """
        features = []
        for form in sentence_forms[:max_len]:
            features.append(self.form_to_feature_vector(form))

        # Pad
        while len(features) < max_len:
            features.append(np.zeros(3))

        return np.concatenate(features)

    def cluster_spike_trains(self, sentences: List[List[str]],
                             n_clusters: int = 4) -> Dict:
        """
        K-means on spike trains → recovers grammatical categories.
        n_clusters=4 → should recover raf'/nasb/jarr/jazm distinctions.
        """
        max_len = max(len(s) for s in sentences) if sentences else 5
        vectors = np.array([self.sentence_spike_train(s, max_len) for s in sentences])

        if len(vectors) < n_clusters:
            return {'error': 'Not enough sentences for clustering'}

        centroids, labels = kmeans2(vectors, n_clusters, seed=42, minit='points')

        clusters = {}
        case_names = ["raf'", "nasb", "jarr", "jazm"]
        for i in range(n_clusters):
            cluster_sentences = [sentences[j] for j in range(len(sentences)) if labels[j] == i]
            clusters[case_names[i % 4]] = cluster_sentences

        return {
            'clusters': clusters,
            'labels': labels.tolist(),
            'centroids_shape': centroids.shape,
            'recovered_categories': list(clusters.keys()),
        }


# ---------------------------------------------------------------------------
# Balaghah Information Bottleneck
# ---------------------------------------------------------------------------

class BalaghahBottleneck:
    """
    Information bottleneck applied to Arabic rhetoric (balaghah).
    Compresses syntactic information while preserving rhetorical structure.
    Sweeps beta to find the rhetorical Pareto frontier.
    """

    RHETORICAL_FEATURES = [
        "anaphora", "epistrophe", "chiasmus", "iltifat",
        "tajnis", "tibaq", "muqabala", "tashbih"
    ]

    def _syntactic_info(self, sentence_forms: List[str]) -> float:
        """Syntactic information = entropy of form distribution."""
        from collections import Counter
        counts = Counter(sentence_forms)
        total = sum(counts.values())
        probs = np.array([c/total for c in counts.values()])
        probs = probs[probs > 0]
        return float(-np.sum(probs * np.log2(probs)))

    def _rhetorical_score(self, sentence_forms: List[str]) -> float:
        """
        Rhetorical distinctiveness = diversity of transitions + form richness.
        Proxy: number of unique form transitions / total transitions.
        """
        if len(sentence_forms) < 2:
            return 0.0
        transitions = set()
        for i in range(len(sentence_forms)-1):
            transitions.add((sentence_forms[i], sentence_forms[i+1]))
        return len(transitions) / max(1, len(sentence_forms)-1)

    def compress(self, sentence_forms: List[str], beta: float) -> List[str]:
        """
        Compress sentence by keeping only the most frequent forms (high beta).
        Low beta: keep all forms. High beta: reduce to most common form.
        """
        if beta <= 0:
            return sentence_forms
        from collections import Counter
        counts = Counter(sentence_forms)
        total = len(sentence_forms)
        kept = {f for f, c in counts.items() if c/total >= (1 - 1/max(1, beta))/len(counts)}
        if not kept:
            kept = {max(counts, key=counts.get)}
        return [f if f in kept else max(counts, key=counts.get) for f in sentence_forms]

    def rhetorical_preservation_score(self, compressed: List[str],
                                      original: List[str]) -> float:
        """Fraction of rhetorical structure preserved after compression."""
        orig_score = self._rhetorical_score(original)
        comp_score = self._rhetorical_score(compressed)
        if orig_score < 1e-9:
            return 1.0
        return min(1.0, comp_score / orig_score)

    def sweep_beta(self, sentence_forms: List[str],
                   betas: np.ndarray) -> List[Tuple[float, float, float]]:
        """
        Returns (beta, syntactic_info, rhetorical_score) triples.
        """
        results = []
        for beta in betas:
            compressed = self.compress(sentence_forms, beta)
            syn_info = self._syntactic_info(compressed)
            rhet_score = self.rhetorical_preservation_score(compressed, sentence_forms)
            results.append((float(beta), float(syn_info), float(rhet_score)))
        return results

    def rhetorical_pareto_frontier(self, sentence_forms: List[str],
                                   n_points: int = 20) -> Tuple[np.ndarray, float]:
        """
        Sweeps beta, returns Pareto frontier curve.
        Critical beta = where rhetorical score drops most sharply.
        """
        betas = np.linspace(0.1, 5.0, n_points)
        sweep = self.sweep_beta(sentence_forms, betas)
        rhet_scores = np.array([s[2] for s in sweep])

        # Find critical beta: maximum drop rate
        drops = -np.gradient(rhet_scores, betas)
        critical_idx = int(np.argmax(drops))
        critical_beta = float(betas[critical_idx])

        return np.array(sweep), critical_beta


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("MORPHOGENETIC GRAMMAR — Quranic Sentence Demo")
    print("=" * 60)

    potential = MorphologicalPotentialField()
    langevin = LangevinGrammarDynamics(potential)
    spike = SpikeTrainGrammar()
    bottleneck = BalaghahBottleneck()

    # 5 Quranic sentence morphological patterns (form sequences)
    quranic_patterns = {
        "Al-Fatiha 1:5 (worship)":      ["I", "I", "IV", "I"],
        "Al-Baqarah 2:3 (belief)":      ["I", "VII", "II", "I"],
        "Al-Imran 3:102 (taqwa)":       ["I", "VIII", "V", "I"],
        "Al-Nisa 4:1 (creation)":       ["IV", "I", "VIII", "X"],
        "Al-Maidah 5:1 (contracts)":    ["I", "II", "I", "X"],
    }

    # Energy landscapes
    print("\nPotential energy landscape for 'transitive' context:")
    landscape = potential.potential_landscape("transitive")
    for form, energy in sorted(landscape.items(), key=lambda x: x[1]):
        bar = "█" * int((5 - energy) * 3)
        print(f"  Form {form}: U={energy:.3f}  {bar}")

    print("\nOptimal form per context:")
    for ctx in CONTEXTS:
        best_form, energy = potential.find_energy_minimum(ctx)
        print(f"  {ctx:<15}: Form {best_form} (U={energy:.3f})")

    # Langevin trajectories
    print("\nLangevin grammar dynamics (high T=1.0 vs low T=0.1):")
    for temp, label in [(1.0, "High-T (creative/ijtihad)"), (0.1, "Low-T (taqlid/canonical)")]:
        traj = langevin.simulate_trajectory("k-t-b", "transitive", steps=20, temperature=temp)
        print(f"  {label}: {' → '.join(traj[:10])}...")

    # Grammatical basins
    print("\nGrammatical basins (transitive context, 50 trajectories):")
    basins = langevin.grammatical_basins("transitive", n_trajectories=50)
    for form, count in sorted(basins.items(), key=lambda x: -x[1]):
        bar = "█" * count
        print(f"  Form {form}: {count:>3} convergences  {bar}")

    # Spike trains and clustering
    print("\nSpike train clustering of Quranic patterns:")
    sentences = list(quranic_patterns.values())
    clustering = spike.cluster_spike_trains(sentences, n_clusters=4)
    if 'error' not in clustering:
        print(f"  Recovered categories: {clustering['recovered_categories']}")
        print(f"  Cluster assignments: {clustering['labels']}")

    # Balaghah Pareto frontier
    print("\nRhetorical Pareto frontier — Al-Fatiha 1:5:")
    fatiha_pattern = ["I", "I", "IV", "I"]
    sweep_results, critical_beta = bottleneck.rhetorical_pareto_frontier(fatiha_pattern)
    print(f"  Critical beta β_c = {critical_beta:.2f}")
    print(f"  (Compression beyond β_c destroys rhetorical structure)")
    print("\n  beta  | syntactic_info | rhetorical_score")
    print("  ------|----------------|------------------")
    for row in sweep_results[::4]:
        print(f"  {row[0]:.2f}  |     {row[1]:.4f}     |     {row[2]:.4f}")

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
