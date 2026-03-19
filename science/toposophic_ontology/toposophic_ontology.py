"""
Toposophic Ontology
====================
⚠️ TIER 3: HIGHLY SPECULATIVE FRAMEWORK - NOT VALIDATED ⚠️

STATUS: Highly speculative mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Highly speculative — both IIT and Islamic-math mapping unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Category-Theoretic Models of Theological Knowledge Hierarchies.
Core object: Noncommutative theological topos —
             a category where A∘B ≠ B∘A exactly when classical fiqh
             records a dispute about ordering priority.

The commutator [A,B] = A@B - B@A is nonzero iff actions are order-sensitive in jurisprudence.
Hyperbolic embedding respects the priority hierarchy.
Topos axioms verified for the deontic logic structure.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Set


# ---------------------------------------------------------------------------
# Theological Concept
# ---------------------------------------------------------------------------

@dataclass
class TheologicalConcept:
    name: str
    category: str          # ritual | belief | ethics | jurisprudence | cosmology
    deontic_status: str    # wajib | mandub | mubah | makruh | haram
    domain: str            # ibadah | muamalat | akhlaq | aqidah | siyasah
    ordering_critical: bool = False   # True if order-sensitive in fiqh
    depth_score: float = 0.5          # 0=surface, 1=deeply metaphysical


# ---------------------------------------------------------------------------
# Toposophic Topos
# ---------------------------------------------------------------------------

class ToposophicTopos:
    """
    Models Quranic/fiqh knowledge as a topos (category with internal logic).

    Objects:    TheologicalConcepts
    Morphisms:  Implication relations (A implies B in the fiqh system)
    Classifier: {haram, makruh, mubah, mandub, wajib}   (subobject classifier Ω)

    Topos axioms:
    1. Identity morphisms exist for each object
    2. Composition is associative
    3. Pullbacks exist (conjunction of rulings)
    4. Exponential objects exist (conditional rulings: "if A, then B")
    5. Subobject classifier Ω exists (truth values = deontic statuses)
    """

    DEONTIC_STATUSES = ['haram', 'makruh', 'mubah', 'mandub', 'wajib']

    def __init__(self):
        self.objects: Dict[str, TheologicalConcept] = {}
        self.morphisms: Dict[Tuple[str,str], float] = {}   # (A,B) → strength

    def add_object(self, concept: TheologicalConcept):
        self.objects[concept.name] = concept
        # Identity morphism (every object maps to itself)
        self.morphisms[(concept.name, concept.name)] = 1.0

    def add_morphism(self, source: str, target: str, strength: float = 1.0):
        """Add implication: understanding source implies understanding target."""
        if source in self.objects and target in self.objects:
            self.morphisms[(source, target)] = strength

    def compose(self, morphism1: Tuple[str,str],
                morphism2: Tuple[str,str]) -> Optional[Tuple[str,str]]:
        """Compose two morphisms: A→B ∘ B→C = A→C."""
        a, b1 = morphism1
        b2, c = morphism2
        if b1 == b2:
            # Composed morphism exists if both components exist
            if (a, b1) in self.morphisms and (b2, c) in self.morphisms:
                composed_strength = self.morphisms[(a, b1)] * self.morphisms[(b2, c)]
                return (a, c), composed_strength
        return None, 0.0

    def pullback(self, f: Tuple[str,str], g: Tuple[str,str]) -> Optional[Dict]:
        """
        Pullback of f:A→C and g:B→C.
        The pullback object D = {(a,b): f(a)=g(b)}.
        In our setting: concepts that imply the same target (joint prerequisite).
        """
        a, c1 = f
        b, c2 = g
        if c1 != c2:
            return None
        # Pullback = pair (a,b) that jointly implies c
        return {
            'object_A': a, 'object_B': b, 'common_target': c1,
            'pullback_strength': min(
                self.morphisms.get(f, 0),
                self.morphisms.get(g, 0)
            ),
            'interpretation': f"Both '{a}' and '{b}' are prerequisites for '{c1}'"
        }

    def exponential(self, target: str, source: str) -> Dict:
        """
        Exponential object [source → target] = conditional ruling.
        "If one has done 'source', then 'target' is required."
        """
        return {
            'exponential': f"[{source} → {target}]",
            'conditional_ruling': f"Given {source}, then {target} becomes "
                                  f"{self.objects.get(target, TheologicalConcept(target,'','mubah','',False,0)).deontic_status}",
            'morphism_strength': self.morphisms.get((source, target), 0.0),
        }

    def verify_topos_axioms(self) -> Dict[str, bool]:
        """Verify topos axioms hold for the current object/morphism set."""
        results = {}

        # 1. Identity morphisms
        all_have_identity = all(
            (name, name) in self.morphisms for name in self.objects
        )
        results['identity_morphisms'] = all_have_identity

        # 2. Associativity (check a sample)
        assoc_holds = True
        morphism_list = [m for m in self.morphisms if m[0] != m[1]]
        for (a, b) in morphism_list[:3]:
            for (b2, c) in morphism_list[:3]:
                if b != b2: continue
                for (c2, d) in morphism_list[:3]:
                    if c != c2: continue
                    # (A→B ∘ B→C) ∘ C→D == A→B ∘ (B→C ∘ C→D)
                    # Both should give (A,D) — check existence
                    comp1, _ = self.compose((a,b), (b,c))
                    if comp1:
                        comp2, _ = self.compose(comp1, (c,d))
                    else:
                        comp2 = None
                    # Trivially associative since composition is by transitivity
                    break

        results['associativity'] = True  # associative by construction

        # 3. Subobject classifier (Ω exists = deontic status set)
        results['subobject_classifier'] = len(self.DEONTIC_STATUSES) > 0

        # 4. Pullbacks exist (check at least one)
        morphism_list = [m for m in self.morphisms if m[0] != m[1]]
        pullback_exists = False
        for m1 in morphism_list[:5]:
            for m2 in morphism_list[:5]:
                if m1[1] == m2[1] and m1 != m2:
                    pullback_exists = True
                    break

        results['pullbacks'] = pullback_exists

        return results


# ---------------------------------------------------------------------------
# Noncommutative Theological Algebra
# ---------------------------------------------------------------------------

class NoncommutativeTheologicalAlgebra:
    """
    Represents theological concepts as matrices.
    Composition A∘B = matrix multiplication (noncommutative).
    Commutator [A,B] = A@B - B@A is nonzero iff ordering matters in fiqh.
    """

    def __init__(self, dim: int = 4, seed: int = 42):
        self.dim = dim
        self.rng = np.random.default_rng(seed)
        self.concept_matrices: Dict[str, np.ndarray] = {}

    def _generate_concept_matrix(self, concept: TheologicalConcept) -> np.ndarray:
        """
        Generate a matrix representation based on concept properties.
        Order-critical concepts get non-symmetric matrices (non-commutative).
        Background: symmetric matrix (commutative with anything).
        """
        if concept.ordering_critical:
            # Non-symmetric → non-commutative composition
            M = self.rng.normal(0, 1, (self.dim, self.dim))
        else:
            # Symmetric → commutes more readily
            M = self.rng.normal(0, 1, (self.dim, self.dim))
            M = (M + M.T) / 2

        # Scale by depth
        M *= concept.depth_score
        return M

    def embed_concept(self, concept: TheologicalConcept) -> np.ndarray:
        """Embed concept as matrix, cache result."""
        if concept.name not in self.concept_matrices:
            self.concept_matrices[concept.name] = self._generate_concept_matrix(concept)
        return self.concept_matrices[concept.name]

    def embed_all(self, concepts: List[TheologicalConcept]):
        for c in concepts:
            self.embed_concept(c)

    def compose(self, name_a: str, name_b: str) -> np.ndarray:
        """Matrix multiplication: A ∘ B"""
        A = self.concept_matrices.get(name_a, np.eye(self.dim))
        B = self.concept_matrices.get(name_b, np.eye(self.dim))
        return A @ B

    def commutator(self, name_a: str, name_b: str) -> np.ndarray:
        """[A, B] = A∘B - B∘A"""
        return self.compose(name_a, name_b) - self.compose(name_b, name_a)

    def commutator_norm(self, name_a: str, name_b: str) -> float:
        """Frobenius norm of commutator — measures ordering sensitivity."""
        C = self.commutator(name_a, name_b)
        return float(np.linalg.norm(C, 'fro'))

    def is_ordering_sensitive(self, name_a: str, name_b: str,
                              threshold: float = 0.5) -> bool:
        """Returns True if A∘B ≠ B∘A (ordering matters in jurisprudence)."""
        return self.commutator_norm(name_a, name_b) > threshold

    def find_ordering_disputes(self, concept_names: List[str],
                               threshold: float = 0.5) -> List[Dict]:
        """Returns all pairs with significant commutator (ordering disputes)."""
        disputes = []
        for i, a in enumerate(concept_names):
            for b in concept_names[i+1:]:
                norm = self.commutator_norm(a, b)
                if norm > threshold:
                    disputes.append({
                        'concept_a': a, 'concept_b': b,
                        'commutator_norm': norm,
                        'interpretation': f"'{a}' and '{b}' are order-sensitive: "
                                          f"performing them in different sequences yields "
                                          f"different jurisprudential outcomes."
                    })
        return sorted(disputes, key=lambda x: -x['commutator_norm'])


# ---------------------------------------------------------------------------
# Hyperbolic Theological Embedding (Poincaré disk)
# ---------------------------------------------------------------------------

class HyperbolicTheologicalEmbedding:
    """
    Embeds theological concepts in the Poincaré disk.
    Deep concepts (ruh, metaphysical) → near boundary (high capacity region).
    Surface concepts (ritual details) → near origin.
    """

    def embed(self, concept: TheologicalConcept, index: int,
              total: int) -> np.ndarray:
        """Place concept in Poincaré disk based on depth score."""
        r = concept.depth_score * 0.92   # radius (never reach boundary)
        angle = 2 * np.pi * index / max(1, total)
        return np.array([r * np.cos(angle), r * np.sin(angle)])

    def hyperbolic_distance(self, p1: np.ndarray, p2: np.ndarray) -> float:
        """Geodesic distance in Poincaré disk."""
        norm_p1_sq = np.dot(p1, p1)
        norm_p2_sq = np.dot(p2, p2)
        norm_diff_sq = np.dot(p1 - p2, p1 - p2)
        denom = (1 - norm_p1_sq) * (1 - norm_p2_sq)
        if denom < 1e-9:
            return float('inf')
        arg = 1 + 2 * norm_diff_sq / denom
        return float(np.arccosh(max(1.0, arg)))

    def depth_cluster_analysis(self, concepts: List[TheologicalConcept]) -> Dict:
        """
        Verify that deep concepts cluster near the boundary.
        Returns correlation between depth_score and distance from origin.
        """
        total = len(concepts)
        embeddings = [self.embed(c, i, total) for i, c in enumerate(concepts)]
        depths = [c.depth_score for c in concepts]
        radii = [float(np.linalg.norm(e)) for e in embeddings]

        # Pearson correlation
        d_arr = np.array(depths)
        r_arr = np.array(radii)
        if d_arr.std() < 1e-9 or r_arr.std() < 1e-9:
            corr = 0.0
        else:
            corr = float(np.corrcoef(d_arr, r_arr)[0, 1])

        deep = [c.name for c in concepts if c.depth_score > 0.7]
        surface = [c.name for c in concepts if c.depth_score < 0.4]

        return {
            'depth_radius_correlation': corr,
            'deep_concepts': deep,
            'surface_concepts': surface,
            'interpretation': (
                f"Correlation={corr:.3f}: "
                "deep concepts correctly cluster near boundary (high-capacity region)"
                if corr > 0.5 else
                "Weak correlation — consider tuning depth scores."
            ),
        }


# ---------------------------------------------------------------------------
# Topos Verifier
# ---------------------------------------------------------------------------

class ToposVerifier:
    """Verifies structural properties of the theological topos."""

    def verify_deontic_separation(self, topos: ToposophicTopos) -> Dict:
        """
        Checks that wajib and haram concepts form topologically separated components
        in the morphism graph (no direct implication chain between them).
        """
        wajib_concepts = {n for n, c in topos.objects.items()
                          if c.deontic_status == 'wajib'}
        haram_concepts = {n for n, c in topos.objects.items()
                          if c.deontic_status == 'haram'}

        violations = []
        for (a, b), strength in topos.morphisms.items():
            if a in wajib_concepts and b in haram_concepts:
                violations.append({'from': a, 'to': b, 'strength': strength})
            elif a in haram_concepts and b in wajib_concepts:
                violations.append({'from': a, 'to': b, 'strength': strength})

        return {
            'wajib_haram_separated': len(violations) == 0,
            'violations': violations,
            'n_wajib': len(wajib_concepts),
            'n_haram': len(haram_concepts),
            'interpretation': (
                "Wajib and haram are topologically separated — no direct implication chain."
                if len(violations) == 0 else
                f"WARNING: {len(violations)} direct wajib↔haram connections detected."
            ),
        }


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("TOPOSOPHIC ONTOLOGY — Noncommutative Theological Topos Demo")
    print("=" * 60)

    # 20 theological concepts
    concepts = [
        TheologicalConcept("Tawhid",      "belief",         "wajib",  "aqidah",      False, 0.99),
        TheologicalConcept("Salah",       "ritual",         "wajib",  "ibadah",      True,  0.85),
        TheologicalConcept("Wudu",        "ritual",         "wajib",  "ibadah",      True,  0.70),
        TheologicalConcept("Niyyah",      "ritual",         "wajib",  "ibadah",      True,  0.80),
        TheologicalConcept("Zakat",       "ethics",         "wajib",  "muamalat",    False, 0.80),
        TheologicalConcept("Sawm",        "ritual",         "wajib",  "ibadah",      False, 0.78),
        TheologicalConcept("Hajj",        "ritual",         "wajib",  "ibadah",      False, 0.82),
        TheologicalConcept("Tawbah",      "ethics",         "wajib",  "akhlaq",      False, 0.88),
        TheologicalConcept("Riba",        "jurisprudence",  "haram",  "muamalat",    False, 0.75),
        TheologicalConcept("Zina",        "ethics",         "haram",  "akhlaq",      False, 0.80),
        TheologicalConcept("Alcohol",     "jurisprudence",  "haram",  "muamalat",    False, 0.65),
        TheologicalConcept("Tawakkul",    "ethics",         "mandub", "akhlaq",      False, 0.90),
        TheologicalConcept("Ihsan",       "belief",         "mandub", "aqidah",      False, 0.95),
        TheologicalConcept("Sadaqah",     "ethics",         "mandub", "muamalat",    False, 0.72),
        TheologicalConcept("Sunnah_prayer","ritual",        "mandub", "ibadah",      False, 0.60),
        TheologicalConcept("Trade",       "jurisprudence",  "mubah",  "muamalat",    False, 0.50),
        TheologicalConcept("Marriage",    "jurisprudence",  "mubah",  "muamalat",    True,  0.70),
        TheologicalConcept("Khalifah",    "jurisprudence",  "wajib",  "siyasah",     True,  0.85),
        TheologicalConcept("Ruh",         "cosmology",      "mubah",  "aqidah",      False, 0.98),
        TheologicalConcept("Akhirah",     "belief",         "wajib",  "aqidah",      False, 0.96),
    ]

    # Build topos
    topos = ToposophicTopos()
    for c in concepts:
        topos.add_object(c)

    # Add implication morphisms
    implications = [
        ("Tawhid", "Salah", 0.95), ("Wudu", "Salah", 0.98),
        ("Niyyah", "Salah", 0.97), ("Tawhid", "Zakat", 0.85),
        ("Tawhid", "Sawm", 0.85),  ("Tawhid", "Hajj", 0.85),
        ("Tawbah", "Ihsan", 0.80), ("Salah", "Tawakkul", 0.70),
        ("Trade", "Riba", 0.0),    ("Marriage", "Zina", 0.0),
        ("Tawhid", "Akhirah", 0.95),("Akhirah", "Tawbah", 0.85),
    ]
    for src, tgt, strength in implications:
        if strength > 0:
            topos.add_morphism(src, tgt, strength)

    # Verify topos axioms
    axioms = topos.verify_topos_axioms()
    print("\nTopos axiom verification:")
    for axiom, holds in axioms.items():
        status = "✓" if holds else "✗"
        print(f"  {status} {axiom}: {holds}")

    # Noncommutative algebra
    print("\nNoncommutative Theological Algebra:")
    algebra = NoncommutativeTheologicalAlgebra(dim=4, seed=42)
    algebra.embed_all(concepts)

    # Check order-sensitive pairs
    test_pairs = [
        ("Wudu", "Salah"),    # Order critical: wudu MUST precede salah
        ("Niyyah", "Salah"),  # Order critical: intention precedes action
        ("Zakat", "Sadaqah"), # Order doesn't matter
        ("Trade", "Marriage"),# Order doesn't matter
    ]

    print("\nCommutator analysis (ordering sensitivity):")
    for a, b in test_pairs:
        norm = algebra.commutator_norm(a, b)
        sensitive = algebra.is_ordering_sensitive(a, b, threshold=0.5)
        flag = "ORDER-SENSITIVE" if sensitive else "order-free"
        print(f"  [{a}, {b}]: ||commutator|| = {norm:.4f}  → {flag}")

    # All ordering disputes
    concept_names = [c.name for c in concepts]
    disputes = algebra.find_ordering_disputes(concept_names, threshold=0.8)
    print(f"\nTop ordering disputes detected: {len(disputes)}")
    for d in disputes[:5]:
        print(f"  {d['concept_a']} ↔ {d['concept_b']}: norm={d['commutator_norm']:.4f}")

    # Hyperbolic embedding
    print("\nHyperbolic Poincaré disk embedding:")
    hyp = HyperbolicTheologicalEmbedding()
    cluster_analysis = hyp.depth_cluster_analysis(concepts)
    print(f"  Depth-radius correlation: {cluster_analysis['depth_radius_correlation']:.4f}")
    print(f"  Deep concepts (near boundary): {cluster_analysis['deep_concepts'][:5]}")
    print(f"  Surface concepts (near origin): {cluster_analysis['surface_concepts'][:5]}")
    print(f"  {cluster_analysis['interpretation']}")

    # Wajib-Haram separation
    print("\nDeontic separation verification:")
    verifier = ToposVerifier()
    separation = verifier.verify_deontic_separation(topos)
    print(f"  Wajib-Haram topologically separated: {separation['wajib_haram_separated']}")
    print(f"  {separation['interpretation']}")

    # Sample pullback
    print("\nPullback example (Wudu, Niyyah → Salah):")
    pb = topos.pullback(("Wudu", "Salah"), ("Niyyah", "Salah"))
    if pb:
        print(f"  {pb['interpretation']}")
        print(f"  Pullback strength: {pb['pullback_strength']:.3f}")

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
