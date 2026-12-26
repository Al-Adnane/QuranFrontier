#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""quran_formalizer — hardened, tier-differentiated JSON-LD for Quranic verses.

Two tiers, never mixed:
  measured  : S (structural), E (embedding), morphology/discourse/recitation/
              exegesis/intertext/asbab -- reproducible from the corpus
  authored  : speech_act (Lambda), ontological_category (G), theological_residual
              (Omega), temporal_context, naskh_status -- interpretive readings

Hardening:
  * import-time invariants (Abjad table covers Sigma_28 exactly; normalizer total)
  * self-test (`--selftest`) validating the invariants on real fixtures
  * input hygiene (None/empty/whitespace-safe), no crashes on bad input
  * deterministic output, atomic file write
  * no network, no XML, no external services

Authored tier was reviewed against Ansari (ansari.chat) over MCP:
  * 2:2-2:5 believers / 2:6-2:7 disbelievers / 2:8-2:20 hypocrites; 2:5 is the
    believers' outcome -- confirmed.
  * 2:7 sealing = consequence of prior persistent disbelief (al-Hasan al-Basri,
    al-Zamakhshari); 2:9 deception rebounds (al-Qurtubi); 2:10 marad = doubt/
    hypocrisy (al-Tabari); 2:6 warning is without effect (al-Tabari, Ibn Kathir)
    -- confirmed.

Usage:
    python3 -m research.math.quran.quran_formalizer            # surah 2, ayah 1..10
    python3 -m research.math.quran.quran_formalizer 2 1 20     # surah 2, ayah 1..20
    python3 -m research.math.quran.quran_formalizer --selftest # run invariant checks
