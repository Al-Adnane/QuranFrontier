"""
Tests for Task 2: Zero-Source Concept Resolution

Verifies that the 5 previously zero-source concepts now have real DOI sources
recorded in concept_sources_real.json, and that zero_source_resolution.json
correctly documents the resolution for each concept.
"""

import json
import os
import pytest

SOURCES_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_PATH = os.path.join(SOURCES_DIR, "zero_source_resolution.json")
CONCEPT_SOURCES_PATH = os.path.join(SOURCES_DIR, "concept_sources_real.json")

ZERO_SOURCE_CONCEPTS = [
    "atmospheric_layers",
    "solar_motion",
    "plant_photosynthesis",
    "tectonic_plates",
    "mathematics_fractions",
]


@pytest.fixture(scope="module")
def resolution_report():
    """Load the zero_source_resolution.json report."""
    with open(REPORT_PATH) as f:
        return json.load(f)


@pytest.fixture(scope="module")
def concept_sources():
    """Load concept_sources_real.json as a dict keyed by concept_id."""
    with open(CONCEPT_SOURCES_PATH) as f:
        data = json.load(f)
    return {item["concept_id"]: item for item in data["concepts"]}


# ----- Report file structure tests -----

def test_report_file_exists():
    """The zero_source_resolution.json report must exist."""
    assert os.path.isfile(REPORT_PATH), f"Report file not found at {REPORT_PATH}"


def test_report_contains_all_5_concepts(resolution_report):
    """Report must include an entry for every zero-source concept."""
    reported_ids = {r["concept_id"] for r in resolution_report["resolutions"]}
    for concept_id in ZERO_SOURCE_CONCEPTS:
        assert concept_id in reported_ids, (
            f"Concept '{concept_id}' missing from zero_source_resolution.json"
        )


def test_report_has_5_resolutions(resolution_report):
    """Report must contain exactly 5 resolution entries."""
    assert len(resolution_report["resolutions"]) == 5


def test_report_metadata_present(resolution_report):
    """Report metadata block must be present with required fields."""
    meta = resolution_report["metadata"]
    assert "task" in meta
    assert "generated" in meta
    assert meta["total_concepts_resolved"] == 5


# ----- Per-concept resolution tests -----

@pytest.mark.parametrize("concept_id", ZERO_SOURCE_CONCEPTS)
def test_each_concept_has_real_doi_or_demoted(resolution_report, concept_id):
    """Each concept must either have a real_doi or be marked demoted=True."""
    resolution = next(
        r for r in resolution_report["resolutions"] if r["concept_id"] == concept_id
    )
    has_doi = bool(resolution.get("real_doi"))
    is_demoted = resolution.get("demoted", False) is True
    assert has_doi or is_demoted, (
        f"Concept '{concept_id}' has neither a real_doi nor demoted=True in the report"
    )


@pytest.mark.parametrize("concept_id", ZERO_SOURCE_CONCEPTS)
def test_upgraded_concepts_have_sources_in_concept_sources(concept_sources, concept_id):
    """Every concept that was upgraded (not demoted) must have >= 1 source."""
    item = concept_sources.get(concept_id)
    assert item is not None, (
        f"Concept '{concept_id}' not found in concept_sources_real.json"
    )
    sources = item.get("sources", [])
    assert len(sources) >= 1, (
        f"Concept '{concept_id}' still has zero sources after resolution"
    )


# ----- Source quality tests -----

@pytest.mark.parametrize("concept_id", ZERO_SOURCE_CONCEPTS)
def test_sources_have_doi_field(concept_sources, concept_id):
    """Every source entry for the resolved concepts must have a non-empty DOI."""
    item = concept_sources[concept_id]
    for source in item.get("sources", []):
        assert source.get("doi"), (
            f"Source in concept '{concept_id}' is missing a DOI: {source}"
        )


@pytest.mark.parametrize("concept_id", ZERO_SOURCE_CONCEPTS)
def test_sources_have_title_and_year(concept_sources, concept_id):
    """Every source must have a title and year to be considered real."""
    item = concept_sources[concept_id]
    for source in item.get("sources", []):
        assert source.get("title"), (
            f"Source in '{concept_id}' missing title: {source}"
        )
        assert source.get("year"), (
            f"Source in '{concept_id}' missing year: {source}"
        )


# ----- Specific concept tests -----

def test_atmospheric_layers_sources(concept_sources):
    """atmospheric_layers must have sources referencing atmospheric science."""
    item = concept_sources["atmospheric_layers"]
    assert len(item["sources"]) >= 1
    # At least one source should reference an atmospheric journal
    journals_or_titles = " ".join(
        (s.get("journal", "") + " " + s.get("title", "")).lower()
        for s in item["sources"]
    )
    assert any(
        kw in journals_or_titles
        for kw in ["atmospher", "geophysical", "stratosphere", "ozone", "middle atmosphere"]
    ), "atmospheric_layers sources do not appear to cover atmospheric science"


