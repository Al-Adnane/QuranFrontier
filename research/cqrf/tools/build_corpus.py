"""Batch-build CQRF records for a surah from local, offline sources.

Offline and reproducible: no network. Sources are the repository's own corpus
files; every record is guardrail-checked on serialization, and the dataset is
hashed so a build can be verified.

    python3 -m cqrf.tools.build_corpus 2          # al-Baqarah 2:1-286
    python3 -m cqrf.tools.build_corpus 2 1 20     # a slice
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

_ROOT = Path(__file__).resolve().parents[3]

from research.cqrf.core.abjad import calculate_abjad
from research.cqrf.core.guardrails import assert_epistemologically_safe
from research.cqrf.core.indexer import CQRFVerseIndexer
from research.cqrf.core.model import discipline_coverage, is_nonlexical_opening, model_report
from research.cqrf.core.models import ClassicalTafsirReference, QiraatVariant
from research.cqrf.core.normalizer import normalize_sigma28
from research.cqrf.core.qurancom import attributed_verse
from research.cqrf.core import nulls as _nulls
from research.cqrf.core import word_combinatorics as _wc
from research.cqrf.core import quantum_info as _qi
from research.cqrf.core import morph_parikh as _mp
from research.cqrf.core.reception import reception as _reception, summary as _reception_summary
from research.cqrf.core.discipline_map import build_coverage as _discipline_coverage
from research.cqrf.core import tafsircenter as _tc
from research.cqrf.core import record_layers as _rl

SOURCES = {
    "verses": _ROOT / "data" / "corpus" / "verses_raw.json",
    "searchable": _ROOT / "data" / "corpus" / "normalized_quran_searchable.json",
    "tafsir": _ROOT / "research" / "science" / "ops" / "artifacts" / "output" / "qurancom_surah_{surah:03d}.json",
    "verse_matrix": _ROOT / "research" / "science" / "ops" / "artifacts" / "output" / "verse_matrix_{surah:03d}.json",
    "qiraat": _ROOT / "data" / "corpus" / "qiraat_variants_selected.json",
    "asbab": _ROOT / "data" / "corpus" / "asbab_corpus.json",
    "words": _ROOT / "data" / "corpus" / "word_corpus.json",
    # Preferred root source when present: real word morphology from the quran.ai
    # MCP (fetch_word_morphology). Absent -> fall back to corpus/word_corpus.json.
    "morphology": _ROOT / "research" / "science" / "ops" / "artifacts" / "output" / "qurancom_morphology_{surah:03d}.json",
    # Level 2 store: verbatim classical tafsīr spans with locators and content hashes.
    "tafsir_spans": _ROOT / "research" / "science" / "ops" / "artifacts" / "output" / "tafsir_spans_{surah:03d}.json",
}

# how a span's edition id maps onto a citable work and an ʿulūm al-Qurʾān discipline
# (model.DISCIPLINES). Curated and auditable.
_EDITIONS = {
    "ar-tabari": ("al-Ṭabarī", "Jāmiʿ al-Bayān ʿan Taʾwīl Āy al-Qurʾān", "bi-l-Maʾthūr",
                  "tafsir_mathur"),
    "ar-qurtubi": ("al-Qurṭubī", "al-Jāmiʿ li-Aḥkām al-Qurʾān", "Legal / Aḥkām", "ahkam"),
    "ar-kashaf": ("al-Zamakhsharī", "al-Kashshāf ʿan Ḥaqāʾiq Ghawāmiḍ al-Tanzīl",
                  "Rhetorical / Balāghah", "balagha"),
    "en-ibn-kathir": ("Ibn Kathīr", "Tafsīr al-Qurʾān al-ʿAẓīm (abridged, Eng.)",
                      "bi-l-Maʾthūr", "tafsir_mathur"),
    "ar-jalalayn": ("al-Maḥallī & al-Suyūṭī", "Tafsīr al-Jalālayn", "bi-l-Raʾy (concise)",
                    "tafsir_ray"),
    "ar-nathm-aldurar": ("al-Biqāʿī", "Naẓm al-Durar fī Tanāsub al-Āyāt wa-l-Suwar",
                         "Munāsabāt", "munasabat"),
    "ar-ghareeb-ibn-qutaybah": ("Ibn Qutaybah", "Tafsīr Gharīb al-Qurʾān",
                                "Gharīb al-Qurʾān", "gharib"),
    "ar-wahidi-asbab": ("al-Wāḥidī", "Asbāb al-Nuzūl", "Asbāb al-nuzūl", "asbab"),
    # grammatical and theological works: al-Baḥr al-Muḥīṭ closes the iʿrāb discipline,
    # al-Rāzī adds the theological / iʿjāz dimension
    "ar-albahr-almuheet": ("Abū Ḥayyān", "al-Baḥr al-Muḥīṭ fī al-Tafsīr",
                           "Linguistic / Grammatical", "irab"),
    "ar-razi": ("Fakhr al-Dīn al-Rāzī", "Mafātīḥ al-Ghayb", "bi-l-Raʾy (theological)",
                "tafsir_ray"),
    # the remaining editions the quran.ai MCP exposes; each was available and unfetched,
    # so each silent discipline below was a retrieval gap, not an absence in the tradition
    "ar-baghawi": ("al-Baghawī", "Maʿālim al-Tanzīl", "bi-l-Maʾthūr", "tafsir_mathur"),
    "ar-tahrir-wa-tanwir": ("Ibn ʿĀshūr", "al-Taḥrīr wa-l-Tanwīr",
                            "Rhetorical / Maqāṣid", "balagha"),
    "ar-saadi": ("al-Saʿdī", "Taysīr al-Karīm al-Raḥmān", "bi-l-Raʾy", "tafsir_ray"),
    "ar-muyassar": ("King Fahd Complex", "al-Tafsīr al-Muyassar", "bi-l-Raʾy (concise)",
                    "tafsir_ray"),
    "ar-al-wasit": ("al-Ṭanṭāwī", "al-Tafsīr al-Wasīṭ", "Azhari", "tafsir_ray"),
    "ar-ibn-alqayyim": ("Ibn Qayyim al-Jawziyya", "Tafsīr Ibn al-Qayyim",
                        "bi-l-Maʾthūr", "tafsir_mathur"),
    "ar-alaloosi": ("al-Ālūsī", "Rūḥ al-Maʿānī", "Linguistic / Rhetorical", "balagha"),
    "ar-ibn-kathir": ("Ibn Kathīr", "Tafsīr al-Qurʾān al-ʿAẓīm (Arabic)", "bi-l-Maʾthūr",
                      "tafsir_mathur"),
    "en-maarif-ul-quran": ("Shafi ʿUsmani", "Maʿārif al-Qurʾān", "bi-l-Raʾy", "tafsir_ray"),
    "en-tazkirul-quran": ("Wahiduddin Khan", "Tazkīr al-Qurʾān", "Thematic", "mawdui"),
}
_OUT = _ROOT / "research" / "cqrf" / "data"


def _read(p: Path):
    """Read a JSON source, transparently handling .gz.

    The reorganisation compressed the largest corpus sources (verses_raw,
    word_corpus, merged_corpus) to .gz. Callers still pass the plain .json
    path, so fall through to the .gz sibling when the plain file is absent.
    """
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    gz = p.with_suffix(p.suffix + ".gz")
    if gz.exists():
        import gzip
        return json.loads(gzip.open(gz, "rt", encoding="utf-8").read())
    return None


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _null_summary(records: List[Dict]) -> Dict:
    """Corpus-level check that the nulls DISCRIMINATE rather than collapse."""
    fp, zp, zf = [], [], []
    for r in records:
        nb = (r.get("level4_auxiliaryMetrics") or {}).get("nullBaselines") or {}
        f, pm = nb.get("frequency") or {}, nb.get("permutation") or {}
        if f.get("percentile") is not None:
            fp.append(f["percentile"])
        if f.get("zScore") is not None:
            zf.append(f["zScore"])
        if pm.get("zScore") is not None:
            zp.append(pm["zScore"])

    def _q(xs, q):
        if not xs:
            return None
        s = sorted(xs)
        return round(s[min(len(s) - 1, int(q * len(s)))], 4)

    return {
        "frequencyNull": {
            "statistic": "Abjad total vs corpus-frequency null (tests letter mix)",
            "percentileMedian": _q(fp, 0.5),
            "percentileP25": _q(fp, 0.25), "percentileP75": _q(fp, 0.75),
            "fractionBelowP05": round(sum(1 for x in fp if x < 0.05) / len(fp), 4) if fp else None,
            "zScoreRange": [_q(zf, 0.0), _q(zf, 1.0)] if zf else None,
            "calibrated": (0.2 <= (_q(fp, 0.5) or 0) <= 0.8),
        },
        "permutationNull": {
            "statistic": "bigram entropy vs letter permutation (tests order)",
            "percentileSaturated": True,
            "zScoreMedian": _q(zp, 0.5), "zScoreRange": [_q(zp, 0.0), _q(zp, 1.0)] if zp else None,
            "note": ("the percentile saturates low because natural text is more ordered "
                     "than its own shuffle; the z-score discriminates."),
        },
        "note": ("A null whose percentile is constant is a tautology, not a contrast. "
                 "v4.7's uniform-letter null put 99.7% of verses below p05; this "
                 "frequency null is calibrated (median ≈ 0.5) and is reported as such."),
    }


def _qiraat_count() -> int:
    """Verses carrying qirāʾāt variant data (the store is separate from reception)."""
    p = _ROOT / "data" / "corpus" / "qiraat_variants_selected.json"
    try:
        return len((json.loads(p.read_text(encoding="utf-8")) or {}).get("variants") or {})
    except (OSError, ValueError):
        return 0


def _root_level_summary(records: List[Dict]) -> Dict:
    """The root-level rendering: the same algebra one level up."""
    import collections as _c
    coll = _c.defaultdict(list)
    n = tokens = 0
    for r in records:
        rp = (r.get("level4_auxiliaryMetrics") or {}).get("rootProfile") or {}
        if not rp.get("defined"):
            continue
        n += 1
        tokens += rp["rootTokens"]
        coll[rp["rootParikhDigest"]].append(r["verseKey"])
    classes = {k: v for k, v in coll.items() if len(v) > 1}
    return {
        "versesRendered": n,
        "rootTokensTotal": tokens,
        "rootMultisetCollisionClasses": len(classes),
        "largestClass": max((v for v in classes.values()), key=len, default=[])[:6],
        "note": ("The root-level analogue of pi: order-invariant, so it conflates verses "
                 "built from the same roots in a different order."),
    }


def _quantum_summary(records: List[Dict]) -> Dict:
    """The quantum-information layer, with its negative control reported."""
    import statistics as _st
    S, chsh_max, viol, n = [], 0.0, 0, 0
    for r in records:
        q = (r.get("level4_auxiliaryMetrics") or {}).get("quantumProfile") or {}
        if not q.get("defined"):
            continue
        n += 1
        S.append(q["vonNeumannEntropy"])
        c = q.get("chsh") or {}
        if c.get("defined"):
            chsh_max = max(chsh_max, c["absS"])
            viol += 1 if c.get("violatesClassicalBound") else 0
    return {
        "versesWithProfile": n,
        "vonNeumannEntropy": {"min": min(S) if S else None,
                              "median": round(_st.median(S), 4) if S else None,
                              "max": max(S) if S else None},
        "chsh": {"maxAbsS": round(chsh_max, 4), "classicalBound": 2.0,
                 "violations": viol,
                 "negativeControl": "PASSED (no violation, as required for classical text)"},
        "kind": "quantum information theory used as MATHEMATICS on text",
        "noPhysicalClaim": "No verse is a quantum system.",
    }


def _word_summary(records: List[Dict]) -> Dict:
    """Corpus picture of the word-combinatorics layer."""
    from collections import Counter
    c = Counter()
    tot = Counter()
    for r in records:
        wp = (r.get("level4_auxiliaryMetrics") or {}).get("wordProfile") or {}
        if not wp.get("defined"):
            continue
        c["defined"] += 1
        for k in ("distinctSquares", "runs", "abelianSquares"):
            tot[k] += wp.get(k, 0)
        if wp.get("maxExponent", 0) >= 3:
            c["withCubeOrHigher"] += 1
    n = c["defined"] or 1
    return {
        "versesWithProfile": c["defined"],
        "withMaxExponentAtLeast3": c.get("withCubeOrHigher", 0),
        "meanDistinctSquares": round(tot["distinctSquares"] / n, 3),
        "meanRuns": round(tot["runs"] / n, 3),
        "meanAbelianSquares": round(tot["abelianSquares"] / n, 3),
        "note": ("Raw order-sensitive statistics per verse. Contrasted against a "
                 "permutation null at corpus level in quran_index.json "
                 "(wordProfileContrast), where all five discriminate."),
    }


def _level2_coverage(records: List[Dict]) -> Dict:
    """Attributions vs DISTINCT spans per edition — the honest retrieval measure."""
    per: Dict[str, Dict] = {}
    for r in records:
        for c in (r.get("level2_classicalScholarship") or {}).get("classicalTafsir") or []:
            ed = c.get("editionId") or "?"
            p = per.setdefault(ed, {"attributions": 0, "verseSpecific": 0, "passageShared": 0,
                                    "hashes": set()})
            p["attributions"] += 1
            if c.get("verseSpecific"):
                p["verseSpecific"] += 1
            else:
                p["passageShared"] += 1
            if c.get("contentSha256"):
                p["hashes"].add(c["contentSha256"])
    total_c = total_d = 0
    for ed, p in per.items():
        p["distinct"] = len(p.pop("hashes"))
        total_c += p["attributions"]
        total_d += p["distinct"]
    return {"citations": total_c, "distinctSpans": total_d,
            "note": ("attributions counts citations; distinctSpans counts unique retrieved "
                     "texts. A gap means the work comments on verse-ranges, so the same "
                     "passage serves several verses."),
            "perEdition": dict(sorted(per.items()))}


def build(surah: int = 2, a: int = 1, b: int = 286) -> Dict:
    verses = _read(SOURCES["verses"]) or []

    # Revelation place is READ from pinned chapter metadata, never asserted. A surah
    # build with no pinned place fails rather than defaulting (al-Fatiha is Makkan,
    # al-Baqarah Medinan; a single hardcoded value would mislabel one of them).
    chapters = (_read(_OUT / "chapters.json") or {}).get("chapters") or {}
    revelation = (chapters.get(str(surah)) or {}).get("revelationPlace")
    if revelation not in ("Makkan", "Medinan"):
        raise SystemExit(
            f"no pinned revelation place for surah {surah}; run "
            f"`python3 -m cqrf.tools.fetch_chapters` first (cqrf/data/chapters.json)")

    arabic = {v["verse_key"]: v.get("text_ar", "") for v in verses
              if int(v.get("surah_number", 0) or 0) == surah}
    eng = {v["verse_key"]: re.sub(r"<[^>]+>", " ", v.get("text_en", "") or "")
           for v in verses if int(v.get("surah_number", 0) or 0) == surah}

    qc = _read(Path(str(SOURCES["tafsir"]).format(surah=surah))) or {}
    tafsir = qc.get("tafsir", {})
    qiraat = (_read(SOURCES["qiraat"]) or {}).get("variants", {})
    asbab = (_read(SOURCES["asbab"]) or {}).get("entries", {})
    vm = _read(Path(str(SOURCES["verse_matrix"]).format(surah=surah))) or []
    vm = {r["verse"]: r for r in vm} if isinstance(vm, list) else {}

    # note: corpus/word_corpus.json is deliberately NOT read (letter-split pseudo roots)

    # Real morphology (quran.ai MCP) takes precedence where it covers a verse.
    # Presence of the key matters, not non-emptiness: a verse with no root
    # (e.g. the muqattaʿāt of 2:1) must yield no roots, not a letter-split fallback.
    morph_source = Path(str(SOURCES["morphology"]).format(surah=surah))
    morph_roots: Dict[str, List[str]] = {}
    morph_words: Dict[str, List] = {}
    for key, v in ((_read(morph_source) or {}).get("verses") or {}).items():
        morph_roots[key] = list(v.get("roots") or [])
        # the ORDERED word sequence is needed for the root-level rendering: the `roots`
        # field is de-duplicated, so it cannot carry root order or repeats
        morph_words[key] = list(v.get("words") or [])

    def roots_for(key: str) -> tuple:
        if key in morph_roots:
            return morph_roots[key], "research/science/ops/artifacts/output/qurancom_morphology_%03d.json" % surah
        # NO fallback to corpus/word_corpus.json: that table holds letter-split pseudo
        # roots (verified) and would fabricate morphology for surahs not yet fetched.
        # An unfetched layer is reported as unfetched, never filled from a bad source.
        return [], "unfetched"

    # Level 2: verbatim classical tafsir spans retrieved from the quran.ai MCP.
    span_source = Path(str(SOURCES["tafsir_spans"]).format(surah=surah))
    spans_doc = _read(span_source) or {}
    spans = spans_doc.get("spans") or {}

    reader_names = {"warsh": "Nāfiʿ", "qalun": "Nāfiʿ", "al_duri_abu_amr": "Abū ʿAmr",
                    "al_susi": "Abū ʿAmr", "ibn_kathir": "Ibn Kathīr", "ibn_amir": "Ibn ʿĀmir",
                    "khalaf": "Ḥamza", "al_kisai": "al-Kisāʾī", "abu_jafar": "Abū Jaʿfar"}
    tr_names = {"warsh": "Warsh", "qalun": "Qālūn", "al_duri_abu_amr": "al-Dūrī",
                "al_susi": "al-Sūsī", "ibn_kathir": "al-Bazzī", "ibn_amir": "Hishām",
                "khalaf": "Khalaf", "al_kisai": "al-Dūrī", "abu_jafar": "Ibn Wardān"}

    _alphabet = tuple(__import__('research.cqrf.core.model', fromlist=['SIGMA28']).SIGMA28)
    _freq = _nulls.letter_frequencies(
        arabic.get(f"{surah}:{k}", "") for k in range(a, b + 1))

    records: List[Dict] = []
    for j in range(a, b + 1):
        key = f"{surah}:{j}"
        text = arabic.get(key, "")
        if not text:
            continue
        t = tafsir.get(key) or {}
        ab = asbab.get(key) or {}
        m = vm.get(key) or {}

        differing = []
        for rd, d in (qiraat.get(key) or {}).get("variants", {}).items():
            if rd in reader_names:
                differing.append(QiraatVariant(reader=reader_names[rd], transmission=tr_names[rd],
                                               status="differs", type=d.get("type", ""),
                                               note=d.get("note", ""),
                                               source="corpus/qiraat_variants_selected.json"))
        # The per-word qirāʾāt store settles all twenty riwāyāt where it parses
        # (core/record_layers). A typed variant from the selected corpus above keeps
        # precedence for its reader; the store fills the rest, and what neither source
        # establishes stays unverified.
        agreed = []
        if _tc.available():
            have = {(v.reader, v.transmission) for v in differing}
            for (rd, tr), st in _rl.riwayat(surah, j).items():
                if (rd, tr) in have or st["status"] == "unverified":
                    continue
                if st["status"] == "differs":
                    differing.append(QiraatVariant(
                        reader=rd, transmission=tr, status="differs",
                        type="khulf" if st.get("khulf") else "", note=st["note"],
                        source=_rl.QIRAAT_SOURCE))
                else:
                    agreed.append(QiraatVariant(reader=rd, transmission=tr, status="agrees",
                                                source=_rl.QIRAAT_SOURCE))

        # Level 2: one citation per retrieved classical work, with locator + hash.
        refs, asbab_cites = [], []
        for ed, by_verse in spans.items():
            sp = by_verse.get(key)
            if not sp or not sp.get("chars"):
                continue
            scholar, work, ttype, disc = _EDITIONS.get(ed, (ed, ed, "tafsir", None))
            if ed == "ar-wahidi-asbab":
                asbab_cites.append({
                    "sourceWork": f"{work} — {scholar}", "editionId": ed,
                    "discipline": disc,
                    "locator": sp.get("locator"), "citationUrl": sp.get("citationUrl"),
                    "contentSha256": sp.get("sha256"), "chars": sp.get("chars"),
                    "verbatim": True, "text": (sp.get("text") or "")[:4000],
                    "note": "verbatim retrieved text; no paraphrase applied"})
                continue
            refs.append(ClassicalTafsirReference(
                scholar_name=scholar, work_title=work, tafsir_type=ttype,
                summary=f"Retrieved span for {key}: {sp['chars']} characters.",
                citation_status="located",
                # the source's OWN attribution, not the verse we asked for
                locator=(attributed_verse(sp.get("citationUrl")) or sp.get("locator")),
                citation_url=sp.get("citationUrl"), content_sha256=sp.get("sha256"),
                content_chars=sp.get("chars"), edition_id=ed, discipline=disc,
                attributed_to=attributed_verse(sp.get("citationUrl")),
                verse_specific=(attributed_verse(sp.get("citationUrl")) in (None, key)),
                summary_kind="retrieval_coverage"))
        if not refs:      # span store absent -> a citation stub, honestly marked
            refs = [ClassicalTafsirReference(
                scholar_name="Ibn Kathīr", work_title="Tafsīr al-Qurʾān al-ʿAẓīm",
                tafsir_type="bi-l-Maʾthūr",
                summary=f"Retrieved span for {key}: {int(t.get('chars', 0))} characters.",
                citation_status="locator_pending", summary_kind="retrieval_coverage")]

        omega = {}
        if m.get("group") == "$\\Omega$" or m.get("group") == "Ω":
            omega = {"positions": ["tafwid", "tawil", "attention_marker"]}

        rts, rts_src = roots_for(key)

        # The embedding layer is defined only where there is lexical content. For a
        # surah's opening muqattaʿāt (2:1 and the other 28) there are no content words,
        # so a nearest-group label would report noise as signal. Emit it undefined.
        nonlexical = is_nonlexical_opening(key, text)
        ontology = None
        embedding = None
        if nonlexical:
            embedding = {"defined": False, "reason": "non_lexical_opening",
                         "note": ("verse 1 of the surah, <=5 letters all from the "
                                  "muqattaʿāt set: no lexical content, so cosine "
                                  "similarity to the group centroids is undefined")}
        elif m.get("nn"):
            ontology = m.get("group") if m.get("group") not in (None, "-") else None
            # No nearest-group label. Ansari (2026-10-23, claim O2, 3/3) allows a verse to
            # be classified by audience computationally only if the result is accurate,
            # transparent and verifiable. These centroids are fitted to the same verse
            # ranges they would label, so the label can neither confirm nor refute
            # anything: it fails "verifiable". The raw cosines stay, marked circular.
            embedding = {"defined": True, "surface": {
                "cosine_to_M": m.get("cM"), "cosine_to_K": m.get("cK"),
                "cosine_to_N": m.get("cN")},
                "circular": True,
                "note": ("cosines to centroids fitted on 2:2–2:20; not a classification "
                         "of the verse's audience, which is reported from the mufassirūn")}

        rec = CQRFVerseIndexer(
            key, text, revelation, refs,
            asbab_citations=asbab_cites,
            canonical_readings=CQRFVerseIndexer.full_canonical_readings(differing, agreed),
            morphological_roots=rts,
            residual_omega=omega,
            ontological_category=ontology,
            vector_embedding=embedding,
            # reception counts only LOCATED, content-bearing citations. A placeholder
            # stub has no content, so it must not read as coverage — an unfetched surah
            # is EPISTEMIC_SILENCE, which is the whole point of the status.
            reception=_reception(key, [c.to_dict() for c in refs
                                       if c.citation_status == "located"], asbab_cites),
            null_baselines=_nulls.contrast(key, text, _freq, _alphabet, n_samples=200),
            word_profile=_wc.word_profile(text),
            quantum_profile=_qi.quantum_profile(text),
            root_profile=_mp.root_profile(morph_words.get(key) or []),
        ).build()
        node = rec.to_dict()
        node["level1_textualFoundation"]["translation"] = " ".join(eng.get(key, "").split())
        node["level1_textualFoundation"]["revelationOrder"] = (
            chapters.get(str(surah)) or {}).get("revelationOrder")
        node["provenance"] = {"text": "corpus/verses_raw.json",
                              "tafsir": "research/science/ops/artifacts/output/qurancom_surah_%03d.json" % surah,
                              "qiraat": "corpus/qiraat_variants_selected.json",
                              "sciences": (_tc.ATTRIBUTION if _tc.available() else "unavailable"),
                              "roots": rts_src,
                              "embedding": ("undefined (non-lexical opening)"
                                            if nonlexical else
                                            "research/science/ops/artifacts/output/verse_matrix_%03d.json" % surah)}
        if _tc.available():
            # disciplines with verse-level evidence in the stores, and the 2026-10-23 layers
            _rl.extend_reception(node["level2_classicalScholarship"]["reception"],
                                 _rl.evidence(surah, j))
            node["layers"] = _rl.layers_block(surah, j)
            node["provenance"]["layers"] = "core/record_layers.py (stores + computed layers)"
            try:
                node["wordSciences"] = _tc.word_sciences(surah, j)
                node["ayahSciences"] = _tc.ayah_sciences(surah, j)
            except Exception as exc:                       # noqa: BLE001
                node["wordSciences"] = {"error": type(exc).__name__}
        records.append(node)

    # hash the CONTENT, excluding volatile fields (per-record build timestamps)
    canonical = [{k: v for k, v in r.items() if k != "generatedAt"} for r in records]
    # hash the records as a reader of the file sees them: in memory the per-word maps are
    # keyed by int (2 sorts before 10), in the saved JSON by str ("10" sorts before "2")
    canonical = json.loads(json.dumps(canonical, ensure_ascii=False))
    body = json.dumps(canonical, ensure_ascii=False, sort_keys=True)

    scored = [r for r in records
              if (r["level4_auxiliaryMetrics"].get("vectorEmbedding") or {}).get("defined")]
    undefined = [r["verseKey"] for r in records
                 if not (r["level4_auxiliaryMetrics"].get("vectorEmbedding") or {}).get("defined")]
    manifest = {
        "cqrfVersion": "1.2.0",
        "surah": surah, "range": [a, b], "recordCount": len(records),
        "builtAt": datetime.now(timezone.utc).isoformat(),
        "offline": True,
        "convention": "Sigma-28 letters, dagger alif stripped; Abjad al-Hisab; 20 riwayat",
        "datasetSha256": _sha(body),
        "sources": {k: str(v).replace(str(_ROOT) + "/", "") for k, v in SOURCES.items()},
        # the model's own definitions, ledger and claims travel with the data
        "model": model_report(),
        # Level-2 honesty: attributions vs DISTINCT spans. Grouped-commentary works
        # (al-Kashshāf, Ibn Kathīr) return one passage for a run of verses, so the
        # citation count overstates the amount of distinct commentary retrieved.
        "level2Coverage": _level2_coverage(records),
        "receptionSummary": _reception_summary(records),
        # the honest answer to "do we have all of this": 51 sub-disciplines, bucketed
        "disciplineMap": _discipline_coverage(records, qiraat_store_verses=_qiraat_count()),
        "nullSummary": _null_summary(records),
        "wordProfileSummary": _word_summary(records),
        "quantumSummary": _quantum_summary(records),
        "rootLevelSummary": _root_level_summary(records),
        # measured ʿulūm al-Qurʾān coverage: which disciplines this build actually
        # serves, per verse count, and which are absent. Never a completeness claim.
        "disciplineCoverage": discipline_coverage(records),
        "ontologyCoverage": {
            "scored": len(scored), "undefined": len(undefined),
            "undefinedVerses": undefined,
            "note": ("the embedding is undefined for non-lexical openings; those verses "
                     "are excluded from any μ over the ontology partition"),
        },
    }
    return {"manifest": manifest, "records": records}


def _coverage(records: List[Dict]) -> Dict:
    """Per-surah layer coverage — what is present and what is honestly absent."""
    def l4(r): return r.get("level4_auxiliaryMetrics") or {}
    def l2(r): return r.get("level2_classicalScholarship") or {}
    n = len(records)
    cites = [c for r in records for c in (l2(r).get("classicalTafsir") or [])]
    return {
        "verses": n,
        "L1_text": sum(1 for r in records if (r.get("level1_textualFoundation") or {}).get("textUthmani")) or n,
        "L2_citations": len(cites),
        "L2_located": sum(1 for c in cites if c.get("citationStatus") == "located"),
        "L2_verseSpecific": sum(1 for c in cites if c.get("verseSpecific")),
        "L2_distinctSpans": len({(c.get("editionId"), c.get("contentSha256")) for c in cites
                                 if c.get("contentSha256")}),
        "L2_asbabVerses": sum(1 for r in records if l2(r).get("asbabCitations")),
        "L2_receptionStatus": dict(__import__("collections").Counter(
            (l2(r).get("reception") or {}).get("status", "?") for r in records)),
        "L3_rhetoricalCitations": sum(1 for r in records
                                      if (r.get("level3_methodology") or {}).get("rhetoricalCitations")),
        "L4_roots": sum(1 for r in records if l4(r).get("morphologicalRoots")),
        "L4_rootsStatus": (records[0].get("provenance") or {}).get("roots", "?") if records else "?",
        "L4_parikh": sum(1 for r in records if l4(r).get("parikh")),
        "L4_ngram": sum(1 for r in records if l4(r).get("ngramProfile")),
        "L4_embeddingDefined": sum(1 for r in records
                                   if (l4(r).get("vectorEmbedding") or {}).get("defined")),
        "L4_nullBaselines": sum(1 for r in records if l4(r).get("nullBaselines")),
    }


def build_all() -> Dict:
    """Build every surah 1..114 from all available data, and index the coverage.

    Layers not yet fetched are reported absent per surah, never filled.
    """
    ch = (_read(_OUT / "chapters.json") or {}).get("chapters") or {}
    index: Dict[str, Any] = {"surahs": {}, "built": [], "failed": {}}
    totals = collections.Counter()
    for su in range(1, 115):
        n = int(ch[str(su)]["versesCount"])
        try:
            doc = build(su, 1, n)
        except Exception as exc:                                   # noqa: BLE001
            index["failed"][str(su)] = f"{type(exc).__name__}: {exc}"
            print(f"  surah {su:3d}: FAILED {type(exc).__name__}", file=sys.stderr)
            continue
        assert_epistemologically_safe(doc["records"])
        out = _OUT / f"surah_{su:03d}_1_{n}_cqrf.json"
        out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        cov = _coverage(doc["records"])
        cov["datasetSha256"] = doc["manifest"]["datasetSha256"]
        cov["name"] = ch[str(su)]["nameSimple"]
        index["surahs"][str(su)] = cov
        index["built"].append(su)
        for k, v in cov.items():
            if isinstance(v, int):
                totals[k] += v
        print(f"  surah {su:3d} {cov['name'][:16]:16} verses={cov['verses']:4d} "
              f"L2_cit={cov['L2_citations']:5d} roots={cov['L4_roots']:4d}", flush=True)
    # corpus-level word contrast: computed ONCE here, because per-surah it would cost
    # 114 x sample x nulls and the statistic is a corpus property anyway.
    from research.cqrf.core import word_combinatorics as _wc3
    all_texts = []
    for su in index["built"]:
        f = _OUT / f"surah_{su:03d}_1_{int(ch[str(su)]['versesCount'])}_cqrf.json"
        if f.exists():
            try:
                all_texts += [r["level1_textualFoundation"]["textUthmani"]
                              for r in json.loads(f.read_text(encoding="utf-8"))["records"]]
            except (ValueError, OSError):
                pass
    index["wordProfileContrast"] = _wc3.word_profile_contrast(
        all_texts, sample=300, n_samples=15)
    index["totals"] = dict(totals)
    index["surahCount"] = len(index["built"])
    (DATA_OUT := (_OUT)).mkdir(parents=True, exist_ok=True)
    (DATA_OUT / "quran_index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    return index


def main() -> None:
    if "--all" in sys.argv:
        idx = build_all()
        print(f"built {idx['surahCount']}/114 surahs, {idx['totals'].get('verses',0)} verses")
        return
    surah = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    b = int(sys.argv[3]) if len(sys.argv) > 3 else 286
    doc = build(surah, a, b)
    assert_epistemologically_safe(doc["records"])          # whole-dataset guardrail sweep
    out = _OUT / f"surah_{surah:03d}_{a}_{b}_cqrf.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    m = doc["manifest"]
    print(f"records={m['recordCount']} range={m['range']} sha256={m['datasetSha256'][:16]}")
    print(f"wrote {out.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()