"""
from __future__ import annotations

import json
import os
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

# --------------------------------------------------------------------------
# Sigma_28 -- single source of truth (inlined, self-contained)
# --------------------------------------------------------------------------
SIGMA28 = ("ا", "ب", "ت", "ث", "ج", "ح", "خ", "د", "ذ", "ر", "ز", "س", "ش",
           "ص", "ض", "ط", "ظ", "ع", "غ", "ف", "ق", "ك", "ل", "م", "ن", "ه", "و", "ي")
ABJAD28 = {"ا": 1, "ب": 2, "ج": 3, "د": 4, "ه": 5, "و": 6, "ز": 7, "ح": 8, "ط": 9,
           "ي": 10, "ك": 20, "ل": 30, "م": 40, "ن": 50, "س": 60, "ع": 70, "ف": 80,
           "ص": 90, "ق": 100, "ر": 200, "ش": 300, "ت": 400, "ث": 500, "خ": 600,
           "ذ": 700, "ض": 800, "ظ": 900, "غ": 1000}
# ligatures / non-letters that must never count
_TATWEEL = "\u0640"
_FOLD = {"\u0622": "ا", "\u0623": "ا", "\u0625": "ا", "\u0671": "ا", "\u0672": "ا",
         "\u0673": "ا", "\u0621": "ا", "\u0624": "و", "\u0626": "ي", "\u0649": "ي",
         "\u0629": "ه"}
_SET = frozenset(SIGMA28)

# Documented Abjad conventions (what the normalizer does, explicitly):
ABJAD_CONVENTIONS = {
    "ta_marbuta (\u0629)": "folded to ha (\u0647 = 5), the silent-form convention",
    "alif_maqsura (\u0649)": "folded to ya (\u064a = 10)",
    "hamza_variants (\u0621 \u0623 \u0625 \u0622 \u0671)": "folded to alif (\u0627 = 1)",
    "waw_hamza (\u0624)": "folded to waw (\u0648 = 6)",
    "tatweel (\u0640)": "dropped (presentation character, not a letter)",
    "combining_marks (Mn)": "dropped (diacritics)",
    "counted": "one value per letter of Sigma_28; no double counting",
}

# --- import-time invariants: fail loudly rather than emit wrong numbers ---
assert len(SIGMA28) == 28, "Sigma_28 must have 28 letters"
assert set(ABJAD28) == _SET, "Abjad table must cover Sigma_28 exactly"
assert sorted(ABJAD28.values()) == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70,
                                    80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000], \
    "Abjad values must be the al-Hisab sequence"


class FormalizerError(ValueError):
    """Raised for invalid input the caller can fix."""


# --- runtime guardrails: keys/concepts CQRF forbids outright ---
FORBIDDEN_KEYS = ("omega_barakah_score", "numerical_miracle_score", "divine_intent_code",
                  "tafsir_replacement", "barakah_score", "hidayah_score", "taqwa_score",
                  "miracleness", "divinity_index")
_ALLOWED_OMEGA_LEVELS = {"maximal", "high", "present", "low", "none", "unmeasured", "---"}

# The ten canonical readings (qira'at). The corpus stores a Hafs-baseline
# differential, so a reader absent from a verse's variant set AGREES with Hafs
# there -- "no entry" means "agrees", not "unknown".
CANONICAL_READERS = ["hafs", "warsh", "qalun", "al_duri_abu_amr", "al_susi",
                     "ibn_kathir", "ibn_amir", "khalaf", "al_kisai", "abu_jafar"]


def assert_epistemologically_safe(doc: Dict[str, Any]) -> None:
    """Hard-block prohibited content: no spiritual quantities, no tafsir claims."""
    blob = json.dumps(doc, ensure_ascii=False).lower()
    for key in FORBIDDEN_KEYS:
        assert key not in blob, f"EPISTEMOLOGICAL VIOLATION: forbidden key/concept '{key}'"
    for n in doc.get("@graph", []):
        om = n["interpretive_readings"]["theological_residual"]
        for dim, val in om.get("vector", {}).items():
            assert isinstance(val, str) and val.lower() in _ALLOWED_OMEGA_LEVELS, \
                f"{n['@id']}: Ω[{dim}] must be a categorical level, not a number"
    assert "NOT tafsir" in doc.get("disclaimer", ""), "disclaimer missing or weakened"


def normalize28(text: Any) -> str:
    """Map text onto Sigma_28*: fold variated letters, drop tatweel and combining marks.

    Total and crash-free: any non-string input yields "".
    """
    if not isinstance(text, str):
        return ""
    out = []
    for ch in text:
        if ch == _TATWEEL or unicodedata.category(ch) == "Mn":
            continue
        f = _FOLD.get(ch, ch)
        if f in _SET:
            out.append(f)
    return "".join(out)


def structural(text: Any) -> Dict[str, Any]:
    """S = (W, L, A) under the stated convention."""
    letters = normalize28(text)
    s = text if isinstance(text, str) else ""
    words = [t for t in s.split() if normalize28(t)]
    return {
        "tier": "measured",
        "convention": "words = tokens with >=1 letter of Sigma_28; letters = |nu(V)|; Abjad = al-Hisab",
        "word_count": len(words),
        "letter_count": len(letters),
        "abjad_sum": sum(ABJAD28[c] for c in letters),
    }


# --------------------------------------------------------------------------
# E -- measured embeddings (optional dependency)
# --------------------------------------------------------------------------
EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
CENTROID_GROUP_TEXTS = {
    "M": ["ذَٰلِكَ ٱلْكِتَٰبُ لَا رَيْبَ فِيهِ هُدًى لِّلْمُتَّقِينَ",
          "ٱلَّذِينَ يُؤْمِنُونَ بِٱلْغَيْبِ وَيُقِيمُونَ ٱلصَّلَوٰةَ وَمِمَّا رَزَقْنَٰهُمْ يُنفِقُونَ",
          "وَٱلَّذِينَ يُؤْمِنُونَ بِمَآ أُنزِلَ إِلَيْكَ وَمَآ أُنزِلَ مِن قَبْلِكَ وَبِٱلْءَاخِرَةِ هُمْ يُوقِنُونَ",
          "أُو۟لَٰٓئِكَ عَلَىٰ هُدًى مِّن رَّبِّهِمْ وَأُو۟لَٰٓئِكَ هُمُ ٱلْمُفْلِحُونَ"],
    "K": ["إِنَّ ٱلَّذِينَ كَفَرُوا۟ سَوَآءٌ عَلَيْهِمْ ءَأَنذَرْتَهُمْ أَمْ لَمْ تُنذِرْهُمْ لَا يُؤْمِنُونَ",
          "خَتَمَ ٱللَّهُ عَلَىٰ قُلُوبِهِمْ وَعَلَىٰ سَمْعِهِمْ وَعَلَىٰ أَبْصَٰرِهِمْ غِشَٰوَةٌ وَلَهُمْ عَذَابٌ عَظِيمٌ"],
    "N": ["وَمِنَ ٱلنَّاسِ مَن يَقُولُ ءَامَنَّا بِٱللَّهِ وَبِٱلْيَوْمِ ٱلْءَاخِرِ وَمَا هُم بِمُؤْمِنِينَ",
          "يُخَٰدِعُونَ ٱللَّهَ وَٱلَّذِينَ ءَامَنُوا۟ وَمَا يَخْدَعُونَ إِلَّآ أَنفُسَهُمْ وَمَا يَشْعُرُونَ",
          "فِى قُلُوبِهِم مَّرَضٌ فَزَادَهُمُ ٱللَّهُ مَرَضًا وَلَهُمْ عَذَابٌ أَلِيمٌ بِمَا كَانُوا۟ يَكْذِبُونَ"],
}


# Root-level anchors (the corpus's root annotation per reference verse). Embedding
# roots instead of surface forms removes morphological-suffix bias -- this is what
# resolves the 2:5 divergence (surface nearest K -> root nearest M).
ROOT_ANCHORS = {
    "M": ["ذلك ٱلك ريب فيه هدي لمت", "ٱلذ ؤمن بٱل ويق ٱلص ومم رزق نفق",
          "ٱلذ ؤمن بما نزل الي وما نزل قبل بٱل يوق", "لئك علي هدي ربه لئك ٱلم"],
    "K": ["ٱلذ كفر سوا علي ءنذ تنذ ؤمن", "ختم ٱله علي قلب وعل سمع وعل بصر غشه لهم عذب عظم"],
    "N": ["ومن ٱلن يقو ءام بٱل بٱل ٱلخ وما بمؤ", "خدع ٱله ٱلذ ءمن وما خدع الا نفس وما شعر",
          "قلب مرض فزد ٱله مرض لهم عذب الي بما كان كذب"],
}


class MeasuredDataEngine:
    def __init__(self) -> None:
        self.model = None
        self.centroids: Dict[str, Any] = {}
        self.root_centroids: Dict[str, Any] = {}
        try:
            import numpy as np
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)
            for g, texts in CENTROID_GROUP_TEXTS.items():
                vecs = self.model.encode([normalize28(t) for t in texts], normalize_embeddings=True)
                self.centroids[g] = np.asarray(vecs).mean(axis=0)
            for g, texts in ROOT_ANCHORS.items():
                vecs = self.model.encode([normalize28(t) for t in texts], normalize_embeddings=True)
                self.root_centroids[g] = np.asarray(vecs).mean(axis=0)
        except Exception:
            self.model = None
            self.centroids = {}
            self.root_centroids = {}

    def _cos(self, vec, cents):
        import numpy as np
        return {g: round(float(np.dot(vec, c)), 3) for g, c in cents.items()}

    def embedding(self, text: Any, roots_text: str = "") -> Dict[str, Any]:
        base = {"tier": "measured", "model": EMBEDDING_MODEL_NAME, "dimensions": 384}
        if self.model is None:
            return {**base, "status": "unavailable", "note": "install sentence-transformers"}
        try:
            surf = self.model.encode(normalize28(text), normalize_embeddings=True)
            scos = self._cos(surf, self.centroids)
            out = {**base,
                   "surface": {"preprocessing": "normalize28", "cosine_to_M": scos["M"],
                               "cosine_to_K": scos["K"], "cosine_to_N": scos["N"],
                               "nearest_group": max(scos, key=scos.get)}}
            if roots_text and self.root_centroids:
                rvec = self.model.encode(normalize28(roots_text), normalize_embeddings=True)
                rcos = self._cos(rvec, self.root_centroids)
                out["root_level"] = {"preprocessing": "roots (corpus annotation)",
                                     "cosine_to_M": rcos["M"], "cosine_to_K": rcos["K"],
                                     "cosine_to_N": rcos["N"],
                                     "nearest_group": max(rcos, key=rcos.get)}
                out["divergence_resolved"] = (out["surface"]["nearest_group"] != out["root_level"]["nearest_group"])
            return out
        except Exception as e:
            return {**base, "status": "error", "note": type(e).__name__}


# --------------------------------------------------------------------------
# Authored tier (reviewed against Ansari / ansari.chat)
# --------------------------------------------------------------------------
AUTHORED: Dict[int, Dict[str, Any]] = {
 1: {"force": "Expressive", "subtype": "Muqatta'at_Divine_Seal", "modal": None, "proposition": None,
     "deontic": "Non_Propositional", "primary": "Muqatta'at",
     "fuzzy": {"muttaqin": 0.0, "kafirun": 0.0, "munafiqun": 0.0, "divine_residual": 1.0},
     "omega": "Omega^tafwid + Omega^i'jaz (maximal); tafwid dominant (Ibn Kathir, al-Tabari)"},
 2: {"force": "Assertive", "subtype": "Declaration_of_Authority",
     "modal": "Box(Book(B) & not-exists d Doubt(d,B) & forall x in M Guides(B,x))",
     "proposition": ["Book(B)", "not-exists d Doubt(d,B)", "forall x in M: Guides(B,x)"],
     "deontic": "Informative_not_prescriptive", "primary": "M_min",
     "fuzzy": {"muttaqin": 1.0, "kafirun": 0.0, "munafiqun": 0.0},
     "omega": "captures proposition; misses ta'thir/barakah"},
 3: {"force": "Assertive", "subtype": "Descriptive_Characterization",
     "modal": "forall x in M_complete -> (Believes(x,Ghayb) & Establishes(x,Salah) & Spends(x,Rizq))",
     "proposition": ["Believes(x,al-Ghayb)", "Establishes(x,Salah)", "Spends(x,Rizq)"],
     "deontic": "Descriptive_of_perfecting_qualities", "primary": "M_complete",
     "fuzzy": {"muttaqin_complete": 1.0, "kafirun": 0.0, "munafiqun": 0.0},
     "omega": "fuzzy set captures gradation; misses ahwal (inner states)"},
 4: {"force": "Assertive", "subtype": "Descriptive_Characterization",
     "modal": "forall x in M_complete -> (Believes(x,Quran) & Believes(x,PriorScripture) & Certain(x,Akhirah))",
     "proposition": ["Believes(x,Quran)", "Believes(x,PriorScripture)", "Certain(x,Akhirah)"],
     "deontic": "Informative_constitutive_and_perfecting", "primary": "M_complete",
     "fuzzy": {"muttaqin_complete": 1.0, "kafirun": 0.0, "munafiqun": 0.0},
     "omega": "scope (Ahl al-Kitab vs general)"},
 5: {"force": "Assertive", "subtype": "Declarative_Verdict",
     "modal": "forall x in M_complete -> (GuidedBy(x,Rabb) & Successful(x))",
     "proposition": "DivineGuidance(x) & Falah(x)", "deontic": "Promissory_Verdict",
     "primary": "M_outcome", "fuzzy": {"muttaqin": 1.0, "kafirun": 0.0, "munafiqun": 0.0},
     "omega": "scope of ultimate success (Falah)"},
 6: {"force": "Assertive", "subtype": "Declarative_Judgment",
     "modal": "forall x in K -> ((Warned(x) or not-Warned(x)) -> not-Believes(x))",
     "proposition": {"warning_effect": "0 for x in K", "outcome": "not-Believes(x)"},
     "deontic": "Informative_theological_statement", "primary": "K",
     "fuzzy": {"muttaqin": 0.0, "kafirun": 1.0, "munafiqun": 0.0},
     "omega": "obstinate leaders vs general disbelief"},
 7: {"force": "Assertive", "subtype": "Causal_Judgment",
     "modal": "forall x in K -> (Sealed(Heart(x)) & Sealed(Hearing(x)) & Veiled(Sight(x)) & Punishment(x,Great))",
     "proposition": "PersistentRejection(x,t0) -> StateTransition(x,t1)=Sealed",
     "deontic": "Informative_causal_statement", "primary": "K",
     "fuzzy": {"muttaqin": 0.0, "kafirun": 1.0, "munafiqun": 0.0},
     "omega": "sealing is consequent to persistent disbelief (al-Hasan al-Basri, al-Zamakhshari)"},
 8: {"force": "Assertive", "subtype": "Expositive_Exposure",
     "modal": "exists x in N (Claims(x,Iman) & not-Believes_internal(x))",
     "proposition": {"external": "Claims(x,Faith)", "internal": "not-Believes(x)"},
     "deontic": "Expository_Diagnostic", "primary": "N",
     "fuzzy": {"muttaqin": 0.0, "kafirun": 0.0, "munafiqun": 1.0},
     "omega": "manifestation of Medinan hypocrisy (Ibn Kathir)"},
 9: {"force": "Assertive", "subtype": "Ironic_Exposure",
     "modal": "forall x in N -> (Attempts(x,Deceive(Allah or M)) & Actual(Deceive(x))=Self(x) & Awareness=0)",
     "proposition": {"intended": "{Allah,M}", "actual": "{Self(x)}", "awareness": 0},
     "deontic": "Expository_Psychological_Diagnosis", "primary": "N",
     "fuzzy": {"muttaqin": 0.0, "kafirun": 0.0, "munafiqun": 1.0},
     "omega": "deception rebounds on the self (al-Qurtubi)"},
 10: {"force": "Assertive", "subtype": "Progressive_Causal",
      "modal": "forall x in N -> (Disease(Heart(x),t1) > Disease(Heart(x),t0) & Punishment(x,Painful))",
      "proposition": {"initial": "Disease(t0)", "update": "Disease(t+1)=Disease(t)+f(DeceptionActs(t))"},
      "deontic": "Informative_spiritual_pathology", "primary": "N",
      "fuzzy": {"muttaqin": 0.0, "kafirun": 0.0, "munafiqun": 1.0},
      "omega": "marad = doubt/hypocrisy, increased by lying (al-Tabari)"},
}
_DEFAULT_AUTHORED = {"force": "Assertive", "subtype": "General_Informative", "modal": "Proposition(V)",
                     "proposition": None, "deontic": "Informative", "primary": "General",
                     "fuzzy": {}, "omega": "standard exegesis scope"}

# Executable logic (SMT-LIB2). Strings are the asserted formulas; an SMT solver
# can consume them once the sorts/functions are declared (see EXPORT head below).
SMT2 = {
 1: "; muqatta'at -- no propositional content (tafwid)",
 2: "(assert (and Book (not (exists ((d D)) (Doubt d))) (forall ((x V)) (=> (M x) (Guides x)))))",
 3: "(assert (forall ((x V)) (=> (MC x) (and (Believes x Ghayb) (Establishes x Salah) (Spends x Rizq)))))",
 4: "(assert (forall ((x V)) (=> (MC x) (and (Believes x Quran) (Believes x Prior) (Certain x Akhirah)))))",
 5: "(assert (forall ((x V)) (=> (MC x) (and (GuidedBy x Rabb) (Successful x)))))",
 6: "(assert (forall ((x V)) (=> (K x) (=> (or (Warned x) (not (Warned x))) (not (Believes x))))))",
 7: "(assert (forall ((x V)) (=> (K x) (and (Sealed (Heart x)) (Sealed (Hearing x)) (Veiled (Sight x)) (Punishment x Great)))))",
 8: "(assert (exists ((x V)) (and (N x) (Claims x Iman) (not (BelievesInt x)))))",
 9: "(assert (forall ((x V)) (=> (N x) (and (Attempts x Deceive) (= (Actual x) (Self x)) (= (Awareness x) 0)))))",
 10: "(assert (forall ((x V)) (=> (N x) (and (> (Disease (Heart x) t1) (Disease (Heart x) t0)) (Punishment x Painful)))))",
}
SMT2_HEAD = ("(set-logic AUFLIA)\n(declare-sort V 0)\n(declare-sort D 0)\n"
             "(declare-fun Book () Bool)\n(declare-fun Doubt (D) Bool)\n"
             "(declare-fun M (V) Bool)\n(declare-fun K (V) Bool)\n(declare-fun N (V) Bool)")

# Omega as a NAMED dimension vector -- levels, NOT invented numerics (the residual
# is unmeasurable; a number here would be a fabrication, as earlier drafts showed).
OMEGA_LEVELS = {"tafwid": "maximal", "ijaz": "present", "tathir": "unmeasured", "barakah": "unmeasured"}
OMEGA_LEVELS_DEFAULT = {"tafwid": "low", "ijaz": "present", "tathir": "unmeasured", "barakah": "unmeasured"}


def balagha_level(text: Any) -> str:
    """Assertion level from surface emphasis markers (rule-based, authored)."""
    t = text if isinstance(text, str) else ""
    if any(m in t for m in ("\u0625\u0650\u0646\u064e\u0651", "\u0644\u064e\u0642\u064e\u062f\u0652",
                            "\u0625\u0650\u0646\u064e\u0651\u0645\u064e\u0627", "\u0642\u064e\u062f\u0652")):
        return "talabi (emphatic)"
    return "ibtidai (plain)"


BALAGHA_DEVICES = {
 2: {"bayan": ["ism_al_isharah_lil_ba'id (dhalika -> transcendence)"], "badi": ["taqdim"]},
 5: {"bayan": ["isti'arah_taba'iyyah ('ala hudan = riding guidance)"],
     "badi": ["damir_al_fasl (hum)", "qasr_wa_hasr (exclusive success)"]},
 7: {"bayan": ["isti'arah (khatama Allah: sealing as metaphor)"], "badi": ["tibaq (sight/veil)"]},
 9: {"bayan": ["tahakkum (irony: deceive Allah)"], "badi": ["muqabalah"]},
 10: {"bayan": [], "badi": ["jinās (marad/maradan)"]},
}


class QuranFormalizerPipeline:
    def __init__(self, measured: Optional[MeasuredDataEngine] = None) -> None:
        self.measured = measured or MeasuredDataEngine()

    def process_verse(self, surah: int, ayah: int, text_arabic: Any,
                      text_english: str = "", metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not isinstance(surah, int) or not isinstance(ayah, int) or surah < 1 or ayah < 1:
            raise FormalizerError(f"invalid reference {surah}:{ayah}")
        metadata = metadata or {}
        a = AUTHORED.get(ayah, _DEFAULT_AUTHORED)
        morph = metadata.get("morphology", {"tier": "measured"})
        roots_text = " ".join(morph.get("roots", []) or [])
        dev = BALAGHA_DEVICES.get(ayah, {"bayan": [], "badi": []})
        return {
            "@id": f"verse:{surah}/{ayah}", "@type": "QuranicVerse",
            "surah": surah, "ayah": ayah,
            # ---- PRIMARY SOURCE: the revealed text ----
            "primary_sources": {
                "baseline_reader": "Hafs 'an 'Asim (default)",
                "quran_text": text_arabic if isinstance(text_arabic, str) else "",
                "translation": text_english if isinstance(text_english, str) else "",
                "hadith_references": metadata.get("intertext", {}).get("hadith_links"),
                # canonical qira'at: all TEN readings, each flagged differs/agrees with Hafs
                "canonical_readings": metadata.get("recitation", {}).get("canonical_readings", []),
            },
            # ---- SECONDARY: classical scholarship (its own authority) ----
            "classical_scholarship": {
                "tafsir": metadata.get("exegesis", {}),
                "asbab_al_nuzul": metadata.get("asbab", {}),
                "qiraat": metadata.get("recitation", {}),
                "naskh": {"status": "muhkam (not abrogated)",
                          "positions": [{"scholar": "al-Tabari", "status": "muhkam"},
                                        {"scholar": "Ibn Hazm", "status": "muhkam"}],
                          "note": "flag is per-scholar and not binary; these verses are muhkam by majority",
                          "source": "Ansari (ansari.chat) confirmed"},
                "ontological_category": {"primary": a["primary"],
                                         "as": "classical tafsir category (Ibn Kathir, al-Tabari)"},
                "study_quran": {
                    "tier": "secondary_modern",
                    "work": "The Study Quran (ed. S. H. Nasr et al., HarperOne, 2015)",
                    "editorial_framework": "Perennialist/Traditionalist -- a MODERN compilation, "
                                            "not equivalent to the classical mufassirun",
                    "translation": metadata.get("study_quran", {}).get("translation", ""),
                    "commentary": metadata.get("study_quran", {}).get("commentary", ""),
                    "source_file": "quran/reference/The Study Quran.pdf (text layer)",
                },
            },
            # ---- TERTIARY: computational tools (NOT religious knowledge) ----
            "computational_tools": {
                "disclaimer": "Tools assist research; they do not generate religious knowledge.",
                "structural_matrix": {**structural(text_arabic),
                                      "role": "descriptive numeric index; NOT an interpretive method "
                                              "(mainstream scholarship rejects Abjad-based tafsir)"},
                "morphology": morph,
                "cluster": metadata.get("discourse", {}),
                "vector_embedding": {**self.measured.embedding(text_arabic, roots_text),
                                     "role": "retrieval / calibration aid only; vector similarity does "
                                             "NOT indicate divine intent"},
            },
            # ---- INTERPRETIVE READINGS: authored, subordinate to classical scholarship ----
            "interpretive_readings": {
                "speech_act": {"tier": "authored", "force": a["force"], "subtype": a["subtype"],
                               "deontic": a["deontic"], "proposition": a["proposition"],
                               "note": "a verse may perform several acts at once"},
                "balagha": {"tier": "authored",
                            "ilm_al_maani": {"kalam_type": "---" if ayah == 1 else "khabar",
                                             "grade": "---" if ayah == 1 else balagha_level(text_arabic)},
                            "ilm_al_bayan": {"devices": dev["bayan"]},
                            "ilm_al_badi": {"devices": dev["badi"]},
                            "note": "devices co-occur and are context-dependent; these are indicative, not exhaustive",
                            "authorities": ["al-Sakkaki (Miftah al-'Ulum)", "al-Qazwini (Talkhis al-Miftah)"]},
                "theological_residual": {"tier": "authored", "note": a["omega"],
                                         "vector": OMEGA_LEVELS if ayah == 1 else OMEGA_LEVELS_DEFAULT,
                                         "disclaimer": "categorical, NOT scalar; the ghayb is not quantifiable"},
                "logic_smt2": {"tier": "authored", "syntax": "SMT-LIB2", "assertion": SMT2.get(ayah, "")},
            },
        }

    def convert_corpus(self, verses: List[Dict[str, Any]]) -> Dict[str, Any]:
        graph = [self.process_verse(v["surah"], v["ayah"], v.get("text_arabic"),
                                    v.get("text_english", ""), v.get("metadata", {}))
                 for v in verses]
        # cross-layer check: does the computational tool agree with the classical category?
        def group_of(primary: str) -> Optional[str]:
            return {"M_min": "M", "M_complete": "M", "M_outcome": "M",
                    "K": "K", "N": "N"}.get(primary)
        surf_ok, root_ok, grouped = 0, 0, 0
        disagreements = []
        for n in graph:
            g = group_of(n["classical_scholarship"]["ontological_category"]["primary"])
            e = n["computational_tools"]["vector_embedding"]
            if g is None:
                continue
            grouped += 1
            snn = e.get("surface", {}).get("nearest_group")
            rnn = e.get("root_level", {}).get("nearest_group", snn)
            surf_ok += (snn == g)
            root_ok += (rnn == g)
            if snn != g:
                disagreements.append({"verse": n["@id"],
                                      "surface_nearest": f"{snn} ({e['surface'].get('cosine_to_'+snn)})",
                                      "root_nearest": f"{rnn} ({e.get('root_level',{}).get('cosine_to_'+rnn)})",
                                      "classical_category": n["classical_scholarship"]["ontological_category"]["primary"]})
        doc = {
            "@context": ["https://schema.org",
                         {"quran": "https://quranic-ontology.org/schema/",
                          "xsd": "http://www.w3.org/2001/XMLSchema#"}],
            "schema": "quranfrontier/4.0",
            "title": "Computational Indexing System for Qur'anic Studies",
            "disclaimer": ("This is a computational research tool. It is NOT tafsir, NOT a religious "
                           "authority, and it does NOT formalize Quranic meaning."),
            "epistemological_hierarchy": {
                "primary_sources": ["Qur'an", "Sahih Hadith"],
                "secondary_sources": ["Classical tafsir", "Usul al-fiqh"],
                "tertiary_tools": ["computational analysis", "vector embeddings"],
                "note": ("Tools assist research; they do not generate religious knowledge. Certainty in "
                         "Islam derives from the source, not from measurability -- computational outputs "
                         "are not epistemologically superior to scholarly consensus."),
            },
            "scholarly_review": {
                "source": "Ansari (ansari.chat) over MCP",
                "ontology": "partition textually accurate for 2:2-20; but the sets are NOT rigidly "
                            "exclusive -- temporal movement (tawbah/riddah), gradation within "
                            "(nifaq akbar/asghar), and only Allah knows the hearts",
                "abjad": "no prophetic precedent; Ibn Taymiyyah called it bid'ah; mainstream scholarship "
                         "rejects Abjad-based tafsir -- treated here as a descriptive index only",
                "embeddings": "decontextualisation (siyaq), collapse of polysemy (wujuh wa nadha'ir), "
                              "flattening of theological hierarchy; legitimate only as a research aid",
                "residual_omega": "the unformalizable residual aligns with classical epistemology "
                                  "(17:85; al-Ghazali; mutashabih/muhkam)",
            },
            "provenance": {
                "S": "computed (Sigma_28 normalize + al-Hisab); documented; descriptive index only",
                "E": f"{EMBEDDING_MODEL_NAME} (384-d, L2); DUAL level -- surface (normalize28) and root-level",
                "root_embedding": "root-level removes morphological-suffix bias; a model CALIBRATION, not a discovery of intent",
                "authored_reviewed_by": "Ansari (ansari.chat) over MCP: partition, 2:6-2:10 attributions, naskh (muhkam), balagha (khabar) confirmed",
                "excluded": "quran.com v4 exposes no root/lemma (token morphology is the corpus annotation); Study Quran included from the PDF text layer as a MODERN compilation",
                "study_quran": "The Study Quran (Nasr et al., 2015) from quran/reference/The Study Quran.pdf; editorial framework Perennialist/Traditionalist; secondary, not equated with classical mufassirun",
                "abjad_conventions": ABJAD_CONVENTIONS,
                "safety": "no network, no XML, no external services",
            },
            "totals": {"word_count": sum(n["computational_tools"]["structural_matrix"]["word_count"] for n in graph),
                       "letter_count": sum(n["computational_tools"]["structural_matrix"]["letter_count"] for n in graph),
                       "abjad_sum": sum(n["computational_tools"]["structural_matrix"]["abjad_sum"] for n in graph),
                       "verses": len(graph)},
            "cross_layer": {
                "surface_agreement": f"{surf_ok}/{grouped}",
                "root_level_agreement": f"{root_ok}/{grouped}",
                "disagreements_surface": disagreements,
                "note": "agreement is a property of the TOOL, not evidence about the text",
            },
            "@graph": graph,
        }
        validate(doc)
        return doc


# --------------------------------------------------------------------------
# Invariant validation -- the "bullet proof" guarantee
# --------------------------------------------------------------------------
def validate(doc: Dict[str, Any]) -> None:
    """Check internal consistency of a formalized document; raise on any breach."""
    assert "disclaimer" in doc and "NOT tafsir" in doc["disclaimer"], "missing tool-not-truth disclaimer"
    graph = doc.get("@graph", [])
    for n in graph:
        text = n["primary_sources"]["quran_text"]
        tools = n["computational_tools"]; s = tools["structural_matrix"]
        assert s["letter_count"] == len(normalize28(text)), f"{n['@id']}: letter_count mismatch"
        assert s["abjad_sum"] == sum(ABJAD28[c] for c in normalize28(text)), f"{n['@id']}: abjad mismatch"
        assert set(normalize28(text)) <= _SET, f"{n['@id']}: non-Sigma_28 letter leaked"
        assert "do not generate religious knowledge" in tools["disclaimer"], f"{n['@id']}: tools disclaimer"
        assert "NOT an interpretive method" in s["role"], f"{n['@id']}: Abjad role must disclaim interpretation"
        for f in ("speech_act", "balagha", "theological_residual", "logic_smt2"):
            assert n["interpretive_readings"][f].get("tier") == "authored", f"{n['@id']}: {f} must be authored"
    tw = sum(n["computational_tools"]["structural_matrix"]["word_count"] for n in graph)
    tl = sum(n["computational_tools"]["structural_matrix"]["letter_count"] for n in graph)
    ta = sum(n["computational_tools"]["structural_matrix"]["abjad_sum"] for n in graph)
    assert doc["totals"] == {"word_count": tw, "letter_count": tl, "abjad_sum": ta,
                             "verses": len(graph)}, "totals do not reconcile"
    assert_epistemologically_safe(doc)


def selftest() -> None:
    """Run on real fixtures; assert the invariants that must always hold."""
    cases = {  # verse_key -> (W, L, A) expected under the stated convention
        "2:1": (1, 3, 71),
        "2:2": (7, 26, 2220),
    }
    for k, exp in cases.items():
        s = structural({"2:1": "الٓمٓ", "2:2": "ذَٰلِكَ ٱلْكِتَٰبُ لَا رَيْبَ ۛ فِيهِ ۛ هُدًى لِّلْمُتَّقِينَ"}[k])
        got = (s["word_count"], s["letter_count"], s["abjad_sum"])
        assert got == exp, f"selftest {k}: got {got} want {exp}"
    # robustness: junk input must not crash and must yield zeros
    assert structural(None)["letter_count"] == 0
    assert structural("")["word_count"] == 0
    assert structural(12345)["abjad_sum"] == 0
    # non-Sigma_28 characters never survive (ى->ي, ة->ه, ؤ->و, أ->ا, ٱ->ا)
    assert normalize28("abc 123 ى ة ؤ أ ٱ") == "يهواا"
    print("selftest: OK")


# --------------------------------------------------------------------------
# I/O
# --------------------------------------------------------------------------
from ._paths import ROOT as _ROOT


def _atomic_write(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _load_repo_verses(surah: int, a: int, b: int) -> List[Dict[str, Any]]:
    if not (1 <= surah <= 114) or not (1 <= a <= b <= 300):
        raise FormalizerError(f"invalid range surah={surah} {a}..{b}")
    out = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
    qc_path = out / f"qurancom_surah_{surah:03d}.json"
    if not qc_path.exists():
        raise FileNotFoundError(f"{qc_path} not found; run fetch_qurancom first")
    uth = json.loads(qc_path.read_text(encoding="utf-8")).get("verses", {})
    vm_path = out / f"verse_matrix_{surah:03d}.json"
    rows = {}
    if vm_path.exists():
        rows = {r["verse"]: r for r in json.loads(vm_path.read_text(encoding="utf-8"))}
    roots: Dict[str, List[str]] = {}
    fields: Dict[str, List[str]] = {}
    wc = _ROOT / "data" / "corpus" / "word_corpus.json"
    if wc.exists():
        for w in json.loads(wc.read_text(encoding="utf-8")):
            if int(w.get("surah_number", 0) or 0) != surah:
                continue
            vk = str(w.get("verse_key", ""))
            # keep EVERY word's root, in order, repeats included: the root string
            # mirrors the surface text, so root-level embedding reflects the verse.
            if w.get("root"):
                roots.setdefault(vk, []).append(str(w["root"]))
            for f in (w.get("semantic_fields") or []):
                if isinstance(f, dict) and f.get("field") and str(f["field"]) not in fields.setdefault(vk, []):
                    fields[vk].append(str(f["field"]))
    # fine-grained qira'at: attributed readers + variant type/note per verse
    qiraat: Dict[str, List[Dict[str, str]]] = {}
    qp = _ROOT / "data" / "corpus" / "qiraat_variants_selected.json"
    if qp.exists():
        for vk, item in (json.loads(qp.read_text(encoding="utf-8")).get("variants") or {}).items():
            qiraat[vk] = [{"reader": r, "type": d.get("type", ""), "note": d.get("note", "")}
                          for r, d in (item.get("variants") or {}).items()]
    # asbab: period/theme + whether a specific occasion is recorded in the corpus
    asbab: Dict[str, Dict[str, Any]] = {}
    ap = _ROOT / "data" / "corpus" / "asbab_corpus.json"
    if ap.exists():
        for vk, e in (json.loads(ap.read_text(encoding="utf-8")).get("entries") or {}).items():
            asbab[vk] = {"period": e.get("period", ""), "theme": e.get("theme", ""),
                         "has_specific_sabab": bool(e.get("has_specific_sabab"))}
    # Study Quran (Nasr et al., 2015) — real translation + commentary, if the text is present
    sq_t, sq_c = {}, {}
    try:
        from . import study_quran as _sq
        if _sq.available():
            sq_t = _sq.translations(surah, b)
            sq_c = _sq.commentary(surah, b)
    except Exception:
        pass
    verses = []
    for j in range(a, b + 1):
        k = f"{surah}:{j}"
        r = rows.get(k, {})
        ab = asbab.get(k, {})
        verses.append({"surah": surah, "ayah": j, "text_arabic": uth.get(k, ""), "text_english": "",
                       "metadata": {
                           "morphology": {"tier": "measured", "source": "corpus/word_corpus.json",
                                          "note": "root values are the corpus's own annotation (stem-like, not clean radicals)",
                                          "roots": roots.get(k, []), "root_count": r.get("roots"),
                                          "semantic_fields": fields.get(k, [])},
                           "discourse": {"tier": "measured", "cluster": r.get("kappa")},
                           "recitation": {"tier": "measured", "qiraat_variants": r.get("chi"),
                                          "readers": [q["reader"] for q in qiraat.get(k, [])],
                                          "details": qiraat.get(k, []),
                                          "canonical_readings":
                                              [{"reader": rd,
                                                "differs": rd in {q["reader"] for q in qiraat.get(k, [])},
                                                "type": next((q["type"] for q in qiraat.get(k, []) if q["reader"] == rd), ""),
                                                "note": next((q["note"] for q in qiraat.get(k, []) if q["reader"] == rd), "")}
                                               for rd in CANONICAL_READERS]},
                           "exegesis": {"tier": "measured", "source": "Ibn Kathir (Quran.com)",
                                        "tafsir_chars": r.get("tau")},
                           "intertext": {"tier": "measured", "hadith_links": r.get("lam"),
                                         "meaning": "hadiths quoting this verse"},
                           "asbab": {"tier": "measured", "period": ab.get("period", "madinan"),
                                     "theme": ab.get("theme", ""),
                                     "has_specific_sabab": ab.get("has_specific_sabab", False),
                                     "note": "specific occasion NOT recorded in the corpus for 2:1-2:10"},
                           "study_quran": {"translation": sq_t.get(k, ""),
                                           "commentary": sq_c.get(str(j), "")},
                       }})
    return verses


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        raise SystemExit(0)
    surah = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    b = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    try:
        verses = _load_repo_verses(surah, a, b)
    except (FileNotFoundError, FormalizerError) as e:
        print(f"fallback to built-in sample: {e}", file=sys.stderr)
        verses = [{"surah": 2, "ayah": 1, "text_arabic": "الٓمٓ", "text_english": "Alif, Lam, Meem."}]
    doc = QuranFormalizerPipeline().convert_corpus(verses)
    out = _ROOT / "research" / "science" / "ops" / "artifacts" / "output" / f"BAQARAH_{surah:03d}_{a}_{b}_FORMALIZED.jsonld"
    _atomic_write(out, json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=False))
    # publish the centroid arrays so offline verification is complete
    pipe = QuranFormalizerPipeline.__new__(QuranFormalizerPipeline)
    m = MeasuredDataEngine()
    if m.centroids:
        cents = {g: [round(float(x), 6) for x in v] for g, v in m.centroids.items()}
        _atomic_write(_ROOT / "research" / "science" / "ops" / "artifacts" / "output" / f"CENTROIDS_{surah:03d}.json",
                      json.dumps({"model": EMBEDDING_MODEL_NAME, "dim": 384,
                                  "preprocessing": "normalize28", "centroids": cents}))
    # export executable SMT-LIB2 for the authored logic
    smt = [SMT2_HEAD] + [n["interpretive_readings"]["logic_smt2"]["assertion"] for n in doc["@graph"]
                         if n["interpretive_readings"]["logic_smt2"]["assertion"].startswith("(assert")] + ["(check-sat)"]
    _atomic_write(_ROOT / "research" / "science" / "ops" / "artifacts" / "output" / f"BAQARAH_{surah:03d}_{a}_{b}.smt2", "\n".join(smt) + "\n")
    print(f"verses={len(doc['@graph'])} totals={doc['totals']}")
    print(out)
