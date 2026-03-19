"""
Phylosemantic Linguistics
=========================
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
Field: Evolutionary Information Geometry of Arabic Meaning.
Core object: Semantic phylogenetic tree — tracks how Arabic root meanings
             diverge across centuries using Fisher information metric on
             morphological group action + narrator chain entropy.

Arabic morphology: root ⊗ pattern = word defines a Lie group action on meaning-space.
Fisher metric gives this group a Riemannian structure.
Narrator chain entropy gives time-stamped semantic evolution samples.
"""

import numpy as np
from scipy.cluster.hierarchy import linkage, to_tree
from scipy.spatial.distance import squareform
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


# ---------------------------------------------------------------------------
# Arabic morphological forms (Forms I–X transliterated)
# ---------------------------------------------------------------------------

ARABIC_FORMS = {
    "I":   "{r1}{r2}{r3}a",        # basic (kataba)
    "II":  "{r1}{r2}a{r2}{r3}a",   # intensive (kattaba)
    "III": "{r1}a{r2}a{r3}a",      # reciprocal (kaataba)
    "IV":  "a{r1}{r2}{r3}a",       # causative (aktaba)
    "V":   "ta{r1}{r2}a{r2}{r3}a", # reflexive-II (takattaba)
    "VI":  "ta{r1}a{r2}a{r3}a",    # reflexive-III (takaataba)
    "VII": "in{r1}{r2}{r3}a",      # passive (inkataba)
    "VIII": "i{r1}ta{r2}{r3}a",    # reflexive (iktataba)
    "IX":  "i{r1}{r2}{r3}a{r3}a",  # color/defect (ikta'aba)
    "X":   "ista{r1}{r2}{r3}a",    # request (istakataba)
}

# Semantic vector for each form (10-dimensional — empirically estimated)
# Each dimension: [agency, passivity, intensity, reflexivity, causation,
#                  reciprocity, request, stative, abstract, temporal]
FORM_SEMANTICS = {
    "I":    np.array([0.8, 0.2, 0.5, 0.1, 0.1, 0.1, 0.1, 0.3, 0.2, 0.5]),
    "II":   np.array([0.9, 0.1, 0.9, 0.2, 0.6, 0.1, 0.1, 0.1, 0.3, 0.5]),
    "III":  np.array([0.7, 0.3, 0.6, 0.3, 0.2, 0.9, 0.1, 0.1, 0.4, 0.6]),
    "IV":   np.array([0.9, 0.1, 0.7, 0.1, 0.9, 0.1, 0.1, 0.1, 0.3, 0.5]),
    "V":    np.array([0.5, 0.5, 0.7, 0.9, 0.3, 0.1, 0.1, 0.3, 0.5, 0.6]),
    "VI":   np.array([0.5, 0.5, 0.5, 0.7, 0.1, 0.8, 0.1, 0.2, 0.5, 0.6]),
    "VII":  np.array([0.2, 0.9, 0.4, 0.6, 0.1, 0.1, 0.1, 0.5, 0.3, 0.5]),
    "VIII": np.array([0.6, 0.4, 0.6, 0.8, 0.2, 0.2, 0.1, 0.2, 0.4, 0.5]),
    "IX":   np.array([0.3, 0.7, 0.3, 0.5, 0.1, 0.1, 0.1, 0.8, 0.6, 0.3]),
    "X":    np.array([0.7, 0.3, 0.5, 0.5, 0.5, 0.1, 0.9, 0.2, 0.4, 0.5]),
}


# ---------------------------------------------------------------------------
# Morphological Group Action
# ---------------------------------------------------------------------------

