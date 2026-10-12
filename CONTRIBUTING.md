# Contributing to QuranFrontier

## Overview
QuranFrontier is an academic research platform exploring mathematical and computational 
frameworks for Quranic and Islamic knowledge representation.

## Contribution Guidelines

### Code Contributions
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Add tests for new functionality
4. Ensure all tests pass: `python3 -m pytest tests/`
5. Submit a pull request

### Science Module Contributions
New science modules must include:
- Explicit tier classification (`⚠️ TIER 1/2/3` in docstring)
- Registration in `infra/integrity/module_registry.py`
- `@speculative` or `@research_only` decorator
- Tests in `tests/`

### Theological Accuracy
All Islamic concepts must be:
- Verified against classical scholarly sources
- Reviewed through the Ansari API (ansari.chat) for theological accuracy
- Clearly labeled as research/academic, not religious guidance

### Code Standards
- Python 3.11+
- Type hints required for public APIs
- Tests required for all new functionality
- No hallucinated DOIs or citations

## Areas for Contribution
- Adding new science modules (with proper disclaimers)
- Expanding the knowledge graph
- Improving tafsir integration
- Building the REST/GraphQL API
- Adding classical scholar citations to the database

## Community
This project welcomes contributions from:
- Islamic scholars reviewing theological accuracy
- Mathematicians verifying mathematical claims
- Computer scientists building the infrastructure
- Translators for multilingual support

For questions, open a GitHub issue.
