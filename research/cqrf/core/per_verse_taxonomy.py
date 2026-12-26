"""Every verse analysed through every sub-discipline of the 51-row taxonomy.

The 51-row map answered "does the framework hold this discipline *at all*". That is a
corpus-level question. This module answers the **per-verse** one:

    for verse a and sub-discipline d:  does d apply to a, and with what evidence?

Seven per-verse verdicts, and every verdict is *derived from data*, never assigned:

  SERVED        a retrieved work tagged with d carries a span for this verse
  PRESENT       the verse carries the datum d measures (e.g. a root sequence, a sabab)
  APPLICABLE    d could apply, but no source for it covers this verse (silence)
  NOT_APPLICABLE d cannot apply to this verse for a structural reason (non-lexical)
  ABSENT        the framework holds no data for d at all — a corpus-level gap
  NOT_REPRESENTABLE d is a reader-state or juristic judgement; never a verse property
  BLOCKED       d is refused by design (iʿjāz scoring)

The distinction that matters: APPLICABLE vs NOT_APPLICABLE. "No asbāb for 2:3" is silence
(we hold the work, it has no entry here). "No roots for 2:1" is structural (the verse has
no lexical content). Collapsing them would misreport 86 surahs of unfetched commentary as
"the tradition says nothing".
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

SERVED = "served"
PRESENT = "present"
APPLICABLE = "applicable"
NOT_APPLICABLE = "not_applicable"
ABSENT = "absent"
NOT_REPRESENTABLE = "not_representable"
BLOCKED = "blocked"

VERDICTS = (SERVED, PRESENT, APPLICABLE, NOT_APPLICABLE, ABSENT, NOT_REPRESENTABLE, BLOCKED)


def _lookup(name: str) -> Dict[str, Any]:
    from .discipline_map import TAXONOMY
    for r in TAXONOMY:
        if r["name"] == name:
            return r
    raise KeyError(name)


def _held(record: Dict[str, Any], cited: Dict[str, Any]) -> Dict[str, tuple]:
    """Verdicts that this verse's own record settles, over the taxonomy's general note."""
    out: Dict[str, tuple] = {}
    layers = record.get("layers") or {}
    place = (record.get("level1_textualFoundation") or {}).get("revelationType")
    if place:
        out["Makkī wa Madanī"] = (PRESENT, f"recorded as {place}")
    if ((record.get("level2_classicalScholarship") or {}).get("asbabCitations")):
        out["Asbāb al-Nuzūl"] = (SERVED, "al-Wāḥidī, Asbāb al-Nuzūl: entry for this verse")
    elif (record.get("ayahSciences") or {}).get("asbabPresent"):
        out["Asbāb al-Nuzūl"] = (SERVED, "quran_tafsircenter.db · ayah_content_nozool")
    marks = layers.get("waqfMarks") or []
    if marks:
        out["Waqf wa al-Ibtidāʾ"] = (PRESENT, f"{len(marks)} pause marks in the printed muṣḥaf")
    faw = layers.get("fawasil") or {}
    if faw.get("letter"):
        out["ʿIlm al-Fawāṣil"] = (PRESENT, f"verse ends on {faw['word']}, letter {faw['letter']}")
    rasm = (record.get("wordSciences") or {}).get("rasm") or {}
    if rasm:
        out["Rasm al-Muṣḥaf"] = (SERVED, f"rasm notes on {len(rasm)} words")
    if (record.get("ayahSciences") or {}).get("tajweed"):
        out["Tajwīd"] = (SERVED, "a tajwīd note is held for this verse")
    taw = (layers.get("tawjih") or {}).get("status")
    if taw == "tawjih_present":
        out["Tawjīh al-Qirāʾāt"] = (PRESENT, "a tawjīh note is held for this verse")
    elif taw == "variants_without_tawjih":
        out["Tawjīh al-Qirāʾāt"] = (APPLICABLE, "readings differ here; no tawjīh note held")
    elif taw == "no_variant":
        out["Tawjīh al-Qirāʾāt"] = (NOT_APPLICABLE, "no variant recorded to explain")
    naskh = (layers.get("naskhLiterature") or {}).get("status")
    if naskh == "discussed_in_naskh_literature":
        out["Nāsikh wa al-Mansūkh"] = (SERVED, "discussed in the naskh works held; not determined here")
    elif naskh:
        out["Nāsikh wa al-Mansūkh"] = (APPLICABLE, "not discussed in the naskh works held")
    for name, key in (("Wujūh wa al-Naẓāʾir", "wujuh"), ("Amthāl al-Qurʾān", "amthal"),
                      ("Qaṣaṣ al-Qurʾān", "qisas")):
        recs = (cited.get(key) or {}).get("records") or []
        if recs:
            out[name] = (SERVED, f"{len(recs)} located references; see each record's citation status")
    return out


def analyse_verse(verse_key: str, record: Dict[str, Any], *,
                  words: Optional[List[Dict[str, Any]]] = None,
                  qiraat: Optional[Dict[str, Any]] = None,
                  crossref_degree: Optional[Dict[str, int]] = None,
                  has_tafsir: bool = True,
                  cited: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """One verdict per sub-discipline for one verse."""
    from .discipline_map import TAXONOMY

    l1 = record.get("level1_textualFoundation") or {}
    l2 = record.get("level2_classicalScholarship") or {}
    l3 = record.get("level3_methodology") or {}
    l4 = record.get("level4_auxiliaryMetrics") or {}
    rec = l2.get("reception") or {}
    per = rec.get("perDiscipline") or {}
    sources = rec.get("evidenceFromStores") or {}
    text = l1.get("textUthmani") or ""
    if not text:
        raise ValueError(f"{verse_key}: not a full CQRF record (no level1 text); "
                         "use core.verse_inputs.for_verse")
    from .model import nu
    letters = nu(text)
    nonlexical = len(letters) < 4
    roots = (l4.get("rootProfile") or {}).get("sequence") or []
    rows: List[Dict[str, Any]] = []

    def add(name: str, verdict: str, evidence: str, **extra) -> None:
        t = _lookup(name)
        if verdict == SERVED:            # name the work actually held, not the usual one
            evidence = sources.get(t.get("key")) or evidence
        rows.append({"layer": t["layer"], "discipline": name, "verdict": verdict,
                     "evidence": evidence, **extra})

    held = _held(record, cited or {})
    for t in TAXONOMY:
        n = t["name"]
        if n in held:
            add(n, *held[n]); continue
        key = t.get("key")
        bucket = t["bucket"]

        # ---- fixed buckets: no per-verse question to ask -------------------
        if bucket == NOT_REPRESENTABLE:
            add(n, NOT_REPRESENTABLE, t["note"]); continue
        if bucket == ABSENT:
            add(n, ABSENT, t["note"]); continue

        # ---- per-discipline rules ------------------------------------------
        if n == "Asbāb al-Nuzūl":
            if rec.get("asbab"):
                add(n, PRESENT, "a specific sabab is recorded for this verse")
            elif per.get("asbab") == "covered":
                add(n, APPLICABLE, "al-Wāḥidī retrieved; no entry for this verse")
            else:
                add(n, APPLICABLE, "no asbāb source retrieved for this corpus")

        elif n == "Aḥruf Sabʿah wa Qirāʾāt":
            qv = (qiraat or {}).get("variants") or {}
            if qv:
                add(n, PRESENT, f"{len(qv)} readers differ: {', '.join(sorted(qv))}",
                    types=sorted({d.get('type') for d in qv.values() if d.get('type')}))
            else:
                add(n, APPLICABLE, "no source consulted for this verse — not 'agrees'")

        elif n == "Mufradāt wa Gharīb al-Qurʾān":
            if per.get("gharib") == "covered":
                add(n, SERVED, "Ibn Qutaybah span retrieved for this verse")
            elif nonlexical:
                add(n, NOT_APPLICABLE, "non-lexical opening: no vocabulary to gloss")
            else:
                add(n, APPLICABLE, "Ibn Qutaybah holds no entry for this verse")

        elif n == "Naḥw wa Iʿrāb":
            if per.get("irab") == "covered":
                add(n, SERVED, "al-Baḥr al-Muḥīṭ span retrieved for this verse")
            elif nonlexical:
                add(n, NOT_APPLICABLE, "non-lexical: nothing to parse")
            else:
                add(n, APPLICABLE, "no grammatical work covers this verse")

        elif n == "Ishtiqāq wa Ṣarf":
            if roots:
                add(n, PRESENT, f"{len(roots)} roots from morphology: {' · '.join(roots[:5])}")
            elif nonlexical:
                add(n, NOT_APPLICABLE, "non-lexical: no derivation")
            elif not words:
                add(n, APPLICABLE, "morphology not retrieved for this surah")
            else:
                add(n, APPLICABLE, "no root recovered for this verse")

        elif n in ("ʿIlm al-Maʿānī", "ʿIlm al-Bayān", "ʿIlm al-Badīʿ"):
            if per.get("balagha") == "covered":
                add(n, SERVED, "al-Kashshāf span retrieved (cited, not computed)")
            elif nonlexical:
                add(n, NOT_APPLICABLE, "non-lexical: no rhetorical structure to cite")
            else:
                add(n, APPLICABLE, "no balāgha work covers this verse")

        elif n == "ʿIlm al-Munāsabāt":
            d = crossref_degree or {}
            if per.get("munasabat") == "covered" or d.get("out") or d.get("in"):
                add(n, SERVED,
                    f"al-Biqāʿī span; mined edges out={d.get('out')} in={d.get('in')}")
            elif nonlexical:
                add(n, NOT_APPLICABLE, "non-lexical: no coherence relation")
            else:
                add(n, APPLICABLE, "no munāsabāt work and no mined edges")

        elif n == "Tafsīr bi-l-Maʾthūr":
            if per.get("tafsir_mathur") == "covered":
                add(n, SERVED, "al-Ṭabarī / Ibn Kathīr span retrieved")
            else:
                add(n, APPLICABLE, "no transmitted-tafsīr work retrieved for this corpus")

        elif n == "Tafsīr bi-l-Dirāyah / al-Raʾy":
            if per.get("tafsir_ray") == "covered":
                add(n, SERVED, "al-Jalālayn / al-Rāzī span retrieved")
            else:
                add(n, APPLICABLE, "no rational-tafsīr work retrieved")

        elif n == "Āyāt al-Aḥkām":
            if per.get("ahkam") == "covered":
                add(n, SERVED, "al-Qurṭubī span retrieved")
            else:
                add(n, APPLICABLE, "no aḥkām work retrieved")

        elif n == "Nāsikh wa al-Mansūkh":
            add(n, APPLICABLE,
                "field present; naskhStatus defaults to Unassessed, no source retrieved")

        elif n == "Muḥkam / Mutashābih":
            add(n, APPLICABLE,
                "dalālah is per-dalīl; `dalalahClaims` empty by design (Ansari)")

        elif n == "Tajwīd":
            add(n, NOT_APPLICABLE, "recitation is not a property of the written verse here")

        elif n == "Wujūh wa al-Naẓāʾir":
            add(n, APPLICABLE, "no wujūh lexicon retrieved")

        elif n == "Amthāl al-Qurʾān":
            add(n, APPLICABLE, "no mathal index retrieved")

        elif n == "Aqsām al-Qurʾān":
            add(n, APPLICABLE, "no oaths index retrieved")

        elif n == "Qaṣaṣ al-Qurʾān":
            add(n, APPLICABLE, "no qiṣaṣ index retrieved")

        elif n == "Tafsīr Mawḍūʿī":
            add(n, APPLICABLE, "thematic synthesis is a modern discipline; not modelled")

        else:
            # any discipline with a reception key we did not special-case
            if key and per.get(key) == "covered":
                add(n, SERVED, f"retrieved work tagged {key}")
            elif bucket == "covered":
                add(n, APPLICABLE, "declared; no evidence for this verse")
            else:
                add(n, ABSENT, t["note"])

    counts: Dict[str, int] = {v: 0 for v in VERDICTS}
    for r in rows:
        counts[r["verdict"]] += 1
    return {"verseKey": verse_key, "rows": rows, "counts": counts,
            "layersCovered": sorted({r["layer"] for r in rows
                                     if r["verdict"] in (SERVED, PRESENT)})}