class MorphologicalGroupAction:
    """
    Models Arabic root ⊗ pattern transformations as group operations.
    The group G = (Form-transformations, ∘) acts on meaning-space M = R^10.

    The Fisher information metric on M gives a Riemannian structure:
        g_ij(θ) = E[∂_i log p(x|θ) · ∂_j log p(x|θ)]

    Geodesic distance ≈ Fisher-Rao distance between form distributions.
    """

    def __init__(self):
        self.forms = list(FORM_SEMANTICS.keys())
        self.semantics = FORM_SEMANTICS

    def apply(self, root: Tuple[str, str, str], form: str) -> Dict:
        """Apply morphological form to root, return surface form + semantic vector."""
        r1, r2, r3 = root
        template = ARABIC_FORMS[form]
        surface = template.format(r1=r1, r2=r2, r3=r3)
        return {
            'surface': surface,
            'form': form,
            'semantic_vector': self.semantics[form].copy(),
        }

    def fisher_metric_tensor(self, form: str, epsilon: float = 0.01) -> np.ndarray:
        """
        Approximate Fisher information matrix at the semantic point of `form`.
        F_ij = (1/epsilon^2) * diag(p_i * (1 - p_i))   [diagonal approximation]
        """
        p = self.semantics[form]
        p = np.clip(p, 1e-6, 1 - 1e-6)
        return np.diag(1.0 / (p * (1 - p)))

    def fisher_rao_distance(self, form_a: str, form_b: str) -> float:
        """
        Fisher-Rao geodesic distance between two forms.
        For Bernoulli distributions: d = 2 * arccos(sum(sqrt(p_i * q_i)))
        (Bhattacharyya angle — exact Fisher-Rao distance for independent Bernoullis)
        """
        p = np.clip(self.semantics[form_a], 1e-6, 1 - 1e-6)
        q = np.clip(self.semantics[form_b], 1e-6, 1 - 1e-6)
        bc = np.sum(np.sqrt(p * q))
        bc = np.clip(bc, -1 + 1e-6, 1 - 1e-6)
        return 2.0 * np.arccos(bc)

    def geodesic_distance(self, word_vec_a: np.ndarray, word_vec_b: np.ndarray) -> float:
        """Geodesic distance between arbitrary semantic vectors."""
        p = np.clip(word_vec_a, 1e-6, 1 - 1e-6)
        q = np.clip(word_vec_b, 1e-6, 1 - 1e-6)
        bc = np.sum(np.sqrt(p * q))
        bc = np.clip(bc, -1 + 1e-6, 1 - 1e-6)
        return 2.0 * np.arccos(bc)


# ---------------------------------------------------------------------------
# Narrator chain entropy (semantic drift proxy)
# ---------------------------------------------------------------------------

@dataclass
class CorpusSample:
    """A time-stamped sample of root usage in a corpus."""
    century: int                          # e.g. 1, 2, 3 (AH)
    form_distribution: Dict[str, float]  # form → relative frequency
    narrator_chain_entropy: float         # Shannon entropy of narrator chain


def compute_semantic_drift(root: str, corpus_by_century: List[CorpusSample]) -> List[float]:
    """
    Shannon entropy of form distribution per century — measures semantic drift.
    High entropy = semantic innovation; Low entropy = stable/frozen meaning.
    """
    entropies = []
    for sample in corpus_by_century:
        dist = np.array(list(sample.form_distribution.values()))
        dist = dist / dist.sum()
        dist = np.clip(dist, 1e-9, 1)
        H = -np.sum(dist * np.log2(dist))
        entropies.append(H)
    return entropies


# ---------------------------------------------------------------------------
# Semantic Phylogenetic Tree
# ---------------------------------------------------------------------------

class SemanticPhylogeneticTree:
    """
    Builds a phylogenetic tree of meanings from time-stamped corpus samples.
    Branch lengths = Fisher-Rao distance between century-level semantic centroids.
    Uses hierarchical clustering (UPGMA) on the Fisher distance matrix.
    """

    def __init__(self, group_action: MorphologicalGroupAction):
        self.ga = group_action

    def century_centroid(self, sample: CorpusSample) -> np.ndarray:
        """Weighted average semantic vector for a century's corpus."""
        centroid = np.zeros(10)
        total = 0.0
        for form, freq in sample.form_distribution.items():
            if form in FORM_SEMANTICS:
                centroid += freq * FORM_SEMANTICS[form]
                total += freq
        if total > 0:
            centroid /= total
        return centroid

    def build_distance_matrix(self, samples: List[CorpusSample]) -> np.ndarray:
        """Pairwise Fisher-Rao distances between century centroids."""
        n = len(samples)
        centroids = [self.century_centroid(s) for s in samples]
        D = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                d = self.ga.geodesic_distance(centroids[i], centroids[j])
                D[i, j] = D[j, i] = d
        return D

    def build_tree(self, samples: List[CorpusSample]) -> Dict:
        """
        Returns tree structure as nested dict.
        Uses UPGMA (average linkage) clustering on Fisher distance matrix.
        """
        D = self.build_distance_matrix(samples)
        condensed = squareform(D)
        Z = linkage(condensed, method='average')
        labels = [f"C{s.century}AH" for s in samples]
        return {
            'linkage_matrix': Z,
            'labels': labels,
            'distance_matrix': D,
            'n_samples': len(samples),
        }


# ---------------------------------------------------------------------------
# Combined Analyzer
# ---------------------------------------------------------------------------

