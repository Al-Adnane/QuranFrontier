#!/usr/bin/env python3
"""
The one and only spec factory for the PA-xx provisional family.

Lives in its own module so that `_builder.py` (tranche A) and `_specs_b.py`
(tranche B) can both import it without a circular import.
"""
from __future__ import annotations


def spec(
    num: str,
    slug: str,
    title: str,
    tagline: str,
    field: str,
    background: list,
    summary: list,
    figures: list,
    sections: list,
    claims: list,
    abstract: str,
    embodiments: list | None = None,
    advantages: list | None = None,
) -> dict:
    return dict(
        num=num, slug=slug, title=title, tagline=tagline, field=field,
        background=background, summary=summary, figures=figures,
        sections=sections, claims=claims, abstract=abstract,
        embodiments=embodiments or [], advantages=advantages or [],
    )


# Common paragraph fragments reused across families.
P = "\\pnum "
