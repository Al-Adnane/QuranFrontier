"""Translation into predicate form, derived from the iʿrāb.

What this is. A verse is rendered as a set of typed relations whose arcs come from the
grammatical analysis, not from invention:

    الحمدُ للهِ ربِّ العالمين
      الحمدُ      مبتدأ                ->  TOPIC
      للهِ        جارّ ومجرور خبر       ->  PRED  (so: TOPIC = PRED)
      ربِّ        صفة لله               ->  MOD
      العالمين    مضاف إليه             ->  GEN

    HAMD(x) ∧ POSS(x, ALLĀH) ∧ RABB(ALLĀH, ʿĀLAMĪN)

Every arc carries the iʿrāb clause that produced it, so the translation can be checked
against the grammar rather than trusted. Predicate symbols are the word's own root.

What this is NOT:

  * not tafsīr — the iʿrāb states grammatical function, not meaning;
  * not a claim that the predicate captures what the verse says. `POSS(x, ALLAH)` records
    that the genitive attaches the praise to God; whether that is "belonging", "due to",
    or "for" is a question the grammar does not settle and the tafsīr does, with sources;
  * not paraphrase-free. A relation name is a gloss on a grammatical term, and the mapping
    is declared in ROLES below so it can be argued with.

The point of building it: it is the largest part of the verse's structure that can be
derived mechanically. It is the honest floor of a "mathematical translation", not a ceiling.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from . import surface as S

#: iʿrāb term -> relation. The mapping is a declared policy, not a fact of Arabic.
ROLES: Dict[str, str] = {
    # longest first: "جار ومجرور" must win over a bare "مجرور", and "مفعول به ثانٍ"
    # over "مفعول به". Matched in this order, so the specific term is never shadowed.
    "مفعول به ثانٍ": "OBJ2",
    "مفعول به ثان": "OBJ2",
    "مفعول به أول": "OBJ",
    "جار ومجرور": "PP",
    "نائب فاعل": "AGENT",
    "مضاف إليه": "GEN",
    "مفعول به": "OBJ",
    "مبتدأ": "TOPIC",
    "خبر": "PRED",
    "نعت": "MOD",
    "صفة": "MOD",
    "فاعل": "AGENT",
    "بدل": "APPOS",
    "معطوف": "CONJ",
    "حال": "ADV",
    "تمييز": "SPEC",
    "مجرور": "PP",
}

#: Grammatical meta-words the iʿrāb discusses ABOUT the verse; never arcs of it.
META = {"التقدير", "التاء", "الواو", "الفاء", "الباء", "الكاف", "الهاء", "الميم",
        "الضمير", "جملة", "وجملة", "الظرف", "حرف", "اسم", "فعل", "مضاف"}

#: Words whose root is irregular or absent; keyed by the normalized surface form.
_RAW_ROOTS: Dict[str, str] = {
    "بسم": "سمي", "الله": "أله", "لله": "أله", "بالله": "أله",
    "الرحمن": "رحم", "الرحيم": "رحم", "الحمد": "حمد", "رب": "ربب",
    "العالمين": "علم", "إياك": "إيا", "نعبد": "عبد", "نستعين": "عون",
    "اهدنا": "هدي", "الصراط": "صرط", "المستقيم": "قوم", "الذين": "الذي",
    "غير": "غير", "المغضوب": "غضب", "الضالين": "ضلل", "أنعمت": "نعم",
    "مالك": "ملك", "يوم": "يوم", "الدين": "دين", "عليهم": "علي",
}


def _norm(s: str) -> str:
    s = re.sub(r"[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]", "", s or "")
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ٱ", "ا"),
                 ("ة", "ه"), ("ى", "ي")):
        s = s.replace(a, b)
    return s.strip()


ROOT_OVERRIDE: Dict[str, str] = {_norm(k): v for k, v in _RAW_ROOTS.items()}


def _verse_tokens(surah: int, ayah: int) -> set:
    """Normalized tokens of the actual verse.

    Used to REJECT iʿrāb entries about the verse rather than of it: the books discuss
    particles, pronouns and the omitted estimate ("والتقدير", "والتاء"), and those are not
    arcs of the verse's structure.
    """
    import sqlite3
    from .tafsir_direct import DB
    from .normalizer import tokenize
    rows = []
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        try:
            rows = con.execute("SELECT wordText FROM word_statistics "
                               "WHERE surahNo=? AND ayahNo=?", (surah, ayah)).fetchall()
        except sqlite3.Error:
            rows = []
        finally:
            con.close()
    except Exception:
        rows = []
    out = set()
    for (w,) in rows:
        for t in tokenize(w or ""):
            out.add(_norm(t))
    return out


def _declared_words(irab: str) -> List[Tuple[str, str, str]]:
    """(word, role-term, clause) for each iʿrāb entry.

    Entries appear as ``WORD: relation …``. A role's voice is the first ROLES key found in
    the clause, which is how the ʿirāb books write it; when none is present the clause is
    kept with role None so the arc can be reported as unclassified rather than dropped.
    """
    out: List[Tuple[str, str, str]] = []
    for raw in re.split(r"[\n؛]|(?<=\.)\s+", irab or ""):
        clause = raw.strip()
        if not clause or len(clause) < 4:
            continue
        head = re.split(r"[:：]", clause, maxsplit=1)
        if len(head) != 2:
            continue
        word = head[0].strip(" .،").strip()
        body = head[1]
        if not word or len(word) > 40 or "{" in word:
            continue
        role = next((v for k, v in ROLES.items() if k in body), None)
        out.append((word, role or "", body.strip()))
    return out


def translate(surah: int, ayah: int, *, irab: Optional[str] = None) -> Dict[str, Any]:
    """One verse as typed relations + its formal object."""
    ws = S.word_sciences(surah, ayah)
    text = irab if irab is not None else (ws["irab"] or "")
    entries = _declared_words(text)
    tokens = _verse_tokens(surah, ayah)

    def _stem(w: str) -> str:
        """Strip proclitics (و ف ب ل ك) and the article, so لله matches الله and
        بالصراط matches الصراط. Without this the matcher dropped the governed noun
        of every preposition — i.e. the object of half the verses."""
        w = _norm(w)
        for _ in range(2):
            w = re.sub(r"^(?:و|ف|ب|ل|ك)", "", w) or w
            w = re.sub(r"^ال", "", w) or w
        return w

    stems = {_stem(t) for t in tokens}

    def _on_verse(word: str) -> bool:
        h = _stem(word.split()[0])
        if not h:
            return False
        return h in stems or any(s0.startswith(h) or h.startswith(s0) for s0 in stems)

    arcs: List[Dict[str, Any]] = []
    for word, role, clause in entries:
        if tokens and not _on_verse(word):
            continue
        key = _norm(word.split()[0])
        root = ROOT_OVERRIDE.get(key) or ROOT_OVERRIDE.get(_norm(word))
        arcs.append({"word": word, "relation": role or None, "predicate": root,
                     "clause": clause[:220],
                     "status": "classified" if role else "role_not_stated"})

    # a compact expression: predicate symbols joined by their relations
    by_rel: Dict[str, List[str]] = {}
    for a in arcs:
        r = a["relation"] or "UNCLASSIFIED"
        sym = (a["predicate"] or _norm(a["word"].split()[0])).upper()
        by_rel.setdefault(r, []).append(sym)

    formula = " ∧ ".join(
        f"{rel}({', '.join(syms)})" for rel, syms in by_rel.items())

    return {
        "verse": f"{surah}:{ayah}",
        "text": ws["irab"] is not None,
        "arcs": arcs,
        "classified": sum(1 for a in arcs if a["relation"]),
        "unclassified": sum(1 for a in arcs if not a["relation"]),
        "expression": formula or None,
        "source": "iʿrāb (tafsir-centre) — grammatical function only",
        "note": ("each arc names its iʿrāb clause. A relation symbol is a gloss on a "
                 "grammatical term; the mapping ROLES is declared so it can be disputed. "
                 "This is not tafsīr: the grammar fixes the attachment, not the meaning."),
    }
