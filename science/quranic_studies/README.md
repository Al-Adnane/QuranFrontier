# Quranic Studies

Analysis algorithms and models extracted from `quran/corpus_extraction/` for science integration and cross-domain research.

## Overview

This module contains specialized algorithms and models for analyzing Quranic text, concepts, and jurisprudential perspectives. The modules support linguistic analysis, concept mapping, and source attribution for academic research.

## Algorithms

Extraction and analysis modules for Quranic text processing:

- **metaphor_extraction.py** - Extract and analyze metaphorical expressions from Quranic verses
- **morphological_analyzer.py** - Analyze Arabic morphological patterns and structures
- **jurisprudence_analyzer.py** - Extract Islamic legal rulings (ahkam) and jurisprudential perspectives
- **madhab_lookup.py** - Comparative jurisprudence lookup across Islamic schools of thought

## Models

Concept mapping and source management:

- **verse_concept_mapper.py** - Map verses to semantic concepts and domains
- **concept_sources.py** - Track and manage source attribution for extracted concepts

## Testing

All modules include comprehensive test suites. Run tests with:

```bash
pytest science/quranic_studies/algorithms/tests/ -v
pytest science/quranic_studies/models/tests/ -v
```

## Module Structure

```
science/quranic_studies/
├── __init__.py
├── README.md
├── algorithms/
│   ├── __init__.py
│   ├── metaphor_extraction.py
│   ├── morphological_analyzer.py
│   ├── jurisprudence_analyzer.py
│   ├── madhab_lookup.py
│   └── tests/
│       ├── __init__.py
│       ├── test_metaphor_extraction.py
│       ├── test_morphological_analyzer.py
│       ├── test_jurisprudence_analyzer.py
│       └── test_madhab_lookup.py
└── models/
    ├── __init__.py
    ├── verse_concept_mapper.py
    ├── concept_sources.py
    └── tests/
        └── __init__.py
```

## Integration

These modules are extracted from the Quran Frontier project's corpus extraction layer and are designed for integration with the broader science research frameworks in Phase 3 wiring.

## Dependencies

See parent project requirements for dependencies on:
- NLP libraries for Arabic text processing
- Ontology management systems
- Source validation frameworks
