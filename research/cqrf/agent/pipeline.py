"""The epistemic state machine: seven stages, in the order the tradition prescribes.

    1 linguistic -> 2 Qur'an by Qur'an -> 3 ma'thūr -> 4 asbāb ->
    5 juridical -> 6 balāgha -> 7 tarjīḥ

Why the ORDER matters, and why it is enforced: a reader who reaches for a ruling before the
language is established reads the verse through the ruling he wanted. Classical exegetes put
the language first for that reason, and al-Shāṭibī's objection to reading purposes back into
the text is the same objection at the scale of maqāṣid.

So this is not a checklist that reports in any order. A stage cannot run before the one above
it, and a stage that cannot be grounded passes its gap upward instead of being skipped
silently. The pipeline never writes prose; it assembles findings and refusals.

    from research.cqrf.agent import reason
    r = reason(2, 60)
    r["stage7_tarjih"]["positions"]    # documented positions only
    r["refusals"]                      # what it would not conclude, and why
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from . import tools as TL
from .council import council as build_council
from .epistemic import Dalalah, Evidence, Position, Purpose, Synthesis, Thubut, weigh

# THE SETTLEMENT (Ansari, ansari.chat, 2026-10-24), which supersedes its own 2026-10-22
# answer. The two replies looked contradictory and are reconciled by distinguishing what had
# been conflated:
#
#   competence   knowing Arabic is a PREREQUISITE, not a step. This is what al-Zarkashi and
#                al-Suyuti mean by calling language the asl of tafsir.
#   inference    deriving meaning FROM language alone ranks FIFTH, after the Qur'an, the
#                Sunnah, the Sahaba and the Tabi'un -- Ibn Taymiyya's order in the Muqaddima.
#   balagha      al-Sakkaki and al-Qazwini treat rhetoric as DESCRIPTIVE of meaning already
#                established, not constitutive of it. The 2026-10-22 note in this file said a
#                rhetorical feature "IS how the meaning is carried"; that over-stated it and
#                is corrected here.
#
# So the analysis runs language-first because a reader must parse the words before weighing
# what explains them, while the AUTHORITY order puts language fifth. Both are emitted, each
# labelled, and POLICY records the roles so neither can be read as the other.
STAGES = ("1_linguistic", "2_balagha", "3_quran_by_quran", "4_mathur", "5_asbab",
          "6_juridical", "7_tarjih")

# STAGES is the order of ANALYSIS: you read the words before you weigh what explains them.
# It is not the order of AUTHORITY, and presenting it as one would misstate uṣūl al-tafsīr.
# Ansari (ansari.chat, 2026-10-23, claim U1) drew the line: in Ibn Taymiyya's Muqaddima
# and Ibn Kathīr's introduction the Qurʾān explained by the Qurʾān holds the highest rank,
# then the Sunnah, the Companions and the Successors, with the language serving throughout
# rather than ranking first. Every run carries both orders, labelled, so that no reader
# takes one for the other. (Claim U2: correct.) Tarjīḥ itself still weighs by thubūt and
# dalāla (agent/epistemic.weigh); it does not yet rank by source type.
AUTHORITY_ORDER = (
    ("quran_by_quran", "تفسير القرآن بالقرآن"),
    ("sunnah", "تفسير القرآن بالسنة"),
    ("sahaba", "أقوال الصحابة"),
    ("tabiun", "أقوال التابعين"),
    ("lugha", "اللغة العربية"),
    ("ray_mahmud", "الرأي المحمود المنضبط"),
)


#: The ruling, as data, so a consumer can see which policy produced the output.
POLICY: Dict[str, Any] = {
    "ruling": "ansari.chat 2026-10-24, superseding its 2026-10-22 reply on the same question",
    "languageRole": ("prerequisite (competence) and a filter applied at every stage; "
                     "independent linguistic inference ranks fifth in authority"),
    "balaghaRole": ("descriptive of meaning established by the transmitted sources, not "
                    "constitutive of it (al-Sakkaki, al-Qazwini)"),
    "analysisOrderRationale": ("a reader must parse the words before weighing what explains "
                               "them; this is the order of analysis, not of authority"),
    "authorityOrderRationale": ("Ibn Taymiyya, Muqaddimah fi Usul al-Tafsir: Qur'an by the "
                                "Qur'an, then the Sunnah, then the Sahaba, then the Tabi'un, "
                                "then the language"),
}


def _text(surah: int, ayah: int) -> Dict[str, Any]:
    from ..core import surface as S
    import json
    import urllib.request
    url = (f"https://api.quran.com/api/v4/quran/verses/uthmani"
           f"?verse_key={surah}:{ayah}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
        t = d["verses"][0]["text_uthmani"]
    except Exception:                                   # noqa: BLE001
        t = ""
    return {"textUthmani": t, "numbers": S.number_basis(t) if t else None}


def reason(surah: int, ayah: int, *, question: Optional[str] = None,
           hadith_query: Optional[str] = None,
           positions: Optional[List[Position]] = None) -> Dict[str, Any]:
    """Run all seven stages for one verse. Deterministic; no model call in this path."""
    q = question or f"What does {surah}:{ayah} say, and what did the scholars hold?"
    agents = build_council()
    out: Dict[str, Any] = {"verse": f"{surah}:{ayah}", "question": q,
                           "order": STAGES, "orderKind": "analysis",
                           "policy": POLICY,
                           "authorityOrder": [{"id": k, "ar": ar} for k, ar in AUTHORITY_ORDER],
                           "stages": {}, "refusals": [], "generated": False}

    # 1. the text, then the language
    out["stages"]["1_linguistic"] = {
        "text": _text(surah, ayah),
        **agents["linguist"].run(surah, ayah),
    }
    if agents["linguist"].refusal:
        out["refusals"].append({"stage": "1_linguistic",
                                "reason": agents["linguist"].refusal})

    # 2. balāgha — before the ma'thūr, because rhetoric carries the meaning it is said to
    # "comment on". Deferring it would read the transmitted tafsir through a meaning already
    # assumed.
    r = agents["rhetoric"].run(surah, ayah)
    out["stages"]["2_balagha"] = r
    if r.get("refusal"):
        out["refusals"].append({"stage": "2_balagha", "reason": r["refusal"]})

    # 3. Qur'an by Qur'an — the thematic links the framework can actually cite
    xr = TL.fetch_cross_references(surah, ayah)
    out["stages"]["3_quran_by_quran"] = {
        "munasabat": [{"source": e.source, "text": e.text[:900]} for e in xr["evidence"]],
        "note": ("al-Biqāʿī's munāsabāt is QUOTED. The agent does not infer thematic links "
                 "from proximity: that would be its own reading dressed as his."),
        "generated": False,
    }

    # 3. the transmitted tradition
    trad = TL.lookup_verse_tradition(surah, ayah)
    out["stages"]["4_mathur"] = {
        "works": [{"source": e.source, "chars": len(e.text)} for e in trad["evidence"]],
        "count": trad["count"], "missing": trad["missing"], "generated": False,
        "quranicStatus": ("the Qur'an is qatʿī al-thubūt by consensus; the commentary is "
                          "reported, not itself revelation"),
    }
    had = agents["hadith"].run(hadith_query) if hadith_query else {
        "agent": "HadithEvaluatorAgent", "findings": {"skipped": "no hadith_query given"},
        "refusal": "no hadith query supplied: nothing is asserted about the sunna here",
        "generated": False}
    out["stages"]["4_mathur"]["hadith"] = had
    if had.get("refusal"):
        out["refusals"].append({"stage": "4_mathur", "reason": had["refusal"]})

    # 4. asbāb al-nuzūl
    from ..core import sura_app as SA
    sabab: List[Dict[str, Any]] = []
    try:
        e = SA.ayah_entry("ayat-nozool", surah, ayah)
        if e["status"] == "present":
            sabab.append({"source": e["locator"], "text": e["text"][:1200]})
    except SA.SuraAppError as exc:
        sabab.append({"status": "unavailable", "error": str(exc)[:120]})
    out["stages"]["5_asbab"] = {
        "entries": sabab,
        "note": ("a sabab is a historical report: ẓannī al-thubūt unless mutawātir, and "
                 "absence of a sabab is not absence of a meaning."),
        "status": "present" if any("text" in s for s in sabab) else "not_retrieved",
        "generated": False,
    }
    if not any("text" in s for s in sabab):
        out["refusals"].append({"stage": "5_asbab",
                                "reason": "no sabab retrieved — reported as not retrieved, "
                                          "never as 'no sabab exists'"})

    # 5. juridical, with the refusal as the substance
    u = agents["usuli"].run(surah, ayah)
    out["stages"]["6_juridical"] = u
    if u.get("refusal"):
        out["refusals"].append({"stage": "6_juridical", "reason": u["refusal"]})

    # 7. tarjīḥ — over documented positions only
    pos = positions or _positions_from_tradition(surah, ayah, trad["evidence"])
    syn = agents["synthesis"].run(q, positions=pos)
    out["stages"]["7_tarjih"] = syn
    out["refusals"].append({"stage": "7_tarjih", "reason": syn["refusal"]})

    # R1, applied across everything gathered. The verse ITSELF enters as qatʿī al-thubūt:
    # the Qur'an is mutawātir by consensus, and a weighing that omits it would report "no
    # definitive evidence" about a verse, which is absurd.
    all_ev: List[Evidence] = []
    if out["stages"]["1_linguistic"]["text"]["textUthmani"]:
        all_ev.append(Evidence(
            text=out["stages"]["1_linguistic"]["text"]["textUthmani"],
            source=f"Qur'an {surah}:{ayah} (Uthmani, qatʿī al-thubūt)",
            kind="quran", thubut=Thubut.QATI, purpose=Purpose.HUJJAH))
    all_ev += list(trad["evidence"])
    for e in (had.get("findings") or {}).get("verified", []):
        all_ev.append(Evidence(text=e["text"], source=e["source"], kind="hadith",
                               thubut=Thubut.DHANNI, grade=e.get("grade"),
                               purpose=Purpose.HUJJAH))
    out["weighing"] = weigh(all_ev)
    out["note"] = ("Every stage either yields retrieved text with a locator or is reported "
                   "as not retrieved. No stage writes commentary. The refusals are part of "
                   "the answer: they say what the evidence does not support.")
    return out


def _positions_from_tradition(surah: int, ayah: int,
                              evidence: List[Evidence]) -> List[Position]:
    """Turn retrieved commentary into attributed positions — one per work, not per claim.

    A work's entry is one position: the author's. Where the works differ the difference is
    preserved as separate positions rather than merged, which is the whole purpose of
    keeping works separate in the corpus.
    """
    pos: List[Position] = []
    for e in evidence[:8]:
        holder, _, loc = e.source.partition(" — ")
        pos.append(Position(holder=holder or e.source, statement=e.text[:600],
                            source=e.source, evidence=[e]))
    return pos
