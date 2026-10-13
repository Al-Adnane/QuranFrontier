"""Test suite for toposophic_ontology module."""

import pytest

from research.science.aqidah.toposophic_ontology.toposophic_ontology import (
    TheologicalConcept, ToposophicTopos,
    NoncommutativeTheologicalAlgebra, HyperbolicTheologicalEmbedding,
    ToposVerifier
)


class TestToposophicOntology:
    """Test toposophic_ontology functionality."""

    def test_theological_concept_instantiates(self):
        concept = TheologicalConcept(
            name="Tawhid", category="belief", deontic_status="wajib",
            domain="aqidah", ordering_critical=False, depth_score=0.99
        )
        assert concept is not None
        assert concept.name == "Tawhid"

    def test_toposophic_topos_instantiates(self):
        topos = ToposophicTopos()
        assert topos is not None

    def test_topos_axioms_return_dict(self):
        topos = ToposophicTopos()
        c1 = TheologicalConcept("Tawhid", "belief", "wajib", "aqidah", False, 0.99)
        c2 = TheologicalConcept("Salah",  "ritual", "wajib", "ibadah", True,  0.85)
        c3 = TheologicalConcept("Wudu",   "ritual", "wajib", "ibadah", True,  0.70)
        for c in [c1, c2, c3]:
            topos.add_object(c)
        topos.add_morphism("Tawhid", "Salah", 0.95)
        topos.add_morphism("Wudu",   "Salah", 0.98)
        result = topos.verify_topos_axioms()
        assert isinstance(result, dict)
        assert len(result) > 0

    def test_identity_morphisms_hold(self):
        topos = ToposophicTopos()
        c = TheologicalConcept("Tawhid", "belief", "wajib", "aqidah", False, 0.99)
        topos.add_object(c)
        axioms = topos.verify_topos_axioms()
        assert axioms["identity_morphisms"] is True

    def test_noncommutative_algebra_commutator_norm_is_non_negative(self):
        algebra = NoncommutativeTheologicalAlgebra(dim=4, seed=42)
        c1 = TheologicalConcept("Wudu",   "ritual", "wajib", "ibadah", True, 0.70)
        c2 = TheologicalConcept("Salah",  "ritual", "wajib", "ibadah", True, 0.85)
        algebra.embed_all([c1, c2])
        norm = algebra.commutator_norm("Wudu", "Salah")
        assert norm >= 0.0

    def test_hyperbolic_embedding_depth_radius_correlation(self):
        hyp = HyperbolicTheologicalEmbedding()
        concepts = [
            TheologicalConcept("Ruh",    "cosmology", "mubah",  "aqidah", False, 0.98),
            TheologicalConcept("Trade",  "jurisp.",   "mubah",  "mualat", False, 0.50),
            TheologicalConcept("Tawhid", "belief",    "wajib",  "aqidah", False, 0.99),
            TheologicalConcept("Sawm",   "ritual",    "wajib",  "ibadah", False, 0.40),
        ]
        result = hyp.depth_cluster_analysis(concepts)
        assert isinstance(result, dict)
        assert "depth_radius_correlation" in result
        # Correlation is between -1 and 1
        assert -1.0 <= result["depth_radius_correlation"] <= 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