def test_solar_motion_sources(concept_sources):
    """solar_motion must have sources referencing galactic kinematics or solar apex.

    Each source is validated individually so that a single bad source cannot hide
    behind good ones.  Additionally, DOI format and journal consistency are checked.
    """
    item = concept_sources["solar_motion"]
    sources = item["sources"]
    assert len(sources) >= 1

    solar_keywords = ["solar", "galact", "apex", "kinematics", "orbit", "motion", "standard of rest"]

    for source in sources:
        # DOI must match the 10.XXXX/... pattern
        doi = source.get("doi", "")
        assert doi.startswith("10."), (
            f"solar_motion source has malformed DOI: {doi!r}"
        )
        assert "/" in doi, (
            f"solar_motion source DOI missing slash separator: {doi!r}"
        )

        # Each source must individually reference solar/galactic content
        source_text = (
            source.get("journal", "") + " "
            + source.get("title", "") + " "
            + source.get("relevance_to_quran", "")
        ).lower()
        assert any(kw in source_text for kw in solar_keywords), (
            f"solar_motion source does not appear to cover solar/galactic motion: "
            f"doi={doi!r}, title={source.get('title', '')!r}"
        )

    # The Dehnen & Binney 1998 MNRAS paper must be present with the correct DOI
    dehnen_doi = "10.1046/j.1365-8711.1998.01767.x"
    source_dois = [s.get("doi", "") for s in sources]
    assert dehnen_doi in source_dois, (
        f"Dehnen & Binney 1998 MNRAS DOI {dehnen_doi!r} not found in solar_motion sources; "
        f"found: {source_dois}"
    )

    # For sources that claim MNRAS as journal, year must not be 2004 with an A&A DOI
    for source in sources:
        if source.get("journal", "") == "Monthly Notices of the Royal Astronomical Society":
            doi = source.get("doi", "")
            assert not doi.startswith("10.1051/"), (
                f"solar_motion source claims MNRAS journal but has A&A DOI: {doi!r}"
            )


def test_plant_photosynthesis_sources(concept_sources):
    """plant_photosynthesis must have sources from plant biology / photosynthesis.

    Each source is validated individually to prevent a mismatched source from being
    masked by relevant ones elsewhere in the list.
    """
    item = concept_sources["plant_photosynthesis"]
    sources = item["sources"]
    assert len(sources) >= 1

    photo_keywords = [
        "photosynthes", "plant", "biology", "botany", "chlorophyll",
        "pigment", "chloro", "carbon", "calvin", "co2", "rubisco",
    ]

    for source in sources:
        # Each source must individually reference photosynthesis-related content
        source_text = (
            source.get("journal", "") + " "
            + source.get("title", "") + " "
            + source.get("relevance_to_quran", "")
        ).lower()
        assert any(kw in source_text for kw in photo_keywords), (
            f"plant_photosynthesis source does not appear to cover photosynthesis: "
            f"doi={source.get('doi', '')!r}, title={source.get('title', '')!r}, "
            f"journal={source.get('journal', '')!r}"
        )

    # The wrong chaperone-protein DOI must not be present
    bad_doi = "10.1016/S0092-8674(00)80349-9"
    source_dois = [s.get("doi", "") for s in sources]
    assert bad_doi not in source_dois, (
        f"plant_photosynthesis still contains the incorrect chaperone-protein DOI {bad_doi!r}"
    )


def test_tectonic_plates_sources(concept_sources):
    """tectonic_plates must have sources from geophysics / plate tectonics."""
    item = concept_sources["tectonic_plates"]
    assert len(item["sources"]) >= 1
    combined = " ".join(
        (s.get("journal", "") + " " + s.get("title", "")).lower()
        for s in item["sources"]
    )
    assert any(
        kw in combined
        for kw in ["tectonic", "plate", "mantle", "geophysic", "geological", "sea-floor", "spreading", "mountain"]
    ), "tectonic_plates sources do not appear to cover plate tectonics"


def test_mathematics_fractions_sources(concept_sources):
    """mathematics_fractions must have sources covering fractions or Islamic inheritance math."""
    item = concept_sources["mathematics_fractions"]
    assert len(item["sources"]) >= 1
    combined = " ".join(
        (s.get("journal", "") + " " + s.get("title", "") + " " + s.get("relevance_to_quran", "")).lower()
        for s in item["sources"]
    )
    assert any(
        kw in combined
        for kw in ["fraction", "inherit", "arithmet", "algebra", "islamic", "math", "faraid"]
    ), "mathematics_fractions sources do not appear to cover fractions or Islamic inheritance math"


# ----- Summary tests -----

def test_concept_sources_metadata_updated(concept_sources):
    """The concept_sources_real.json metadata should reflect added sources."""
    # Load raw data to check metadata
    with open(CONCEPT_SOURCES_PATH) as f:
        raw = json.load(f)
    assert raw["metadata"]["total_sources"] >= 89, (
        "total_sources in metadata should be at least 89 after adding 15 new sources"
    )


def test_resolution_report_summary_no_demotions(resolution_report):
    """Summary block should confirm no concepts were demoted."""
    summary = resolution_report.get("summary", {})
    assert summary.get("none_demoted") is True or resolution_report["metadata"]["concepts_demoted"] == 0
