"""Test suite for causal_abrogation_mechanics module."""

import pytest

from research.science.quran.causal_abrogation_mechanics.causal_abrogation_mechanics import (
    Verse, AbrogationRecord, NaskhDAG, CausalAbrogationEngine
)


class TestCausalAbrogationMechanics:
    """Test causal_abrogation_mechanics functionality."""

    def test_verse_instantiates(self):
        verse = Verse(
            id="2:180",
            topic="inheritance",
            ruling="bequest_to_relatives",
            deontic_status="wajib",
            period="madani",
            revelation_order=14,
        )
        assert verse is not None
        assert verse.id == "2:180"

    def test_naskh_dag_instantiates(self):
        dag = NaskhDAG()
        assert dag is not None

    def test_naskh_dag_add_and_retrieve_verse(self):
        dag = NaskhDAG()
        verse = Verse("2:180", "inheritance", "bequest", "wajib", "madani", 14)
        dag.add_verse(verse)
        assert "2:180" in dag.verses

    def test_naskh_dag_descendants(self):
        dag = NaskhDAG()
        v1 = Verse("2:180", "inheritance", "bequest",    "wajib", "madani", 14)
        v2 = Verse("4:11",  "inheritance", "fixed_share","wajib", "madani", 92)
        dag.add_verse(v1)
        dag.add_verse(v2)
        # v2 is a later revelation that abrogates v1
        rec = AbrogationRecord(
            abrogating_verse="4:11",
            abrogated_verse="2:180",
            scholarly_certainty=0.8,
            rationale="later verse specifies shares",
        )
        dag.add_abrogation(rec)
        descendants = dag.get_descendants("4:11")
        assert "2:180" in descendants

    def test_causal_abrogation_engine_observational_distribution(self):
        dag = NaskhDAG()
        v1 = Verse("2:180", "inheritance", "bequest",    "wajib", "madani", 14)
        v2 = Verse("4:11",  "inheritance", "fixed_share","wajib", "madani", 92)
        dag.add_verse(v1)
        dag.add_verse(v2)
        rec = AbrogationRecord("4:11", "2:180", 0.8, "later verse")
        dag.add_abrogation(rec)
        engine = CausalAbrogationEngine(dag)
        dist = engine.observational_distribution()
        assert isinstance(dist, dict)
        assert len(dist) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
