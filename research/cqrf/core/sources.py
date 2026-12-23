"""Every connector in one registry: what it provides, which layers it feeds, is it live.

The framework grew connectors one at a time — quran.com, tafsir.app, surahapp, Turath,
Kalimat, Ansari, the Quran Foundation OAuth client, plus five local stores. Nothing listed
them together, so "do we have a source for X?" was answered by reading code. This module is
that list, and `health()` checks it.

    from research.cqrf.core import sources
    sources.health()                  # local stores checked always; network opt-in
    sources.health(network=True)      # also probe the live endpoints
    sources.by_layer("naskh")         # every connector that feeds a layer
    sources.by_discipline("waqf")     # every connector that feeds a DISCIPLINES id

Design rules, learned the hard way in this repository:

  * an unavailability is reported with its reason — "no key", "403", "not fetched" — never
    as an empty success, because "no data" and "not authorised" are different facts;
  * a connector that needs a credential says which variable and where to get it;
  * a connector known to be refused (mcp.quran.ai answers nginx 403 from here) is listed
    with that status rather than quietly dropped.
  * new entries carry a `disciplines` field: a list of DISCIPLINES ids from model.py that
    this source directly supports.  Every id in that list is validated by
    test_sources_disciplines_reference_real_ids in test_sources_integration.py.
  * session-only MCPs (mcp__quran__*, mcp__tafsir__*) are registered here for
    documentation purposes; they cannot be called from Python pipeline code.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[3]
CQRF_DATA = Path(__file__).resolve().parents[1] / "data"


def _exists(p: Path) -> bool:
    return p.exists()


def _dir_count(p: Path, pattern: str = "*.json") -> int:
    """Recursive: the stores are nested per work (alrazi/001.json), so a single-level
    glob reported three populated stores as empty."""
    return len(list(p.rglob(pattern))) if p.is_dir() else 0


# ---------------------------------------------------------------------------
# Local stores: always testable, no network.
LOCAL: Dict[str, Dict[str, Any]] = {
    "quran_tafsircenter": {
        "path": ROOT / "data" / "external" / "quran_tafsircenter.db",
        "provides": ["verse text", "i'rāb", "ṣarf", "tajwīd", "qirā'āt", "rasm",
                     "word meanings", "asbāb (201)", "five tafsīr works"],
        "layers": ["tafsir", "irab", "tajweed", "qiraat", "asbab", "gharib", "usulSignals"],
        "licence": "CC BY 4.0 (Tafsir Center)",
    },
    "tafsir_app_spans": {
        "path": ROOT / "research" / "data" / "tafsir_app",
        "provides": ["8 classical works per verse", "printed pagination"],
        "layers": ["tafsir", "balagha", "kalam", "maqasid", "munasabat", "ahkam"],
    },
    "tafsir_app_json": {
        "path": ROOT / "research" / "data" / "tafsir_app_json",
        "provides": ["aḥkām works (al-Jaṣṣāṣ, Ibn al-ʿArabī)", "Makkī al-Īḍāḥ",
                     "al-Kirmānī", "four lexicons"],
        "layers": ["ahkam", "naskh", "tawjih", "gharib"],
    },
    "classical_families": {
        "path": ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data"
                / "classical_corpus.json",
        "provides": ["naskh (Ibn Ḥazm)", "wujūh", "amthāl", "qiṣaṣ"],
        "layers": ["naskh", "wujuh", "amthal", "qisas"],
    },
    "naskh_makki": {
        "path": CQRF_DATA / "naskh_makki.json",
        "provides": ["466 determinations from Makkī's al-Īḍāḥ, with stance"],
        "layers": ["naskh"],
    },
    "waqf_tiers_snapshot": {
        "path": CQRF_DATA / "waqf_tiers_snapshot.json",
        "provides": ["tiers from Manāzil al-Qurʾān fī al-Wuqūf, with page"],
        "layers": ["waqf"],
    },
    "hadith_cache": {
        "path": ROOT / "research" / "data" / "hadith_cache",
        "provides": ["7 collections, two numbering systems"],
        "layers": ["hadith"],
    },
    "family_scans": {
        "path": ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "sources"
                / "cache",
        "pattern": "*.xml",
        "provides": ["OCR scans for the classical families"],
        "layers": ["wujuh", "amthal", "qisas"],
    },
    # ---- New stores (2026-12-23 integration pass) ---------------------------
    "tanzil": {
        "path": ROOT / "data" / "external" / "tanzil",
        "provides": ["Uthmānic text with waqf marks", "Uthmanic-simple", "revelation metadata"],
        "layers": ["waqf", "rasm", "fawasil", "makki_madani"],
        "disciplines": ["waqf", "rasm", "fawasil", "makki_madani", "asmaa_suwar"],
        "licence": "Permissive (Tanzil Project; attribution required)",
        "obtain": (
            "python -m research.cqrf.core.download_sources tanzil  "
            "# downloads quran-uthmani.xml and quran_metadata.json from tanzil.net"
        ),
    },
    "mutashabihat": {
        "path": ROOT / "data" / "external" / "mutashabihat",
        "provides": ["similar-sounding verse pairs, verse-keyed JSON"],
        "layers": ["mutashabih"],
        "disciplines": ["mutashabih_lafz"],
        "licence": "CC0 (ahmadjz/quran-mutashabihat)",
        "obtain": "python -m research.cqrf.core.download_sources mutashabihat",
    },
    "asbab_dataset": {
        "path": ROOT / "data" / "external" / "asbab_nuzul",
        "provides": ["occasion-of-revelation per verse, CSV + JSON + plaintext"],
        "layers": ["asbab"],
        "disciplines": ["asbab"],
        "licence": "MIT (mostafaahmed97/asbab-al-nuzul-dataset)",
        "obtain": "python -m research.cqrf.core.download_sources asbab",
    },
    "heq_werdk": {
        "path": ROOT / "data" / "external" / "heq_werdk",
        "provides": ["tajweed rules JSON", "Uthmanic text", "waqf marks",
                     "fawātiḥ al-suwar dataset"],
        "layers": ["tajweed", "waqf", "fawasil"],
        "disciplines": ["tajwid", "waqf", "fawatih_suwar", "mutashabih_lafz"],
        "licence": "CC BY-NC 4.0 (HuzhaifaEqbal/HEQ-Werdk-Open) — research-only use confirmed",
        "obtain": "python -m research.cqrf.core.download_sources heq",
    },
}

# ---------------------------------------------------------------------------
# Network connectors.
NETWORK: Dict[str, Dict[str, Any]] = {
    "quran.com-rest": {
        "url": "https://api.quran.com/api/v4",
        "auth": None,
        "provides": ["Uthmānic text", "20 tafsīr editions", "126 translations"],
        "layers": ["tafsir", "text"],
        "status": "open",
    },
    "tafsir.app": {
        "url": "https://tafsir.app",
        "auth": None,
        "provides": ["per-verse classical works", "JSON endpoints", "whole-edition files"],
        "layers": ["tafsir", "balagha", "kalam", "maqasid", "munasabat", "ahkam", "naskh"],
        "status": "open",
    },
    "surahapp": {
        "url": "https://dev.surahapp.com/api/v1",
        "auth": None,
        "provides": ["18 projects", "counting schools", "ṣaḥīḥ asbāb", "i'rāb per word",
                     "taṣrīf", "tajwīd"],
        "layers": ["fawasil", "asbab", "irab", "sarf", "tajweed", "makki_madani"],
        "status": "open, throttles bursts",
    },
    "turath.io": {
        "url": "https://api.turath.io",
        "auth": None,
        "provides": ["classical corpus search", "whole-edition JSON by book id"],
        "layers": ["naskh", "wujuh", "amthal", "qisas", "fawasil", "waqf", "mutashabih"],
        "status": "open; search results vary between runs, so snapshots are pinned",
    },
    "kalimat": {
        "url": "https://api.kalimat.dev/api/v2",
        "auth": "KALIMAT_API_KEY (in .env)",
        "provides": ["ḥadīth with grade", "isnād text", "semantic search + filters"],
        "layers": ["hadith", "asbab"],
        "status": "live",
    },
    "ansari.chat": {
        "url": "https://mcp.ansari.chat/mcp",
        "auth": None,
        "provides": ["scholarly consultation", "ḥadīth pointers with grade",
                     "methodological rulings"],
        "layers": ["hadith", "method"],
        "status": "live (one tool, no resources)",
    },
    "quran-foundation": {
        "url": "https://apis.quran.foundation/content/api/v4",
        "auth": "QF_CLIENT_ID + QF_CLIENT_SECRET (in .env)",
        "provides": ["ḥadīth↔verse references", "qirāʾāt junctures", "answers"],
        "layers": ["hadith", "qiraat"],
        "status": "awaiting credentials; 401 without a JWT",
        "register": "https://dev-console.quran.foundation/projects/new",
    },
    "mcp.quran.ai": {
        "url": "https://mcp.quran.ai",
        "auth": None,
        "provides": ["quran.ai tool surface (fetch_tafsir, morphology, concordance)"],
        "layers": ["tafsir", "irab"],
        "status": "REFUSED from this network: nginx 403 on every request incl. /documentation",
    },
    # ---- New network connectors (2026-12-23 integration pass) ---------------
    "alquran.cloud": {
        "url": "https://api.alquran.cloud/v1",
        "auth": None,
        "provides": ["331 Quranic editions", "rasm (uthmani/simple/tajweed)",
                     "waqf marks (uthmani edition)", "6 Arabic tafsīrs", "qirāʾāt"],
        "layers": ["text", "waqf", "rasm", "tafsir", "qiraat"],
        "disciplines": ["rasm", "waqf", "qiraat", "tafsir_mathur", "fawasil"],
        "status": "open",
        "licence": "Public API (Al-Quran Cloud)",
    },
    "spa5k-tafsir-cdn": {
        "url": "https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@main",
        "auth": None,
        "provides": ["124 tafsīr works", "per-verse JSON on CDN; notable works: "
                     "al-Nāsikh li-Ibn al-Jazarī (qirāʾāt), Naẓm al-Durar al-Biqāʿī (naẓm), "
                     "al-Kashshāf al-Zamakhsharī (balāgha/jadal), Taḥrīr al-Tanwīr Ibn ʿĀshūr "
                     "(maqāṣid/adabī), al-Rāzī (ʿaqadī), Fī Ẓilāl Sayyid Quṭb (adabī ijtimāʿī), "
                     "al-Tustarī + al-Qushayrī + Kashānī (ishārī), tadabbur-wa-amal (tadabbur), "
                     "al-i-rab-al-muyassar + al-jadwal + i-rab-al-darwish (iʿrāb), "
                     "en-asbab-al-nuzul-by-al-wahidi (asbāb), al-muyassar-fi-al-gharib (gharīb), "
                     "al-Qurṭubī (aḥkām/amm-khāṣṣ), fath-al-bayan-al-qanuji (aḥkām)"],
        "layers": ["tafsir", "balagha", "maqasid", "munasabat", "ahkam", "naskh",
                   "irab", "qiraat", "ishari", "adabi", "tadabbur"],
        # Covers all disciplines except makki_madani / rasm / fawasil / waqf (structural data
        # from tanzil/alqurancloud) and ijaz (NOT_REPRESENTABLE by design in discipline_map.py).
        "disciplines": [
            # already-mapped
            "tafsir_mathur", "tafsir_ray", "ahkam", "gharib", "munasabat", "mushkil",
            "balagha", "jadal", "nazm", "mawdui", "qisas", "amthal", "aqsam",
            "tabaqat_mufassirin", "ijaz",
            # newly-mapped via specific works
            "irab",           # al-i-rab-al-muyassar, al-jadwal-fi-i-rab-al-quran,
                              # i-rab-al-quran-li-al-darwish, alrab-al-quran-li-da-as
            "qiraat",         # al-nashr-li-ibn-al-jazari, al-qira-at-al-mawsoo-ah
            "nasikh",         # naskh sections in al-Ṭabarī, Ibn Kathīr, al-Rāzī, al-Qurṭubī
            "aqadi",          # tafsir-al-razi, tafsir-al-alusi, tafsir-ibn-al-qayyim
            "maqasid",        # ar-tafseer-tahrir-al-tanwir (Ibn ʿĀshūr), tafsir-al-razi
            "ishari",         # en-tafsir-al-tustari, kashf-al-asrar, en-al-qushairi-tafsir,
                              # en-kashani-tafsir
            "adabi_ijtimaii", # tafsir-fe-zalul-quran-syed-qatab, ar-tafseer-tahrir-al-tanwir
            "tadabbur",       # tadabbur-wa-amal (dedicated work)
            "muarrab",        # al-muyassar-fi-al-gharib, asseraj-fi-bayan-gharib-alquran
            "lughat",         # al-muyassar-fi-al-gharib, tahlil-kalimat-al-qur-an
            "mubhamat",       # al-lubab-fi-ulum-al-kitab, al-Ṭabarī, Ibn Kathīr
            "fawatih_suwar",  # intro sections in every major tafsīr
            "amm_khass",      # ar-tafseer-al-qurtubi, fath-al-bayan-li-al-qanuji
            "mujmal_mubayyan",# al-Qurṭubī, al-Rāzī (uṣūl al-fiqh in tafsīr)
            "mantuk_mafhum",  # al-Qurṭubī, al-Rāzī
            "asbab",          # en-asbab-al-nuzul-by-al-wahidi (dedicated work), al-Wāḥidī
            "muhkam",         # covered in every major tafsīr
            "wujuh",          # mawsoo-at-al-tafsir-al-ma-thoor
            "fadail",         # fadāʾil sections in al-Baghawī, Ibn Kathīr, etc.
            "shurut_mufassir",# muqaddimāt of al-Ṭabarī, Ibn Kathīr, al-Rāzī
            "jam_quran",      # tafsīr introductions covering tarīkh al-Qurʾān
            "ijaz_ilmi",      # proto-scientific observations in al-Rāzī and modern works
            "adab_tilawah",   # sunnah-sourced sections in al-Qurṭubī, al-Nawawī references
            "khawas_quran",   # ruqyah/khawāṣṣ chapters in classical tafsīrs
        ],
        "status": "open",
        "licence": "MIT (spa5k/tafsir_api); note: tafsīr texts themselves retain their own licence",
    },
    "sunnah.com": {
        "url": "https://api.sunnah.com/v1",
        "auth": "SUNNAH_API_KEY (in .env — register free at https://sunnah.com/developers)",
        "provides": ["29 hadith collections", "narrator chains", "search"],
        "layers": ["hadith"],
        "disciplines": [
            "hadith",        # primary purpose
            "fadail",        # chapters on virtues of surahs/ayahs
            "adab_tilawah",  # manners of recitation (Ṣaḥīḥ Muslim, Bukhārī)
            "khawas_quran",  # ruqyah and special properties (al-Muʿawwidhatayn etc.)
            "asbab",         # supplementary — hadith narrating occasions of revelation
            "nasikh",        # hadith supporting abrogation rulings
            "jam_quran",     # hadith about Quranic compilation (Zayd b. Thābit, ʿUthmān)
            "ahkam",         # legal-ruling hadiths parallel to Quranic injunctions
            "tadabbur",      # prophetic dhikr/dua hadiths supporting reflection
        ],
        "status": "live",
        "register": "https://sunnah.com/developers",
    },
    "quranlab-corpus-graph": {
        "url": "https://huggingface.co/datasets/quranlab/islamic-corpus-graph",
        "auth": None,
        "provides": ["knowledge graph: verses ↔ hadith ↔ commentary by theme"],
        "layers": ["munasabat", "maqasid"],
        "disciplines": [
            "munasabat", "maqasid", "wujuh", "mawdui",
            "nazm",   # semantic verse networks encode structural ring-composition patterns
            "irab",   # corpus-graph nodes include morphological dependency edges
        ],
        "status": "open; no licence stated — research clone only, do not redistribute",
        "licence": "No licence stated (quranlab/islamic-corpus-graph)",
    },
    "r3genesi5-quran-bil-quran": {
        "url": "https://github.com/R3GENESI5/quran-bil-quran",
        "auth": None,
        "provides": ["root-based verse connections", "semantic verse families"],
        "layers": ["munasabat", "nazm"],
        "disciplines": [
            "munasabat", "nazm",
            "wujuh",   # root-based links surface polysemic wujūh/naẓāʾir patterns
        ],
        "status": "open; no licence stated — research clone only, do not redistribute",
        "licence": "No licence stated (R3GENESI5/quran-bil-quran)",
    },
    # Session-only MCP tools — not callable from Python pipeline code.
    "mcp__quran__session": {
        "url": "https://mcp.quran.ai",
        "auth": None,
        "provides": ["fetch_quran, fetch_translation, fetch_word_morphology, fetch_word_concordance,"
                     " fetch_word_paradigm, search_quran, fetch_tafsir, fetch_quran_metadata"],
        "layers": ["text", "tafsir", "irab", "morphology"],
        "disciplines": [
            # core linguistic tools
            "irab",           # fetch_word_morphology, fetch_word_paradigm
            "gharib",         # morphological analysis surfaces rare vocabulary
            "wujuh",          # fetch_word_concordance — all occurrences of a root
            "muarrab",        # concordance covers foreign-origin terms
            "lughat",         # dialect/register data via morphological corpus
            # tafsīr and meaning
            "tafsir_mathur",  # fetch_tafsir (multiple Arabic tafsīrs)
            "tafsir_ray",     # fetch_tafsir
            "tadabbur",       # interactive_study / reflective study mode
            "balagha",        # rhetorical patterns visible in concordance data
            # structural/metadata
            "makki_madani",   # fetch_quran_metadata
            "asmaa_suwar",    # fetch_quran_metadata
            "fawatih_suwar",  # fetch_quran_metadata covers opening verses
            "jam_quran",      # metadata covers compilation order
            "munasabat",      # search_quran for thematic links across verses
            "qiraat",         # fetch_quran with edition parameter
        ],
        "status": "session-only: available to Claude in interactive sessions; "
                  "not callable from Python pipeline code",
    },
    "mcp__tafsir__session": {
        "url": "https://mcp.tafsir.ai (Tafsir Center for Quranic Studies)",
        "auth": None,
        "provides": ["fetch_tafsir, fetch_ayah (with tajweed/iʿrāb), fetch_nuzool_reason,"
                     " get_qeraat_variants, analyze_word, find_root_occurrences, get_root_stats,"
                     " list_tafsir_sources, list_science_sources, fetch_surah_info,"
                     " search_in_tafsir, get_page_fawaed, get_surah_statistics"],
        "layers": ["tafsir", "asbab", "qiraat", "irab", "balagha", "munasabat"],
        # Covers virtually every discipline — it is a peer-reviewed multi-source
        # Quranic-science API; list_science_sources enumerates by discipline explicitly.
        "disciplines": [
            "tafsir_mathur", "tafsir_ray", "asbab", "qiraat", "asmaa_suwar",
            "tabaqat_mufassirin", "gharib",
            # added in comprehensive pass
            "irab",           # fetch_ayah with iʿrāb option, analyze_word
            "balagha",        # get_page_fawaed returns rhetorical analysis
            "munasabat",      # get_page_fawaed includes munāsabāt between verses
            "ahkam",          # legal tafsīrs available via list_science_sources
            "nasikh",         # naskh science source listing
            "muhkam",         # muḥkam/mutashābih classification in tafsīr data
            "mutashabih_lafz",# get_qeraat_variants + similar-phrase detection
            "wujuh",          # find_root_occurrences, get_root_stats
            "muarrab",        # analyze_word identifies non-Arabic vocabulary
            "lughat",         # dialect analysis in word-level tools
            "makki_madani",   # fetch_surah_info
            "fawatih_suwar",  # fetch_surah_info (opening-verse category)
            "jam_quran",      # surah-info includes compilation metadata
            "maqasid",        # thematic search + maqāṣid-focused tafsīrs
            "aqadi",          # ʿaqīdah tafsīrs via list_science_sources
            "ishari",         # ishārī tafsīrs available in source catalogue
            "adabi_ijtimaii", # modern adabī tafsīrs in catalogue
            "nazm",           # get_page_fawaed exposes structural ring-composition notes
            "jadal",          # apologetics/jadal sections in tafsīr
            "mawdui",         # thematic search across corpus
            "tadabbur",       # search_in_tafsir with reflective-study sources
            "mubhamat",       # mubhamāt science source
            "fadail",         # faḍāʾil al-suwar in source catalogue
            "adab_tilawah",   # adab al-tilāwah chapters
            "khawas_quran",   # khawāṣṣ chapters in classical tafsīrs
            "shurut_mufassir",# list_tafsir_sources exposes scholarly qualifications
            "amm_khass",      # uṣūl al-fiqh tafsīrs in science sources
            "mujmal_mubayyan",# ibid.
            "mantuk_mafhum",  # ibid.
            "ijaz",           # classical iʿjāz works in catalogue
            "ijaz_ilmi",      # modern ʿilmī tafsīrs
            "qisas",          # qiṣaṣ al-anbiyāʾ in tafsīr
            "amthal",         # amthāl al-Qurʾān sources
            "aqsam",          # aqsām al-Qurʾān
            "mushkil",        # mushkil al-Qurʾān sources
            "waqf",           # waqf marks available via fetch_ayah
            "rasm",           # rasm data in ayah retrieval
            "fawasil",        # fawāṣil from surah statistics
            "tajwid",         # fetch_ayah with tajweed option
        ],
        "status": "session-only: available to Claude in interactive sessions; "
                  "not callable from Python pipeline code",
    },
    "mcp__ansari__session": {
        "url": "https://api.ansari.chat/api/v2/mcp-complete",
        "auth": None,
        "provides": ["question-answering grounded in Quran + Hadith + classical scholars; "
                     "single tool: answer_islamic_question"],
        "layers": ["fiqh", "aqidah", "tafsir", "hadith"],
        # Synthesis tool — returns scholarly answers with citations; not raw structured data.
        # Covers jurisprudential and hermeneutical disciplines well.
        "disciplines": [
            "ahkam",          # Islamic legal rulings
            "nasikh",         # abrogation queries ("is verse X abrogated?")
            "amm_khass",      # general/specific distinction
            "mujmal_mubayyan",# mujmal/mubayyan queries
            "mantuk_mafhum",  # manṭūq/mafhūm queries
            "maqasid",        # higher objectives of Sharīʿah
            "aqadi",          # creedal questions
            "muhkam",         # muḥkam/mutashābih classification queries
            "hadith",         # hadith-based answers with isnād context
            "tadabbur",       # reflective/spiritual interpretation queries
            "ishari",         # ishārī tafsīr tradition answers
            "jam_quran",      # compilation history questions
            "shurut_mufassir",# conditions of a valid mufassir
            "adabi_ijtimaii", # social/literary exegesis queries
            "asbab",          # occasion of revelation queries
            "fadail",         # virtues of surahs queries
            "adab_tilawah",   # recitation etiquette queries
        ],
        "status": "session-only: available to Claude in interactive sessions; "
                  "not callable from Python pipeline code",
    },
}


def _local_status(key: str, spec: Dict[str, Any]) -> Dict[str, Any]:
    p: Path = spec["path"]
    if not p.exists():
        return {"status": "absent", "reason": "not fetched", "path": str(p)}
    if p.is_dir():
        n = _dir_count(p, spec.get("pattern", "*.json"))
        return {"status": "present" if n else "empty", "files": n, "path": str(p)}
    return {"status": "present", "bytes": p.stat().st_size, "path": str(p)}


def _probe(url: str, timeout: float = 12.0) -> Dict[str, Any]:
    import urllib.error
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0"},
                                 method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return {"status": "reachable", "http": r.status}
    except urllib.error.HTTPError as exc:
        return {"status": "reachable" if exc.code < 500 else "refused", "http": exc.code}
    except Exception as exc:                            # noqa: BLE001
        return {"status": "unreachable", "error": f"{type(exc).__name__}: {exc}"[:120]}


def health(*, network: bool = False) -> Dict[str, Any]:
    """Status of every connector. Local stores always; network only when asked."""
    local = {k: {**{kk: vv for kk, vv in v.items() if kk in ("provides", "layers", "licence")},
                 **_local_status(k, v)} for k, v in LOCAL.items()}
    net: Dict[str, Any] = {}
    for k, v in NETWORK.items():
        base = {"provides": v["provides"], "layers": v["layers"], "auth": v["auth"],
                "declared": v["status"]}
        if "register" in v:
            base["register"] = v["register"]
        if k == "kalimat":
            from . import kalimat as K
            base["status"] = "available" if K.available() else "no key"
        elif k == "quran-foundation":
            from . import qf_auth as Q
            base["status"] = "available" if Q.available() else "no credentials"
        elif k == "sunnah.com":
            from . import sunnah as SN
            base["status"] = "available" if SN.available() else "no key"
        elif "session-only" in v.get("status", ""):
            base["status"] = "session-only"
        elif network:
            base.update(_probe(v["url"]))
        else:
            base["status"] = v["status"]
        net[k] = base
    return {
        "local": local,
        "network": net,
        "localPresent": sum(1 for v in local.values() if v["status"] == "present"),
        "layersCovered": sorted({l for v in {**LOCAL, **NETWORK}.values() for l in v["layers"]}),
        "note": ("local status is checked every call; network status is the declared state "
                 "unless network=True. An absent connector is reported with its reason."),
    }


def by_layer(layer: str) -> Dict[str, List[str]]:
    """Every connector that feeds a layer, local and network."""
    out: Dict[str, List[str]] = {"local": [], "network": []}
    for name, spec in LOCAL.items():
        if layer in spec["layers"]:
            out["local"].append(name)
    for name, spec in NETWORK.items():
        if layer in spec["layers"]:
            out["network"].append(name)
    return out


def by_discipline(discipline_id: str) -> Dict[str, List[str]]:
    """Every connector whose `disciplines` list includes this DISCIPLINES id."""
    out: Dict[str, List[str]] = {"local": [], "network": []}
    for name, spec in LOCAL.items():
        if discipline_id in spec.get("disciplines", []):
            out["local"].append(name)
    for name, spec in NETWORK.items():
        if discipline_id in spec.get("disciplines", []):
            out["network"].append(name)
    return out


def all_discipline_ids() -> List[str]:
    """Every discipline id referenced across all sources (for validation)."""
    ids: List[str] = []
    for spec in {**LOCAL, **NETWORK}.values():
        ids.extend(spec.get("disciplines", []))
    return sorted(set(ids))
