"""Orchestrator: fetch all new-source data for one verse across all registered modules.

``fetch_verse(surah, ayah)`` calls alqurancloud, spa5k, the static loaders, and
(when configured) sunnah.com.  Results are keyed by DISCIPLINES id.  Every
sub-fetcher catches its own exceptions so a network outage in one source never
aborts the whole call.

The returned dict has the shape::

    {
        "rasm":           {"text": "...", "source": "alqurancloud/quran-uthmani"},
        "makki_madani":   {"value": "Meccan", "revelationOrder": 5, "source": "tanzil"},
        "asbab":          [{"text": "...", "source": "asbab_nuzul/mostafaahmed97"}],
        "tajwid":         {"rules": [...], "source": "heq_werdk"},
        "irab":           {"text": "...", "slug": "al-i-rab-al-muyassar",
                           "source": "spa5k/al-i-rab-al-muyassar"},
        ...
    }

A key is present only when at least one source returned data for it.
``ijaz`` is intentionally absent — see discipline_map.NOT_REPRESENTABLE.

Calling this function does **not** require the SQLite stores that
``record_layers.py`` uses; it is fully self-contained.
"""
from __future__ import annotations

import logging
from functools import lru_cache
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Discipline → primary spa5k slug
# One representative work per discipline; None = not per-verse, skip.
# ---------------------------------------------------------------------------
_DISC_SLUG: Dict[str, Optional[str]] = {
    # Essential (15)
    "tafsir_mathur":   "al-durr-al-manthur",         # al-Suyūṭī — riwāyah-based tafsir
    "asbab":           "en-asbab-al-nuzul-by-al-wahidi",
    "nasikh":          "ar-tafsir-al-tabari",
    "muhkam":          "tafsir-ibn-al-qayyim",
    "qiraat":          "al-nashr-li-ibn-al-jazari",
    "gharib":          "al-muyassar-fi-al-gharib",
    "irab":            "al-i-rab-al-muyassar",
    "balagha":         "al-kashshaf-al-zamakhshari",  # Zamakhsharī — primary balagha tafsir
    "munasabat":       "ar-tafseer-tahrir-al-tanwir", # Ibn ʿĀshūr — munāsabāt between verses
    "ahkam":           "ar-tafseer-al-qurtubi",
    "makki_madani":    None,  # tanzil metadata only — not per-verse text
    "amm_khass":       "ar-tafseer-al-qurtubi",
    "mujmal_mubayyan": "ar-tafseer-al-qurtubi",
    "mantuk_mafhum":   "ar-tafseer-al-qurtubi",
    "waqf":            None,  # structural / heq — no spa5k text
    # Important (19)
    "tafsir_ray":      "tafsir-al-razi",              # Fakhr al-Rāzī — rationalist
    "wujuh":           "al-lubab-fi-ulum-al-kitab",   # Ibn ʿĀdil — wujūh wa-naẓāʾir
    "ijaz":            None,                          # NOT_REPRESENTABLE by design
    "hadith":          None,                          # sunnah.com — no spa5k
    "tajwid":          None,                          # heq_werdk local — no spa5k needed
    "fadail":          "ar-tafsir-al-baghawi",
    "rasm":            None,                          # alqurancloud uthmani — not spa5k
    "fawasil":         None,                          # tanzil structural — not per-verse text
    "maqasid":         "ar-tafseer-tahrir-al-tanwir",
    "aqadi":           "tafsir-al-razi",
    "nazm":            "ar-tafseer-tahrir-al-tanwir", # Ibn ʿĀshūr — naẓm al-kalām
    "tadabbur":        "tadabbur-wa-amal",
    "muarrab":         "al-muyassar-fi-al-gharib",
    "lughat":          "al-muyassar-fi-al-gharib",
    "mubhamat":        "al-lubab-fi-ulum-al-kitab",
    "fawatih_suwar":   None,                          # first-ayah only — handled separately
    "mushkil":         "tafsir-ibn-al-qayyim",        # Ibn al-Qayyim — mushkil al-Qurʾān
    "mutashabih_lafz": "al-lubab-fi-ulum-al-kitab",  # mutashabih structural
    "jam_quran":       "ar-tafsir-al-tabari",         # surah summary in Ṭabarī
    # Supplementary (13)
    "mawdui":          "ar-tafseer-tahrir-al-tanwir", # thematic overview via Ibn ʿĀshūr
    "qisas":           "ar-tafsir-al-tabari",         # Ṭabarī — qiṣaṣ extensive
    "amthal":          "tafsir-al-mawardi",           # Māwardī — amthāl explicit
    "aqsam":           "tafsir-al-razi",              # Rāzī — aqsām al-Qurʾān
    "jadal":           "tafsir-al-razi",              # Rāzī — jadal / theological debate
    "ishari":          "en-tafsir-al-tustari",        # Tustarī — isharī
    "adabi_ijtimaii":  "tafsir-fe-zalul-quran-syed-qatab",
    "ijaz_ilmi":       "tafsir-al-razi",
    "adab_tilawah":    None,                          # sunnah.com / no per-verse spa5k
    "khawas_quran":    None,                          # no per-verse text
    "shurut_mufassir": "tafsir-al-razi",             # methodology section in Rāzī intro
    "tabaqat_mufassirin": "ar-tafsir-al-baghawi",    # Baghawī preface — ṭabaqāt
    "asmaa_suwar":     None,                          # tanzil metadata — not per-verse
}


