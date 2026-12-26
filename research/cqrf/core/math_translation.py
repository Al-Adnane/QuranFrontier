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

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from . import surface as S

SYMBOLS = Path(__file__).resolve().parents[1] / "qmath" / "data" / "signature.json"
_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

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
        # a verb's clause goes on to name its agent; that role is the agent's, not the verb's
        plain = re.sub(r"[\u064B-\u065F\u0670]", "", body).strip()
        role = "VERB" if re.match(r"فعل\b", plain) else next((v for k, v in ROLES.items() if k in body), None)
        out.append((word, role or "", body.strip()))
    return out


@lru_cache(maxsize=1)
def _table() -> Dict[str, Any]:
    """The grammar symbols and the numbered roots, from the model's one symbol table."""
    d = json.loads(SYMBOLS.read_text(encoding="utf-8"))
    return {"terms": [(k, re.compile(rf"(?:{g['terms']})(?!\w)" if not g["terms"].endswith(")") else g["terms"]))
                      for k, g in d["grammar"].items() if g["terms"]],
            "glyph": {k: g["glyph"] for k, g in d["grammar"].items()},
            "root": {r: i for i, r in enumerate(d["roots"]["list"].split(), 1)},
            "god": d["consts"]["b1"]["glyph"]}


def _word_terms(clause: str) -> Tuple[List[str], bool, bool]:
    """(grammar terms, is the name of God, heads a possessive) for one word's iʿrāb."""
    found: List[str] = []
    god = False
    plain = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", clause)
    for seg in re.split(r"،\s*|\s+و(?=[﴿(])", plain):
        seg = re.sub(r"^و?(?:[﴿(][^﴾)]*[﴾)]\s*)", "", seg.strip()).strip()
        seg = re.sub(r"^(?:المزحلقة|الفارقة|الموطئة|الأولى|الثانية|المحذوفة)\s+", "", seg)
        if re.match(r"و?(?:شبه )?(?:الجملة|جملة|المصدر)", seg):
            continue                                    # about a phrase, not about this word
        if re.match(r"و?(?:نائب )?(?:ال)?فاعل ضمير مستتر|و?نائب الفاعل ضمير مستتر", seg):
            found.append("hidden_agent")
            continue
        m = re.match(r"(?:اسم|لفظ) الجلالة\s*", seg)
        if m:
            god, seg = True, seg[m.end():]
        for part in (seg, *re.findall(r"في محل (?:رفع|نصب|جر|جزم) (.+)", seg)):
            for group in (("particle", "verb", "noun"), ("role",)):
                hit = next((k for k, rx in _table()["terms"] if k.partition(".")[0] in group and rx.match(part)), None)
                if hit and hit not in found:
                    found.append(hit)
        if re.match(r"فعل", seg) and "لم يسم فاعله" in seg:
            found.append("passive")
    return found, god, "وهو مضاف" in plain or "وهي مضاف" in plain


def structure(irab: Mapping[str, str], words: Sequence[Mapping[str, Any]] = ()) -> Dict[str, Any]:
    """The verse's grammar as one formula over its word positions 1..n.

    Read word by word from the numbered iʿrāb of the verse record, so every symbol belongs to a
    known word. The formula states grammatical function only, never meaning.
    """
    if not irab:
        return {"status": "absent", "value": "?", "reason": "no word-by-word iʿrāb on file"}
    t, n = _table(), len(irab)
    roots = {w["position"]: w.get("root") for w in words} if len(words) == n else {}
    rows, atoms, unread, heads = [], [], [], set()
    sub = lambda k: str(k).translate(_SUB)
    for i in range(1, n + 1):
        terms, god, head = _word_terms(irab.get(str(i), ""))
        if head:
            heads.add(i)
        parts = []
        for k in terms:
            if k == "role.genitive" and i - 1 in heads and "noun.attached" not in terms:
                parts.append(f"{t['glyph']['possessive']}({i - 1},{i})")
            else:
                parts.append(f"{t['glyph'][k]}({i})")
        if roots.get(i) in t["root"]:
            parts.append(f"√{sub(t['root'][roots[i]])}({i})")
        if god:
            parts.append(f"{i} ↦ {t['god']}")
        if not terms:
            unread.append(i)
        rows.append({"word": i, "terms": terms, "root": roots.get(i), "irab": irab.get(str(i))})
        atoms += parts
    return {"status": "computed", "formula": " ∧ ".join(atoms), "words": rows, "unclassified": unread,
            **({} if roots else {"rootsNote": "morphology and iʿrāb count the words differently; roots left out"}),
            "source": "Tafsir Center iʿrāb, word by word; roots from quran.com morphology",
            "note": "grammatical function only; not tafsīr"}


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
