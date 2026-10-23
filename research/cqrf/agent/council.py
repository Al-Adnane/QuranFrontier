"""The scholarly council: one specialist per classical faculty, each with a refusal.

Each agent answers a narrow question from retrieved evidence and reports what it could not
establish. None of them writes commentary. Their value is that they *cannot* paper over a
gap: the Linguist cannot rule where there is no iʿrāb, the Hadith evaluator cannot certify a
narration it did not fetch, and the Uṣūlī cannot invent a naskh verdict.

  LinguistAgent          ʿilm al-lugha wa-l-iʿrāb      root, lemma, case, gharīb
  HadithEvaluatorAgent   muṣṭalaḥ al-ḥadīth           grade, disclosure, purpose
  UsuliAgent             uṣūl al-fiqh                 ʿāmm/khāṣṣ, muṭlaq/muqayyad, naskh
  RhetoricAgent          ʿilm al-balāgha              what the balāgha works hold
  SynthesisAgent         al-muḥaqqiq                  documented positions only

The Uṣūlī deserves a note. ʿĀmm/khāṣṣ and muṭlaq/muqayyad are *interpretive acts* — no index
can hand them over. What this agent can do is report (a) what the uṣūl works say about the
verse's wording, quoted, and (b) whether a naskh work records a claim about this verse. It
then refuses to label the verse general or specific, because that labelling is ijtiḥād and
the framework does not perform it.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from . import tools as TL
from .epistemic import Dalalah, Evidence, Position, Purpose, Synthesis, Thubut, Violation


class Agent:
    name = "agent"
    discipline = ""
    refusal: Optional[str] = None

    def _result(self, findings: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": self.name, "discipline": self.discipline,
                "findings": findings, "refusal": self.refusal,
                "generated": False}


class LinguistAgent(Agent):
    name = "LinguistAgent"
    discipline = "ʿilm al-lugha wa-l-iʿrāb"

    def run(self, surah: int, ayah: int, word_index: Optional[int] = None) -> Dict[str, Any]:
        m = TL.analyze_morphology(surah, ayah, word_index)
        has_irab = bool(m.get("irab"))
        words = m.get("words") or []
        self.refusal = (None if has_irab else
                        "no iʿrāb entry for this verse: the agent will not infer case "
                        "endings from the bare rasm")
        return self._result({
            "irab": m.get("irab"),
            "wordCount": len(words),
            "words": words,
            "sarf": m.get("sarf"),
            "qiraatDivergingWords": [q["wordNo"] for q in (m.get("qiraatDiverging") or [])],
            "checked": ["iʿrāb (tafsir-centre)", "lexemes", "ṣarf per word"],
        })


class HadithEvaluatorAgent(Agent):
    name = "HadithEvaluatorAgent"
    discipline = "muṣṭalaḥ al-ḥadīth"

    def run(self, query: str, *, required_grade: Optional[str] = None,
            books: Optional[List[str]] = None) -> Dict[str, Any]:
        r = TL.verify_hadith(query, required_grade=required_grade, books=books)
        ev: List[Evidence] = r.get("evidence") or []
        usable = [e for e in ev if e.purpose == Purpose.HUJJAH]
        virtues = [e for e in ev if e.purpose != Purpose.HUJJAH]
        for e in ev:
            e.check_use()          # raises if a weak one was marked hujjah
        if "error" in r:
            self.refusal = r["error"]
        elif not ev:
            self.refusal = ("no narration retrieved for this query: reported as not retrieved, "
                            "not as non-existence")
        else:
            self.refusal = None
        return self._result({
            "verified": [{"source": e.source, "grade": e.grade, "text": e.text[:400]}
                         for e in usable],
            "fadailOnly": [{"source": e.source, "grade": e.grade, "text": e.text[:300]}
                           for e in virtues],
            "indexReportedTotal": r.get("indexReportedTotal"),
            "unavailable": r.get("unavailable", []),
        })


class UsuliAgent(Agent):
    name = "UsuliAgent"
    discipline = "uṣūl al-fiqh"

    # Ansari (ansari.chat, 2026-10-22) corrected this agent's first design. It withheld
    # ʿāmm/khāṣṣ, muṭlaq/muqayyad and naskh outright, on the reasoning that they are
    # ijtihād. That conflated two different things: the MUJTAHID's applicative reasoning,
    # which belongs to the jurist, and the MUFASSIR's establishment of scope, which
    # al-Shāṭibī (al-Muwāfaqāt) and Ibn Taymiyyah both treat as tafsīr work that precedes
    # and constrains fiqh. Refusing it entirely was overcautious.
    #
    # So the agent now DOES report scope and naskh — as the documented position of a named
    # work, quoted, never as this tool's own determination. What remains refused is the
    # derivation: the tool will not itself declare a verse ʿāmm. The distinction is between
    # "al-Rāzī treats this as ʿāmm" (reportable) and "this verse is ʿāmm" (ijtihād).
    # Unambiguous technical phrases only. The first version included bare "خاص" and
    # "مطلقا", which are ordinary Arabic ("specific to them", "absolutely"), and it also
    # matched "عام" — which means "year". That produced noise on every verse, so the
    # detector was narrowed to phrases a mufassir uses only when discussing scope.
    # Measured: these fire 8 times on 2:229 and 12 on 5:6, and zero on the narrative 2:60,
    # which is the correct result rather than a failure.
    SCOPE_TERMS = ("العموم", "التخصيص", "لفظ عام", "المطلق والمقيد",
                   "الناسخ والمنسوخ", "منسوخ", "ناسخ")
    CATEGORIES = ("ʿāmm", "khāṣṣ", "muṭlaq", "muqayyad", "mansūkh", "muhkam")

    def _scope_passages(self, surah: int, ayah: int) -> List[Dict[str, str]]:
        """Sentences where a work itself speaks about scope or abrogation."""
        import re
        from ..core import tafsir_app as TA
        from ..core import tafsir_direct as TD
        found: List[Dict[str, str]] = []
        texts: List[tuple] = []
        for k, v in TD.local_works(surah, ayah).items():
            if v["status"] == "present":
                texts.append((f"{v['author']} — {v['work']} {v['locator']}", v["text"]))
        app = TA.from_store(surah, ayah)
        for k, v in app["works"].items():
            if v["status"] == "present":
                texts.append((f"{v.get('author')} — {v.get('work')} ({v.get('locator')})",
                              v["text"]))
        for source, t in texts:
            for sent in re.split(r"(?<=[.؟!\n])", t):
                if len(sent) < 40 or len(sent) > 600:
                    continue
                if any(term in sent for term in self.SCOPE_TERMS):
                    found.append({"source": source, "text": sent.strip()})
                    break                      # one passage per work is enough to locate it
        return found

    def run(self, surah: int, ayah: int) -> Dict[str, Any]:
        n = TL.check_naskh_status(surah, ayah)
        scope = self._scope_passages(surah, ayah)
        self.refusal = (
            "the agent reports what named works say about scope and abrogation, quoted. It "
            "does not itself DECLARE this verse ʿāmm, khāṣṣ or mansūkh: the distinction is "
            "between 'al-Rāzī treats this as ʿāmm' (reportable) and 'this verse is ʿāmm' "
            "(the mufassir's ijtihād, which a text index cannot perform). Where no work uses "
            "scope terminology, that means no such discussion was found in these works, not "
            "that the verse has none.")
        return self._result({
            "scopePassages": scope,
            "scopePassageCount": len(scope),
            "naskhPassages": [{"source": e.source, "text": e.text[:500]}
                              for e in (n.get("evidence") or [])],
            "naskhWorks": n.get("works"),
            "naskhNote": n.get("note"),
            "notDerivedByTool": list(self.CATEGORIES),
            "unavailable": n.get("unavailable", []),
        })


class RhetoricAgent(Agent):
    name = "RhetoricAgent"
    discipline = "ʿilm al-balāgha"

    def run(self, surah: int, ayah: int) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for label, slug in (("kashshaf", "kashaf"), ("razi", "alrazi"),
                            ("baydawi", "albaydawee")):
            r = TL.lookup_verse_tradition(surah, ayah, scholar=label)
            ev = r.get("evidence") or []
            out[label] = {"source": ev[0].source, "chars": len(ev[0].text),
                          "text": ev[0].text[:600]} if ev else {"status": "absent"}
        present = [k for k, v in out.items() if "source" in v]
        self.refusal = (None if present else
                        "no balāgha work returned text: the agent will not describe "
                        "rhetorical features from its own reading")
        out["_present"] = present
        return self._result(out)


class SynthesisAgent(Agent):
    name = "SynthesisAgent"
    discipline = "al-muḥaqqiq — fiqh al-iʾtilāf wa-l-tarjīḥ"

    def run(self, question: str, *,
            positions: Optional[List[Position]] = None,
            consensus: Optional[str] = None,
            unresolved: Optional[List[str]] = None,
            refused: Optional[List[str]] = None) -> Dict[str, Any]:
        s = Synthesis(question=question, positions=positions or [],
                      consensus=consensus, unresolved=unresolved or [],
                      refused=refused or [])
        self.refusal = ("the agent does not issue a ruling (ḥukm), a fatwa, or a novel "
                        "position. It compares documented positions and names disagreement.")
        out: Dict[str, Any] = s.as_dict()
        try:
            s.check()                                      # R3
        except Violation as exc:
            out["violation"] = str(exc)
        return self._result(out)


def council() -> Dict[str, Agent]:
    return {"linguist": LinguistAgent(), "hadith": HadithEvaluatorAgent(),
            "usuli": UsuliAgent(), "rhetoric": RhetoricAgent(),
            "synthesis": SynthesisAgent()}
