"""
Pytest configuration and shared fixtures for algorithm tests.
"""

import json
import os
import sys
import tempfile
import pytest

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))


@pytest.fixture
def sample_verses():
    """Sample Quranic verses for testing."""
    return {
        "verses": [
            {"verse_key": "1:1", "arabic_text": "بِسْمِ اللَّهِ", "translation": "In the name of Allah"},
            {"verse_key": "1:2", "arabic_text": "الْحَمْدُ لِلَّهِ", "translation": "Praise be to Allah"},
            {"verse_key": "1:5", "arabic_text": "إِيَّاكَ نَعْبُدُ", "translation": "You alone we worship"},
            {"verse_key": "2:1", "arabic_text": "الم", "translation": "Alif Lam Meem"},
            {"verse_key": "2:5", "arabic_text": "أُولَٰئِكَ", "translation": "Those are"},
            {"verse_key": "2:20", "arabic_text": "صُمٌّ بُكْمٌ", "translation": "Deaf, dumb"},
            {"verse_key": "3:1", "arabic_text": "الم", "translation": "Alif Lam Meem"},
            {"verse_key": "3:10", "arabic_text": "إِنَّ الَّذِينَ", "translation": "Indeed those"},
        ]
    }


@pytest.fixture
def sample_concepts():
    """Sample concept mappings for testing."""
    return {
        "mappings": {
            "1:1": [{"concept_id": "concept_alpha", "confidence": 0.9, "tier": 1}],
            "1:2": [
                {"concept_id": "concept_alpha", "confidence": 0.8, "tier": 1},
                {"concept_id": "concept_beta", "confidence": 0.7, "tier": 2},
            ],
            "1:5": [{"concept_id": "concept_beta", "confidence": 0.85, "tier": 1}],
            "2:1": [{"concept_id": "concept_alpha", "confidence": 0.75, "tier": 1}],
            "2:5": [{"concept_id": "concept_gamma", "confidence": 0.95, "tier": 1}],
            "2:20": [{"concept_id": "concept_delta", "confidence": 0.88, "tier": 2}],
            "3:1": [{"concept_id": "concept_alpha", "confidence": 0.7, "tier": 1}],
            "3:10": [{"concept_id": "concept_beta", "confidence": 0.82, "tier": 1}],
        }
    }


@pytest.fixture
def temp_corpus_file(sample_verses):
    """Create temporary corpus file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(sample_verses, f)
        temp_path = f.name
    yield temp_path
    os.unlink(temp_path)


@pytest.fixture
def temp_concepts_file(sample_concepts):
    """Create temporary concepts file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(sample_concepts, f)
        temp_path = f.name
    yield temp_path
    os.unlink(temp_path)


@pytest.fixture
def sample_embeddings():
    """Sample embeddings for testing."""
    import numpy as np
    np.random.seed(42)
    
    return {
        "verse_embeddings": {
            "1:1": np.random.rand(768).tolist(),
            "1:2": np.random.rand(768).tolist(),
            "2:1": np.random.rand(768).tolist(),
        },
        "concept_embeddings": {
            "mercy": np.random.rand(768).tolist(),
            "justice": np.random.rand(768).tolist(),
            "wisdom": np.random.rand(768).tolist(),
        }
    }


@pytest.fixture
def temp_embeddings_file(sample_embeddings):
    """Create temporary embeddings file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(sample_embeddings, f)
        temp_path = f.name
    yield temp_path
    os.unlink(temp_path)


@pytest.fixture
def sample_narrative():
    """Sample narrative structure for testing."""
    return {
        "story_id": "story_musa",
        "verses": ["20:9-98", "26:10-68", "27:7-14", "28:3-46"],
        "characters": ["Musa", "Harun", "Firawn", "Allah"],
        "events": [
            {"verse": "20:9", "event": "Call to prophethood", "location": "Mount Tur"},
            {"verse": "20:17", "event": "Miracle of staff", "location": "Mount Tur"},
            {"verse": "20:24", "event": "Mission to Firawn", "location": "Egypt"},
        ],
        "themes": ["prophethood", "miracles", "oppression", "deliverance"]
    }


@pytest.fixture
def sample_morphology():
    """Sample morphological data for testing."""
    return {
        "words": [
            {
                "word": "بِسْمِ",
                "root": "س م و",
                "pattern": "فِعْل",
                "pos": "NOUN",
                "morphology": {
                    "number": "singular",
                    "gender": "masculine",
                    "case": "genitive"
                }
            },
            {
                "word": "اللَّهِ",
                "root": "ا ل ه",
                "pattern": "فَعَل",
                "pos": "PROPN",
                "morphology": {
                    "number": "singular",
                    "gender": "masculine",
                    "case": "genitive",
                    "definiteness": "definite"
                }
            }
        ]
    }


@pytest.fixture
def sample_deontic():
    """Sample deontic logic data for testing."""
    return {
        "rulings": [
            {"verse": "2:183", "action": "fasting", "deontic_status": "obligatory", "madhab": "all"},
            {"verse": "2:185", "action": "breaking_fast_illness", "deontic_status": "permitted", "madhab": "all"},
            {"verse": "4:3", "action": "polygamy", "deontic_status": "permitted", "conditions": ["justice"]},
            {"verse": "5:3", "action": "pork_consumption", "deontic_status": "forbidden", "madhab": "all"},
        ]
    }
