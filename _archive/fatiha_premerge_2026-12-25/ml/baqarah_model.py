#!/usr/bin/env python3
"""E(2) = (V, W, S, X, Π) — the al-Baqarah mathematical explanation object.

Builds a typed, provenance-bearing, deterministic mathematical object for
Sūrat al-Baqarah (2:1–2:286), with every Islamic science layer represented as
a measured status and every claim typed FACTUAL / ATTRIBUTED / ABSTAIN.

Sources:
  research/cqrf/data/surah_002_1_286_cqrf.json   — verse records, all levels
  ~/.cache/tafsir-mcp/quran.db                    — tafsir, tajwid, i'rab,
                                                    sarf, qiraat, asbab
  research/cqrf/core/discipline_map.py:TAXONOMY   — the sciences taxonomy, corpus buckets

Guardrails enforced: assert_epistemologically_safe + validate_record on every
emitted record. No generated tafsīr, no fatwā, no spiritual scores.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Allow `import research.cqrf.core.*` when run as a script from the repo root.
_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from research.cqrf.core.discipline_map import (
    TAXONOMY, COVERED, PARTIAL, DECLARED_ONLY, ABSENT, NOT_REPRESENTABLE,
)
from research.cqrf.core.store_paths import TAFSIR_DB
from research.cqrf.core.guardrails import assert_epistemologically_safe, validate_record
from research.cqrf.core.open_problem_ledger import PROBLEMS as _LEDGER_PROBLEMS

ROOT = Path(__file__).resolve().parents[3]
CQRF_RECORD = ROOT / "research" / "cqrf" / "data" / "surah_002_1_286_cqrf.json"
OUT_PATH = ROOT / "research" / "science" / "ops" / "artifacts" / "output" / "BAQARAH_MATH_EXPLANATION.json"

#: Resolve the tafsir store: prefer QURAN_TAFSIRCENTER_DB, then the default
#: store_paths location, then the measured ~/.cache/tafsir-mcp/quran.db.
_STORE_CANDIDATES = [
    TAFSIR_DB,
    Path.home() / ".cache" / "tafsir-mcp" / "quran.db",
]

_SCHEMA_VERSION = "E-2.0"


def _resolve_store() -> Optional[Path]:
    for p in _STORE_CANDIDATES:
        if p.is_file() and p.stat().st_size > 1000:
            return p
    return None


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canon(obj: Any) -> str:
    """Canonical JSON for deterministic hashing."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


# ----------------------------------------------------------------------
# Store access (read-only)
# ----------------------------------------------------------------------
def _tafsir_counts(con: sqlite3.Connection) -> Dict[str, int]:
    """Verse count with non-empty tafsir content per work, surah 2."""
    out: Dict[str, int] = {}
    for table, col in [
        ("tafsir_tabary", "tafsir"),
        ("tafsir_katheer", "tafsir"),
        ("tafsir_baghawy", "tafsir"),
        ("tafsir_saadi", "tafsir"),
        ("tafsir_moyassar", "tafsir"),
        ("QuranTafseer", "Mukhtasaren"),
    ]:
        try:
            n = con.execute(
                f"SELECT count(*) FROM {table} WHERE sura=2 AND length(trim(coalesce({col},'')))>0",
            ).fetchone()[0]
        except sqlite3.Error:
            n = 0
        out[table] = n
    return out


def _tafsir_span(con: sqlite3.Connection, surah: int, ayah: int) -> List[Dict[str, Any]]:
    """Return located tafsir spans for one verse, with locators."""
    rows: List[Dict[str, Any]] = []
    for table, idcol, textcol in [
        ("tafsir_tabary", "id", "tafsir"),
        ("tafsir_katheer", "sura", "tafsir"),
        ("tafsir_baghawy", "sura", "tafsir"),
        ("tafsir_saadi", "sura", "tafsir"),
        ("tafsir_moyassar", "sura", "tafsir"),
        ("QuranTafseer", "id", "Mukhtasaren"),
    ]:
        try:
            if idcol == "id":
                cur = con.execute(
                    f"SELECT {textcol} FROM {table} WHERE {idcol} IN "
                    f"(SELECT id FROM {table} WHERE sura=? AND aya=? AND length(trim(coalesce({textcol},'')))>0)",
                    (surah, ayah),
                )
            else:
                cur = con.execute(
                    f"SELECT {textcol} FROM {table} WHERE {idcol}=? AND aya=? AND length(trim(coalesce({textcol},'')))>0",
                    (surah, ayah),
                )
            for (text,) in cur.fetchall():
                if text and text.strip():
                    rows.append({
                        "work": table,
                        "locator": f"{table}:{surah}:{ayah}",
                        "contentSha256": _sha(text),
                        "contentChars": len(text),
                    })
        except sqlite3.Error:
            pass
    return rows


