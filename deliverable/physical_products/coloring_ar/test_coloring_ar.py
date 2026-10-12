#!/usr/bin/env python3
"""Regression tests for the AR coloring book pipeline."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_pages import CATALOGUE, load_verified_verses, verify_catalogue, build_page  # noqa: E402


def test_every_verse_citation_matches_the_corpus():
    catalogue = json.load(open(CATALOGUE, encoding="utf-8"))
    verified = load_verified_verses()
    errors = verify_catalogue(catalogue, verified)
    assert not errors, f"{len(errors)} verse citation mismatch(es): {errors}"


def test_no_human_figures_flag_present_on_every_page():
    catalogue = json.load(open(CATALOGUE, encoding="utf-8"))
    for p in catalogue["parables"]:
        page = build_page(p)
        assert page["print_page"]["no_human_figures"] is True


def test_every_page_has_narration_and_quiz():
    catalogue = json.load(open(CATALOGUE, encoding="utf-8"))
    for p in catalogue["parables"]:
        page = build_page(p)
        assert page["app_content"]["narration_script"]
        assert page["app_content"]["quiz_question"]
        assert page["app_content"]["quiz_answer"]


def test_minimum_launch_set_size():
    catalogue = json.load(open(CATALOGUE, encoding="utf-8"))
    assert len(catalogue["parables"]) >= 6, "Launch set should have at least 6 pages"


if __name__ == "__main__":
    test_every_verse_citation_matches_the_corpus()
    test_no_human_figures_flag_present_on_every_page()
    test_every_page_has_narration_and_quiz()
    test_minimum_launch_set_size()
    print("All coloring_ar tests passed.")