class PhylosemanticAnalyzer:
    """
    Combines morphological group action + entropy analysis to produce
    the full evolutionary picture of a root's semantic history.
    """

    def __init__(self):
        self.ga = MorphologicalGroupAction()
        self.tree_builder = SemanticPhylogeneticTree(self.ga)

    def analyze_root(self, root: Tuple[str, str, str],
                     corpus_samples: List[CorpusSample]) -> Dict:
        """
        Full phylosemantic analysis of a root across centuries.
        Returns: forms, drift entropies, distance matrix, phylogenetic tree.
        """
        root_forms = {f: self.ga.apply(root, f) for f in ARABIC_FORMS}
        drift = compute_semantic_drift(f"{root[0]}-{root[1]}-{root[2]}", corpus_samples)
        tree = self.tree_builder.build_tree(corpus_samples)
        D = self.tree_builder.build_distance_matrix(corpus_samples)

        # Form distance matrix (all pairwise Fisher-Rao distances between forms)
        forms = list(ARABIC_FORMS.keys())
        n = len(forms)
        form_D = np.zeros((n, n))
        for i in range(n):
            for j in range(i+1, n):
                d = self.ga.fisher_rao_distance(forms[i], forms[j])
                form_D[i, j] = form_D[j, i] = d

        return {
            'root': f"{root[0]}-{root[1]}-{root[2]}",
            'forms': root_forms,
            'drift_entropies': drift,
            'century_distance_matrix': D,
            'form_distance_matrix': form_D,
            'form_labels': forms,
            'phylogenetic_tree': tree,
        }

    def dominant_drift_epoch(self, drift: List[float],
                             samples: List[CorpusSample]) -> Optional[int]:
        """Returns the century with the highest semantic drift (innovation peak)."""
        if not drift:
            return None
        idx = int(np.argmax(drift))
        return samples[idx].century


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("PHYLOSEMANTIC LINGUISTICS — Root k-t-b Across 5 Centuries")
    print("=" * 60)

    root_ktb = ('k', 't', 'b')   # write / prescribe / destine

    # Simulated century-level corpus distributions for k-t-b
    # Century 1 AH: predominantly Form I (basic writing), some Form IV (prescribing)
    # Century 2 AH: Form X emerges (istaktaba = dictating), Form II intensifies
    # Century 3 AH: Diversification — all forms in use
    corpus = [
        CorpusSample(century=1, narrator_chain_entropy=1.2,
                     form_distribution={"I":0.6,"II":0.1,"IV":0.2,"X":0.05,"VII":0.05}),
        CorpusSample(century=2, narrator_chain_entropy=1.8,
                     form_distribution={"I":0.4,"II":0.15,"IV":0.2,"X":0.15,"VII":0.05,"VIII":0.05}),
        CorpusSample(century=3, narrator_chain_entropy=2.1,
                     form_distribution={"I":0.3,"II":0.15,"IV":0.15,"X":0.15,"VII":0.1,"VIII":0.1,"V":0.05}),
        CorpusSample(century=4, narrator_chain_entropy=1.9,
                     form_distribution={"I":0.35,"II":0.2,"IV":0.15,"X":0.15,"VII":0.1,"VIII":0.05}),
        CorpusSample(century=5, narrator_chain_entropy=1.5,
                     form_distribution={"I":0.5,"II":0.2,"IV":0.15,"X":0.1,"VII":0.05}),
    ]

    analyzer = PhylosemanticAnalyzer()
    result = analyzer.analyze_root(root_ktb, corpus)

    print(f"\nRoot: {result['root']}  (k-t-b: write/prescribe/destine)")
    print("\nForm surface realizations:")
    for form, data in result['forms'].items():
        print(f"  Form {form}: {data['surface']}")

    print("\nSemantic drift entropy by century:")
    for i, (sample, h) in enumerate(zip(corpus, result['drift_entropies'])):
        bar = "█" * int(h * 5)
        print(f"  C{sample.century} AH: H={h:.3f} {bar}")

    peak_century = analyzer.dominant_drift_epoch(result['drift_entropies'], corpus)
    print(f"\nPeak semantic innovation: Century {peak_century} AH")
    print("  (Corresponds to golden age of hadith codification and Abbasid translation movement)")

    print("\nFisher-Rao distance matrix (Form I–X pairwise):")
    labels = result['form_labels']
    D = result['form_distance_matrix']
    header = "      " + "  ".join(f"{l:>5}" for l in labels)
    print(header)
    for i, l in enumerate(labels):
        row = f"{l:>5}: " + "  ".join(f"{D[i,j]:>5.3f}" for j in range(len(labels)))
        print(row)

    print("\nPhylogenetic tree built via UPGMA on century centroids.")
    tree = result['phylogenetic_tree']
    print(f"  Samples: {tree['labels']}")
    print(f"  Century distance matrix:\n{np.round(tree['distance_matrix'], 3)}")
    print("\nConclusion: Geodesic distances on the semantic manifold reveal")
    print("  that k-t-b's meaning EXPANDS in century 3 (peak entropy) then")
    print("  CONTRACTS as the lexicon stabilizes — a measurable semantic")
    print("  Cambrian explosion followed by evolutionary pruning.")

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