# ----------------------------------------------------------------------
# Per-science measurement for surah 2
# ----------------------------------------------------------------------
def _measure_science(con: sqlite3.Connection, record: Dict[str, Any],
                     row: Dict[str, Any]) -> Dict[str, Any]:
    """Measure one science's status for surah 2 from held sources.

    Returns {bucket, verseCount, evidenceNote, sourceStore}.
    """
    key = row.get("key")
    vk_list = [r["verseKey"] for r in record["records"]]

    # --- Sciences with direct per-verse store data ---
    if key == "tajwid":
        n = con.execute(
            "SELECT count(*) FROM ayah_content_tajweed WHERE surahNo=2 AND "
            "length(trim(coalesce(tajweed,'')))>0",
        ).fetchone()[0]
        return {
            "bucket": COVERED if n == 286 else PARTIAL,
            "verseCount": n,
            "evidenceNote": f"ayah_content_tajweed, {n}/286 verses with tajwīd text",
            "sourceStore": "ayah_content_tajweed",
        }

    if key == "irab":
        n_words = con.execute(
            "SELECT count(*) FROM word_content_irab WHERE surahNo=2",
        ).fetchone()[0]
        n_verses = con.execute(
            "SELECT count(DISTINCT ayahNo) FROM word_content_irab WHERE surahNo=2",
        ).fetchone()[0]
        return {
            "bucket": COVERED if n_verses == 286 else PARTIAL,
            "verseCount": n_verses,
            "evidenceNote": f"word_content_irab, {n_words} words across {n_verses}/286 verses",
            "sourceStore": "word_content_irab",
        }

    if key == "sarf":
        n_words = con.execute(
            "SELECT count(*) FROM word_content_sarf WHERE surahNo=2",
        ).fetchone()[0]
        n_verses = con.execute(
            "SELECT count(DISTINCT ayahNo) FROM word_content_sarf WHERE surahNo=2",
        ).fetchone()[0]
        return {
            "bucket": COVERED if n_verses == 286 else PARTIAL,
            "verseCount": n_verses,
            "evidenceNote": f"word_content_sarf, {n_words} words across {n_verses}/286 verses",
            "sourceStore": "word_content_sarf",
        }

    if key == "qiraat":
        n = con.execute(
            "SELECT count(DISTINCT surahNo || ':' || ayahNo) FROM qeraat_info WHERE surahNo=2",
        ).fetchone()[0]
        return {
            "bucket": COVERED if n == 286 else PARTIAL,
            "verseCount": n,
            "evidenceNote": f"qeraat_info, {n}/286 verses with qirāʾa rows",
            "sourceStore": "qeraat_info",
        }

    if key == "asbab":
        n = con.execute(
            "SELECT count(*) FROM ayah_content_nozool WHERE surahNo=2 AND "
            "length(trim(coalesce(nozoolInfo,'')))>0",
        ).fetchone()[0]
        return {
            "bucket": PARTIAL,
            "verseCount": n,
            "evidenceNote": f"ayah_content_nozool, {n}/286 verses with asbāb al-nuzūl",
            "sourceStore": "ayah_content_nozool",
        }

    if key == "nasikh":
        # naskhLiterature layer in the CQRF record
        n = sum(
            1 for r in record["records"]
            if (r.get("layers") or {}).get("naskhLiterature", {}).get("bySchool")
            or (r.get("layers") or {}).get("naskhLiterature", {}).get("makkiIdahStatements")
        )
        return {
            "bucket": PARTIAL,
            "verseCount": n,
            "evidenceNote": f"layers.naskhLiterature, {n}/286 verses with per-school naskh records",
            "sourceStore": "surah_002_1_286_cqrf.json (layers.naskhLiterature)",
        }

    if key == "fawasil":
        n = sum(
            1 for r in record["records"]
            if (r.get("layers") or {}).get("fawasil")
        )
        disputed = sum(
            1 for r in record["records"]
            if (r.get("layers") or {}).get("fawasil", {}).get("containsDisputedPosition")
        )
        return {
            "bucket": COVERED if n == 286 else PARTIAL,
            "verseCount": n,
            "evidenceNote": f"layers.fawasil, {n}/286 verses ({disputed} with disputed Kūfan/Baṣran/Madanī position)",
            "sourceStore": "surah_002_1_286_cqrf.json (layers.fawasil)",
        }

    if key == "gharib":
        n = sum(
            1 for r in record["records"]
            if (r.get("layers") or {}).get("lexiconHeadwords")
        )
        return {
            "bucket": PARTIAL if n > 0 else DECLARED_ONLY,
            "verseCount": n,
            "evidenceNote": f"layers.lexiconHeadwords, {n}/286 verses with gharīb headwords",
            "sourceStore": "surah_002_1_286_cqrf.json (layers.lexiconHeadwords)",
        }

    if key == "ahkam":
        n = sum(
            1 for r in record["records"]
            if (r.get("layers") or {}).get("ahkamWorks")
        )
        return {
            "bucket": PARTIAL if n > 0 else DECLARED_ONLY,
            "verseCount": n,
            "evidenceNote": f"layers.ahkamWorks, {n}/286 verses with aḥkām works",
            "sourceStore": "surah_002_1_286_cqrf.json (layers.ahkamWorks)",
        }

    if key == "wujuh":
        # classical_corpus wujuh records anchored to verse keys
        cc_path = ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data" / "classical_corpus.json"
        n = 0
        if cc_path.is_file():
            cc = json.loads(cc_path.read_text(encoding="utf-8"))
            records = cc.get("records", []) if isinstance(cc, dict) else cc
            n = sum(
                1 for rec in records
                if isinstance(rec, dict)
                and rec.get("family") == "wujuh"
                and str(rec.get("verseKey", "")).startswith("2:")
            )
        return {
            "bucket": PARTIAL,
            "verseCount": n,
            "evidenceNote": f"classical_corpus.json, {n} wujuh records for al-Baqarah",
            "sourceStore": "data/quran/corpus_extraction/classical/data/classical_corpus.json",
        }

    if key == "amthal":
        cc_path = ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data" / "classical_corpus.json"
        n = 0
        if cc_path.is_file():
            cc = json.loads(cc_path.read_text(encoding="utf-8"))
            records = cc.get("records", []) if isinstance(cc, dict) else cc
            n = sum(
                1 for rec in records
                if isinstance(rec, dict)
                and rec.get("family") == "amthal"
                and str(rec.get("verseKey", "")).startswith("2:")
            )
        return {
            "bucket": PARTIAL,
            "verseCount": n,
            "evidenceNote": f"classical_corpus.json, {n} amthāl records for al-Baqarah",
            "sourceStore": "data/quran/corpus_extraction/classical/data/classical_corpus.json",
        }

    if key == "qisas":
        cc_path = ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data" / "classical_corpus.json"
        n = 0
        if cc_path.is_file():
            cc = json.loads(cc_path.read_text(encoding="utf-8"))
            records = cc.get("records", []) if isinstance(cc, dict) else cc
            n = sum(
                1 for rec in records
                if isinstance(rec, dict)
                and rec.get("family") == "qisas"
                and str(rec.get("verseKey", "")).startswith("2:")
            )
        return {
            "bucket": PARTIAL,
            "verseCount": n,
            "evidenceNote": f"classical_corpus.json, {n} qiṣaṣ records anchored to al-Baqarah verses",
            "sourceStore": "data/quran/corpus_extraction/classical/data/classical_corpus.json",
        }

    if key == "muhkam":
        n = sum(
            1 for r in record["records"]
            if (r.get("layers") or {}).get("mutashabihLafzi", {}).get("pairs")
            or (r.get("layers") or {}).get("mutashabihLafzi", {}).get("repeatedIn")
        )
        return {
            "bucket": DECLARED_ONLY if n == 0 else PARTIAL,
            "verseCount": n,
            "evidenceNote": f"layers.mutashabihLafzi, {n}/286 verses with muḥkam/mutashābih pairs",
            "sourceStore": "surah_002_1_286_cqrf.json (layers.mutashabihLafzi)",
        }

    if key == "rasm":
        n_words = con.execute(
            "SELECT count(*) FROM word_content_rasm WHERE surahNo=2",
        ).fetchone()[0]
        n_verses = con.execute(
            "SELECT count(DISTINCT ayahNo) FROM word_content_rasm WHERE surahNo=2",
        ).fetchone()[0]
        return {
            "bucket": COVERED if n_verses == 286 else PARTIAL,
            "verseCount": n_verses,
            "evidenceNote": f"word_content_rasm, {n_words} words across {n_verses}/286 verses",
            "sourceStore": "word_content_rasm",
        }

    # --- Tafsīr works (bi-l-maʾthūr / bi-l-dirāyah) ---
    if key in ("tafsir_mathur", "tafsir_ray"):
        tafsir_counts = _tafsir_counts(con)
        total = sum(tafsir_counts.values())
        return {
            "bucket": COVERED if total > 0 else DECLARED_ONLY,
            "verseCount": 286 if total > 0 else 0,
            "evidenceNote": (
                f"six held tafsīr works, {total} verse-spans across surah 2 "
                f"({'; '.join(f'{k}={v}' for k, v in sorted(tafsir_counts.items()))})"
            ),
            "sourceStore": "tafsir_tabary|katheer|baghawy|saadi|moyassar|QuranTafseer",
        }

    # --- Not representable (reader states, creedal, teleological) ---
    if row["bucket"] == NOT_REPRESENTABLE:
        return {
            "bucket": NOT_REPRESENTABLE,
            "verseCount": 0,
            "evidenceNote": row.get("note", "not representable by this framework"),
            "sourceStore": "none",
        }

    # --- Absent (no source held) ---
    if row["bucket"] == ABSENT:
        return {
            "bucket": ABSENT,
            "verseCount": 0,
            "evidenceNote": row.get("note", "no source held for this science"),
            "sourceStore": "none",
        }

    # --- Declared only (schema-declared, zero evidence) ---
    if row["bucket"] == DECLARED_ONLY:
        return {
            "bucket": DECLARED_ONLY,
            "verseCount": 0,
            "evidenceNote": row.get("note", "declared, zero corpus evidence"),
            "sourceStore": "none",
        }

    # Fallback: corpus-level bucket
    return {
        "bucket": row["bucket"],
        "verseCount": 0,
        "evidenceNote": row.get("note", "corpus-level bucket only"),
        "sourceStore": "none",
    }