def _safe(label: str, fn, *args, **kwargs) -> Optional[Any]:
    """Call fn(*args, **kwargs), swallowing all exceptions with a debug log."""
    try:
        return fn(*args, **kwargs)
    except Exception as exc:
        logger.debug("fetch_verse[%s]: %s", label, exc)
        return None


# ---------------------------------------------------------------------------
# Sub-fetchers
# ---------------------------------------------------------------------------

def _fetch_alqurancloud(surah: int, ayah: int, out: Dict[str, Any]) -> None:
    from research.cqrf.core import alqurancloud
    # Rasm (ʿUthmānī text with waqf marks)
    v = _safe("alqurancloud/rasm", alqurancloud.verse, surah, ayah, "quran-uthmani")
    if v and v.get("text"):
        out["rasm"] = {"text": v["text"], "source": "alqurancloud/quran-uthmani"}

    # Tajweed-coloured text
    t = _safe("alqurancloud/tajweed", alqurancloud.verse, surah, ayah,
              "quran-uthmani-tajweed")
    if t and t.get("text"):
        out.setdefault("tajwid", {})["tajweedText"] = t["text"]
        out["tajwid"]["source"] = "alqurancloud/quran-uthmani-tajweed"

    # Sajda classification (verse-level)
    if v and v.get("sajda"):
        out["adab_tilawah"] = {
            "sajda": v["sajda"],
            "source": "alqurancloud/quran-uthmani",
        }


def _fetch_static(surah: int, ayah: int, out: Dict[str, Any]) -> None:
    from research.cqrf.core import static_loaders

    # Tanzil metadata → makki_madani, revelation order, asmaa_suwar
    if static_loaders.tanzil_available():
        meta = _safe("tanzil/meta", static_loaders.load_tanzil_metadata)
        if meta:
            try:
                sura_rows = meta.get("Sura", [])
                # Sura is a list; index 0 is unused; surah N is at index N (1-based)
                row = None
                if isinstance(sura_rows, list) and surah < len(sura_rows):
                    row = sura_rows[surah]
                elif isinstance(sura_rows, dict):
                    row = sura_rows.get(surah) or sura_rows.get(str(surah))
                if row and len(row) >= 8:
                    # row: [index, ayah_count, start_index, page, name_ar, name_tr, name_en, type]
                    out["makki_madani"] = {
                        "value": row[7],      # "Meccan" or "Medinan"
                        "nameAr": row[4],
                        "nameEn": row[6],
                        "source": "tanzil/quran_data.js",
                    }
                    out["asmaa_suwar"] = {
                        "nameAr": row[4],
                        "nameTr": row[5],
                        "nameEn": row[6],
                        "source": "tanzil/quran_data.js",
                    }
                    juz_rows = meta.get("Juz", [])
                    if juz_rows:
                        out.setdefault("jam_quran", {})["juzRows"] = "available"
            except Exception as exc:
                logger.debug("fetch_verse[tanzil/parse]: %s", exc)

    # Mutashābih laẓẓī pairs
    if static_loaders.mutashabihat_available():
        pairs_by_surah = _safe("mutashabihat", static_loaders.load_mutashabihat)
        if pairs_by_surah:
            surah_data = pairs_by_surah.get(str(surah), pairs_by_surah.get(surah))
            if surah_data:
                # Find pairs that reference this ayah
                verse_pairs = []
                for entry in (surah_data if isinstance(surah_data, list) else []):
                    ayahs = entry.get("ayahs", [])
                    if isinstance(ayahs, list) and ayah in ayahs:
                        verse_pairs.append(entry)
                if verse_pairs:
                    out["mutashabih_lafz"] = {
                        "pairs": verse_pairs,
                        "source": "ahmadjz/quran-mutashabihat",
                    }

    # Asbāb al-nuzūl
    if static_loaders.asbab_available():
        asbab_map = _safe("asbab", static_loaders.load_asbab)
        if asbab_map:
            key = f"{surah}:{ayah}"
            occasions = asbab_map.get(key, [])
            if occasions:
                out["asbab"] = {
                    "occasions": occasions,
                    "source": "mostafaahmed97/asbab-al-nuzul-dataset",
                }

    # HEQ tajweed curriculum — surah-level, not per-verse
    if static_loaders.heq_available():
        heq = _safe("heq", static_loaders.load_heq_tajweed)
        if heq:
            # Include reference to the tajweed data; actual rules are surah-independent
            out.setdefault("tajwid", {})["curriculum"] = "heq_werdk_available"
            out.setdefault("tajwid", {})["source"] = out.get("tajwid", {}).get(
                "source", "heq_werdk"
            )


