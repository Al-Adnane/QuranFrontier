#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn surah frameworks into isnād-typed claims and seal them with the arbiter.

Every number a framework publishes becomes a :class:`~math_framework.quran.isnad.Claim`
whose tier decides what provenance it must carry:

* L6 Abjad is declared **AUXILIARY** — a fixed lookup table, not revelation.
* L1-L5, L7 statistics are **DERIVED** — deterministic functions of the text,
  so they record ``computed_by`` + ``code_hash`` + ``corpus_hash``.
* Revelation place/order/type from the corpus metadata are **TRANSMITTED**,
  carrying an isnād to the source edition.

The whole batch is then run through :class:`Muhakam`; anything failing a uṣūl
rule is quarantined rather than silently shipped.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Tuple

from .framework import SurahFramework
from .isnad import Claim, Link, Tier, computed_claim, corpus_hash_of, transmitted_claim
from .muhakam import Muhakam

ROOT = Path(__file__).resolve().parents[3]
CORPUS_JSON = ROOT / "corpus" / "normalized_quran_searchable.json"

CODE_HASH = "sha256:" + hashlib.sha256(
    (Path(__file__).read_bytes() + (ROOT / "research" / "math_framework" / "quran" / "framework.py").read_bytes())
).hexdigest()


def _corpus_hash() -> str:
    return corpus_hash_of(CORPUS_JSON.read_bytes())


def _metadata_isnad() -> List[Link]:
    return [
        Link(work="Quran Corpus", author="King Fahd Complex / Quran.com API",
             book="Uthmani Script", note="corpus/chapters.json"),
    ]


def surah_claims(fw: SurahFramework, *, corpus_hash: str) -> List[Claim]:
    """Materialise the publishable claims of one surah framework."""
    subj = f"surah:{fw.surah}"
    derived = [
        ("word_total", fw.measure.word_total),
        ("letter_total", fw.measure.letter_total),
        ("word_entropy_nats", fw.measure.word_entropy_nats),
        ("letter_entropy_nats", fw.measure.letter_entropy_nats),
        ("type_count", fw.vocabulary.type_count),
        ("zipf_exponent", fw.vocabulary.zipf_exponent),
        ("letter_entropy_normalized", fw.letters.entropy_normalized),
        ("cv_burstiness", fw.sequence.cv),
        ("spectral_radius", fw.graph.spectral_radius),
        ("ayah_share", fw.position.ayah_share),
    ]
    auxiliary = [
        ("text_abjad", fw.abjad.text_abjad),
        ("name_abjad", fw.abjad.name_abjad),
        ("abjad_per_ayah", fw.abjad.abjad_per_ayah),
    ]
    transmitted = [
        ("revelation_place", fw.revelation_place),
        ("revelation_order", fw.revelation_order),
        ("surah_type", fw.surah_type),
        ("revelation_class", fw.revelation_class),
    ]

    claims: List[Claim] = [
        computed_claim(
            Tier.DERIVED, subj, k, v,
            computed_by="research.math_framework.quran.framework",
            code_hash=CODE_HASH, corpus_hash=corpus_hash,
            rule_set="L1-L5,L7 descriptive statistics",
        )
        for k, v in derived
    ]
    claims += [
        computed_claim(
            Tier.AUXILIARY, subj, k, v,
            computed_by="research.math_framework.quran.alphabet.abjad_value",
            code_hash=CODE_HASH, corpus_hash=corpus_hash,
            rule_set="L6 abjad lookup (MODEL)",
        )
        for k, v in auxiliary
    ]
    claims += [
        transmitted_claim(subj, k, v, _metadata_isnad(), "mashhur")
        for k, v in transmitted
    ]
    return claims


def seal_frameworks(frameworks: Dict[int, SurahFramework]) -> Tuple[Muhakam, Dict]:
    """Run every surah's claims through the arbiter; return it plus a report."""
    corpus_hash = _corpus_hash()
    arbiter = Muhakam(strict=True)
    all_claims: List[Claim] = []
    for s in sorted(frameworks):
        all_claims.extend(surah_claims(frameworks[s], corpus_hash=corpus_hash))
    arbiter.seal(all_claims)
    report = arbiter.report()
    report["code_hash"] = CODE_HASH
    report["corpus_hash"] = corpus_hash
    report["total_claims"] = len(all_claims)
    report["guardrail"] = "Level 1 ≻ Level 2 ≻ Level 3 ≫ Level 4-20"
    return arbiter, report


__all__ = ["surah_claims", "seal_frameworks", "CODE_HASH"]
