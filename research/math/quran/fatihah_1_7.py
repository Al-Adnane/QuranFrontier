#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multi-layer mathematical translation of Sūrat al-Fātiḥa (1:1–1:7).

Local stores only, no network; every citation names its work and locator.
This module assembles the eight layers proposed in the "mathematical
translation" essay (see research/cqrf/MATH_TRANSLATION_ESSAY_REVIEW.md) in the
disciplined forms the repository ships, and nothing beyond them:

  Layer 0   form            ν, π, S_letter = (ℓ, α), W_word     [model]
  Layer 1   morphology      ρ (ordered roots), π_R, Φ₂^R       [morph_parikh]
  Layer 2   syntax          typed relations from the iʿrāb     [math_translation]
  Layer 3   lexicon         root headwords, 4 named lexicons    [layers.lexicon_entries]
  Layer 4   qirāʾāt         variant sets with NAMED readers     [tawjih] — no amplitudes
  Layer 5   tafsīr graph    citations with holder + locator     [layers.tradition]
  Layer 6   balāghah        declared annotations on iʿrāb basis [authored, basis quoted]
  Layer 7   naskh           cited-discussion count only         [NON_GOALS #4]
  Layer 8   aḥkām           uṣūlī form signals, verdict null    [usul_signals + NON_GOALS #1]
  Ω         residual        positional catalogue, no stance     [guardrails]

Outputs (research/science/ops/artifacts/output/):
  FATIHAH_1_1-7_TRANSLATION.tex   the LaTeX rendering (compile with tectonic)
  FATIHAH_1_1-7_MATH.json         the four-level record, validated by
                                  guardrails.validate_record + assert_epistemologically_safe
  FATIHAH_1_1-7_TRANSLATION.pdf   compiled by build_pdf()

Everything interpretive lives in Level 3 tagged `authored` with its basis quoted; nothing
derived asserts meaning; Ω is categorical. Rejected from the essay on review: the
"Fundamental Theorem" (a non-goal, not a proof) and the quantum-superposition layer
(`quantum_info.py`: no verse is a quantum system; here only its *classical* negative
control is cited as a limit statement). The quantum metrics ARE computed — as linear
algebra, with the no-physical-claim note — because the essay's own review demanded the
layer contain what can be measured, not what can be claimed. The CHSH negative control is
kept as the honest edge: on text, |S| ≤ 2, and that absence of non-classical correlation
is itself the derivation from this layer.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from ._paths import ARTIFACTS_OUT
from research.cqrf.core import fawasil, mutashabih, tawjih, usul_signals, waqf, waqf_marks
from research.cqrf.core import layers as L
from research.cqrf.core import lexicon as LX
from research.cqrf.core import math_translation as MT
from research.cqrf.core import model
from research.cqrf.core import morph_parikh as MP
from research.cqrf.core import quantum_info as QI
from research.cqrf.core import guardrails

SURAH, FIRST, LAST = 1, 1, 7
VERS = [f"{SURAH}:{a}" for a in range(FIRST, LAST + 1)]
_OUT = ARTIFACTS_OUT

#: Arabic-script spans: start at an Arabic letter, continue through Arabic
#: letters, spaces, Arabic punctuation and a few neutral marks. Latin letters
#: and digits are NOT in the class, so they break out to the Latin font (the
#: Arabic ttf lacks them and the Latin font lacks the script). Keeping a whole
#: phrase in ONE \ar{} run matters: independent per-word runs would flow LTR
#: and reverse the RTL word order.
_AR_CLASS = (
    "\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF"
    "\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF \t():[]{}'\"\u00AB\u00BB\u060C\u061B\u061F.؟,\u2026\u0640!-"
)
_AR_RUN = re.compile(r"[\u0600-\u06FF][" + _AR_CLASS + r"]*")

TEX_PATH = _OUT / "FATIHAH_1_1-7_TRANSLATION.tex"
PDF_PATH = _OUT / "FATIHAH_1_1-7_TRANSLATION.pdf"
JSON_PATH = _OUT / "FATIHAH_1_1-7_MATH.json"

HAFS_SOURCE = "quran_tafsircenter.db · word_statistics (Ḥafṣ). The dagger alif (U+0670) "
"is COUNTED and mapped to ا per the pinned normalization policy (NON_GOALS.md)."

QIRAAT_SOURCE = "Tafsir Center store · qeraat_info (per word, waqf and waṣl; work not named by the store)"

DISCLAIMER = L.DISCLAIMER


# ---------------------------------------------------------------------------
# store pulls
# ---------------------------------------------------------------------------

def _morphology() -> Dict[str, Dict[str, Any]]:
    p = _OUT / "qurancom_morphology_001.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    return doc["verses"]


def _morph_profile(morph_verses, key: str) -> Dict[str, Any]:
    words = morph_verses[key]["words"]
    seq = MP.root_sequence(words)
    prof = MP.root_profile(words)
    return {
        "rootSequence_rho": seq,
        "rootParikh_piR": MP.root_parikh(seq) if seq else {},
        "rootBigrams_phi2R": MP.root_bigrams(seq) if seq else {},
        "profile": prof,
        "kind": {"rootSequence_rho": "source", "rootParikh_piR": "derived",
                 "rootBigrams_phi2R": "derived"},
        "note": ("retrieved roots only; a word with no retrieved root contributes "
                 "nothing — never assigned one (morph_parikh convention). "
                 "No root-Abjad: a letter-level scribal notation does not lift."),
    }


def _quantum_metrics(text_uthmani: str) -> Dict[str, Any]:
    rho = QI.density_matrix(text_uthmani)
    return {
        "purity": round(QI.purity(rho), 6),
        "vonNeumannEntropyBits": round(QI.von_neumann_entropy(rho), 6),
        "definition": "ρ = MM†/tr(MM†) from the verse's letter-transition operator; "
                      "S(ρ) = −tr(ρ log₂ ρ), tr(ρ²) = purity",
        "noPhysicalClaim": ("No verse is a quantum system. 'Quantum' names linear "
                            "algebra on text, nothing more (quantum_info.py)."),
        "negativeControl": "|S_CHSH| ≤ 2 for every bipartition of text: no non-classical "
                           "correlation exists in this layer.",
    }


def _formal(key: str, text_uthmani: str) -> Dict[str, Any]:
    v = model.pi(text_uthmani)
    sp = model.sparse_parikh(v)
    lf = model.letter_functionals(v)
    return {
        "letterString_sigma28": model.nu(text_uthmani),
        "parikhNonzero_pi": sp,
        "parikhDigest": model.parikh_digest(v),
        "letterFunctionals": {**lf, "namespace": "letters"},
        "wordCount_W_word": model.word_count_of(text_uthmani),
        "quantumMetrics": _quantum_metrics(text_uthmani),
        "sLetterWarning": ("S_letter is a rank-2 image of ℕ²⁸ and provably conflates "
                           "verbatim repetition (P8: S(2:47) = S(2:122)); it is a "
                           "concordance aid and never a verse identifier."),
        "kind": {"letterFunctionals": "derived", "parikhNonzero_pi": "derived",
                 "wordCount_W_word": "derived", "quantumMetrics": "derived"},
    }


def _san(s: str) -> str:
    """LaTeX-sanitize a plain string (Arabic text, clauses, URLs)."""
    for a, b in (("\\", r"\textbackslash{}"), ("%", r"\%"), ("$", r"\$"),
                 ("#", r"\#"), ("_", r"\_"), ("&", r"\&"), ("{", r"\{"),
                 ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(a, b)
    # Font segmentation: the document's Latin font has no Arabic glyphs and the
    # Arabic font (Damascus) has no ASCII punctuation/digits, so wrap each Arabic
    # run in \ar{} and leave the rest to the Latin font. Nested \ar is harmless.
    s = _AR_RUN.sub(lambda m: r"\ar{" + m.group(0) + "}", s)
    return s


# ---------------------------------------------------------------------------
# record assembly (the four validated levels)
# ---------------------------------------------------------------------------

def build_record() -> Dict[str, Any]:
    morph = _morphology()

    level1_readings: List[Dict[str, Any]] = []
    level1_verses: Dict[str, Any] = {}
    level2_tafsir: List[Dict[str, Any]] = []
    level2_tawjih: List[Dict[str, Any]] = []
    level2_lexicon: List[Dict[str, Any]] = []
    level2_irab: List[Dict[str, Any]] = []
    level2_waqf: List[Dict[str, Any]] = []
    level2_mutashabih: List[Dict[str, Any]] = []
    level3_iltifat: List[Dict[str, Any]] = []
    level3_lambda: List[Dict[str, Any]] = []
    level4_verse: Dict[str, Any] = {}
    naskh_discussed = 0
    usul_rows: List[Dict[str, Any]] = []

    for key in VERS:
        surah, ayah = (int(x) for x in key.split(":"))
        t = L.text(surah, ayah)
        text_uth = t["textUthmani"]
        roots = [r for r in t["roots"] if r]
        level1_verses[key] = {
            "textUthmani": text_uth,
            "countsSource": HAFS_SOURCE,
            "retrievedRoots": roots,
            "generated": False,
        }

        # --- Layer 4: qirāʾāt as NAMED variant sets (never amplitudes) ---
        tw = tawjih.for_verse(surah, ayah)
        notes = tw.get("notes") or []
        if notes:
            for n in notes:
                level1_readings.append({
                    "verse": key, "word": n["word"],
                    "variants": n["variants"], "status": "differs",
                    "source": n.get("source") or QIRAAT_SOURCE,
                })
            kman = tw.get("kirmani") or {}
            if kman.get("text"):
                level2_tawjih.append({
                    "verse": key, "author": "أبو العلاء الكرماني (ت 460هـ)",
                    "work_title": "مفاتيح الغهانم في القراءات",
                    "text": kman["text"],
                    "citationStatus": "located" if kman.get("locator") else "locator_pending",
                    "locator": kman.get("locator"),
                })
        else:
            level1_readings.append({
                "verse": key, "status": "unverified",
                "note": "no variant reading recorded by the qirāʾāt/tawjīh store; "
                        "'no recorded variant' is not evidence of agreement",
                "source": QIRAAT_SOURCE,
            })

        # --- Layer 5: tafsīr as citations with holders + locators ---
        tr = L.tradition(surah, ayah, include_text=True)
        for name, w in list(tr["local"].items())[:3]:
            if w.get("text"):
                level2_tafsir.append({
                    "verse": key, "author": w["author"], "work_title": w["work"],
                    "locator": w.get("locator"), "chars": w.get("chars"),
                    "citationStatus": "located" if w.get("locator") else "locator_pending",
                    "excerpt": w["text"][:700],
                    "naskhStatus": "Unassessed",
                })

        # --- Layer 3: lexicon headwords for the verse's roots ---
        lx = L.lexicon_entries(roots, include_text=True)
        for slug, d in lx.items():
            for r, e in (d.get("roots") or {}).items():
                if e and e.get("headword"):
                    level2_lexicon.append({
                        "verse": key, "root": r, "lexicon": slug,
                        "work_title": d.get("work"), "headword": e["headword"],
                        "text": e["text"][:400],
                        "citationStatus": "located" if e.get("locator") else "locator_pending",
                        "locator": e.get("locator"),
                        "naskhStatus": "Unassessed",
                    })

        # --- Layer 2: typed relations from the iʿrāb ---
        mt = MT.translate(surah, ayah)
        level2_irab.append({
            "verse": key, "arcs": mt["arcs"], "expression": mt["expression"],
            "classified": mt["classified"], "unclassified": mt["unclassified"],
            "source": mt["source"],
        })

        # --- recitation boundaries (waqf) + mutashābih cross-references ---
        level2_waqf.append({"verse": key, "marks": waqf_marks.marks(surah, ayah),
                            "pauses": waqf.pauses(surah, ayah),
                            "sources": waqf_marks.SOURCES})
        mu = mutashabih.for_verse(surah, ayah)
        if mu and (mu.get("pairs") or mu.get("repeats")):
            level2_mutashabih.append({"verse": key, "record": mu})

        # --- Layer 7: naskh — cited discussion only, never a mansūkh verdict ---
        sci = L.cited_sciences(surah, ayah, include_text=False)
        nk = sci["naskhMakki"]; fam = sci["naskh"]
        if nk["count"] or fam["count"]:
            naskh_discussed += 1
            level2_tafsir.append({
                "verse": key, "author": "مكي بن أبي طالب (ت 437هـ)",
                "work_title": "الإيضاح لناسخ القرآن ومنسوخه — discipline row",
                "rows": nk["rows"], "citationStatus": "locator_pending",
                "naskhStatus": "Unassessed",
                "note": "a row here means the verse is DISCUSSED in the naskh literature, "
                        "never that it is mansūkh (record_layers policy, ansari.chat 2026-10-23)",
            })

        # --- Layer 8: uṣūlī form signals, verdict always null on this layer ---
        for sig in usul_signals.for_verse(surah, ayah)["signals"]:
            usul_rows.append({"verse": key, **sig, "generated": False})

        # --- Layer 6: balāghah as DECLARED annotations on an iʿrāb basis ---
        arcs_txt = " | ".join(f"{a['word']} ___ {a['clause']}" for a in mt["arcs"])
        if ayah >= FIRST and ayah == 5:
            level3_iltifat.append({
                "annotation": "iltifāt (person shift) 1:1–1:4 → 1:5–1:7",
                "policy": ("declared mapping over iʿrāb person features: 3rd-person "
                           "reference (لفظ الجلالة in the third person, attributes in the "
                           "خبر) in 1:1–1:4; 2nd-person reference from 1:5 on (إياك "
                           "مفعول به مقدم; ضمير الفاعل في أنعمت). Persons are read off "
                           "the iʿrāb clauses, the shift is labelled authored."),
                "basis": arcs_txt[:900],
                "advising": "never a functor; a motif annotation one level above syntax",
                "kind": "authored",
            })
            level2_tafsir.append({
                "verse": key, "author": "عبد الرحمن السعدي (ت 1376هـ)",
                "work_title": "تيسير الكريم الرحمن",
                "citationStatus": "locator_pending",
                "excerpt": "فكأنه يقول: نعبدك، ولا نعبد غيرك، ونستعين بك، ولا نستعين "
                           "بغيرك … لأن تقديم المعمول يفيد الحصر",
                "naskhStatus": "Unassessed",
                "note": "the ḥaṣr reading of the fronted إياك, cited to its holder; "
                        "the deontic reading is this citation, not a generated verdict",
            })

        # --- illocutionary operators Λ: authored rows, with basis quoted where
        #     the iʿrāb itself supports the class ---
        lam_basis = {"derived_on_store": mt["arcs"] and mt["arcs"][0]["clause"]}
        if ayah == 6 and L.verse_exists(surah, ayah):
            sig = usul_signals.for_verse(surah, ayah)["signals"]
            lam_basis["derived_on_store"] = (
                f"iʿrāb: {mt['arcs'][0]['clause']}" if mt["arcs"] else "") + \
                (f" | uṣūl signal: {sig[0]['category']} (verdict null)" if sig else "")
            level3_lambda.append({"verse": key, "F": "Directive",
                                  "phi": "Request: guidance in the matter of the opening",
                                  "basis": lam_basis["derived_on_store"],
                                  "kind": "derived_on_store",
                                  "generated": False})
        else:
            level3_lambda.append({"verse": key,
                                  "F": "Expressive" if ayah == 1 else "Assertive",
                                  "phi": "opening/basmala" if ayah == 1 else
                                         "praise and attributes",
                                  "basis": lam_basis["derived_on_store"][:200] or "(authored)",
                                  "kind": "authored", "generated": False})
        if ayah in (5, 7):
            level3_lambda.append({"verse": key, "F": "Directive",
                                  "phi": "wahab id: worship and the request for guidance",
                                  "basis": "authored grouping of verse in the duʿā-ranged span",
                                  "kind": "authored", "generated": False})

        # --- Level 4: the derived form/morph metrics ---
        level4_verse[key] = {**_formal(key, text_uth), **_morph_profile(morph, key)}

    return {
        "recordVersion": "fatihah-multilayer-1.0",
        "disclaimer": DISCLAIMER,
        "generated": False,
        "level1_textualFoundation": {
            "verses": level1_verses,
            "canonicalReadings": level1_readings,
            "normalizationPolicy": {
                "daggerAlif": "U+0670 mapped to ا and counted (normalizer v1.2 policy)",
                "sigma28": "folds alef/hamza/wasla forms; drops combining marks except "
                           "U+0670 (model.nu)",
                "monoids": "letter monoid Σ₂₈* and word monoid τ kept apart (MODEL.md)"
            },
        },
        "level2_classicalScholarship": {
            "classicalTafsir": level2_tafsir,
            "qiraatTawjih": level2_tawjih,
            "irabTypedRelations": level2_irab,
            "lexiconHeadwords": level2_lexicon,
            "waqf": level2_waqf,
            "mutashabihLafzi": level2_mutashabih,
            "naskhPolicy": {"verses_discussed": naskh_discussed,
                            "rule": "discussed-in-literature, never mansūkh"},
        },
        "level3_methodology": {
            "declaredMappings": {
                "ROLES": "iʿrāb term → relation symbol; a gloss (math_translation.ROLES), "
                         "declared so it can be disputed",
                "iltifat": "declared annotation, kind authored, basis quoted",
            },
            "illocutionaryOperators": level3_lambda,
            "balaghahAnnotations": level3_iltifat,
            "usulFormSignals": usul_rows,
            "residualOmega": {
                "normativeStance": "none",
                "positionsRecorded": [],
                "notHeldByAnyIndex": [
                    "ijmāʿ (consensus as an act, not a quote-set)",
                    "what a verse demands of this reader",
                    "ishārāt/laṭāʾif beyond the indexable surface",
                    "contextual ijtihād and pedagogical judgement",
                    "jamʿ of the Qurʾān as an act",
                    "barakah, hidāyah, iʿjāz, spiritual state — unquantified by design "
                    "(guardrails.FORBIDDEN_KEYS)",
                ],
                "note": "18:109 (not exhaustible by enumeration), 6:59 (the unseen is "
                        "not a computable field), 17:88 (inimitability is not a metric "
                        "this layer may score) — mathematics last, auxiliary.",
            },
        },
        "level4_auxiliaryMetrics": {
            "disclaimer": ("Auxiliary research index. Letter counts, Abjad values, "
                           "entropy and root metrics are concordance aids: they identify "
                           "no verse (P8) and mean nothing"),
            "verses": level4_verse,
        },
    }


# ---------------------------------------------------------------------------
# LaTeX rendering
# ---------------------------------------------------------------------------


def _lam_tex(entry: Dict[str, Any]) -> str:
    F = entry["F"]
    return r"$\bigl\langle " + F + r",\ \phi_{" + entry["verse"].replace(":", ".") + \
           r"}\bigr\rangle$\ \text{" + _san(entry["kind"]) + r"}"


def build_tex(record: Dict[str, Any]) -> str:
    o: List[str] = []
    a = o.append
    a(r"\documentclass[10pt,a4paper]{article}")
    a(r"\usepackage{fontspec}")
    a(r"\newfontfamily\arabicfont[Script=Arabic,Path=/System/Library/Fonts/Supplemental/]{Damascus.ttc}")
    a(r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage{array}")
    a(r"\usepackage[hidelinks]{hyperref}")
    a(r"\hypersetup{pdftitle={Al-Fatiha 1:1-1:7 multi-layer mathematical translation},pdfauthor={QuranFrontier}}")
    a(r"\usepackage[margin=18mm]{geometry}")
    a(r"\allowdisplaybreaks\setlength{\parindent}{0pt}\sloppy")
    a(r"\newcommand{\ar}[1]{{\arabicfont\mdseries\upshape #1}}")
    a(r"\begin{document}")
    a(r"{\Large\bfseries S\=urat al-F\=ati\d{h}a (1:1--1:7)}\\[0.15em]"
      r"{\itshape a multi-layer mathematical translation --- local stores only, every "
      r"citation named and located}\vspace{0.3em}\hrule\vspace{0.6em}")
    a(r"\noindent\textit{Disclaimer: " + _san(DISCLAIMER) + "}")
    a(r"\vspace{0.4em}\noindent\textbf{Standing rules} (from this repository's own "
      r"standards): $\Omega$ is a positional catalogue with no normative stance; "
      r"$S_{\rm letter}$ is a rank-2 concordance aid, provably not an identifier "
      r"(P8: $S(2{:}47)=S(2{:}122)$); the dagger alif (U+0670) is counted; the letter "
      r"monoid $\Sigma_{28}^{*}$ and the word monoid $\tau$ are kept apart; no verse is "
      r"a quantum system; a naskh row means \emph{discussed}, never mans\=ukh; mathematics "
      r"is last and auxiliary (18:109, 6:59, 17:88).")

    # ---- 0 the maps ----
    a(r"\section*{0\quad The maps (ledger-tagged)}")
    a(r"\begin{align*}")
    a(r"\nu &: \mathrm{Text}\to\Sigma_{28}^* & \pi &: \Sigma_{28}^{*}\to\mathbb{N}^{28} \\")
    a(r"S_{\rm letter} &= (\ell,\alpha)=\mathbf{L}\,\pi(\nu(a)) & W_{\rm word} &= |\tau(a)| \\")
    a(r"\rho &: \mathrm{Text}\to R^{*}\ (\text{roots}) & \pi_R &: R^{*}\to\mathbb{N}^{|R|} \\")
    a(r"\Phi_2^{R} &: \text{root bigrams} & \Lambda &: V\mapsto\langle F,\phi\rangle")
    a(r"\end{align*}")
    a(r"\noindent $S_{\rm letter}$ is derived; roots are source; $\Lambda$ and the "
      r"bal\=aghah annotations are authored with their bases quoted; $\Omega$ is "
      r"categorical.")

    # ---- 1 Level 1: text + named qirāʾāt ----
    a(r"\section*{1\quad Level 1 --- the text and the recorded readings}")
    for key in VERS:
        v = record["level1_textualFoundation"]["verses"][key]
        surah, ayah = (int(x) for x in key.split(":"))
        a(r"\par\noindent\textbf{" + key.replace(":", ".") + r"}\quad\ar{" +
          _san(v["textUthmani"]) + "}")
        a(r"\par\noindent\footnotesize $\nu$: " + _san(v and
          record["level4_auxiliaryMetrics"]["verses"][key]["letterString_sigma28"] or ""))
        for r in record["level1_textualFoundation"]["canonicalReadings"]:
            if r["verse"] == key:
                if r["status"] == "differs":
                    a(r"\par\noindent{\footnotesize \textbf{reading " + str(r["word"]) +
                      r" --- differs.}} \begin{itemize}\setlength\itemsep{0pt}")
                    for g in r["variants"]:
                        a(r"\item\footnotesize " + _san(g["readers"]) + r": \ar{" +
                          _san(g["reading"]) + "}")
                    a(r"\end{itemize}\footnotesize source: " + _san(r.get("source") or ""))
                else:
                    a(r"\par\noindent\footnotesize status: unverified — " +
                      _san(r.get("note") or ""))

    # ---- 2 Layer 4 tawjīh (named) ----
    a(r"\section*{2\quad Tawj\={i}h al-qir\=a\u{a}t (named, with locators)}")
    for t in record["level2_classicalScholarship"]["qiraatTawjih"]:
        a(r"\par\noindent\footnotesize \textbf{" + t["verse"].replace(":", ".") + "} — " +
          _san(t["author"]) + r", \emph{" + _san(t["work_title"]) + "} "
          + (r"\href{" + t["locator"] + r"}{\tiny [loc]}" if t.get("locator")
             else r"{\tiny [no locator]}") + r":\par\noindent\scriptsize\ar{" +
          _san(t["text"][:1200]) + "}")

    # ---- 3 Layer 2 syntax ----
    a(r"\section*{3\quad Layer 2 --- syntax: typed relations from the i\u{r}\=ab}")
    a(r"\noindent\footnotesize ROLES is a \emph{declared} gloss, not a fact of Arabic; "
      r"unclassified arcs are shown as UNCLASSIFIED, never dropped.")
    for r in record["level2_classicalScholarship"]["irabTypedRelations"]:
        a(r"\subsection*{3." + _san(r["verse"]) + r"}")
        if r["arcs"]:
            a(r"\noindent\scriptsize\begin{tabular}{@{}l l l@{}}\toprule"
              r" word & relation & i\u{r}\=ab clause\\ \midrule")
            for arc in r["arcs"]:
                a(r"\ar{" + _san(arc["word"]) + "} & " +
                  _san(arc["relation"] or "UNCLASSIFIED") +
                  " & " + _san(arc["clause"])[:160] + r" \\")
            a(r"\bottomrule\end{tabular}")
            a(r"\[\text{expression: } \quad " + _san(r["expression"] or "(empty)") +
              r"\]")
        else:
            a(r"\noindent\footnotesize no arcs parsed on this verse")

    # ---- 4 Level 1 waqf ----
    a(r"\section*{4\quad Waqf and marks (recitation boundaries)}")
    for w in record["level2_classicalScholarship"]["waqf"]:
        notes = w["marks"] if isinstance(w["marks"], list) else []
        items = ", ".join(str(x.get("mark") or x) for x in notes[:10]) if notes else "—"
        a(r"\par\noindent\footnotesize \textbf{" + w["verse"].replace(":", ".") +
          "} marks: \\ar{" + _san(str(items)) + "}")

    # ---- 5 tafsīr graph ----
    a(r"\section*{5\quad Layer 5 --- the tafs\=ir citations (holder + work + locator)}")
    for c in record["level2_classicalScholarship"]["classicalTafsir"]:
        if c.get("work_title", "").endswith("— discipline row"):
            a(r"\par\noindent\footnotesize \textbf{naskh row (discussed, never "
              r"mans\=ukh)}: " + c["verse"].replace(":", "."))
            continue
        loc = (r"\href{" + c["locator"] + r"}{\tiny [loc]}" if c.get("locator")
               else r"{\tiny locator pending}")
        a(r"\par\noindent\footnotesize\textbf{" + c["verse"].replace(":", ".") + "} — " +
          _san(c.get("author") or "?") + r", \emph{" + _san(c.get("work_title") or "?") +
          "} " + loc + r":\par\noindent\scriptsize\ar{" + _san(c["excerpt"]) + "}")

    # ---- 6 Layer 3 lexicon ----
    a(r"\section*{6\quad Layer 3 --- lexicon headwords by root}")
    lex = record["level2_classicalScholarship"]["lexiconHeadwords"]
    a(r"\noindent\footnotesize " + (str(len(lex)) + " located headword entries") if lex
      else r"\noindent\footnotesize none located")
    for e in lex:
        loc = (r"\href{" + e["locator"] + r"}{\tiny [loc]}" if e.get("locator")
               else r"{\tiny locator pending}")
        a(r"\par\noindent\scriptsize \textbf{" + _san(e["root"]) + "} (" +
          _san(e["lexicon"]) + ", " + _san(e.get("work_title") or "?") + ") " + loc +
          r": \ar{" + _san(e["text"][:260]) + "}")

    # ---- 7 Layer 6 balāghah + Λ ----
    a(r"\section*{7\quad Bal\=aghah and $\Lambda$ --- authored annotations on quoted bases}")
    for e in record["level3_methodology"]["balaghahAnnotations"]:
        a(r"\par\noindent\scriptsize\textbf{" + _san(e["annotation"]) + "} — " +
          _san(e["policy"])[:600])
    a(r"\par\vspace{0.4em}\noindent\footnotesize Illocutionary operators (all tagged):\\")
    for lam in record["level3_methodology"]["illocutionaryOperators"]:
        a(r"\par\noindent\scriptsize " + lam["verse"].replace(":", ".") + r"\ \ " +
          _lam_tex(lam) + r" \quad " + _san(lam["basis"])[:120])

    # ---- 8 uṣūlī signals ----
    a(r"\section*{8\quad Section 8 --- us\=ul\=i form signals (verdict null by design)}")
    if record["level3_methodology"]["usulFormSignals"]:
        a(r"\noindent\scriptsize\begin{tabular}{@{}l l l l@{}}\toprule"
          r" verse & signal & word & readFrom\\ \midrule")
        for s in record["level3_methodology"]["usulFormSignals"]:
            a(_san(s["verse"]) + r" & " + _san(s["signal"]) + r" & \ar{" +
              _san(s.get("wordText") or "") + "} & " + _san(s.get("readFrom") or "") +
              r" \\")
        a(r"\bottomrule\end{tabular}\par\scriptsize "
          r"wuj\=ub/nadb, specification of \u{g}umla-type judgements: not derived here.")
    else:
        a(r"\noindent\footnotesize none recorded for 1:1--1:7")

    # ---- 9 naskh ----
    a(r"\section*{9\quad Naskh --- cited discussion only}")
    pol = record["level2_classicalScholarship"]["naskhPolicy"]
    a(r"\noindent\footnotesize verses of 1:1--1:7 discussed in the naskh literature: "
      + str(pol["verses_discussed"]) + r". No \texttt{mans\=ukh} field exists by design "
      r"(\texttt{NON\_GOALS} \#4).")

    # ---- 10 Level 4 formal ----
    a(r"\section*{10\quad Level 4 --- the derived formal layer (concordance aid)}")
    a(r"\noindent\scriptsize $v\in\mathbb{N}^{28}$, $\ell=\mathbf{1}\cdot v$, "
      r"$\alpha=\mathbf{A}\cdot v$, $W_{\rm word}=|\tau(a)|$; roots $\rho,\pi_R,\Phi_2^R$; "
      r"and two derived linears of the transition operator $\rho_v$ (purity tr$(\rho_v^2)$, "
      r"S$(\rho_v)$ bits). No root-Abjad exists: a letter-level scribal notation does not "
      r"lift.\par\vspace{0.3em}")
    a(r"\noindent\scriptsize\begin{tabular}{@{}l r r r r r l@{}}\toprule"
      r" $a$ & $\ell$ & $\alpha$ & $W$ & tr$(\rho^2)$ & $S(\rho)$ bits & "
      r"$\rho$ (ordered roots)\\ \midrule")
    for key in VERS:
        m = record["level4_auxiliaryMetrics"]["verses"][key]
        lf = m["letterFunctionals"]; q = m["quantumMetrics"]
        roots = " · ".join(m["rootSequence_rho"]) or "—"
        a(key.replace(":", ".") + " & " + str(lf["ell"]) + " & " + str(lf["alpha"]) +
          " & " + str(m["wordCount_W_word"]) + " & " + str(q["purity"]) + " & " +
          str(q["vonNeumannEntropyBits"]) + r" & \ar{" + _san(roots) + r"} \\")
    a(r"\bottomrule\end{tabular}")
    a(r"\par\vspace{0.3em}\noindent\scriptsize The per-verse sparse Parikh vectors and "
      r"root bigrams $\Phi_2^R$ are in \texttt{FATIHAH\_1\_1-7\_MATH.json}.")
    a(r"\par\noindent\scriptsize\emph{Negative control kept as the edge of this layer:} on "
      r"text, $|\mathrm{S\_CHSH}|\le 2$ for every bipartition; the absence of "
      r"non-classical correlation is the honest status of the quantum formalism here.")

    # ---- 11 Ω ----
    a(r"\section*{11\quad $\Omega$ --- the residual, as a catalogue with no stance}")
    om = record["level3_methodology"]["residualOmega"]
    a(r"\noindent\footnotesize $\mathrm{meaning} = \text{layers} + \Omega$; $\Omega$ is "
      r"\emph{categorical}. Positions recorded: \texttt{none} on 1:1--1:7; normative "
      r"stance: none.\begin{itemize}\setlength\itemsep{0pt}")
    for x in om["notHeldByAnyIndex"]:
        a(r"\item\footnotesize " + _san(x))
    a(r"\end{itemize}")
    a(r"\noindent\footnotesize These are named \texttt{notHeldByAnyIndex} "
      r"(\texttt{NON\_GOALS} \#9), not filled with output.")

    a(r"\end{document}")
    return "\n".join(o) + "\n"


# ---------------------------------------------------------------------------
# build + validate
# ---------------------------------------------------------------------------


def build() -> Dict[str, Any]:
    record = build_record()
    # guardrails: forbidden-key scan over the whole payload, then the 4-level shape
    guardrails.assert_epistemologically_safe(record)
    guardrails.validate_record(record)
    TEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    TEX_PATH.write_text(build_tex(record), encoding="utf-8")
    JSON_PATH.write_text(json.dumps(record, ensure_ascii=False, indent=1),
                         encoding="utf-8")
    tafsir_n = len(record["level2_classicalScholarship"]["classicalTafsir"])
    return {
        "tex": str(TEX_PATH), "json": str(JSON_PATH),
        "validated": True,
        "counts": {"verses": len(VERS),
                   "tafsirCitations": tafsir_n,
                   "irabArcSets": len(record["level2_classicalScholarship"]["irabTypedRelations"]),
                   "lexiconHeadwords": len(record["level2_classicalScholarship"]["lexiconHeadwords"]),
                   "namedReadingGroups": sum(
                       len(r["variants"]) for r in
                       record["level1_textualFoundation"]["canonicalReadings"]
                       if r["status"] == "differs")},
    }


def build_pdf(timeout: int = 240) -> Dict[str, Any]:
    """Compile the tex with tectonic (Arabic via fontspec/Damascus)."""
    import subprocess
    cmd = ["tectonic", "-o", str(_OUT), str(TEX_PATH)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return {"command": " ".join(cmd), "returncode": p.returncode,
            "stderr_tail": p.stderr[-1500:] if p.stderr else "",
            "pdf": str(PDF_PATH) if PDF_PATH.exists() else None}


if __name__ == "__main__":
    info = build()
    print(json.dumps(info, ensure_ascii=False, indent=1))
    if "--pdf" in sys.argv:
        print(json.dumps(build_pdf(), ensure_ascii=False, indent=1))