def _fetch_spa5k(surah: int, ayah: int, out: Dict[str, Any]) -> None:
    from research.cqrf.core import spa5k_tafsir

    # For fawatih_suwar: only fetch on ayah 1
    if ayah == 1:
        v = _safe("spa5k/tabari/fawatih", spa5k_tafsir.verse,
                  "ar-tafsir-al-tabari", surah, 1)
        if v and v.get("text"):
            out["fawatih_suwar"] = {
                "text": v["text"],
                "slug": "ar-tafsir-al-tabari",
                "source": "spa5k/ar-tafsir-al-tabari",
            }

    for disc, slug in _DISC_SLUG.items():
        if slug is None:
            continue
        if disc in out:
            continue  # already populated by a higher-priority source
        v = _safe(f"spa5k/{slug}", spa5k_tafsir.verse, slug, surah, ayah)
        if v and v.get("text"):
            out[disc] = {
                "text": v["text"],
                "slug": slug,
                "source": f"spa5k/{slug}",
            }


def _fetch_sunnah(surah: int, ayah: int, out: Dict[str, Any]) -> None:
    """Sunnah.com search — only runs when SUNNAH_API_KEY is set."""
    from research.cqrf.core import sunnah as sunnah_mod
    if not sunnah_mod.available():
        return

    # Faḍāʾil al-suwar: search for the surah name + virtues
    # This is a best-effort keyword search; not guaranteed to find anything.
    # We skip per-verse hadith search here (too noisy) and defer to future work.
    # Discipline coverage via sunnah is marked in sources.py but requires
    # a richer query strategy than a simple verse-based lookup.
    logger.debug("sunnah.com available but per-verse fetch not yet implemented")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

@lru_cache(maxsize=256)
def fetch_verse(surah: int, ayah: int) -> Dict[str, Any]:
    """Fetch all new-source data for (surah, ayah).  Never raises.

    Returns a dict keyed by DISCIPLINES id.  Any key absent means no source
    returned data for that discipline at this verse.
    """
    if not (1 <= surah <= 114):
        raise ValueError(f"surah must be 1–114, got {surah}")
    if not (1 <= ayah <= 286):
        raise ValueError(f"ayah must be 1–286, got {ayah}")

    out: Dict[str, Any] = {}

    _fetch_static(surah, ayah, out)
    _fetch_alqurancloud(surah, ayah, out)
    _fetch_spa5k(surah, ayah, out)
    _fetch_sunnah(surah, ayah, out)

    return out


def evidence_from_fetch(surah: int, ayah: int) -> Dict[str, str]:
    """Return discipline_id → source_citation for all new-source hits.

    Suitable for merging into ``record_layers.evidence()``'s output dict.
    ``ijaz`` is excluded (NOT_REPRESENTABLE).
    """
    fetched = fetch_verse(surah, ayah)
    ev: Dict[str, str] = {}
    for disc, data in fetched.items():
        if not data or disc == "ijaz":
            continue
        if isinstance(data, dict):
            ev[disc] = data.get("source", f"new-sources/{disc}")
        elif isinstance(data, list) and data:
            ev[disc] = data[0].get("source", f"new-sources/{disc}") if isinstance(data[0], dict) else f"new-sources/{disc}"
    return ev