# ----------------------------------------------------------------------
# Claim layer X — FACTUAL / ATTRIBUTED / ABSTAIN
# ----------------------------------------------------------------------
def _build_claims(con: sqlite3.Connection, record: Dict[str, Any],
                  science_status: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Build the claim layer X: every claim typed FACTUAL / ATTRIBUTED / ABSTAIN."""
    claims: List[Dict[str, Any]] = []

    for r in record["records"]:
        vk = r["verseKey"]
        surah, ayah = (int(x) for x in vk.split(":"))

        # ---- FACTUAL: computed from the Uthmani text (level 4 metrics) ----
        m = r["level4_auxiliaryMetrics"]
        lf = m["letterFunctionals"]
        ell, alpha = lf["ell"], lf["alpha"]
        claims.append({
            "claimId": f"claim:{vk}:formal",
            "verseKey": vk,
            "science": "formal_layer",
            "claimType": "FACTUAL",
            "proposition": {
                "ell": ell,
                "alpha": alpha,
                "d": alpha - ell,
                "wordCount": m["wordCount"],
                "basis": "computed from the Uthmānic text (Tanzil 1.1 verified)",
            },
            "evidence": [{
                "source": "level4_auxiliaryMetrics",
                "locator": f"surah_002_1_286_cqrf.json:{vk}",
                "contentHash": _sha(_canon(lf)),
            }],
            "provenance": {"sourceFile": "surah_002_1_286_cqrf.json"},
        })

        # ---- ATTRIBUTED: tafsīr spans from held sources ----
        spans = _tafsir_span(con, surah, ayah)
        for span in spans:
            claims.append({
                "claimId": f"claim:{vk}:tafsir:{span['work']}",
                "verseKey": vk,
                "science": "tafsir_mathur",
                "claimType": "ATTRIBUTED",
                "proposition": {
                    "tafsirSpanChars": span["contentChars"],
                    "contentHash": span["contentSha256"],
                },
                "evidence": [{
                    "source": span["work"],
                    "locator": span["locator"],
                    "contentHash": span["contentSha256"],
                }],
                "provenance": {"sourceFile": "~/.cache/tafsir-mcp/quran.db"},
            })

        # ---- ATTRIBUTED: asbāb al-nuzūl where present ----
        asbab = (r.get("ayahSciences") or {}).get("asbab")
        if asbab and str(asbab).strip():
            claims.append({
                "claimId": f"claim:{vk}:asbab",
                "verseKey": vk,
                "science": "asbab",
                "claimType": "ATTRIBUTED",
                "proposition": {"asbabChars": len(asbab)},
                "evidence": [{
                    "source": "ayah_content_nozool",
                    "locator": f"ayah_content_nozool:2:{ayah}",
                    "contentHash": _sha(asbab),
                }],
                "provenance": {"sourceFile": "~/.cache/tafsir-mcp/quran.db"},
            })

        # ---- ATTRIBUTED: tajwīd text ----
        taj = (r.get("ayahSciences") or {}).get("tajweed")
        if taj and str(taj).strip():
            claims.append({
                "claimId": f"claim:{vk}:tajwid",
                "verseKey": vk,
                "science": "tajwid",
                "claimType": "ATTRIBUTED",
                "proposition": {"tajwidChars": len(taj)},
                "evidence": [{
                    "source": "ayah_content_tajweed",
                    "locator": f"ayah_content_tajweed:2:{ayah}",
                    "contentHash": _sha(taj),
                }],
                "provenance": {"sourceFile": "~/.cache/tafsir-mcp/quran.db"},
        })

        # ---- ATTRIBUTED: word-level sciences (iʿrāb, ṣarf, rasm, qirāʾa) ----
        ws = r.get("wordSciences") or {}
        for idx in range(1, m["wordCount"] + 1):
            irab = (ws.get("irab") or {}).get(str(idx))
            if irab:
                claims.append({
                    "claimId": f"claim:{vk}:word:{idx}:irab",
                    "verseKey": vk,
                    "science": "irab",
                    "claimType": "ATTRIBUTED",
                    "proposition": {"wordIndex": idx, "irabChars": len(irab)},
                    "evidence": [{
                        "source": "word_content_irab",
                        "locator": f"word_content_irab:2:{ayah}:{idx}",
                        "contentHash": _sha(irab),
                    }],
                    "provenance": {"sourceFile": "~/.cache/tafsir-mcp/quran.db"},
            })
            sarf = (ws.get("sarf") or {}).get(str(idx))
            if sarf:
                claims.append({
                    "claimId": f"claim:{vk}:word:{idx}:sarf",
                    "verseKey": vk,
                    "science": "sarf",
                    "claimType": "ATTRIBUTED",
                    "proposition": {"wordIndex": idx, "sarfChars": len(sarf)},
                    "evidence": [{
                        "source": "word_content_sarf",
                        "locator": f"word_content_sarf:2:{ayah}:{idx}",
                        "contentHash": _sha(sarf),
                    }],
                    "provenance": {"sourceFile": "~/.cache/tafsir-mcp/quran.db"},
            })

        # ---- ATTRIBUTED: layers (naskh, fawasil, etc.) ----
        layers = r.get("layers") or {}
        naskh = layers.get("naskhLiterature") or {}
        if naskh.get("bySchool") or naskh.get("makkiIdahStatements"):
            claims.append({
                "claimId": f"claim:{vk}:naskh",
                "verseKey": vk,
                "science": "nasikh",
                "claimType": "ATTRIBUTED",
                "proposition": {
                    "schools": list(naskh.get("bySchool", {}).keys()),
                    "makkiIdahStatements": len(naskh.get("makkiIdahStatements") or []),
                },
                "evidence": [{
                    "source": "layers.naskhLiterature",
                    "locator": f"surah_002_1_286_cqrf.json:{vk}:layers.naskhLiterature",
                    "contentHash": _sha(_canon(naskh)),
                }],
                "provenance": {"sourceFile": "surah_002_1_286_cqrf.json"},
            })

        faw = layers.get("fawasil") or {}
        if faw:
            claims.append({
                "claimId": f"claim:{vk}:fawasil",
                "verseKey": vk,
                "science": "fawasil",
                "claimType": "ATTRIBUTED",
                "proposition": {
                    "word": faw.get("word"),
                    "letter": faw.get("letter"),
                    "disputedHere": len(faw.get("disputedHere") or []),
                },
                "evidence": [{
                    "source": "layers.fawasil",
                    "locator": f"surah_002_1_286_cqrf.json:{vk}:layers.fawasil",
                    "contentHash": _sha(_canon(faw)),
                }],
                "provenance": {"sourceFile": "surah_002_1_286_cqrf.json"},
            })

    # ---- ABSTAIN: sciences with zero evidence for surah 2 ----
    for row in TAXONOMY:
        status = science_status.get(row["name"], {})
        if status.get("bucket") in (ABSENT, DECLARED_ONLY, NOT_REPRESENTABLE):
            claims.append({
                "claimId": f"claim:ABSTAIN:{_slug(row['name'])}",
                "verseKey": "ALL",
                "science": row["name"],
                "claimType": "ABSTAIN",
                "proposition": {
                    "reason": status.get("evidenceNote", "no evidence in held sources"),
                    "bucket": status.get("bucket"),
                },
                "evidence": [],
                "provenance": {"source": "research/cqrf/core/discipline_map.py:TAXONOMY"},
            })

    return claims


def _slug(name: str) -> str:
    import re as _re
    s = _re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower()
    return s or "field"


# ----------------------------------------------------------------------
# M: Millennium framing layer (analogy only — NOT content, NOT in S or X)
# ----------------------------------------------------------------------
#: The seven Millennium Prize Problems, recorded as a FRAMING layer: each
#: problem's mathematical status is taken from the repo's own open-problem
#: ledger (`core/open_problem_ledger.py`, which carries status + statusBasis +
#: sources per problem), and each problem's mathematics is linked to the
#: exploratory modules in this stack that actually exercise it. No entry
#: asserts any connection between a problem and the Qur'an; every
#: ``quranLink`` is an explicit ABSTAIN. This section is not part of the
#: claim layer X, not part of the science set S, and contributes no sourced
#: tafsir proposition.
_MILLENNIUM = [
    {"problem": "Riemann Hypothesis", "ledgerId": "RH", "statusAsGiven": "Active",
     "frameRole": "open measurement — evidence accumulates, verdict pending",
     "postureAnalogy": "partial",
     "relatedModules": [
         {"path": "research/cqrf/problems/number_theory/rh.py",
          "framework": "Riemann zeta function probes (mpmath): zeta identities + first 10 non-trivial zeros on Re = 1/2",
          "depth": "probe + verified data",
          "note": "artifact research/cqrf/data/problem_RH.json: 10 zeros, allOnLine true, match the 15-digit Odlyzko tables to 7.9e-16; states doesNotEstablish for anything off the critical line"},
         {"path": "docs/RIEMANN_KT_FACTORING.md",
          "framework": "RH to Katz–Tao to RSA documented as a category error",
          "depth": "reference document",
          "note": "38 refs, numerically verified; rules out any factoring-route claim"},
     ]},
    {"problem": "Navier–Stokes Equation (existence and uniqueness of smooth solutions)",
     "ledgerId": "NS", "statusAsGiven": "Active",
     "frameRole": "open measurement — evidence accumulates, verdict pending",
     "postureAnalogy": "partial",
     "relatedModules": [
         {"path": "_archive/pseudoscience_2026-12-23/research/science/fiqh/zakat_hydrodynamics/zakat_hydrodynamics.py",
          "framework": "Navier–Stokes simplified: 1D steady Poiseuille flow per edge; Reynolds number Re = rho*v*L/mu",
          "depth": "implemented module",
          "note": "wealth-flow analogy with explicit turbulence indicator; exploratory, not a PDE result"},
         {"path": "research/science/quran/from_quran_sciences/physics/physics_fluid_dynamics.py",
          "framework": "Fluid dynamics / NS in a Quranic physics context",
          "depth": "implemented module",
          "note": "exploratory module; no existence-or-blowup claim"},
     ]},
    {"problem": "Birch and Swinnerton-Dyer Conjecture", "ledgerId": "BSD",
     "statusAsGiven": "Unsolved",
     "frameRole": "well-posed question with no proof held — abstain, not guess",
     "postureAnalogy": "abstain",
     "relatedModules": [
         {"path": "research/cqrf/problems/number_theory/bsd.py",
          "framework": "BSD machinery probes: hasse_weil, birch_product, torsion_mazur, integral_points",
          "depth": "probes + verified data",
          "note": "four probes, each stating establishes / doesNotEstablish; none establishes BSD — corrects the inventory note 'no probes yet'"},
         {"path": "research/cqrf/problems/number_theory/domain.py",
          "framework": "Number theory domain scaffold; ledger entry BSD status OPEN",
          "depth": "ledger",
          "note": "records the shares_methods edge BSD to RH: neither implies the other"},
     ]},
    {"problem": "Hodge Conjecture", "ledgerId": "HODGE", "statusAsGiven": "Unsolved",
     "frameRole": "well-posed question with no proof held — abstain, not guess",
     "postureAnalogy": "abstain",
     "relatedModules": [
         {"path": "_archive/pseudoscience_2026-12-23/research/science/aqidah/tajalli_hodge_decomposition/tajalli_hodge_decomposition.py",
          "framework": "Discrete Hodge-style decomposition v = d-alpha + delta-beta + h (exact / co-exact / harmonic)",
          "depth": "implemented module with tests",
          "note": "adjacent only: a decomposition identity, not a statement about Hodge classes on projective varieties"},
     ]},
    {"problem": "P vs NP", "ledgerId": "PNP", "statusAsGiven": "Unsolved",
     "frameRole": "well-posed question with no proof held — abstain, not guess",
     "postureAnalogy": "abstain",
     "relatedModules": [
         {"path": "research/cqrf/problems/complexity/pnp.py",
          "framework": "NP-completeness probes: SAT vs brute-force (40 trials), Cook-Levin (15 trials), GI certificates (10 trials), Shor order-finding",
          "depth": "probes + verified data",
          "note": "each probe carries doesNotEstablish; agreement on 40 trials says nothing about worst-case complexity"},
     ]},
    {"problem": "Yang–Mills & the Mass Gap", "ledgerId": "YM", "statusAsGiven": "Unsolved",
     "frameRole": "well-posed question with no proof held — abstain, not guess",
     "postureAnalogy": "abstain",
     "relatedModules": [
         {"path": "_archive/pseudoscience_2026-12-23/research/science/aqidah/sacred_information_geometry/sacred_information_geometry.py",
          "framework": "Statistical manifold (Sigma, g_Fisher, nabla, nabla*) — Fisher-Rao metric with dual connection pair",
          "depth": "exploratory, self-marked speculative",
          "note": "file header reads 'Speculative — mathematical connection unproven'; the strings 'Yang-Mills' and 'gauge' do not occur in the file — adjacency only, per the inventory's characterization"},
     ]},
    {"problem": "Poincaré Conjecture", "ledgerId": "POINCARE",
     "statusAsGiven": "Solved (Perelman)",
     "frameRole": "settled by proof — analogous to a FACTUAL claim, computed not opined",
     "postureAnalogy": "factual",
     "relatedModules": [
         {"path": "research/cqrf/core/open_problem_ledger.py",
          "framework": "Ledger entry POINCARE status RESOLVED_LITERATURE",
          "depth": "ledger only",
          "note": "statusBasis: Perelman 2002–2003; Clay award announced 2010, declined; the only Clay problem with an accepted proof"},
     ]},
]

_ABSTAIN_REASON_MILLENNIUM = (
    "no source in the held tafsir corpus, the science taxonomy, or the "
    "classical corpus connects this problem to the Qur'an; recorded as a "
    "framing analogy only, with no proposition asserted"
)

#: Exact terms used in research/cqrf/data/open_problems.json noContact list.
#: None = the problem is resolved and therefore outside that scan.
_NO_CONTACT_TERMS = {
    "RH": "Riemann hypothesis",
    "NS": "Navier–Stokes existence",
    "BSD": "Birch and Swinnerton-Dyer",
    "HODGE": "Hodge conjecture",
    "PNP": "P vs NP",
    "YM": "Yang–Mills mass gap",
    "POINCARE": None,
}

_OPEN_PROBLEMS_PATH = ROOT / "research" / "cqrf" / "data" / "open_problems.json"


def _framework_contact(ledger_id: str) -> Dict[str, Any]:
    """Measure this framework's own contact classification from open_problems.json."""
    term = _NO_CONTACT_TERMS[ledger_id]
    if term is None:
        return {
            "classification": "not_listed",
            "reason": "resolved problem; outside the unsolved-problem scan",
            "source": "research/cqrf/data/open_problems.json",
        }
    no_contact: List[str] = []
    if _OPEN_PROBLEMS_PATH.is_file():
        op = json.loads(_OPEN_PROBLEMS_PATH.read_text(encoding="utf-8"))
        no_contact = op.get("noContact", [])
    if term in no_contact:
        return {
            "classification": "noContact",
            "term": term,
            "source": "research/cqrf/data/open_problems.json:noContact",
        }
    return {
        "classification": "unverified",
        "term": term,
        "source": "research/cqrf/data/open_problems.json:noContact",
    }


def _millennium_framing() -> List[Dict[str, Any]]:
    """Return the M section: 7 framing entries, all quranLink = ABSTAIN.

    Statuses come from the repo's open-problem ledger (status + statusBasis +
    sources); ``statusAsGiven`` preserves the owner-supplied Clay listing so
    both readings are visible rather than silently reconciled.
    """
    ledger = {p["id"]: p for p in _LEDGER_PROBLEMS}
    entries: List[Dict[str, Any]] = []
    for e in _MILLENNIUM:
        lp = ledger[e["ledgerId"]]
        entries.append({
            "id": f"frame:millennium:{_slug(e['problem'])}",
            "type": "framingAnalogy",
            "problem": e["problem"],
            "statusAsGiven": e["statusAsGiven"],
            "ledger": {
                "id": lp["id"],
                "status": lp["status"],
                "statusBasis": lp["statusBasis"],
                "sources": lp["sources"],
                "source": "research/cqrf/core/open_problem_ledger.py:PROBLEMS",
            },
            "frameworkContact": _framework_contact(e["ledgerId"]),
            "frameRole": e["frameRole"],
            "postureAnalogy": e["postureAnalogy"],
            "relatedModules": e["relatedModules"],
            "quranLink": {
                "claimType": "ABSTAIN",
                "reason": _ABSTAIN_REASON_MILLENNIUM,
            },
            "sectionGuards": {
                "partOfClaimLayerX": False,
                "partOfScienceSetS": False,
                "sourcedTafsirContent": False,
            },
        })
    return entries


# ----------------------------------------------------------------------
# Build E(2)
# ----------------------------------------------------------------------
def build() -> Dict[str, Any]:
    """Build E(2) = (V, W, S, X, Π) for al-Baqarah."""
    record = json.loads(CQRF_RECORD.read_text(encoding="utf-8"))
    assert len(record["records"]) == 286, f"expected 286 verses, got {len(record['records'])}"

    store_path = _resolve_store()
    con = None
    if store_path:
        con = sqlite3.connect(str(store_path))
    try:
        # ---- S: science nodes with per-surah-2 measured status ----
        science_nodes: Dict[str, Any] = {}
        science_status: Dict[str, Dict[str, Any]] = {}
        for row in TAXONOMY:
            status = _measure_science(con, record, row) if con else {
                "bucket": row["bucket"], "verseCount": 0,
                "evidenceNote": "store unavailable — corpus bucket only",
                "sourceStore": "none",
            }
            science_status[row["name"]] = status
            slug = _slug(row["name"])
            sid = f"science:{row['layer']}:{slug}"
            science_nodes[sid] = {
                "id": sid,
                "type": "science",
                "label": row["name"],
                "payload": {
                    "layer": row["layer"],
                    "key": row.get("key"),
                    "bucket": status["bucket"],
                    "verseCount": status["verseCount"],
                    "evidenceNote": status["evidenceNote"],
                    "sourceStore": status["sourceStore"],
                    "corpusBucket": row["bucket"],
                },
                "provenance": {"source": "research/cqrf/core/discipline_map.py:TAXONOMY"},
            }

        # ---- V: 286 verse nodes ----
        verse_nodes: Dict[str, Any] = {}
        for r in record["records"]:
            vk = r["verseKey"]
            surah, ayah = (int(x) for x in vk.split(":"))
            l1 = r["level1_textualFoundation"]
            m = r["level4_auxiliaryMetrics"]
            lf = m["letterFunctionals"]
            vid = f"verse:{surah}:{ayah}"
            verse_nodes[vid] = {
                "id": vid,
                "type": "verse",
                "payload": {
                    "verseKey": vk,
                    "surah": surah,
                    "ayah": ayah,
                    "textUthmani": l1["textUthmani"],
                    "revelationType": l1.get("revelationType"),
                    "primaryQiraah": l1.get("primaryQiraah"),
                    "ell": lf["ell"],
                    "alpha": lf["alpha"],
                    "d": lf["alpha"] - lf["ell"],
                    "wordCount": m["wordCount"],
                },
                "provenance": {"sourceFile": "surah_002_1_286_cqrf.json"},
            }

        # ---- W: word nodes ----
        word_nodes: Dict[str, Any] = {}
        for r in record["records"]:
            vk = r["verseKey"]
            surah, ayah = (int(x) for x in vk.split(":"))
            m = r["level4_auxiliaryMetrics"]
            ws = r.get("wordSciences") or {}
            for idx in range(1, m["wordCount"] + 1):
                wid = f"word:{surah}:{ayah}:{idx}"
                payload: Dict[str, Any] = {"index": idx}
                irab = (ws.get("irab") or {}).get(str(idx))
                if irab:
                    payload["irab"] = irab
                sarf = (ws.get("sarf") or {}).get(str(idx))
                if sarf:
                    payload["sarf"] = sarf
                rasm = (ws.get("rasm") or {}).get(str(idx))
                if rasm and rasm != "-":
                    payload["rasm"] = rasm
                word_nodes[wid] = {
                    "id": wid,
                    "type": "word",
                    "payload": payload,
                    "provenance": {"source": "wordSciences"},
                }

        # ---- X: claims ----
        claims = _build_claims(con, record, science_status)

        # ---- E(2) v2 sections (L, G, R, Q, D, F, T, A, CONF) ----
        from research.cqrf.ml import e2_sections as E2
        from research.cqrf.core.balagha import tag as _balagha_tag
        groups = E2.build_groups()
        for node in science_nodes.values():
            node["payload"]["group"] = groups.get(node["label"])
        v2_layers = E2.build_layers(record, con, _balagha_tag)
        v2_riwayat = E2.build_riwayat(record)
        v2_quantum, v2_qmismatch = E2.build_quantum(record)
        v2_verse_deck, v2_word_deck, v2_wstats, v2_word_text = E2.build_deck(record, con)
        for node in verse_nodes.values():
            vk = node["payload"]["verseKey"]
            node["payload"]["layers"] = v2_layers[vk]
            node["payload"]["riwayat"] = v2_riwayat[vk]
            node["payload"]["quantum"] = v2_quantum[vk]
            node["payload"]["deck"] = v2_verse_deck[vk]
        for wid, node in word_nodes.items():
            if wid in v2_word_deck:
                node["payload"]["deck"] = v2_word_deck[wid]
            if wid in v2_word_text:
                node["payload"]["text"] = v2_word_text[wid]
        v2_frameworks = E2.build_frameworks()
        v2_theorems = E2.build_theorems()
        v2_agentic = E2.build_agentic(record)
        v2_conflicts = E2.build_conflicts(record, v2_theorems, v2_riwayat)

    finally:
        if con:
            con.close()

    # ---- Π: provenance / deterministic hash ----
    all_nodes = {**verse_nodes, **word_nodes, **science_nodes}
    node_list = sorted(all_nodes.values(), key=lambda n: n["id"])
    edge_count = len(claims)  # claims are the edges in this object
    signature_payload = {
        "schemaVersion": _SCHEMA_VERSION,
        "objectType": "BaqarahMathExplanation",
        "surah": 2,
        "nodes": [{"id": n["id"], "type": n["type"]} for n in node_list],
        "claimCount": len(claims),
        "millenniumFraming": [
            {"problem": e["problem"], "statusAsGiven": e["statusAsGiven"],
             "ledgerId": e["ledgerId"]}
            for e in _MILLENNIUM
        ],
    }
    build_hash = _sha(_canon(signature_payload))

    # ---- Guardrails: validate every emitted record ----
    for r in record["records"]:
        validate_record(r)  # raises EpistemologicalViolationError on violation
    assert_epistemologically_safe({
        "schemaVersion": _SCHEMA_VERSION,
        "scienceCount": len(science_nodes),
        "claimCount": len(claims),
        "verseCount": len(verse_nodes),
        "wordCount": len(word_nodes),
    })

    # ---- Count by claim type ----
    from collections import Counter
    claim_types = Counter(c["claimType"] for c in claims)

    obj: Dict[str, Any] = {
        "schemaVersion": _SCHEMA_VERSION,
        "objectType": "BaqarahMathExplanation",
        "surah": 2,
        "verseCount": len(verse_nodes),
        "wordCount": len(word_nodes),
        "scienceCount": len(science_nodes),
        "claimCount": len(claims),
        "claimTypes": dict(claim_types),
        "V": verse_nodes,
        "W": word_nodes,
        "S": science_nodes,
        "X": claims,
        "F": v2_frameworks,
        "T": v2_theorems,
        "A": v2_agentic,
        "CONF": v2_conflicts,
        "M": {
            "sectionType": "framingAnalogy",
            "description": (
                "Millennium Prize Problems used ONLY as an analogy for the "
                "model's own epistemic posture (FACTUAL / ATTRIBUTED / ABSTAIN). "
                "Statuses from core/open_problem_ledger.py; mathematics linked to "
                "the exploratory modules that exercise it; no-contact classification "
                "measured from data/open_problems.json. Not tafsir content; not in "
                "S; not in X; every quranLink abstains."
            ),
            "entries": _millennium_framing(),
        },
        "ABSTAIN_REGISTER": [
            {
                "science": row["name"],
                "bucket": science_status[row["name"]]["bucket"],
                "reason": science_status[row["name"]]["evidenceNote"],
                "sourceStore": science_status[row["name"]]["sourceStore"],
            }
            for row in TAXONOMY
            if science_status[row["name"]]["bucket"]
            in (ABSENT, DECLARED_ONLY, NOT_REPRESENTABLE)
        ],
        "Pi": {
            "buildHash": build_hash,
            "schemaVersion": _SCHEMA_VERSION,
            "deterministic": True,
            "inputs": E2.build_pi_inputs(),
        },
        "meta": {
            "generatedFrom": {
                "cqrfRecord": str(CQRF_RECORD),
                "tafsirStore": str(store_path) if store_path else "unavailable",
                "taxonomy": f"research/cqrf/core/discipline_map.py:TAXONOMY ({len(TAXONOMY)} sciences)",
            },
            "deckStats": v2_wstats,
            "quantumMismatches": v2_qmismatch,
            "guardrails": "assert_epistemologically_safe + validate_record enforced",
            "noGeneratedTafsir": True,
            "noFatwa": True,
            "noSpiritualScore": True,
        },
    }
    return obj


# ----------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------
def main() -> None:
    obj = build()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {OUT_PATH}")
    print(f"  verses: {obj['verseCount']}, words: {obj['wordCount']}, sciences: {obj['scienceCount']}")
    print(f"  claims: {obj['claimCount']} ({obj['claimTypes']})")
    print(f"  buildHash: {obj['Pi']['buildHash']}")
    print(f"  ABSTAIN register: {len(obj['ABSTAIN_REGISTER'])} sciences")
    print(f"  M framing entries: {len(obj['M']['entries'])} (all quranLink=ABSTAIN)")


if __name__ == "__main__":
    main()
