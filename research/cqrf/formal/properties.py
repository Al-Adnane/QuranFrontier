
"""Machine-checkable properties for CQRF (openai/math Lean ethos)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class PropertyResult:
    name: str
    status: str
    detail: str = ""
    examples: List[str] = field(default_factory=list)


@dataclass
class PropertyReport:
    results: List[PropertyResult]

    def summarize(self) -> Dict[str, Any]:
        proved = failed = inapplicable = 0
        for r in self.results:
            if r.status == "PROVED":
                proved += 1
            elif r.status == "FAILED":
                failed += 1
            else:
                inapplicable += 1
        return {
            "proved": proved,
            "failed": failed,
            "inapplicable": inapplicable,
            "results": [
                {"name": r.name, "status": r.status, "detail": r.detail, "examples": r.examples[:5]}
                for r in self.results
            ],
            "note": "Corpus-level checks, not general theorems about revelation.",
        }


def _prop_sigma28_stable() -> PropertyResult:
    from research.cqrf.core.arabic_to_math import translate_arabic_to_math
    samples = [
        "ذَٰلِكَ ٱلْكِتَـٰبُ لَا رَيْبَ ۛ فِيهِ ۛ هُدًى لِّلْمُتَّقِينَ",
        "الٓمٓ",
        "بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ",
    ]
    bad = []
    for t in samples:
        m1 = translate_arabic_to_math("x", t)
        m2 = translate_arabic_to_math("x", m1.nu)
        if m1.nu != m2.nu:
            bad.append(t[:24])
    return PropertyResult(
        "P1_sigma28_stable_on_normalized",
        "PROVED" if not bad else "FAILED",
        "normalize(normalize(text)).nu == normalize(text).nu",
        bad,
    )


def _prop_metrics_nonnegative() -> PropertyResult:
    from research.cqrf.infra.store import CorpusStore
    store = CorpusStore()
    rows = store._conn.execute(
        "SELECT verse_key, abjad, letter_count FROM metrics LIMIT 500"
    ).fetchall()
    bad = []
    for r in rows:
        key, ab, ell = r[0], r[1], r[2]
        if (ab is not None and ab < 0) or (ell is not None and ell < 0):
            bad.append(str(key))
    store.close()
    return PropertyResult(
        "P2_metrics_nonnegative",
        "PROVED" if not bad else "FAILED",
        f"checked {len(rows)} rows",
        bad,
    )


def _prop_ikhtilaf_cardinality() -> PropertyResult:
    from research.cqrf.infra.store import CorpusStore
    from research.cqrf.reception.integrity import spans_from_store
    from research.cqrf.reception.ikhtilaf import detect_ikhtilaf

    store = CorpusStore()
    keys = [r[0] for r in store._conn.execute(
        "SELECT DISTINCT verse_key FROM tafsir LIMIT 80"
    ).fetchall()]
    bad = []
    for key in keys:
        spans = spans_from_store(store, key)
        res = detect_ikhtilaf(key, spans)
        n = len(res.positions)
        if res.status == "IKHTILAF_DETECTED" and n < 2:
            bad.append(key)
        if res.status == "EPISTEMIC_SILENCE" and n != 0:
            bad.append(key)
        if res.status == "SINGLE_READING" and n != 1:
            bad.append(key)
    store.close()
    return PropertyResult(
        "P3_ikhtilaf_cardinality",
        "PROVED" if not bad else "FAILED",
        "IKHTILAF>=2, SINGLE==1, SILENCE==0",
        bad,
    )


def _prop_forbidden_keys() -> PropertyResult:
    from research.cqrf.core.guardrails import FORBIDDEN_KEYS, assert_epistemologically_safe
    assert_epistemologically_safe({"ell": 26, "alpha": 2220})
    try:
        assert_epistemologically_safe({"barakah_score": 1.0})
        return PropertyResult("P4_forbidden_keys_blocked", "FAILED", "accepted forbidden key")
    except Exception:
        return PropertyResult(
            "P4_forbidden_keys_blocked",
            "PROVED",
            f"|FORBIDDEN_KEYS|={len(FORBIDDEN_KEYS)}",
        )


def _prop_sha_spans() -> PropertyResult:
    from research.cqrf.infra.store import CorpusStore
    from research.cqrf.reception.integrity import verify_store_integrity
    store = CorpusStore()
    rep = verify_store_integrity(store)
    store.close()
    stale = rep.get("stale_spans", 0)
    return PropertyResult(
        "P5_span_sha_integrity",
        "PROVED" if stale == 0 else "FAILED",
        f"verified={rep.get('verified_spans')} stale={stale}",
    )


def _prop_gold_2_2() -> PropertyResult:
    from research.cqrf.infra.store import CorpusStore
    store = CorpusStore()
    m = store.get_metrics("2:2")
    store.close()
    if not m:
        return PropertyResult("P6_gold_2_2", "INAPPLICABLE", "2:2 missing")
    ok = m.get("letter_count") == 26 and m.get("abjad") == 2220
    return PropertyResult(
        "P6_gold_2_2",
        "PROVED" if ok else "FAILED",
        f"ell={m.get('letter_count')} alpha={m.get('abjad')}",
    )


def _prop_policy_pinned() -> PropertyResult:
    from research.cqrf.core.sigma28_policy import POLICY_ID, POLICY_RULES
    return PropertyResult(
        "P7_sigma28_policy_pinned",
        "PROVED" if POLICY_ID and len(POLICY_RULES) >= 5 else "FAILED",
        POLICY_ID,
    )


def _prop_finite_certs() -> PropertyResult:
    from research.science.mathsuite.prover.certificates import certificate_collatz_range, certificate_r3_table
    c = certificate_collatz_range(1000)
    r = certificate_r3_table(8)
    ok = c.get("all_reach_one") and r.get("matches_gold")
    return PropertyResult(
        "P8_finite_math_certificates",
        "PROVED" if ok else "FAILED",
        f"collatz={c.get('status')} r3={r.get('status')}",
    )


def verify_all_properties() -> Dict[str, Any]:
    results = [
        _prop_sigma28_stable(),
        _prop_metrics_nonnegative(),
        _prop_ikhtilaf_cardinality(),
        _prop_forbidden_keys(),
        _prop_sha_spans(),
        _prop_gold_2_2(),
        _prop_policy_pinned(),
        _prop_finite_certs(),
    ]
    return PropertyReport(results=results).summarize()
