"""The master model of al-Fātiḥa: everything the separate modules held, once, in one file.

    python -m research.cqrf.ml.fatiha_master [--reading nafi.warsh] [--math | --json]
    python -m research.cqrf.ml.fatiha_master --cosmic [--json]      school fibres and extension sets
    python -m research.cqrf.ml.fatiha_master --exhaustive [--write | --check]   the grid and its receipt

Exits 1 if any check fails. The formulas are translated by hand from the text and its sources.
`build`, `verify` and `report` are the core model; the other parts carry a suffix (`build_protocol`,
`build_exhaustive`). The general tools (consensus filter, certificates, silence atlas, confluence, sampling
bounds) are here to be called; no check of the model rests on their demonstrations.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict, deque
from dataclasses import dataclass, field
from enum import Enum
from functools import lru_cache
from itertools import combinations, permutations
from pathlib import Path
from typing import (Any, Callable, Dict, FrozenSet, Hashable, Iterable, List, Mapping, Optional, Sequence, Set,
                    Tuple)

from research.cqrf.qmath import layers as qlayers
from research.cqrf.qmath import model as qmodel
from research.cqrf.qmath import store
from research.cqrf.qmath.dispute import REBUT, UNDERCUT, Attack, Graph
from research.cqrf.qmath.errors import SpecViolation
from research.cqrf.qmath.formula import Signature, check, show, symbols
from research.cqrf.qmath.kernel import Prover, theory
from research.cqrf.qmath.records import Basis, Grade, Status
from research.cqrf.qmath.text import expand, normalize_sigma28


# ==========================================================================
# Sound: syllables and weight   [was fatiha_sound.py]
# ==========================================================================
# Syllables and weight of vocalised Qurʾānic text, joined and at pause, computed from the marks.
#
# Weight: short vowel 1, long vowel 2, each closing consonant 1.
# Recited madd lengths of 2, 4 or 6 counts are not represented: a long vowel always weighs 2.

FATHA, DAMMA, KASRA, SUKUN, SHADDA = "\u064e", "\u064f", "\u0650", "\u0652", "\u0651"
DAGGER, MADDA, WASL = "\u0670", "\u0653", "ٱ"
SMALL_WAW = "\u06e5"                                  # a ḍamma lengthened only when reading on
SHORT = {FATHA: "a", DAMMA: "u", KASRA: "i"}
TANWIN = {"\u064b": "a", "\u064c": "u", "\u064d": "i", "\u08f0": "a", "\u08f1": "u", "\u08f2": "i",
          "\u0657": "a", "\u065e": "u", "\u0656": "i"}
CONS = dict(zip("ءأإؤئبتثجحخدذرزسشصضطظعغفقكلمنهويةى",
                "ʔ ʔ ʔ ʔ ʔ b t θ j ḥ x d ð r z s š ṣ ḍ ṭ ẓ ʕ ġ f q k l m n h w y t y".split()))
#: The filled dot marks a shaded consonant: ṣād blended with zāy, or a softened hamza.
DOT = "\u06ec"
SHADED = {"ص": "ẕ", "إ": "ʾ"}
LONG = {"a": "ā", "i": "ī", "u": "ū"}
VOWELS = set("aiuāīū")


@dataclass(frozen=True)
class Syllable:
    text: str

    @property
    def weight(self) -> int:
        return sum(2 if c in "āīū" else 1 if c in "aiu" else 0 for c in self.text) + len(self.coda)

    @property
    def coda(self) -> str:
        return re.search("[^aiuāīū]*$", self.text).group()


def _letters(word: str) -> List[Tuple[str, str]]:
    word = word.replace("آ", "ا" + MADDA).replace("\u0640", "")
    word = re.sub("[\u06d6-\u06db\u06de\u06e9\u06dd\u0660-\u0669]", "", word)
    return re.findall("([ء-يٱ])([^ء-يٱ]*)", word)


def _phones(word: str, start: bool) -> Tuple[List[str], bool]:
    """Phones of one word, and whether its opening hamza was dropped in joined speech."""
    ls, out, dropped = _letters(word), [], False
    divine = re.sub("[^ء-يٱ]", "", word) in ("ٱلله", "لله")
    for i, (l, marks) in enumerate(ls):
        vowel = next((SHORT[m] for m in marks if m in SHORT), None)
        tanwin = next((TANWIN[m] for m in marks if m in TANWIN), None)
        if l == WASL:
            if start:
                out += ["ʔ", "a" if len(ls) > 1 and ls[1][0] == "ل" else "i"]
            else:
                dropped = True
            continue
        silent_carrier = l in "اىوي" and vowel is None and tanwin is None and \
            SUKUN not in marks and SHADDA not in marks
        if silent_carrier:
            if out and out[-1] in {"ا": "a", "ى": "a", "و": "u", "ي": "i"}[l]:
                out[-1] = LONG[out[-1]]
            continue
        if l == "ل" and vowel is None and SUKUN not in marks and SHADDA not in marks:
            continue                                    # the article's lām, assimilated
        if l not in CONS:
            raise ValueError(f"cannot read {l!r} in {word!r}")
        out += [SHADED.get(l, CONS[l]) if DOT in marks else CONS[l]] * (2 if SHADDA in marks else 1)
        if vowel:
            out.append(LONG[vowel] if DAGGER in marks or SMALL_WAW in marks or (divine and SHADDA in marks) else vowel)
        elif tanwin:
            out += [tanwin, "n"]
    return out, dropped


def _pause(word: str, ph: List[str]) -> List[str]:
    last = [x for x in _letters(word) if x[0] not in "اى" or any(m in SHORT for m in x[1])][-1]
    tanwin = next((TANWIN[m] for m in last[1] if m in TANWIN), None)
    if last[0] == "ة":
        return ph[:-3 if tanwin else -2] + ["h"]
    if tanwin:
        return ph[:-2] + ["ā"] if tanwin == "a" else ph[:-2]
    return ph[:-1] if ph[-1] in "aiu" or SMALL_WAW in last[1] else ph


def syllables(words: List[str], pause: bool) -> Tuple[Syllable, ...]:
    """Recite ``words`` as one breath. ``pause`` stops on the last word; otherwise it runs on."""
    ph: List[str] = []
    for i, w in enumerate(words):
        p, dropped = _phones(w, start=i == 0)
        if dropped and ph and ph[-1] in "āīū":          # long vowel shortens before the join
            ph[-1] = {v: k for k, v in LONG.items()}[ph[-1]]
        ph += _pause(w, p) if pause and i == len(words) - 1 else p
    out: List[str] = []
    for i, c in enumerate(ph):
        opens = c not in VOWELS and i + 1 < len(ph) and ph[i + 1] in VOWELS
        if opens:
            out.append(c)
        elif not out:
            raise ValueError("speech cannot open on a closed consonant")
        else:
            out[-1] += c
    return tuple(Syllable(s) for s in out)


def weight(s: Tuple[Syllable, ...]) -> int:
    return sum(x.weight for x in s)


# ==========================================================================
# Formulas: each verse, tied to its words   [was fatiha_math.py]
# ==========================================================================
# al-Fātiḥa in mathematics: each verse as formulas, each formula tied to its words.
#
# These renderings are written by hand from the wording of the verse, not learned: no
# verse-to-formula training data exists. The commentary
# formulas come from `qmath/data/sura_001.json`, where each carries its quotation.

EXTRA = {
    "eta": (["B", "B"], "η", "begins in the name of"),
    "e1": (["B"], "ε₁", "is al-Raḥmān, the Entirely Merciful"),
    "e2": (["B"], "ε₂", "is al-Raḥīm, the Especially Merciful"),
    "chi": (["B"], "χ", "is the one to whom all praise is due"),
    "xi": (["B"], "ξ", "belongs to the worlds"),
    "ze": (["B"], "ζ", "is one of those who say \"we\" in 1:5"),
    "ga": (["B", "B", "P"], "γ", "guides … to the path"),
    "de": (["B", "B"], "δ", "bestows favour on"),
    "ga2": (["B", "B", "P"], "γ₂", "keeps … on the path"),
    "ta": (["B"], "τ", "exists necessarily"),
    "ob": (["B", "B"], "Δ₁", "is obliged to worship"),
    "fo": (["B", "B"], "Δ₅", "is forbidden to worship"),
    "io": (["B", "B"], "ι", "begets"),
    "rho5": (["B", "B"], "ρ₅", "owns (a thing)"),
    "ga3": (["B", "B", "P"], "γ₃", "gives … more guidance on the path"),
    "oa": (["B", "B", "P"], "Δ₆", "is obliged, in every rakʿa of prayer, to ask … for guidance to the path"),
}
SOURCES = Path(__file__).with_name("fatiha_sources.json")
STATE, ASK = "⊦", "⇡"
_U = [["u", "B"]]
_WU = [["w", "B"], ["u", "B"]]
_GUIDE = ["all", [["w", "B"]], ["->", ["ze", "w"], ["ga", "b1", "w", "p1"]]]

#: verse -> (force, words covered, formula). 1:4 depends on the reading.
VERSES: Dict[str, List[Any]] = {
    "1:1": [(STATE, [1, 2], ["eta", "b2", "b1"]), (STATE, [3], ["e1", "b1"]), (STATE, [4], ["e2", "b1"])],
    "1:2": [(STATE, [1, 2], ["all", _U, ["<->", ["chi", "u"], ["=", "u", "b1"]]]),
            (STATE, [3, 4], ["all", _U, ["->", ["xi", "u"], ["rho1", "b1", "u"]]])],
    "1:3": [(STATE, [1], ["e1", "b1"]), (STATE, [2], ["e2", "b1"])],
    "1:4": [(STATE, [1, 2, 3], {"malik_long": ["Xi", "b1", "d1"], "malik_short": ["Sg", "b1", "d1"]})],
    "1:5": [(STATE, [1, 2], ["&", ["ze", "b2"], ["all", _WU, ["->", ["ze", "w"],
                             ["<->", ["om1", "m1", "w", "u"], ["=", "u", "b1"]]]]]),
            (STATE, [3, 4], ["all", _WU, ["->", ["ze", "w"],
                             ["<->", ["om2", "m1", "w", "u"], ["=", "u", "b1"]]]])],
    # What is asked is guidance. "Straight" is an adjective of the path, so it is stated.
    "1:6": [(ASK, [1], _GUIDE), (STATE, [2, 3], ["Pi", "p1"])],
    # "The path of" stands in for "the path" of 1:6, so the request goes on. Whose path it is, is stated:
    # the blessing is a past verb, and "not" describes the blessed. That this is a statement is inferred.
    "1:7": [(ASK, [1], _GUIDE),
            (STATE, [2, 3, 4], ["&", ["ex", _U, ["de", "b1", "u"]],
                                ["all", _U, ["->", ["de", "b1", "u"], ["pi", "u", "p1"]]]]),
            (STATE, [5, 6, 7, 8, 9], ["all", _U, ["->", ["de", "b1", "u"],
                                               ["&", ["~", ["th1", "u"]], ["~", ["th2", "u"]]]]])],
}


def _raw() -> Dict[str, Any]:
    d = json.loads(json.dumps(store.load_json(store.DATA / "signature.json")))
    for k, (args, glyph, means) in EXTRA.items():
        d["preds"][k] = {"args": args, "glyph": glyph, "means": means}
    return d


def signature() -> Signature:
    return Signature.load(_raw())


def translate(verse_key: str, reading: str = "asim.hafs") -> Dict[str, Any]:
    """The formulas of one verse under one reading. Raises KeyError outside al-Fātiḥa."""
    raw, sura = _raw(), store.load_json(store.DATA / "sura_001.json")
    sig, groups = Signature.load(raw), sura["readingGroups"]
    long = reading in expand(["alif"], groups)
    expand([reading], groups)                       # rejects an unknown reading
    lines, used = [], set()

    def text(f: Any) -> str:
        check(f, sig)
        s = show(f, sig)
        used.update(k for part in ("consts", "preds") for k, v in raw[part].items() if v["glyph"] in s)
        return s
    for force, words, f in VERSES[verse_key]:
        f = f["malik_long" if long else "malik_short"] if isinstance(f, dict) else f
        lines.append({"force": force, "words": words, "formula": text(f), "tree": f})
    commentary = [{"formula": text(c["formula"]), "source": c["source"], "basis": c["basis"],
                   "quotation": c["quotation"], "meaning": c["meaning"]}
                  for c in sura["claims"]
                  if c["locus"].split("#")[0] == verse_key and c["source"]
                  and reading in expand(c["readings"], groups)]
    return {
        "status": "AUTHORED_FROM_THE_WORDING, NOT LEARNED",
        "reading": reading, "lines": lines, "commentary": commentary,
        "symbols": {raw[p][k]["glyph"]: raw[p][k]["means"]
                    for p in ("consts", "preds") for k in raw[p] if k in used},
    }


def symbols_only(records: List[Dict[str, Any]]) -> str:
    out = []
    for r in records:
        m = r["mathLayer"]
        out.append("(" + r["verseKey"].replace(":", ",") + ")")
        out += [f"  {x['force']} {x['formula']}" for x in m["lines"]]
    return "\n".join(out)


# ==========================================================================
# Ascending protocol, Layers 0 to 4   [was fatiha_protocol.py]
# ==========================================================================
# The ascending protocol, Layers 0 to 4: physics, numbers, logic, existence, al-Fātiḥa.
#
# Source: the "Cosmic Quranic Transmission Protocol" from Ansari web, supplied on 2026-12-24. Its claims form a theory
# of their own. Each one is compared with every commentator by the solver, and a quotation is given where one was found.
# Numbers are computed here, not typed in, except the two measured constants of Layer 0.

HYDROGEN_HZ, LIGHT, INVERSE_ALPHA = 1420405751, 299792458, 137.035999
VALUES = {"⊤": "proved", "⊥": "refuted", "?": "open", "Ω": "outside proof"}
#: Asserted, given no truth value, and never a premise.
OMEGA = ["iʿjāz", "ghayb", "hidāyah", "barakah"]

_all = lambda body: ["all", _U, body]
_only = lambda f: _all(["<->", f, ["=", "u", "b1"]])
_made = lambda f: _all(["->", ["!=", "u", "b1"], f])
_group = lambda head, *marks: _all(["<->", head, ["&", ["si", "u"], *marks]])
K, C = ["ka1", "u"], ["ka2", "u"]

#: id, layer, force, formula, meaning, passage, quotation (None: stated by the protocol, no quotation found)
CLAIMS = [
    ("C1", 3, "⊦", _only(["ta", "u"]), "God alone exists necessarily",
     "razi/2:255/part2", "موجود واحد واجب الوجود لذاته"),
    ("C2", 3, "⊦", _made(["rho2", "b1", "u"]), "Everything other than God is created by Him",
     "saadi/39:62", "أنَّ جميعَ الأشياءِ ـ غيرَ اللهِ ـ مخلوقةٌ"),
    ("C3", 3, "⊦", ["~", ["ex", _U, ["rho2", "u", "b1"]]], "Nothing created God", "razi/2:255/part2", "ومستغن في وجوده عن كل ما سواه"),
    ("C4", 3, "⊦", ["~", ["ex", _U, ["|", ["io", "b1", "u"], ["io", "u", "b1"]]]], "He begets not, nor was He begotten",
     "saadi/112:3", "لم يَلِدْ ولم يولَدْ"),
    ("C5", 4, "⊦", ["&", ["eta", "b2", "b1"], ["e1", "b1"], ["e2", "b1"]],
     "1:1 The reciter begins in the name of God, the Merciful", "saadi/1:1", "أبتدئ بكل اسم لله تعالى"),
    ("C6", 4, "⊦", _only(["chi", "u"]), "1:2 All praise is due to God alone", "baghawi/1:2", "أن المستحق للحمد هو الله عز وجل"),
    ("C7", 4, "⊦", _made(["&", ["rho1", "b1", "u"], ["rho2", "b1", "u"], ["rho3", "b1", "u"], ["rho4", "b1", "u"]]),
     "1:2 He is Lord of all creation: He creates, sustains and governs it", "saadi/1:2", "على انفراده بالخلق والتدبير, والنعم"),
    ("C8", 4, "⊦", _made(["mu1", "b1", "u"]), "1:3 al-Raḥmān: mercy to all creation",
     "baghawi/1:3", "فالرحمن بمعنى الرزاق في الدنيا وهو على العموم لكافة الخلق"),
    ("C9", 4, "⊦", _made(["<->", ["mu2", "b1", "u"], ["beta", "u"]]), "1:3 al-Raḥīm: mercy to the believers (one of the views al-Baghawī reports)",
     "baghawi/1:3", "والرحيم بمعنى المعافي في الآخرة والعفو في الآخرة للمؤمنين على الخصوص"),
    ("C10", 4, "⊦", _all(["<->", ["Sg", "u", "d1"], ["=", "u", "b1"]]), "1:4 On the Day, authority is God's alone",
     "baghawi/1:4", "فلا ملك ولا أمر إلا له"),
    ("C11", 4, "⊦", _only(["om1", "m1", "b2", "u"]), "1:5 Worship is for God alone", "saadi/1:5", "نعبدك, ولا نعبد غيرك"),
    ("C12", 4, "⊦", _only(["om2", "m1", "b2", "u"]), "1:5 Reliance is on God alone",
     "saadi/1:5", "ونستعين بك, ولا نستعين بغيرك"),
    ("C13", 4, "⇡", ["&", ["ga", "b1", "b2", "p1"], ["ga2", "b1", "b2", "p1"]], "1:6 Guide us to the path, and keep us on it",
     "saadi/1:6", "فاهدنا إلى الصراط واهدنا في الصراط"),
    ("C14", 4, "⊦", _group(["de", "b1", "u"], K, C), "1:7 The blessed know the truth and act on it",
     "ibnalqayyim/1:7/a", "فالعالِمُ بِالحَقِّ العامِلُ بِهِ هو المُنْعَمُ عَلَيْهِ"),
    ("C15", 4, "⊦", _group(["th1", "u"], K, ["~", C]), "1:7 Those under anger know the truth and leave it",
     "ibnalqayyim/1:7/b", "والمغضوب عليه عارفٌ به علمًا، منسلخ منه عملًا"),
    ("C16", 4, "⊦", _group(["th2", "u"], ["~", K], ["~", C]), "1:7 Those astray do not know the truth and do not act on it",
     "ibnalqayyim/1:7/b", "والضالّ منسلخٌ عنه علمًا وعملًا"),
    ("C17", 4, "⊦", _all(["->", ["si", "u"], ["|", ["de", "b1", "u"], ["th1", "u"], ["th2", "u"]]]),
     "1:7 Every accountable human is in one of the three groups",
     "ibnalqayyim/1:7/a", "فَهَذِهِ أقْسامُ المُكَلَّفِينَ لا يَخْرُجُونَ عَنْها ألْبَتَّةَ"),
    ("C18", 3, "⊦", ["&", ["si", "b2"], _all(["->", ["si", "u"], ["rho2", "b1", "u"]])],
     "The reciter is human, and every human is created by God", None, None),
    ("C19", 4, "⊦", _all(["->", ["si", "u"], ["&", ["ob", "u", "b1"], ["~", ["fo", "u", "b1"]]]]),
     "1:5 Worshipping God alone is an obligation, so it is not forbidden",
     "saadi/4:36", "بل الواجبُ المتعيِّن إخلاصُ العبادة لمن له الكمالُ المطلق"),
    ("C20", 4, "⊦", ["all", [["w", "B"], ["u", "B"]], ["->", ["&", ["si", "w"], ["!=", "u", "b1"]], ["fo", "w", "u"]]],
     "1:5 Worshipping anything other than God is forbidden to everyone",
     "saadi/6:151", "تحريماً عامًّا شاملاً لكل أحد … أن يُعْبَدَ المخلوق كما يُعْبَدُ الله"),
    ("C21", 4, "⊦", _made(["rho5", "b1", "u"]), "1:2 God owns everything other than Him", "baghawi/1:2", "فالله تعالى مالك العالمين ومربيهم"),
    ("C22", 4, "⇡", ["ga3", "b1", "b2", "p1"], "1:6 Give us more guidance on the path", "baghawi/1:6", "بمعنى التثبيت وبمعنى طلب مزيد الهداية"),
    ("C23", 4, "⊦", _all(["->", ["si", "u"], ["oa", "u", "b1", "p1"]]),
     "1:6 Asking God for this guidance is a duty in every rakʿa (al-Saʿdī's statement)", "saadi/1:6",
     "وجب على الإنسان أن يدعو الله به في كل ركعة من صلاته"),
]
#: Said by a source quoted above, against conclusion Q3.
AGAINST = {"Q3": ("Ibn al-Qayyim", "ibnalqayyim/1:7/a", "فَكُلٌّ مِنهُما ضالٌّ مَغْضُوبٌ عَلَيْهِ")}
CONCLUSIONS = [
    ("Q1", ["~", ["io", "b1", "b2"]], "The reciter is not God's offspring"),
    ("Q2", _all(["->", ["ta", "u"], ["~", ["ex", [["w", "B"]], ["rho2", "w", "u"]]]]), "What exists necessarily is not created"),
    ("Q3", _all(["&", ["~", ["&", ["de", "b1", "u"], ["th1", "u"]]], ["~", ["&", ["de", "b1", "u"], ["th2", "u"]]],
                 ["~", ["&", ["th1", "u"], ["th2", "u"]]]]), "The three groups do not overlap"),
    ("Q4", _all(["->", ["&", ["si", "u"], C], K]), "No human acts on the truth without knowing it"),
    ("Q5", ["&", ["!=", "b1", "b2"], ["~", ["si", "b1"]], ["~", ["th1", "b1"]], ["~", ["th2", "b1"]]],
     "God is not the reciter, not human, and in neither other group"),
    ("Q6", _all(["<->", ["rho2", "b1", "u"], ["!=", "u", "b1"]]), "God creates exactly what is other than Him"),
    ("Q7", ["&", ["ob", "b2", "b1"], ["om1", "m1", "b2", "b1"],
            ["~", ["ex", _U, ["&", ["om1", "m1", "b2", "u"], ["fo", "b2", "u"]]]]],
     "The reciter of 1:5 does what is obligatory and nothing that is forbidden"),
]


def physics() -> Dict[str, float]:
    """Layer 0. A length and a time that hydrogen gives everywhere, and three pure numbers."""
    quarter, sign, last = 0.0, 1.0, 0.0
    for k in range(20000):
        last, quarter, sign = quarter, quarter + sign / (2 * k + 1), -sign
    return {"hydrogen line, Hz": HYDROGEN_HZ, "unit of time, s": 1 / HYDROGEN_HZ, "unit of length, m": LIGHT / HYDROGEN_HZ,
            "pi": 2 * (quarter + last), "e": sum(1 / math.factorial(k) for k in range(20)), "1/alpha": INVERSE_ALPHA}


def successor(x: frozenset) -> frozenset:
    return x | {x}


def add(x: int, y: int) -> int:
    return x if y == 0 else add(x, y - 1) + 1


def times(x: int, y: int) -> int:
    return 0 if y == 0 else add(times(x, y - 1), x)


def primes(top: int = 20) -> List[int]:
    return [p for p in range(2, top) if all(p % d for d in range(2, p))]


def numbers() -> List[frozenset]:
    """Layer 1. 0 = ∅ and n + 1 = n ∪ {n}."""
    out = [frozenset()]
    while len(out) < 5:
        out.append(successor(out[-1]))
    return out


def grounded(passage: str, quotation: str) -> bool:
    here = store.load_json(SOURCES)
    if passage not in here:
        store.verify_quotation(passage, quotation)      # raises unless it is there
        return True
    p = here[passage]
    text, at = store.fold(p["text"]), 0
    for part in quotation.split("…"):                   # the parts must come in this order
        at = text.find(store.fold(part), at)
        if at < 0:
            return False
    return store.sha(p["text"]) == p["sha256"]


def premises() -> Dict[str, Any]:
    return {c[0]: c[3] for c in CLAIMS if c[2] == "⊦"}       # a request is never a premise


@lru_cache(maxsize=None)
def _built_protocol(reading: str, commentators: str) -> str:
    sig = signature()
    p, th = Prover(sig), premises()
    said = qmodel.load(1, qmodel.signature()).claims
    ths = {s: theory(said, reading, [s]) for s in json.loads(commentators)}
    claims = []
    for i, layer, force, f, meaning, passage, quotation in CLAIMS:
        views = {} if force == "⇡" else {
            s: "agrees" if p.entails(t, f) else "differs" if p.sat([*t.values(), f]) is False else "silent" for s, t in ths.items()}
        claims.append({"id": i, "layer": layer, "force": force, "formula": show(f, sig), "tree": f, "meaning": meaning,
                       "passage": passage, "quotation": quotation, "views": views})
    concl = [{"id": i, "formula": show(f, sig), "tree": f, "meaning": meaning,
              "from": [sorted(c) for c in p.prove(th, f).cores]} for i, f, meaning in CONCLUSIONS]
    clash = {s: sorted(p.conflict({**t, **th})) for s, t in ths.items() if p.sat([*t.values(), *th.values()]) is False}
    return json.dumps({"claims": claims, "conclusions": concl, "conflicts": clash}, ensure_ascii=False)


def build_protocol(reading: str, commentators: Dict[str, str], verses: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"source": "Cosmic Quranic Transmission Protocol, Ansari web, 2026-12-24",
            "physics": physics(), "primes": primes(), "values": VALUES, "omega": OMEGA,
            "checksum": {"rhyme": [v["sound"]["coda"] for v in verses],
                         "weights": [v["sound"]["weightPaused"] for v in verses]},
            "transmission": "?", **json.loads(_built_protocol(reading, json.dumps(list(commentators))))}


def verify_protocol(b: Dict[str, Any]) -> Dict[str, bool]:
    n, ph, p = numbers(), b["physics"], Prover(signature())
    th = {c["id"]: c["tree"] for c in b["claims"] if c["force"] == "⊦"}
    return {
        "physics and numbers recompute": abs(ph["pi"] - math.pi) < 1e-5 and abs(ph["e"] - math.e) < 1e-12
        and abs(ph["unit of length, m"] - 0.21106) < 1e-5 and [len(x) for x in n] == list(range(5))
        and all(add(x, y) == x + y and times(x, y) == x * y for x in range(6) for y in range(6))
        and b["primes"] == [2, 3, 5, 7, 11, 13, 17, 19],
        "protocol claims do not contradict each other": p.sat(th.values()) is True,
        "protocol conclusions follow": all(c["from"] and all(p.entails(th, c["tree"], k) for k in c["from"]) for c in b["conclusions"]),
        "protocol quotations are in their sources": all(grounded(c["passage"], c["quotation"]) for c in b["claims"] if c["passage"])
        and all(grounded(p, q) for _, p, q in AGAINST.values()),
    }


def report_protocol(b: Dict[str, Any], names: Dict[str, str]) -> List[str]:
    ph, sums = b["physics"], b["checksum"]
    out = ["", f"The ascending protocol ({b['source']})",
           "Layer 0, physics: " + ", ".join(f"{k} = {v:.10g}" for k, v in ph.items()),
           "Layer 1, numbers: 0 = ∅, n + 1 = n ∪ {n}; primes " + ", ".join(map(str, b["primes"])),
           "Layer 2, logic: " + ", ".join(f"{k} {v}" for k, v in b["values"].items()) + "; {φ, φ → ψ} ⊢ ψ"]
    for n, title in ((3, "existence"), (4, "al-Fātiḥa")):
        out.append(f"Layer {n}, {title}:")
        for c in (c for c in b["claims"] if c["layer"] == n):
            says = [f"{names[s]} {w}" for s, w in c["views"].items() if w != "silent"]
            out.append(f"  {c['id']} {c['force']} {c['formula']}\n      {c['meaning']}. "
                       + (f"{c['passage']}: \"{c['quotation']}\"" if c["passage"] else "Stated by the protocol; no quotation found")
                       + (". " + ", ".join(says) if says else ""))
    out += [f"  ⊢ {c['formula']}  ⇐ " + " / ".join("{" + ", ".join(k) + "}" for k in c["from"]) + f"   {c['meaning']}"
            for c in b["conclusions"]]
    return out + [f"Checksum: rhyme {' '.join(sums['rhyme'])}; weights {' + '.join(map(str, sums['weights']))} = {sum(sums['weights'])}",
                  "Ω, asserted and not proved: " + ", ".join(b["omega"]), "Transmission by independent routes: ? (no chains on file)"]


# ==========================================================================
# Core model: text, 31 layers, checks, report   [was fatiha_model.py]
# ==========================================================================
# The al-Fātiḥa model, end to end: text -> 31 layers -> formulas, sound and links -> checks.
#
#     python -m research.cqrf.ml.fatiha_master [--reading nafi.warsh] [--math | --json]
#
# Exits 1 if any check fails. The formulas are translated by hand from the text and its sources.

#: propositions; links between verses; spoken and written form; no truth value given
LOGIC, LINKS, FORM, OPEN = "logic", "links", "form", "open"

#: name, domain, rows of the project taxonomy, type number in al-Burhān, in al-Itqān.
#: Numbers are read from the two printed contents lists; None where no type has that subject.
LAYERS: Tuple[Tuple[str, str, Tuple[str, ...], Optional[str], Optional[str]], ...] = (
    ("tajwid", FORM, ("Tajwīd",), None, "31-33"),
    ("qiraat", LOGIC, ("Aḥruf Sabʿah wa Qirāʾāt",), "22", "22-27"),
    ("waqf", FORM, ("Waqf wa al-Ibtidāʾ",), "24", "28"),
    ("rasm", FORM, ("Rasm al-Muṣḥaf", "Ḍabṭ wa al-Shakl"), "25", "76"),
    ("fawasil", FORM, ("ʿIlm al-Fawāṣil",), "3", "59"),
    ("sarf", LOGIC, ("Ishtiqāq wa Ṣarf",), "19", None),
    ("nahw", LOGIC, ("Naḥw wa Iʿrāb",), "20", "41"),
    ("gharib", LOGIC, ("Mufradāt wa Gharīb al-Qurʾān",), "18", "36"),
    ("wujuh_nazair", LOGIC, ("Wujūh wa al-Naẓāʾir",), "4", "39"),
    ("maani", LOGIC, ("ʿIlm al-Maʿānī",), "45", "55-57"),
    ("bayan", LOGIC, ("ʿIlm al-Bayān",), "43-44", "52-54"),
    ("badi", FORM, ("ʿIlm al-Badīʿ",), "46", "58"),
    ("ijaz", OPEN, ("Wujūh al-Iʿjāz",), "38", "64"),
    ("makki_madani", LOGIC, ("Makkī wa Madanī",), "9", "1"),
    ("asbab", LOGIC, ("Asbāb al-Nuzūl",), "1", "9"),
    ("naskh", LOGIC, ("Nāsikh wa al-Mansūkh",), "34", "47"),
    ("tafsir_mathur", LOGIC, ("Tafsīr bi-l-Maʾthūr",), "41", "77-78"),
    ("qisas", LOGIC, ("Qaṣaṣ al-Qurʾān", "Isrāʾīliyyāt Analysis"), None, None),
    ("ayat_ahkam", LOGIC, ("Āyāt al-Aḥkām",), "32", None),
    ("amm_khass", LOGIC, ("ʿĀmm / Khāṣṣ", "Muṭlaq / Muqayyad"), None, "45"),
    ("muhkam_mutashabih", LOGIC, ("Muḥkam / Mutashābih",), "36", "43"),
    ("maqasid", OPEN, ("Maqāṣid al-Sharīʿah",), None, None),
    ("aqida", LOGIC, ("Tafsīr ʿAqadī / Kalāmī",), None, None),
    ("jadal", LOGIC, ("Jadal wa Barāhīn",), "33", "68"),
    ("munasabat", LINKS, ("ʿIlm al-Munāsabāt",), "2", "62"),
    ("nazm", LINKS, ("Naẓm al-Durar / Ring Composition",), None, None),
    ("mawdui", LOGIC, ("Tafsīr Mawḍūʿī",), None, None),
    ("tadabbur", OPEN, ("Tathābbul al-Qalb", "Tazkiyat al-Nafs"), None, None),
    ("ishari", OPEN, ("Tafsīr Ishārī",), None, None),
    ("adabi_ijtimai", OPEN, ("Tafsīr Adabī Ijtimāʿī",), None, None),
    ("ijaz_ilmi", OPEN, ("Al-Kawniyyāt wa al-Āfāq",), None, None),
)

#: Two ways the seven verses are counted. The keys stay those of the printed muṣḥaf.
COUNTINGS: Dict[str, Dict[str, Any]] = {
    "basmala": {"omit": (), "split": {}},
    "anamta": {"omit": ("1:1",), "split": {"1:7": 4}},
}
#: Who holds what, as each source reports it. The sources disagree about the jurists of Kūfa.
BASMALA = [
    {"counting": "basmala", "source": "al-Baghawī on 1:1", "holders": "readers of Mecca and Kūfa, most jurists of the Ḥijāz",
     "passage": "baghawi/1:1/part4",
     "quotation": "وَذَهَبَ قُرَّاءُ مَكَّةَ وَالْكُوفَةِ وَأَكْثَرُ فُقَهَاءِ الْحِجَازِ إِلَى أَنَّهَا مِنَ الْفَاتِحَةِ"},
    {"counting": "anamta", "source": "al-Baghawī on 1:1", "holders": "readers of Medina and Basra, jurists of Kūfa",
     "passage": "baghawi/1:1/part3",
     "quotation": "فَذَهَبَ قُرَّاءُ الْمَدِينَةِ وَالْبَصْرَةِ وَفُقَهَاءُ الْكُوفَةِ إِلَى أَنَّهَا لَيْسَتْ مِنْ فَاتِحَةِ الْكِتَابِ"},
    {"counting": "anamta", "source": "al-Qurṭubī on 1:1", "holders": "Medina, Syria, Basra, Mālik",
     "passage": "qurtubi/1:1/part4",
     "quotation": "وَكَذَا عَدَّ أَهْلُ الْمَدِينَةِ وَأَهْلُ الشَّامِ وَأَهْلُ الْبَصْرَةِ"},
    {"counting": "basmala", "source": "al-Qurṭubī on 1:1", "holders": "readers and jurists of Kūfa",
     "passage": "qurtubi/1:1/part4",
     "quotation": "وَأَمَّا أَهْلُ الْكُوفَةِ مِنَ الْقُرَّاءِ وَالْفُقَهَاءِ فَإِنَّهُمْ عَدُّوا فِيهَا"},
    {"counting": "basmala", "source": "al-Ālūsī on 1:1", "holders": "ascribed to Aḥmad: a verse of al-Fātiḥa only (third of ten views)",
     "passage": "alusi/1:1/positions",
     "quotation": "وقال بعض الشافعية وحمزة ونسب للإمام أحمد بالثالث"},
]
SOURCE_CONFLICTS = ["jurists of Kūfa: al-Baghawī says they do not count the basmala in al-Fātiḥa, al-Qurṭubī says they do",
                    "Aḥmad: al-Ālūsī reports as ascribed to him that the basmala is a verse of al-Fātiḥa, Ansari gives the Ḥanbalī position that it is not"]

#: Four rulings by four schools, as Ansari gives them. Its quotations are checked against its stored answers, not the books.
SCHOOLS = ["Shāfiʿī", "Ḥanafī", "Mālikī", "Ḥanbalī"]
RULINGS = [
    {"question": "the basmala is a verse of al-Fātiḥa", "passage": "ansari/basmala", "holds": [True, False, False, False],
     "quotations": ["والبسملةُ آيةٌ كاملةٌ مِن الفاتحةِ", "وليست البسملةُ آيةً مِن الفاتحةِ", "وليست [أي البسملة] بآيةٍ مِن الفاتحةِ",
                    "وليست [التسميةُ] مِن الفاتحةِ"]},
    {"question": "the imam and one praying alone must recite al-Fātiḥa in every rakʿa", "passage": "ansari/fatiha",
     "holds": [True, False, True, True],
     "quotations": ["قِرَاءَةُ الفَاتِحَةِ فِي كُلِّ رَكْعَةٍ", "وَقِرَاءَةُ الْفَاتِحَةِ فِي الأُولَيَيْنِ مَعًا وَاجِبٌ، وَفِي الأُخْرَيَيْنِ سُنَّةٌ",
                    "وَفَاتِحَةٌ بِمُعَيَّنِ لَفْظٍ وَحَرَكَةٍ بِكُلِّ رَكْعَةٍ، لَا لِمُؤْتَمٍّ",
                    "وَقِرَاءَةُ الْفَاتِحَةِ رُكْنٌ فِي كُلِّ رَكْعَةٍ فِي حَقِّ الإِمَامِ وَالْمُنْفَرِدِ"]},
    {"question": "āmīn is said aloud in audible prayers", "passage": "ansari/amin", "holds": [True, False, False, True],
     "quotations": ["ويجهر به في الجهرية إمام ومأموم ومنفرد", "ويخفيهما الإمام والمأموم", "ولا يقولها الإمام في جهر، ويقولها الفذ والمأموم سرا",
                    "ويجهر به الإمام والمأموم في صلاة جهرية"]},
    {"question": "one able to recite in Arabic may recite it in another language", "passage": "ansari/persian",
     "holds": [False, False, False, False],
     "quotations": ["وَلَا تَجُوزُ الْقِرَاءَةُ بِغَيْرِ الْعَرَبِيَّةِ", "لَا يُجْزِئُهُ إلَّا أَنْ يَعْجِزَ عَنْ الْعَرَبِيَّةِ",
                    "وَلَا يُجْزِئُ التَّعْبِيرُ عَنْهُ بِغَيْرِ اللَّفْظِ الْعَرَبِيِّ", "وَلَا تُجْزِئُهُ الْقِرَاءَةُ بِغَيْرِ الْعَرَبِيَّةِ"]},
]
RULING_CONFLICTS = ["1:6 in every rakʿa: al-Saʿdī says asking it is a duty in each (C23), Ansari gives the Ḥanafī position that "
                    "al-Fātiḥa is a duty in the first two only of an obligatory prayer"]

#: Where the sura was revealed is reported with disagreement, so neither side is asserted.
REVELATION = [
    {"place": "Mecca", "source": "al-Baghawī on 1:1", "holders": "most",
     "passage": "baghawi/1:1/part1",
     "quotation": "وَهِيَ مَكِّيَّةٌ عَلَى قَوْلِ الْأَكْثَرِينَ"},
    {"place": "Medina", "source": "al-Baghawī on 1:1", "holders": "Mujāhid",
     "passage": "baghawi/1:1/part1",
     "quotation": "وَقَالَ مُجَاهِدٌ: مَدَنِيَّةٌ"},
    {"place": "both, sent down twice", "source": "al-Baghawī on 1:1", "holders": "unnamed",
     "passage": "baghawi/1:1/part1",
     "quotation": "وَقِيلَ: نَزَلَتْ مَرَّتَيْنِ مَرَّةً بِمَكَّةَ وَمَرَّةً بِالْمَدِينَةِ"},
]
#: Al-Sarrāj's three grades of pause in this sura, strongest first.
PAUSE = {"تام": "‖", "حسن": "|", "قبيح": "×"}

GLYPH = {Status.ATTESTED: "⊤", Status.STRUCTURAL: "⊤", Status.BASE: "·",
         Status.SOURCE_SILENT: "∅", Status.UNMODELED: "?", Status.NOT_REPRESENTABLE: "Ω"}
_BEST = [Status.ATTESTED, Status.STRUCTURAL, Status.BASE, Status.SOURCE_SILENT,
         Status.UNMODELED, Status.NOT_REPRESENTABLE]


DOMAINS = {LOGIC: "₁", LINKS: "₂", FORM: "₃", OPEN: "₄"}
#: Words whose grammar rests on an earlier verse. The quoted words are the iʿrāb record of the
#: dependent word. For 1:3 and 1:4 the record gives an ordinal (second, third, fourth adjective)
#: that continues from the first adjective at 1:2 word 3; that they describe 1:2 word 2 is inferred.
GRAMMAR = [
    {"word": "1:3#1", "of": "1:2#2", "quotation": "نَعْتٌ ثَانٍ", "basis": "inferred"},
    {"word": "1:3#2", "of": "1:2#2", "quotation": "نَعْتٌ ثَالِثٌ", "basis": "inferred"},
    {"word": "1:4#1", "of": "1:2#2", "quotation": "نَعْتٌ رَابِعٌ", "basis": "inferred"},
    {"word": "1:7#1", "of": "1:6#2", "quotation": "بَدَلٌ مِنْ ﴿الصِّرَاطَ﴾", "basis": "quoted"},
]


def quoted(q: Dict[str, Any]) -> bool:
    """Is the quotation in its stored passage, and is that passage unaltered?"""
    p = store.load_json(SOURCES).get(q["passage"])
    return bool(p) and store.sha(p["text"]) == p["sha256"] and \
        f" {store.fold(q['quotation'])} " in f" {store.fold(p['text'])} "


#: "ʿalayhim" at 1:7, words 4 and 7: same letters, different sound (Tafsir Center qirāʾāt, 1:7).
HIM_WORDS = (4, 7)
HUM = ("hamza.khalaf", "hamza.khallad", "yaqub.ruways", "yaqub.rawh")          # "ʿalayhum", also at pause
HIMU = ("ibnkathir.bazzi", "ibnkathir.qunbul", "abujafar.ibnwardan", "abujafar.ibnjammaz")  # "ʿalayhimū", reading on
HIMU_TOO = ("nafi.qalun",)                                                     # both ways are reported from him
#: "ṣirāṭ" with the ṣād blended with zāy: verse, word, who, and who also reads a plain ṣād (Tafsir Center qirāʾāt, 1:6 and 1:7).
BLEND = {"1:6": (2, ("hamza.khalaf",), ("hamza.khallad",)), "1:7": (1, ("hamza.khalaf",), ())}
#: "wa-iyyāka", 1:5 word 3. Stopping on it, Ḥamza softens the hamza or keeps it. Reading on, all agree (same source, 1:5).
SOFT_STOP = ("1:5", 3, ("hamza.khalaf", "hamza.khallad"))
SPOKEN_ONLY = [{"word": "1:5#3", "source": "Tafsir Center qirāʾāt, 1:5"},
               {"word": "1:7#4", "source": "Tafsir Center qirāʾāt, 1:7 words 4 and 7"}]

#: What al-Saʿdī says a verse establishes, for layers the general records leave empty.
SAADI = "saadi/1:7/full"
CELLS = {
    ("1:2", "aqida"): "توحيد الربوبية يؤخذ من قوله: {رب العالمين}",
    ("1:4", "aqida"): "وإثبات الجزاء على الأعمال في قوله: {مالك يوم الدين} وأن الجزاء يكون بالعدل",
    ("1:5", "aqida"): "توحيد الإلهية وهو إفراد الله بالعبادة يؤخذ من لفظ {الله} ومن قوله: {إياك نعبد",
    ("1:6", "aqida"): "وتضمنت إثبات النبوة في قوله: {اهدنا الصراط المستقيم}",
    ("1:6", "jadal"): "بل تضمنت الرد على جميع أهل البدع والضلال في قوله: {اهدنا الصراط المستقيم}",
}


def _words(rec: Dict[str, Any], reading: str = "asim.hafs", other: bool = False) -> List[str]:
    """The vocalised words of one verse in one reading. ``other``: the second way, where two are reported."""
    words = rec["level1_textualFoundation"]["textUthmani"].split()
    sura = store.load_json(store.DATA / "sura_001.json")
    for v in sura["variants"]:
        verse, _, n = v["word"].partition("#")
        if verse == rec["verseKey"] and reading in expand(v["readings"], sura["readingGroups"]):
            old = words[int(n) - 1]
            new = old.replace("ص", "س") if v["kind"] == "phonetic" else old.replace("\u0640", "").replace("\u0670", "", 1)
            if normalize_sigma28(new) != normalize_sigma28(v["form"]):
                raise SpecViolation(f"{v['word']}: cannot vocalise {v['form']}")
            words[int(n) - 1] = new
    if rec["verseKey"] == "1:7":
        for n in HIM_WORDS:
            w = words[n - 1]
            if reading in HUM:
                w = w.replace("هِ", "هُ")
            elif reading in HIMU or (other and reading in HIMU_TOO):
                w = w.replace("مْ", "مُ\u06e5")
            words[n - 1] = w
    if rec["verseKey"] in BLEND:
        n, always, too = BLEND[rec["verseKey"]]
        if reading in always or (other and reading in too):
            words[n - 1] = words[n - 1].replace("ص", "ص" + DOT)
    return words


def _pauses(verse: str, words: List[str]) -> List[Dict[str, Any]]:
    """Al-Sarrāj's rulings, each placed on the word it stops after."""
    bare = lambda t: "".join(c for c in normalize_sigma28(t) if c != "ا")
    have, at, out = [bare(w) for w in words], 0, []
    for row in store.load_json(store.RECORDS / "waqf_tiers_snapshot.json")["rows"]:
        if row["verseKey"] != verse:
            continue
        want = [bare(w) for w in row["phrase"].split()]
        end = next((i + len(want) for i in range(at, len(have)) if have[i:i + len(want)] == want), None)
        if end is None:
            raise SpecViolation(f"{verse}: pause phrase not in the verse: {row['phrase']}")
        at = end - len(want)
        out.append({"afterWord": end, "grade": row["tier"], "glyph": PAUSE[row["tier"]], "source": row["locator"]})
    return out


def _sound(words: List[str]) -> Dict[str, Any]:
    joined, paused = syllables(words, False), syllables(words, True)
    return {"joined": [s.text for s in joined], "paused": [s.text for s in paused],
            "weightJoined": weight(joined), "weightPaused": weight(paused),
            "lastWeight": paused[-1].weight, "coda": paused[-1].coda[-1:]}


def _parsed(q: Dict[str, Any], recs: Dict[str, Any]) -> bool:
    """Does the stored iʿrāb of the word open with the quoted words?"""
    v, _, n = q["word"].partition("#")
    return store.fold(recs[v]["wordSciences"]["irab"][n]).startswith(store.fold(q["quotation"]) + " ")


#: Commentators, each kept in a separate theory. "katheer" is the commentator, not the reader Ibn Kathīr of Mecca.
COMMENTATORS = {"saadi": "al-Saʿdī", "baghawi": "al-Baghawī", "katheer": "Ibn Kathīr"}


def _premises(lines: Dict[str, Any], reading: str, source: str) -> Dict[str, Any]:
    """Statements of the text plus one commentator. A request states no fact, so it is left out."""
    th = {f"{v}.{i}": l["tree"] for v, ls in lines.items() for i, l in enumerate(ls, 1) if l["force"] == "⊦"}
    return {**th, **theory(qmodel.load(1, qmodel.signature()).claims, reading, [source])}


def _conclusions(lines: Dict[str, Any], reading: str) -> List[Dict[str, Any]]:
    """What the statements prove, with every smallest set of premises that is enough."""
    return json.loads(_proved(json.dumps({s: _premises(lines, reading, s) for s in COMMENTATORS})))


@lru_cache(maxsize=None)
def _proved(premises: str) -> str:
    """Readings that share the same premises share the same proofs."""
    sig, out, ths = signature(), [], json.loads(premises)
    p = Prover(sig)
    for t in store.load_json(store.DATA / "sura_001.json")["theorems"]:
        by = {src: p.prove(th, t["formula"]) for src, th in ths.items()}
        out.append({"id": t["id"], "formula": show(t["formula"], sig), "tree": t["formula"], "meaning": t["meaning"],
                    "by": {src: {"verdict": x.verdict.value, "from": [sorted(c) for c in x.cores]}
                           for src, x in by.items()}})
    return json.dumps(out, ensure_ascii=False)


def build(reading: str = "asim.hafs") -> Dict[str, Any]:
    recs = store.sura_records(1)
    base = qmodel.load(1, qmodel.signature())
    status = {(c.locus, c.layer): c for c in base.cells}
    maths = {r["verseKey"]: translate(r["verseKey"], reading) for r in recs}

    sig = signature()
    terms = {v: set().union(*(symbols(l["tree"], sig) for l in m["lines"])) for v, m in maths.items()}
    everywhere = set.intersection(*terms.values())
    raw = _raw()
    glyph = {k: x["glyph"] for part in ("consts", "preds") for k, x in raw[part].items()}
    links = [{"from": a, "to": b, "shared": sorted(glyph[t] for t in (terms[a] & terms[b]) - everywhere)}
             for a, b in combinations(terms, 2) if (terms[a] & terms[b]) - everywhere]

    variants: Dict[str, List[str]] = {}
    for x in [*base.variants, *SPOKEN_ONLY]:
        variants.setdefault(x["word"].partition("#")[0], []).append(x["source"])

    verses = []
    for r in recs:
        v, cells, words = r["verseKey"], [], _words(r, reading)
        pauses = _pauses(v, _words(r))
        for name, domain, rows, burhan, itqan in LAYERS:
            found = [status[(v, qlayers.BY_NAME[x].id)] for x in rows]
            best = min(found, key=lambda c: _BEST.index(c.status))
            st = Status.NOT_REPRESENTABLE if domain == OPEN else best.status
            evidence = [] if domain == OPEN else list(best.evidence)
            if name == "waqf" and pauses:
                st, evidence = Status.ATTESTED, sorted({x["source"] for x in pauses})
            if name == "qiraat" and variants.get(v):
                st, evidence = Status.ATTESTED, variants[v]
            if (v, name) in CELLS:
                st, evidence = Status.ATTESTED, [f"al-Saʿdī, at the end of 1:7: {CELLS[v, name]}"]
            if name == "makki_madani":
                st, evidence = Status.ATTESTED, [x["source"] + ": " + x["quotation"] for x in REVELATION]
            cells.append({"layer": name, "domain": domain, "status": st.value, "glyph": GLYPH[st],
                          "evidence": evidence,
                          "burhan": burhan, "itqan": itqan})
        verses.append({"verseKey": v, "text": " ".join(words), "math": maths[v],
                       "sound": _sound(words), "pauses": pauses, "layers": cells})
        second = _words(r, reading, other=True)
        if second != words:
            verses[-1]["soundToo"] = _sound(second)
        if v == SOFT_STOP[0] and reading in SOFT_STOP[2]:
            upto = words[:SOFT_STOP[1]]
            soft = [*upto[:-1], upto[-1].replace("إ", "إ" + DOT)]
            verses[-1]["stops"] = [{"afterWord": SOFT_STOP[1], "ways": [_sound(soft)["paused"], _sound(upto)["paused"]]}]

    endings = {}
    for name, c in COUNTINGS.items():
        parts = []
        for r in recs:
            v, w = r["verseKey"], _words(r, reading)
            if v in c["omit"]:
                continue
            cut = c["split"].get(v)
            parts += [w[:cut], w[cut:]] if cut else [w]
        endings[name] = [_sound(p) for p in parts]
    sides = list(COUNTINGS)
    dispute = Graph(sides, [Attack(sides[0], sides[1], "rebut", "admitted"),
                            Attack(sides[1], sides[0], "rebut", "admitted")], [])
    return {"sura": 1, "reading": reading,
            "status": "FORMULAS TRANSLATED BY HAND FROM THE TEXT AND ITS SOURCES",
            "verses": verses, "links": links, "inEveryVerse": sorted(glyph[t] for t in everywhere),
            "grammar": GRAMMAR,
            "conclusions": _conclusions({v: x["lines"] for v, x in maths.items()}, reading),
            "protocol": build_protocol(reading, COMMENTATORS, verses),
            "endings": endings, "revelation": REVELATION,
            "rulings": {"schools": SCHOOLS, "rows": RULINGS, "sourceConflicts": RULING_CONFLICTS},
            "basmala": {"positions": BASMALA, "sourceConflicts": SOURCE_CONFLICTS,
                        "standing": sorted(sorted(s) for s in dispute.preferred()),
                        "settled": sorted(dispute.grounded())}}


@lru_cache(maxsize=None)
def _built(reading: str) -> str:
    return json.dumps(build(reading), ensure_ascii=False)


def verse(verse_key: str, reading: str = "asim.hafs") -> Dict[str, Any]:
    """One verse of the model, for the translator."""
    if verse_key not in VERSES:
        raise SpecViolation(f"not a verse of al-Fātiḥa: {verse_key!r}")
    return next(v for v in json.loads(_built(reading))["verses"] if v["verseKey"] == verse_key)


def _proofs_hold(m: Dict[str, Any]) -> bool:
    lines = {v["verseKey"]: v["math"]["lines"] for v in m["verses"]}
    return _rechecked(json.dumps({s: _premises(lines, m["reading"], s) for s in COMMENTATORS}),
                      json.dumps(m["conclusions"]))


@lru_cache(maxsize=None)
def _rechecked(premises: str, conclusions: str) -> bool:
    """Prove each conclusion again from only the premises it names, and check none is spare."""
    ths, p = json.loads(premises), Prover(signature())
    for c in json.loads(conclusions):
        for src, x in c["by"].items():
            yes, no = p.entails(ths[src], c["tree"]), p.entails(ths[src], ["~", c["tree"]])
            if yes is None or no is None or x["verdict"] != ("proved" if yes else "refuted" if no else "open"):
                return False
            goal = c["tree"] if yes else ["~", c["tree"]]
            if (yes or no) != bool(x["from"]):
                return False
            for core in x["from"]:
                if not set(core) <= ths[src].keys() or not p.entails(ths[src], goal, core) or \
                        any(p.entails(ths[src], goal, [k for k in core if k != d]) for d in core):
                    return False
    return True


def verify(m: Dict[str, Any]) -> Dict[str, bool]:
    """Each check is recomputed from the model it is given; the whole is also compared with a fresh build."""
    recs = {r["verseKey"]: r for r in store.sura_records(1)}
    trees = [l["tree"] for v in m["verses"] for l in v["math"]["lines"]]
    p = Prover(signature())
    claims = qmodel.load(1, qmodel.signature()).claims
    said = {s: theory(claims, m["reading"], [s]) for s in COMMENTATORS}
    states = {c["glyph"] for v in m["verses"] for c in v["layers"]}
    return {
        "seven verses, 31 layers each": [v["verseKey"] for v in m["verses"]] == [f"1:{i}" for i in range(1, 8)]
        and all(len({c["layer"] for c in v["layers"]}) == 31 for v in m["verses"]),
        "text is the stored text": all(v["text"].split() == _words(recs[v["verseKey"]], m["reading"]) for v in m["verses"]),
        "every word is covered by a formula": all(
            [w for l in v["math"]["lines"] for w in l["words"]] == list(range(1, len(v["text"].split()) + 1))
            for v in m["verses"]),
        "formulas do not contradict each other": p.sat(trees) is True,
        "nothing differs from a fresh build": json.dumps(m, ensure_ascii=False) == _built(m["reading"]),
        "protocol does not contradict the verses": p.sat([*trees, *(c["tree"] for c in m["protocol"]["claims"])]) is True,
        "formulas do not contradict al-Baghawī": p.sat([*trees, *said["baghawi"].values()]) is True,
        "formulas do not contradict al-Saʿdī": p.sat([*trees, *said["saadi"].values()]) is True,
        "formulas do not contradict Ibn Kathīr": p.sat([*trees, *said["katheer"].values()]) is True,
        "sound recomputes from the text": all(v["sound"] == _sound(v["text"].split()) for v in m["verses"]),
        "every quotation is in its source": all(quoted(q) for q in [*m["basmala"]["positions"], *m["revelation"],
                                                                 *({**r, "quotation": q} for r in m["rulings"]["rows"] for q in r["quotations"])])
        and all(grounded(SAADI, q) for q in CELLS.values()),
        "a full pause closes only at a verse end": all(
            x["afterWord"] == len(v["text"].split()) for v in m["verses"] for x in v["pauses"] if x["glyph"] == "‖"),
        "grammar links are in the iʿrāb records": all(_parsed(q, recs) for q in m["grammar"]),
        "conclusions follow, with no spare premise": _proofs_hold(m),
        "links join the request to the path": any(
            (l["from"], l["to"]) == ("1:6", "1:7") for l in m["links"]),
        "both countings give seven verses": all(len(e) == 7 for e in m["endings"].values()),
        "basmala dispute left open": len(m["basmala"]["standing"]) == 2 and not m["basmala"]["settled"],
        "open layers carry no verdict": all(
            c["glyph"] == "Ω" and not c["evidence"] for v in m["verses"] for c in v["layers"] if c["domain"] == OPEN),
        "every ⊤ names its evidence": all(c["evidence"] for v in m["verses"] for c in v["layers"] if c["glyph"] == "⊤"),
        "gaps are shown": "?" in states and "Ω" in states,
        **verify_protocol(m["protocol"]),
    }


#: How each check is settled. "proved": by the solver. "source": against stored text. The rest: "computed".
CHECK_BASIS = {
    "formulas do not contradict each other": "proved",
    "formulas do not contradict al-Saʿdī": "proved",
    "formulas do not contradict al-Baghawī": "proved",
    "protocol does not contradict the verses": "proved",
    "formulas do not contradict Ibn Kathīr": "proved",
    "conclusions follow, with no spare premise": "proved",
    "protocol claims do not contradict each other": "proved",
    "protocol conclusions follow": "proved",
    "protocol quotations are in their sources": "source",
    "text is the stored text": "source",
    "every quotation is in its source": "source",
    "grammar links are in the iʿrāb records": "source",
}


def commentator_conflicts(reading: str) -> List[List[str]]:
    """Smallest set of claims, for each pair of commentators, that cannot all hold. Shown, not settled."""
    p, claims = Prover(signature()), qmodel.load(1, qmodel.signature()).claims
    ths = [theory(claims, reading, pair) for pair in combinations(COMMENTATORS, 2)]
    if any(p.sat(th.values()) is None for th in ths):
        raise SpecViolation("the solver could not decide whether the commentators conflict")
    return [sorted(p.conflict(th)) for th in ths if p.sat(th.values()) is False]


def open_points(m: Dict[str, Any]) -> List[str]:
    """What the checks cannot settle, read from the model. While any remain, it is not certified."""
    claims = {c.id: c for c in qmodel.load(1, qmodel.signature()).claims}
    used = {k for c in m["conclusions"] for x in c["by"].values() for core in x["from"] for k in core}
    assumed = sorted(k for k in used if k in claims and not claims[k].source)
    inferred = [q["word"] for q in m["grammar"] if q["basis"] == "inferred"]
    gaps = sum(c["glyph"] == "?" for v in m["verses"] for c in v["layers"])
    out = []
    if assumed:
        out.append("conclusions use premises with no source: " + ", ".join(assumed))
    if inferred:
        out.append("grammar links inferred, not quoted: " + ", ".join(inferred))
    if gaps:
        out.append(f"{gaps} of {sum(len(v['layers']) for v in m['verses'])} layer cells have nothing on file")
    for core in commentator_conflicts(m["reading"]):
        who = sorted({COMMENTATORS[claims[k].source] for k in core if claims[k].source})
        out.append(f"{' and '.join(who)}, as written here, cannot both hold: " + ", ".join(core))
    out += [f"the protocol and {COMMENTATORS[s]} cannot both hold: " + ", ".join(core)
            for s, core in m["protocol"]["conflicts"].items()]
    out += [f"{who} is against the protocol's {k}: {passage}" for k, (who, passage, _) in AGAINST.items()]
    alone = [c["id"] for c in m["protocol"]["claims"] if not c["passage"]]
    if alone:
        out.append("protocol claims with no quotation found: " + ", ".join(alone))
    out.append("quotations in Ansari's answers on the four schools were not checked against the books")
    return out + ["sources conflict on " + c for c in [*m["basmala"]["sourceConflicts"], *m["rulings"]["sourceConflicts"]]]


def _cite(core: List[str]) -> str:
    """(1,5)₂ is the second formula of 1:5; A8 is a commentary claim; B1 a modelling assumption."""
    name = lambda k: "({})".format(k.split(".")[0].replace(":", ",")) + "₀₁₂₃₄"[int(k.split(".")[1])] \
        if ":" in k else k.replace("BG", "B")
    return "{" + ", ".join(name(k) for k in core) + "}"


def math_only(m: Dict[str, Any]) -> str:
    k = lambda v: "(" + v.replace(":", ",") + ")"
    out = []
    for v in m["verses"]:
        s = v["sound"]
        out.append(k(v["verseKey"]))
        out += [f"  {l['force']} {l['formula']}" for l in v["math"]["lines"]]
        out.append(f"  μ = {s['weightJoined']} → {s['weightPaused']},  |σ| = {len(s['joined'])} → {len(s['paused'])},"
                   f"  κ = {s['coda']}")
        out.append("  " + " ".join(f"{x['afterWord']}{x['glyph']}" for x in v["pauses"]))
        out += [f"  Λ{sub} = " + "".join(c["glyph"] for c in v["layers"] if c["domain"] == d)
                for d, sub in DOMAINS.items()]
    out.append("")
    out += [f"{k(l['from'])} — {k(l['to'])} : {', '.join(l['shared'])}" for l in m["links"]]
    at = lambda w: "(" + w.replace(":", ",").replace("#", ",") + ")"
    out += [f"{at(q['word'])} → {at(q['of'])}" for q in m["grammar"]]
    out.append("∩ = {" + ", ".join(m["inEveryVerse"]) + "}")
    for i, e in enumerate(m["endings"].values(), 1):
        out.append(f"N{'₀₁₂'[i]} = 7 : " + " ".join(f"{x['coda']}{x['lastWeight']}" for x in e))
    out.append("N₁ ⇄ N₂")
    out += [f"q{'₁₂₃₄'[i]}(h₁…h₄) = " + "".join("⊤" if x else "⊥" for x in r["holds"]) for i, r in enumerate(m["rulings"]["rows"])]
    out.append("")
    for c in m["conclusions"]:
        if c["by"]["saadi"]["verdict"] == "proved":
            out.append(f"⊢ {c['formula']}  ⇐ " + " / ".join(_cite(core) for core in c["by"]["saadi"]["from"]))
        else:
            out.append(f"⊬ {c['formula']}")
    return "\n".join(out)


def report(m: Dict[str, Any], checks: Dict[str, bool]) -> str:
    out = [f"al-Fātiḥa, reading {m['reading']}. {m['status']}.", "", math_only(m), "",
           *(f"Λ{sub} {d}: " + ", ".join(x[0] for x in LAYERS if x[1] == d) for d, sub in DOMAINS.items()),
           "⊤ evidence on file   · base text, no word variant on file   ∅ source searched, silent   ? nothing on file yet   Ω not given a truth value",
           "3‖ full pause after word 3   | good, not full   × bad (al-Sarrāj)",
           "μ weight and |σ| syllables, joined → paused; κ final consonant. — links verses that share a symbol.",
           "(1,7,1) → (1,6,2): word 1 of 1:7 depends in grammar on word 2 of 1:6.",
           "⊢ proved from the statements and al-Saʿdī, ⇐ from which premises (/ separates alternatives); ⊬ not proved.",
           *(f"  {c['formula']}: {c['meaning']}. " + "; ".join(f"{who}: {c['by'][s]['verdict']}" for s, who in COMMENTATORS.items())
             for c in m["conclusions"]),
           "N₁ counts the basmala as verse 1; N₂ ends verse 6 at \"anʿamta ʿalayhim\". Both stand; al-Ālūsī counts ten views in all:"]
    out += [f"  {x['source']}: {x['holders']} -> {'N₁' if x['counting'] == 'basmala' else 'N₂'}" for x in m["basmala"]["positions"]]
    out += ["  Sources conflict on " + c for c in m["basmala"]["sourceConflicts"]]
    out += [f"Revealed: {x['place']}, {x['holders']} ({x['source']})" for x in m["revelation"]]
    out.append("Rulings as Ansari gives them; h₁ to h₄ are " + ", ".join(m["rulings"]["schools"]) + ":")
    out += [f"  q{'₁₂₃₄'[i]} {r['question']}: " + ", ".join(f"{s} {'yes' if x else 'no'}" for s, x in zip(m["rulings"]["schools"], r["holds"]))
            for i, r in enumerate(m["rulings"]["rows"])]
    out += ["  Sources conflict on " + c for c in m["rulings"]["sourceConflicts"]]
    out += report_protocol(m["protocol"], COMMENTATORS)
    out += [""] + [f"  {'pass' if ok else 'FAIL'}  {CHECK_BASIS.get(n, 'computed'):8}  {n}" for n, ok in checks.items()]
    left = open_points(m)
    out += ["", f"{sum(checks.values())} of {len(checks)} checks pass. {len(left)} points open:"]
    out += [f"  open  {x}" for x in left]
    return "\n".join(out)


# ==========================================================================
# Transmission: Menger cuts and independence   [was isnad_menger.py]
# ==========================================================================
# Stratified Menger gate for tawātur: computable cut, curated independence.
#
# Honest split (QURANMATH_IDEAS_NOTE idea 1):
#   * kappa_stratified is a property of the graph — computed here by max-flow
#     with vertex splitting, per generation slice.
#   * Independence of attestation is NOT a graph property. It must be supplied
#     as an IndependenceWitness: typed, provenance-anchored, path-disjointness
#     mechanically rechecked. A bare string/bool is rejected (no presence-checks).
# A cut >= k alone yields NECESSARY_ONLY, never tawātur.

class GateVerdict(Enum):
    TA_WATUR_ATTESTED = "tawatur_attested"
    NECESSARY_ONLY = "necessary_only"
    INDEPENDENT_BELOW_TAWATUR = "independent_below_tawatur"
    NOT_TAWATUR = "not_tawatur"


@dataclass(frozen=True)
class IndependenceWitness:
    """Curated claim that the named paths attest independently.

    paths: narrator paths (tuples of node names), must be pairwise
    vertex-disjoint; disjointness is rechecked mechanically.
    anchor: provenance anchor (work + locus) — required, non-empty.
    """
    paths: Tuple[Tuple[str, ...], ...]
    anchor: str
    curator: str

    def __post_init__(self) -> None:
        if not isinstance(self.anchor, str) or not self.anchor.strip():
            raise SpecViolation("independence witness needs a provenance anchor")
        if not isinstance(self.curator, str) or not self.curator.strip():
            raise SpecViolation("independence witness needs a named curator")
        seen: set = set()
        for p in self.paths:
            if not p:
                raise SpecViolation("empty path in independence witness")
            if seen & set(p):
                raise SpecViolation(f"witness paths are not vertex-disjoint at {seen & set(p)}")
            seen |= set(p)


class IsnadGraph:
    """Nodes carry a generation (ṭabaqah); edges go narrator -> narrator."""

    def __init__(self, generations: Dict[str, int], edges: Sequence[Tuple[str, str]]) -> None:
        self.generations = dict(generations)
        self.edges = tuple(edges)
        for a, b in self.edges:
            if a not in self.generations or b not in self.generations:
                raise SpecViolation(f"edge to unknown narrator: {(a, b)}")
            if self.generations[b] != self.generations[a] + 1:
                raise SpecViolation(f"edge {(a, b)} does not span consecutive generations")
        self.max_gen = max(self.generations.values()) if self.generations else -1

    def layer(self, g: int) -> List[str]:
        return sorted(n for n, gg in self.generations.items() if gg == g)

    def slice_edges(self, g: int) -> List[Tuple[str, str]]:
        return [(a, b) for a, b in self.edges if self.generations[a] == g]


def vertex_connectivity(adj: Mapping[Hashable, Iterable[Hashable]], source: Hashable, sink: Hashable) -> int:
    """Most source-to-sink paths that share no node between the ends, by max-flow on split nodes."""
    if source == sink:
        return 0
    cap: Dict[Tuple[Any, Any], int] = {}
    near: Dict[Any, List[Any]] = defaultdict(list)

    def add_arc(u: Any, v: Any) -> None:
        cap[u, v] = 1
        cap.setdefault((v, u), 0)
        near[u].append(v)
        near[v].append(u)

    for n in {*adj, *(x for xs in adj.values() for x in xs)} - {source, sink}:
        add_arc((n, "in"), (n, "out"))
    for a, bs in adj.items():
        for b in set(bs):
            add_arc((a, "out"), (b, "in"))
    start, goal, flow = (source, "out"), (sink, "in"), 0
    while True:
        parent: Dict[Any, Any] = {start: None}
        q = deque([start])
        while q and goal not in parent:
            u = q.popleft()
            for v in near[u]:
                if v not in parent and cap[u, v] > 0:
                    parent[v] = u
                    q.append(v)
        if goal not in parent:
            return flow
        v = goal
        while parent[v] is not None:
            u = parent[v]
            cap[u, v] -= 1
            cap[v, u] += 1
            v = u
        flow += 1


def _mincut_slice(graph: IsnadGraph, g: int) -> int:
    """Largest disjoint matching between generation g and the next."""
    adj: Dict[Hashable, List[Hashable]] = {("S",): graph.layer(g), **{b: [("T",)] for b in graph.layer(g + 1)}}
    for a, b in graph.slice_edges(g):
        adj.setdefault(a, []).append(b)
    return vertex_connectivity(adj, ("S",), ("T",))


@dataclass(frozen=True)
class GateResult:
    verdict: GateVerdict
    kappa_stratified: int
    slice_cuts: Tuple[int, ...]
    k_required: int
    note: str


def tawatur_gate(graph: IsnadGraph, k: int,
                 witness: Optional[IndependenceWitness] = None) -> GateResult:
    """k: school-relative threshold (declared by the caller, never defaulted here
    beyond requiring an explicit positive int)."""
    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise SpecViolation("k must be a positive int declared by the school fibre")
    if witness is not None and not isinstance(witness, IndependenceWitness):
        raise SpecViolation(
            "independence must be an IndependenceWitness, not truthiness: "
            f"got {type(witness).__name__}")
    cuts = tuple(_mincut_slice(graph, g) for g in range(graph.max_gen))
    kappa = min(cuts) if cuts else 0
    if kappa < k:
        return GateResult(GateVerdict.NOT_TAWATUR, kappa, cuts, k,
                          f"stratified cut {kappa} < k={k}: a bottleneck (madār) exists")
    if witness is None:
        return GateResult(GateVerdict.NECESSARY_ONLY, kappa, cuts, k,
                          "cut condition met; independence not curated — necessary, not sufficient")
    if len(witness.paths) < k:
        return GateResult(GateVerdict.NECESSARY_ONLY, kappa, cuts, k,
                          f"only {len(witness.paths)} disjoint paths witnessed, k={k} required")
    known = set(graph.generations)
    for p in witness.paths:
        if any(n not in known for n in p):
            raise SpecViolation(f"witness path names unknown narrator: {p}")
        if any(e not in graph.edges for e in zip(p, p[1:])):
            raise SpecViolation(f"witness path is not a chain in the graph: {p}")
    return GateResult(GateVerdict.TA_WATUR_ATTESTED, kappa, cuts, k,
                      "cut >= k and >= k vertex-disjoint paths curated with anchor "
                      f"{witness.anchor!r}")


#: A modelling assumption: no source on file gives a number.
TAWATUR_MIN_K = 4


def global_gate(adj: Mapping[str, Iterable[str]], source: str, sink: str, k: int,
                witness: Optional[IndependenceWitness] = None) -> GateResult:
    """End to end, for chains of unequal length, which IsnadGraph refuses.

    Slice cuts alone can all reach k with no k disjoint chains from end to end. Witness paths list the
    narrators between source and sink. Below TAWATUR_MIN_K independent chains are never called tawātur.
    """
    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise SpecViolation("k must be a positive int declared by the school fibre")
    if witness is not None and not isinstance(witness, IndependenceWitness):
        raise SpecViolation(f"independence must be an IndependenceWitness: got {type(witness).__name__}")
    kappa = vertex_connectivity(adj, source, sink)
    if kappa < k:
        return GateResult(GateVerdict.NOT_TAWATUR, kappa, (kappa,), k, f"end-to-end cut {kappa} < k={k}")
    for p in witness.paths if witness else ():
        chain = (source, *p, sink)
        if any(b not in adj.get(a, ()) for a, b in zip(chain, chain[1:])):
            raise SpecViolation(f"witness path is not a chain in the graph: {chain}")
    if witness is None or len(witness.paths) < k:
        return GateResult(GateVerdict.NECESSARY_ONLY, kappa, (kappa,), k,
                          "cut condition met; independence of k chains not witnessed")
    verdict = GateVerdict.TA_WATUR_ATTESTED if k >= TAWATUR_MIN_K else GateVerdict.INDEPENDENT_BELOW_TAWATUR
    return GateResult(verdict, kappa, (kappa,), k, f"{len(witness.paths)} disjoint chains curated with anchor {witness.anchor!r}")


#: Entered by hand with no stored source, so it is never witnessed and never certified. The links need checking.
ASIM_CHAINS: Dict[str, List[str]] = {
    "prophet": ["ibn_masud", "ubayy", "ali"],
    "ibn_masud": ["alqama", "aswad"],
    "ubayy": ["abu_jafar"],
    "ali": ["abu_abd_al_rahman"],
    "alqama": ["ibrahim"],
    "aswad": ["ibrahim"],
    "abu_jafar": ["nafi"],
    "abu_abd_al_rahman": ["asim"],
    "ibrahim": ["asim"],
}
ASIM_CLAIM = {"status": "UNVERIFIED", "passage": None,
              "named_source": "Ibn al-Jazarī, al-Nashr fī al-Qirāʾāt al-ʿAshr, §isnād of ʿĀṣim",
              "paths": (("ali", "abu_abd_al_rahman"), ("ibn_masud", "alqama", "ibrahim"))}


def demo_isnad() -> Dict[str, GateResult]:
    """The madār case vs the independent case — the required empirical shape,
    on synthetic graphs (no isnad dataset is on file; that absence is the point)."""
    # Bottleneck: every L2 node is reachable only through `madar`, so the
    # L1->L2 slice cut is 1 however many companions feed L1.
    madar = IsnadGraph(
        {"c1": 0, "c2": 0, "c3": 0, "s1": 1, "madar": 1, "s2": 1, "t1": 2, "t2": 2, "t3": 2},
        [("c1", "s1"), ("c2", "madar"), ("c3", "s2"),
         ("madar", "t1"), ("madar", "t2"), ("madar", "t3")])
    indep = IsnadGraph(
        {"c1": 0, "c2": 0, "c3": 0, "s1": 1, "s2": 1, "s3": 1, "t1": 2, "t2": 2, "t3": 2},
        [("c1", "s1"), ("c2", "s2"), ("c3", "s3"),
         ("s1", "t1"), ("s2", "t2"), ("s3", "t3")])
    wit = IndependenceWitness(
        paths=(("c1", "s1", "t1"), ("c2", "s2", "t2"), ("c3", "s3", "t3")),
        anchor="synthetic fixture — no isnad dataset on file", curator="demo")
    return {"madar_k2": tawatur_gate(madar, 2),
            "indep_k3_no_witness": tawatur_gate(indep, 3),
            "indep_k3_witnessed": tawatur_gate(indep, 3, wit)}


# ==========================================================================
# School fibres and extension sets   [was fatiha_cosmic.py]
# ==========================================================================
# The cosmic model of Sūrat al-Fātiḥa: Layer 0 physics → Layer 1 numbers → Layer 2 logic →
# Layer 3 existence → Layer 4 al-Fātiḥa, then the 31 per-verse layers beneath it.
#
# Architecture (from Q1–Q8):
#
#     Layer 0 physics, Layer 1 numbers, Layer 2 logic        -- ascending protocol (build_protocol)
#     Layer 3 existence                                      -- protocol C1–C4 (God's unity, creation, begetting)
#     Layer 4 al-Fātiḥa                                      -- protocol C5–C23 + conclusions Q1–Q7
#     m fibre (uṣūl algebra: Σ_m, ≤_m, R_m^under, lift_m)    -- school-relative admission order
#     v : Evidence → L_m                                     -- valuation point inside fibre m
#     L_m = T_thubūt × D_dalālah × C_corroboration           -- product poset of grades (records.Grade)
#
# Two-stage defeat (Q5):
#     Admission: preference-sensitive, school-relative — is the undercutter admitted in school m?
#     Defeat: preference-independent once admitted — an admitted undercut defeats regardless of ≤_m.
#
# Deliverable is the extension set; common, ikhtilāf, shādhdh are operators on it (Q2):
#     common  = ⋂ extensions   (skeptical consequence; nothing fabricated if empty; ijmāʿ is a cited input instead)
#     ikhtilāf= (⋃ extensions) \ (⋂ extensions)  — cross-fiber: ∃φ ∈ E₁ \ E₂
#     shādhdh = ¬⋃ extensions — defeated in every extension
#
# No scalar grade anywhere: incomparability is witnessed (Incomparable), never asserted.
# Metamorphic invariance: extensions are identical under every linear extension of ≤_m.

# --------------------------------------------------------------------------- fibre / grading
@dataclass(frozen=True)
class Incomparable:
    """A witness that two grades are genuinely incomparable, not silently ordered.

    witness: (i, j) where coordinate i crosses in one direction and coordinate j crosses in the other.
    """
    first: Tuple[str, str]   # (grade_a_coord_i, grade_b_coord_i) with a_i > b_i
    second: Tuple[str, str]  # (grade_a_coord_j, grade_b_coord_j) with a_j < b_j


def coord(a: Grade, name: str) -> Any:
    return {"transmission": a.transmission, "indication": a.indication,
            "attribution": a.attribution}[name]


def incomparable_witness(a: Grade, b: Grade) -> Optional[Incomparable]:
    """If a ∥ b, return coordinates that cross; otherwise None."""
    if a.compare(b) != "∥":
        return None
    names = ["transmission", "indication", "attribution"]
    up = [n for n in names if coord(a, n) > coord(b, n)]
    down = [n for n in names if coord(a, n) < coord(b, n)]
    if up and down:
        return Incomparable((up[0], down[0]), (up[-1], down[-1]))
    return None


def scalarize(g: Grade) -> None:
    """Deliberately unimplemented: a grade is not a number. Raising prevents collapse."""
    raise SpecViolation("a grade is not a number; do not coerce it to a scalar weight")


# --------------------------------------------------------------------------- shared subsignature Σ₀
@dataclass(frozen=True)
class Sigma0:
    """Invariant core shared by every school theory: the typing judgment, not agreed content."""
    sorts: Tuple[str, ...]
    relations: Tuple[str, ...]
    axioms: Tuple[str, ...]

    def embedding_ok(self, school_sorts: Iterable[str], school_relations: Iterable[str],
                     school_axioms: Iterable[str]) -> bool:
        """ι_m : Σ₀ ↪ Σ_m holds when every Σ₀ sort/relation/axiom is carried into the school theory."""
        s, r, ax = set(school_sorts), set(school_relations), set(school_axioms)
        return set(self.sorts) <= s and set(self.relations) <= r and set(self.axioms) <= ax


SIGMA0 = Sigma0(
    sorts=("Text", "Sentence", "Rule", "Cause", "Scope"),
    relations=("Naskh", "Takhṣīṣ", "Taʿlīl", "Posteriority", "Contradiction", "CoExtensive"),
    axioms=("temporal condition of naskh", "structural distinction of takhṣīṣ",
            "no evidentiary bootstrapping"),
)


# --------------------------------------------------------------------------- extension set views
def extension_views(extensions: List[FrozenSet[str]],
                    all_args: Optional[Iterable[str]] = None) -> Dict[str, FrozenSet[str]]:
    """what is common, ikhtilāf, shādhdh as operators on the extension set (Q2).

    in every extension = ⋂ extensions (skeptical). Not called ijmāʿ: consensus is a cited input, see filter_extensions
    ikhtilāf= (⋃ extensions) ∖ (⋂ extensions)
    shādhdh = args defeated in every extension (in no extension)
    """
    if not extensions:
        ij: set = set()
    else:
        ij = set(extensions[0])
        for e in extensions[1:]:
            ij &= set(e)
    union: set = set()
    for e in extensions:
        union |= set(e)
    ikh = union - ij
    shadhdh = set(all_args) - union if all_args is not None else set()
    return {"in every extension": frozenset(ij), "ikhtilāf": frozenset(ikh),
            "shādhdh": frozenset(shadhdh), "extension set": frozenset(union)}


def cross_fiber_ikhtilaf(frame_a: Any, frame_b: Any) -> bool:
    """ikhtilāf(AF₁, AF₂) ⟺ ∃ φ : E₁ ⊨ φ and E₂ ⊭ φ — disagreement across fibres."""
    ea = extension_views(frame_a.preferred())
    eb = extension_views(frame_b.preferred())
    return bool(ea["extension set"] - eb["extension set"]) or bool(eb["extension set"] - ea["extension set"])


# --------------------------------------------------------------------------- two-stage admission/defeat
@dataclass(frozen=True)
class RuleSpec:
    """Grade-aware undercutter rule specification.

    status: "admitted" / "rejected" / "unmodeled" — fiber-level admission.
    anchor: provenance source for the doctrinal status.
    admit_at: minimum Grade at which the rule may fire (rule.admit_at <= state.grade).
    downgrade_to: Grade the system moves to after the rule fires
                  (downgrade_to <= state.grade in Grade.__le__ order).
    """
    status: str
    anchor: Optional[str]
    admit_at: Grade
    downgrade_to: Grade
    rid: str = ""  # rule identifier, populated from the dict key at construction


@dataclass(frozen=True)
class ARSState:
    """Minimal state for the grade-aware admission gate (H3 mechanical).

    grade: current epistemic grade (product poset).
    active_rules: set of rule ids already fired.
    """
    grade: Grade
    active_rules: FrozenSet[str] = frozenset()


@dataclass
class SchoolFiber:
    """m = ⟨Σ_m, ≤_m, R_m^under, lift_m⟩ — the uṣūl algebra of one school/riwāya.

    undercutters maps undercutter id → RuleSpec.
    Preference-independent defeat: an admitted undercut defeats regardless of ≤_m.
    Preference-sensitive admission: whether an undercutter counts at all is school-relative,
    further gated by admit_at grade at evaluation time.
    """
    name: str
    le_m: List[Tuple[str, str]]          # strict preference pairs (a, b): a preferred to b
    sorts: Tuple[str, ...]               # school signature sorts carrying Σ₀
    relations: Tuple[str, ...]           # school signature relations carrying Σ₀
    axioms: Tuple[str, ...]              # school signature axioms carrying Σ₀
    undercutters: Dict[str, RuleSpec] = field(default_factory=dict)
    lift_m: str = "weakest-link"         # domain-specific lifting (declared, never forced)

    def admitted_undercutters(self) -> List[str]:
        return [uid for uid, r in self.undercutters.items() if r.status == "admitted"]

    def is_admitted(self, uid: str) -> bool:
        return self.undercutters[uid].status == "admitted"


def admit(rule: RuleSpec, state: ARSState) -> bool:
    """H3 mechanical gate: reads status, active rules, grade only. Never reads scope.

    A rule fires only when:
      1. Its fiber-level status is "admitted".
      2. It has not already fired (not in active_rules).
      3. Its admit_at grade is <= current state grade (Grade.__le__ order).
    """
    if rule.status != "admitted":
        return False
    if rule.rid in state.active_rules:
        return False
    return rule.admit_at <= state.grade


def shell(initial_scope: FrozenSet[str], final_scope: FrozenSet[str]) -> Dict[str, Any]:
    """Terminal post-processor after monotone kernel saturation.

    Never feeds back into admit(). Returns annotation only:
      - exhausted: final scope is empty and initial scope was non-empty.
      - escalation: "NASH" if exhausted, else None.
    """
    exhausted = final_scope == frozenset() and initial_scope != frozenset()
    return {"exhausted": exhausted, "escalation": "NASH" if exhausted else None}


def build_graph(args: List[str], attacks: List[Tuple[str, str, str]],
                fiber: SchoolFiber) -> Graph:
    """Build the attack graph with two-stage admission.

    attacks: (source, target, kind) with kind in {"rebut", "undercut"}.
    An undercutter that is not admitted in fibre m is never applied (UNMODELED status).
    A rebut is preference-sensitive; an admitted undercut defeats regardless of ≤_m.
    """
    ga = []
    for s, t, kind in attacks:
        if kind == UNDERCUT and s in fiber.admitted_undercutters():
            status = "admitted"
        elif kind == UNDERCUT:
            status = "unmodeled"         # school rejects or has not consulted this undercutter
        else:
            status = "admitted"          # rebuts are always applied; preference decides defeat
        ga.append((s, t, kind, status))
    return Graph(args, [Attack(*a) for a in ga], fiber.le_m)


# --------------------------------------------------------------------------- metamorphic invariance
def linear_extensions(pairs: List[Tuple[str, str]], items: List[str]) -> List[List[Tuple[str, str]]]:
    """All topological orders of the strict preference order ≤_m."""
    items = list(dict.fromkeys(items))
    order: List[str] = []
    used: set = set()
    remaining = set(items)
    out: List[List[str]] = []

    def visit(avail: List[str]) -> None:
        if not remaining:
            out.append(order.copy())
            return
        for i, a in enumerate(avail):
            # every predecessor of a must already be used
            preds_ok = all(b in used for b, c in pairs if c == a)
            if preds_ok:
                order.append(a); used.add(a); remaining.discard(a)
                visit(avail[:i] + avail[i + 1:])
                remaining.add(a); used.discard(a); order.pop()

    visit(items.copy())
    return [ [(a, b) for idx, a in enumerate(o) for b in o[idx + 1:]] for o in out ]


def metamorphic_invariance(graph: Graph) -> bool:
    """∀ ℓ₁, ℓ₂ ∈ LinExt(≤): extensions(AF, ℓ₁) == extensions(AF, ℓ₂).

    Internal linearization is permitted; the constraint is on observable output only.
    """
    args = list(graph.args)
    prefs = sorted(set(graph.pref))
    if not prefs:
        return True
    extensions = {tuple(sorted(e)) for e in graph.preferred()}
    for lin in linear_extensions(prefs, args):
        g2 = Graph(args, graph.attacks, lin)
        if {tuple(sorted(e)) for e in g2.preferred()} != extensions:
            return False
    return True


# --------------------------------------------------------------------------- cosmic model
def fibre_conflicts(fibres: Mapping[str, SchoolFiber]) -> List[str]:
    """Schools whose preferred counting here disagrees with the ruling Ansari gives for them. Shown, not settled."""
    row, out = RULINGS[0], []
    for school, holds in zip(SCHOOLS, row["holds"]):
        if school in fibres and ("basmala", "anamta") in fibres[school].le_m and not holds:
            out.append(f"{school}: the fibre prefers counting the basmala, Ansari's ruling for the school says it is not a verse")
        if school in fibres and ("anamta", "basmala") in fibres[school].le_m and holds:
            out.append(f"{school}: the fibre prefers not counting the basmala, Ansari's ruling for the school says it is a verse")
    return out


@lru_cache(maxsize=None)
def cosmic(reading: str = "asim.hafs") -> Dict[str, Any]:
    """Build the full cosmic model for one reading: protocol layers 0–4 + 31 fatiha layers
    + extension-set machinery + metamorphic invariance."""
    m = build(reading)
    b = build_protocol(reading, COMMENTATORS, m["verses"])
    checks = verify(m)
    pchecks = verify_protocol(b)

    # Two-stage admission/defeat demonstration on the basmala dispute (Layer 4):
    # sides "basmala" vs "anamta"; rebuts both ways; preference per school.
    # Each fibre carries Σ₀ (the invariant core) plus its school-specific refinement:
    # Ḥanafī adds the Mashhūr sort; Mālikī adds ʿAmal; Shāfiʿī adds Jimāʿ al-ʿIlm.
    def fibre(name: str, pref: List[Tuple[str, str]], uc: Dict[str, RuleSpec],
              sorts: Tuple[str, ...] = (), relations: Tuple[str, ...] = (),
              axioms: Tuple[str, ...] = ()) -> SchoolFiber:
        return SchoolFiber(name, pref,
                           sorts=(*SIGMA0.sorts, *sorts),
                           relations=(*SIGMA0.relations, *relations),
                           axioms=(*SIGMA0.axioms, *axioms),
                           undercutters=uc)

    _GRADE_BOTTOM = Grade(transmission="ahad", indication="zanni",
                          attribution=Basis.ASSUMPTION)

    fibres: Dict[str, SchoolFiber] = {
        "Ṣāḥibayn": fibre("Ṣāḥibayn", [("basmala", "anamta")],
                          {"mashhūr": RuleSpec(rid="mashhūr",
                                               status="admitted",
                                               anchor="al-Jaṣṣāṣ, Uṣūl al-Jaṣṣāṣ",
                                               admit_at=_GRADE_BOTTOM,
                                               downgrade_to=_GRADE_BOTTOM)}),
        "Ḥanafī":   fibre("Ḥanafī", [("anamta", "basmala")],
                          {"mashhūr": RuleSpec(rid="mashhūr",
                                               status="rejected",
                                               anchor="al-Jaṣṣāṣ: Āḥād cannot takhṣīṣ ʿāmm ab initio",
                                               admit_at=_GRADE_BOTTOM,
                                               downgrade_to=_GRADE_BOTTOM)},
                          sorts=("Mashhūr",)),
        "Mālikī":   fibre("Mālikī", [("basmala", "anamta")],
                          {"ʿamal": RuleSpec(rid="ʿamal",
                                           status="admitted",
                                           anchor="ʿAmal Ahl al-Madīnah",
                                           admit_at=_GRADE_BOTTOM,
                                           downgrade_to=_GRADE_BOTTOM)},
                          relations=("ʿAmal",)),
        "Shāfiʿī":  fibre("Shāfiʿī", [("basmala", "anamta")],
                          {"ʿamal": RuleSpec(rid="ʿamal",
                                           status="rejected",
                                           anchor="al-Shāfiʿī, Jimāʿ al-ʿIlm",
                                           admit_at=_GRADE_BOTTOM,
                                           downgrade_to=_GRADE_BOTTOM)},
                          relations=("Jimāʿ al-ʿIlm",)),
    }
    frames = {name: build_graph(["basmala", "anamta"],
                                [("basmala", "anamta", REBUT), ("anamta", "basmala", REBUT)],
                                fb) for name, fb in fibres.items()}
    ext_views = {name: extension_views(fr.preferred(), ("basmala", "anamta")) for name, fr in frames.items()}
    meta = {name: metamorphic_invariance(fr) for name, fr in frames.items()}

    # Σ₀ embedding: every school theory carries the invariant core (ι_m : Σ₀ ↪ Σ_m).
    sigma_ok = all(SIGMA0.embedding_ok(fb.sorts, fb.relations, fb.axioms) for fb in fibres.values())

    isnad = global_gate(ASIM_CHAINS, "prophet", "asim", k=2)

    return {
        "reading": reading,
        "model": m,
        "protocol": b,
        "checks": {**checks, **pchecks},
        "open_points": [*open_points(m), *fibre_conflicts(fibres),
                        "the chains to ʿĀṣim are entered by hand; no passage on file supports them"],
        "fibres": {name: {"le_m": fb.le_m,
                          "admitted_undercutters": fb.admitted_undercutters(),
                          "extensions": {k: sorted(v) for k, v in ext_views[name].items()},
                          "metamorphic_invariant": meta[name]}
                    for name, fb in fibres.items()},
        "sigma0": {
            "sorts": list(SIGMA0.sorts), "relations": list(SIGMA0.relations),
            "axioms": list(SIGMA0.axioms), "embedding_ok": sigma_ok,
        },
        "menger": {
            "vertex_connectivity": isnad.kappa_stratified,
            "k_threshold": isnad.k_required,
            "verdict": isnad.verdict.value,
            "status": ASIM_CLAIM["status"],
            "named_source": ASIM_CLAIM["named_source"],
        },
        "cosmic_layers": [
            {"layer": 0, "name": "physics", "fields": list(b["physics"].keys())},
            {"layer": 1, "name": "numbers", "count": len(b["primes"]), "primes": b["primes"]},
            {"layer": 2, "name": "logic", "values": b["values"]},
            {"layer": 3, "name": "existence", "claims": [c["id"] for c in b["claims"] if c["layer"] == 3]},
            {"layer": 4, "name": "al-Fātiḥa", "claims": [c["id"] for c in b["claims"] if c["layer"] == 4]},
            {"layer": None, "name": "31 per-verse layers", "count": len(LAYERS)},
        ],
    }


def verify_cosmic(c: Dict[str, Any]) -> Dict[str, bool]:
    """Every cosmic check recomputed from the model it is given."""
    checks = dict(c["checks"])
    checks["cosmic metamorphic invariance"] = all(
        fb["metamorphic_invariant"] for fb in c["fibres"].values())
    checks["cosmic sigma0 embedding"] = c["sigma0"]["embedding_ok"]
    checks["cosmic extension set delivered"] = all(
        bool(ev["extension set"]) for ev in
        [fb["extensions"] for fb in c["fibres"].values()])
    # no grade is ever coerced to a scalar: records.Grade.__float__ raises — verified by construction
    checks["cosmic menger κ ≥ k"] = c["menger"]["vertex_connectivity"] >= c["menger"]["k_threshold"]
    checks["cosmic isnād not certified without a stored passage"] = \
        c["menger"]["status"] == "UNVERIFIED" and c["menger"]["verdict"] == GateVerdict.NECESSARY_ONLY.value
    checks["cosmic menger not tawātur at k=2"] = c["menger"]["verdict"] != GateVerdict.TA_WATUR_ATTESTED.value
    return checks


def report_cosmic(c: Dict[str, Any]) -> str:
    lines = [f"Cosmic model of al-Fātiḥa, reading {c['reading']}",
             f"  checks pass: {sum(c['verify_cosmic'].values())} of {len(c['verify_cosmic'])}",
             "", "Layers:", ]
    for cl in c["cosmic_layers"]:
        lines.append(f"  Layer {cl['layer']}: {cl['name']}")
    lines.append("")
    lines.append("Extension sets (two-stage admission/defeat):")
    for name, fb in c["fibres"].items():
        lines.append(f"  {name}: {fb['extensions']}  metamorphic={fb['metamorphic_invariant']}")
    lines.append("")
    lines.append("Σ₀ subsignature: " + ", ".join(c["sigma0"]["sorts"]) +
                 " / relations: " + ", ".join(c["sigma0"]["relations"]) +
                 f"  embedding_ok={c['sigma0']['embedding_ok']}")
    lines.append("")
    mg = c["menger"]
    lines.append(f"Chains to ʿĀṣim: κ={mg['vertex_connectivity']}, k={mg['k_threshold']}, "
                 f"verdict={mg['verdict']}, source {mg['status']}")
    lines.append("")
    lines.append("Open points:")
    for x in c["open_points"]:
        lines.append(f"  open  {x}")
    return "\n".join(lines)


# ==========================================================================
# Ijmāʿ as a cited filter   [was ijma_filter.py]
# ==========================================================================
# Ijmāʿ as filter, not output: E_adm = {E : forall phi in Ijmāʿ_verified, E does not derive ¬phi}.
#
# The verified-consensus set is an INPUT (cited rulings), never computed here.
# An extension that derives the negation of a verified-consensus literal is
# removed, with the breached locus recorded. If the filter empties the set,
# the result is a typed FLAG (EmptyAdmissibility), distinct from silence.

def neg(literal: str) -> str:
    return literal[1:] if literal.startswith("¬") else "¬" + literal


@dataclass(frozen=True)
class FilterResult:
    kept: Tuple[FrozenSet[str], ...]
    dropped: Tuple[Tuple[FrozenSet[str], str], ...]  # (extension, breached locus)
    empty_admissibility: bool


def filter_extensions(extensions: Sequence[FrozenSet[str]],
                      verified_consensus: FrozenSet[str],
                      provenance: Optional[Mapping[str, str]] = None) -> FilterResult:
    """provenance: consensus literal -> citation anchor. Every consensus
    literal used must carry one; an uncited 'consensus' is a SpecViolation."""
    if verified_consensus and provenance is None:
        raise SpecViolation("verified consensus requires a provenance mapping")
    if provenance is not None:
        missing = [phi for phi in verified_consensus if not provenance.get(phi)]
        if missing:
            raise SpecViolation(f"verified-consensus literals without citation: {missing}")
    kept: List[FrozenSet[str]] = []
    dropped: List[Tuple[FrozenSet[str], str]] = []
    for ext in extensions:
        breached = next((phi for phi in sorted(verified_consensus) if neg(phi) in ext), None)
        if breached is None:
            kept.append(ext)
        else:
            dropped.append((ext, breached))
    return FilterResult(tuple(kept), tuple(dropped), empty_admissibility=not kept and bool(extensions))


# ==========================================================================
# School granularity   [was school_quotient.py]
# ==========================================================================
# School granularity: two-level quotient (riwāya fine, madhhab coarse).
#
# Fibers are equivalence classes of jurists sharing an uṣūl core. The
# quotient groups fibers by that core; the riwāya level is never erased
# (quotient entries carry their members). Granularity is a verdict with
# a reason, not UNKNOWN-by-default:
#   TOO_FINE   every fiber is its own class (madhhab categories erased)
#   TOO_COARSE distinct uṣūl cores merged (precision lost) — detectable
#              only against a declared expected core count
#   BALANCED   otherwise

class GranularityVerdict(Enum):
    BALANCED = "balanced"
    TOO_FINE = "too_fine"
    TOO_COARSE = "too_coarse"


@dataclass(frozen=True)
class Fiber:
    fiber_id: str
    usul_core: Tuple[str, ...]
    riwayat: Tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.usul_core:
            raise SpecViolation("fiber needs a non-empty usul core")


class SchoolSpace:
    def __init__(self) -> None:
        self._fibers: Dict[str, Fiber] = {}

    def add(self, fiber: Fiber) -> None:
        if fiber.fiber_id in self._fibers:
            raise SpecViolation(f"duplicate fiber {fiber.fiber_id!r}")
        self._fibers[fiber.fiber_id] = fiber

    def quotient(self) -> Dict[Tuple[str, ...], Tuple[str, ...]]:
        out: Dict[str, list] = {}
        for fid, f in self._fibers.items():
            out.setdefault(f.usul_core, []).append(fid)
        return {k: tuple(sorted(v)) for k, v in sorted(out.items())}

    def verdict(self, expected_cores: Optional[int] = None) -> GranularityVerdict:
        if not self._fibers:
            raise SpecViolation("empty school space")
        q = self.quotient()
        if len(q) == len(self._fibers) and len(self._fibers) > 1:
            return GranularityVerdict.TOO_FINE
        if expected_cores is not None and len(q) < expected_cores:
            return GranularityVerdict.TOO_COARSE
        return GranularityVerdict.BALANCED


# ==========================================================================
# Span certificates   [was span_certificates.py]
# ==========================================================================
# Span-based certificates with real overlap agreement.
#
# The primitive is a character span in a text, not a verse number
# (counting-school dependent). A certificate binds (span, frame_hash,
# extension_hash) to the actual substring. Glue succeeds only if the
# overlapping substrings are byte-identical AND the frames agree;
# disagreement on the overlap returns None with the reason recorded —
# never a silent union.

@dataclass(frozen=True)
class CertificateSpan:
    start: int
    end: int

    def __post_init__(self) -> None:
        if self.start < 0 or self.end < self.start:
            raise SpecViolation(f"invalid span {(self.start, self.end)}")

    def overlaps(self, other: "CertificateSpan") -> bool:
        return self.start < other.end and other.start < self.end

    def intersection(self, other: "CertificateSpan") -> Optional["CertificateSpan"]:
        if not self.overlaps(other):
            return None
        return CertificateSpan(max(self.start, other.start), min(self.end, other.end))

    def union(self, other: "CertificateSpan") -> Optional["CertificateSpan"]:
        if self.overlaps(other):
            return CertificateSpan(min(self.start, other.start), max(self.end, other.end))
        return None  # disjoint spans do not glue


def _short_sha(text: str) -> str:
    return store.sha(text)[:16]


@dataclass(frozen=True)
class Certificate:
    span: CertificateSpan
    text: str          # the full character stream this span indexes
    frame_hash: str
    extension: frozenset

    def __post_init__(self) -> None:
        if self.end_out_of_range():
            raise SpecViolation("span beyond text")

    def end_out_of_range(self) -> bool:
        return self.span.end > len(self.text)

    @property
    def substring(self) -> str:
        return self.text[self.span.start:self.span.end]

    @property
    def extension_hash(self) -> str:
            return _short_sha(json.dumps(sorted(self.extension), ensure_ascii=False))


def make_certificate(text: str, span: CertificateSpan, frame: str,
                     extension: frozenset) -> Certificate:
    return Certificate(span, text, _short_sha(frame), frozenset(extension))


def glue(a: Certificate, b: Certificate) -> Optional[Certificate]:
    """Sheaf condition, enforced on content: overlapping substrings must be
    identical and frames must agree. Disjoint spans return None."""
    if a.frame_hash != b.frame_hash:
        return None
    inter = a.span.intersection(b.span)
    if inter is None:
        return None
    if a.text[inter.start:inter.end] != b.text[inter.start:inter.end]:
        return None  # disagreement on the overlap: no glue
    union = a.span.union(b.span)
    assert union is not None
    text = a.text if len(a.text) >= len(b.text) else b.text
    return Certificate(union, text, a.frame_hash, a.extension | b.extension)


# ==========================================================================
# Typed dispatch   [was typed_dispatch.py]
# ==========================================================================
# Typed dispatch: five codomains, category errors rejected.
#
# Layer kinds exist (qmath/layers.py, the DOMAINS above) but nothing
# enforced that a value written into a cell matches the layer's codomain
# — that is how a rhetorical-form layer ends up routed to AUTOMATA.
# Here dispatch is a typed table: each layer id has exactly one codomain,
# validate() raises SpecViolation on any mismatch, and unknown codomain
# names (e.g. "AUTOMATA") are rejected at lookup, not silently accepted.

class Codomain(Enum):
    PROPOSITIONAL = "propositional"    # {⊤, ⊥, ?, ∅}
    STRUCTURAL = "structural"          # edge set between loci
    PHONETIC = "phonetic"              # interval classification
    AESTHETIC = "aesthetic"            # effect typology (closed vocabulary)
    ALLUSIVE = "allusive_open"         # deliberately open; refuses truth verdicts


@dataclass(frozen=True)
class Interval:
    low: float
    high: float
    klass: str

    def __post_init__(self) -> None:
        if self.low > self.high:
            raise SpecViolation(f"inverted interval {(self.low, self.high)}")


PROPOSITIONAL_VALUES = frozenset({"⊤", "⊥", "?", "∅"})
AESTHETIC_VOCAB = frozenset({"concision", "imagery", "emphasis", "harmony", "none_named"})

_DOMAIN_MAP = {
    LOGIC: Codomain.PROPOSITIONAL,
    LINKS: Codomain.STRUCTURAL,
    FORM: Codomain.PHONETIC,
    OPEN: Codomain.ALLUSIVE,
}
# Declared overrides: rhetorical/aesthetic layers are not phonetic intervals,
# and i'jaz is an effect typology, not a truth value admitted by default.
_OVERRIDES = {"badi": Codomain.AESTHETIC, "ijaz": Codomain.AESTHETIC,
              "rasm": Codomain.STRUCTURAL}


def codomain_of(layer_id: str) -> Codomain:
    for name, domain, _rows, _b, _i in LAYERS:
        if name == layer_id:
            return _OVERRIDES.get(name, _DOMAIN_MAP[domain])
    raise SpecViolation(f"unknown layer {layer_id!r}: no codomain declared")


def validate(layer_id: str, value: object) -> Codomain:
    """Return the codomain iff value is well-typed for the layer."""
    cod = codomain_of(layer_id)
    ok = False
    if cod is Codomain.PROPOSITIONAL:
        ok = isinstance(value, str) and value in PROPOSITIONAL_VALUES
    elif cod is Codomain.STRUCTURAL:
        ok = isinstance(value, frozenset) and all(
            isinstance(e, tuple) and len(e) == 2 and all(isinstance(x, str) for x in e)
            for e in value)
    elif cod is Codomain.PHONETIC:
        ok = isinstance(value, Interval)
    elif cod is Codomain.AESTHETIC:
        ok = isinstance(value, str) and value in AESTHETIC_VOCAB
    elif cod is Codomain.ALLUSIVE:
        # Allusive cells refuse truth verdicts by construction.
        ok = value == "OPEN"
    if not ok:
        raise SpecViolation(
            f"category error: layer {layer_id!r} ({cod.value}) cannot hold {value!r}")
    return cod


def dispatch(layer_id: str, codomain_name: str) -> Codomain:
    """Look up a codomain by name; unknown names (AUTOMATA, TRUTH, ...) raise."""
    try:
        cod = Codomain[codomain_name.upper()]
    except KeyError:
        raise SpecViolation(f"unknown codomain {codomain_name!r}: "
                            f"declared codomains are {[c.name for c in Codomain]}")
    declared = codomain_of(layer_id)
    if cod is not declared:
        raise SpecViolation(f"layer {layer_id!r} is {declared.value}, not {cod.value}")
    return cod


# ==========================================================================
# Silence atlas   [was silence_atlas.py]
# ==========================================================================
# Silence atlas with strict precedence and terminal statuses.
#
# Two defects in the export's Gate 4 are fixed here:
#   1. Precedence ambiguity: FLAG and UNMODELED are existential while
#      unanimous POS/NEG are universal; evaluated in the wrong order a
#      single FLAG cell is swallowed by an all-POS match. Here the order
#      is fixed: FLAG > UNMODELED > CrossDisputed > unanimous > SILENT.
#   2. SILENT collapsing to mubāḥ: deontic_default() returns None for
#      SILENT. Silence is epistemic non-derivation, never permissibility.
# Every atlas outcome is a terminal status (TERMINAL_STATUSES); the module
# is additive and not wired into build().

class Local(Enum):
    POS = "POS"
    NEG = "NEG"
    INTRA_DISPUTED = "INTRA_DISPUTED"
    SILENT = "SILENT"
    UNMODELED = "UNMODELED"
    FLAG = "FLAG"


# Deontic opposition (Opp), not Boolean negation.
OPP_PAIRS = {frozenset({"Wajib(a)", "Haram(a)"}), frozenset({"Mandub(a)", "Makruh(a)"})}


def opposite(literal: str) -> Optional[str]:
    for pair in OPP_PAIRS:
        if literal in pair:
            other = next(iter(pair - {literal}))
            # generalise the action token: Wajib(a) -> Haram(a)
            return other
    return None


def evaluate_cell(extensions: Sequence[FrozenSet[str]], phi: str,
                  unmodeled_support: bool = False) -> Local:
    """extensions: admissible extension sets (each a set of literals).
    Empty extension set at this point -> FLAG. Unmodeled support -> UNMODELED
    (blocks SILENT). Opposition uses Opp, not negation."""
    if not extensions:
        return Local.FLAG
    if unmodeled_support:
        return Local.UNMODELED
    opp = opposite(phi)
    has_phi = any(phi in e for e in extensions)
    has_opp = opp is not None and any(opp in e for e in extensions)
    all_phi = all(phi in e for e in extensions)
    all_opp = opp is not None and all(opp in e for e in extensions)
    if has_phi and has_opp:
        return Local.INTRA_DISPUTED
    if all_phi:
        return Local.POS
    if all_opp:
        return Local.NEG
    return Local.SILENT


class AtlasOutcome(Enum):
    FLAGGED_INCOHERENT = "Flagged-Incoherent"
    UNMODELED_INCOMPLETE = "Unmodeled-Incomplete"
    CROSS_DISPUTED = "Cross-Disputed"
    AGREED_POSITIVE = "Model-Agreed-Positive"
    AGREED_NEGATIVE = "Model-Agreed-Negative"
    MODEL_SILENT = "Model-Silent"


TERMINAL_STATUSES: FrozenSet[AtlasOutcome] = frozenset(AtlasOutcome)


def aggregate(atlas: Sequence[Local]) -> AtlasOutcome:
    """Strict precedence: FLAG, UNMODELED, cross-dispute, unanimous, silent."""
    cells: Set[Local] = set(atlas)
    if Local.FLAG in cells:
        return AtlasOutcome.FLAGGED_INCOHERENT
    if Local.UNMODELED in cells:
        return AtlasOutcome.UNMODELED_INCOMPLETE
    if Local.POS in cells and Local.NEG in cells:
        return AtlasOutcome.CROSS_DISPUTED
    if cells == {Local.POS}:
        return AtlasOutcome.AGREED_POSITIVE
    if cells == {Local.NEG}:
        return AtlasOutcome.AGREED_NEGATIVE
    if cells <= {Local.SILENT, Local.INTRA_DISPUTED}:
        return AtlasOutcome.MODEL_SILENT
    # POS/NEG mixed with SILENT only: no unanimity, no dispute.
    return AtlasOutcome.MODEL_SILENT


def deontic_default(outcome: AtlasOutcome) -> Optional[str]:
    """SILENT never defaults to Mubah. Only unanimous outcomes carry a
    deontic reading, and even then the caller must name the school."""
    if outcome is AtlasOutcome.AGREED_POSITIVE:
        return "POS(where established)"
    if outcome is AtlasOutcome.AGREED_NEGATIVE:
        return "NEG(where established)"
    return None


@dataclass(frozen=True)
class AtlasReport:
    outcome: AtlasOutcome
    cells: int
    deontic_default: Optional[str]

    def __post_init__(self) -> None:
        if self.outcome not in TERMINAL_STATUSES:
            raise SpecViolation("atlas outcome is not a terminal status")


def atlas_for(phi: str, cell_verdicts: Sequence[Local]) -> AtlasReport:
    if not cell_verdicts:
        raise SpecViolation("empty atlas: no cells evaluated")
    out = aggregate(cell_verdicts)
    return AtlasReport(out, len(cell_verdicts), deontic_default(out))


# ==========================================================================
# Rule confluence   [was ars_confluence.py]
# ==========================================================================
# ARS confluence, honestly scoped. This replaces the export's unsound
# Knaster-Tarski claim (monotonicity proof inverted; see QURANMATH_IDEAS_NOTE).
#
# Theorem implemented here (finite, static scopes): if every rule's scope
# and admissibility are independent of the current state, every maximal
# saturation sequence reaches the same normal form:
#     remaining = universe \ union(scopes of admitted rules)
# No fixed-point machinery is needed; saturation terminates because the
# applied set grows monotonically in a finite rule set.
#
# Counterexample implemented here (state-dependent admission): rule u is
# admitted only while v has not been applied. Order v,u leaves u's scope
# unremoved; order u,v removes it. Two normal forms — confluence FAILS.
# The engine therefore refuses a confluence claim for state-dependent
# rules and exhibits the counterexample instead.

@dataclass(frozen=True)
class StaticRule:
    name: str
    scope: FrozenSet[int]


@dataclass(frozen=True)
class DynamicRule:
    name: str
    scope: FrozenSet[int]
    admitted_when: Callable[[FrozenSet[str]], bool]  # depends on applied set


def _valid_names(rules: Sequence) -> List[str]:
    names = [r.name for r in rules]
    if len(set(names)) != len(names):
        raise SpecViolation(f"duplicate rule names: {names}")
    return names


def saturate_static(rules: Sequence[StaticRule], universe: FrozenSet[int],
                    order: Sequence[str]) -> FrozenSet[int]:
    by_name = {r.name: r for r in rules}
    remaining = set(universe)
    for name in order:
        remaining -= set(by_name[name].scope)
    return frozenset(remaining)


def saturate_dynamic(rules: Sequence[DynamicRule], universe: FrozenSet[int],
                     order: Sequence[str]) -> FrozenSet[int]:
    by_name = {r.name: r for r in rules}
    applied: set = set()
    remaining = set(universe)
    for name in order:
        r = by_name[name]
        if r.admitted_when(frozenset(applied)):
            remaining -= set(r.scope)
            applied.add(name)
    return frozenset(remaining)


def normal_forms_static(rules: Sequence[StaticRule],
                        universe: FrozenSet[int]) -> set:
    names = _valid_names(rules)
    if len(names) > 7:
        raise SpecViolation("exhaustive permutation check limited to 7 rules")
    return {saturate_static(rules, universe, p) for p in permutations(names)}


def normal_forms_dynamic(rules: Sequence[DynamicRule],
                         universe: FrozenSet[int]) -> set:
    names = _valid_names(rules)
    if len(names) > 7:
        raise SpecViolation("exhaustive permutation check limited to 7 rules")
    return {saturate_dynamic(rules, universe, p) for p in permutations(names)}


def confluence_status_static(rules: Sequence[StaticRule],
                             universe: FrozenSet[int]) -> Tuple[bool, set]:
    nfs = normal_forms_static(rules, universe)
    expected = frozenset(universe - set().union(*[set(r.scope) for r in rules])
                         if rules else set(universe))
    return (len(nfs) == 1 and nfs == {expected}), nfs


def state_dependent_counterexample() -> Tuple[List[DynamicRule], FrozenSet[int], set]:
    """v always admitted (removes 3); u admitted only if v not yet applied
    (removes 2). Order u,v -> remaining {1}; order v,u -> remaining {1,2}."""
    rules = [
        DynamicRule("u", frozenset({2}), lambda applied: "v" not in applied),
        DynamicRule("v", frozenset({3}), lambda applied: True),
    ]
    universe = frozenset({1, 2, 3})
    return rules, universe, normal_forms_dynamic(rules, universe)


def claim_confluence(rules: Sequence, universe: FrozenSet[int]) -> str:
    """The only honest entry point: static rules get a theorem, dynamic
    rules get a refusal with the counterexample exhibited."""
    if rules and all(isinstance(r, StaticRule) for r in rules):
        ok, _ = confluence_status_static(rules, universe)  # type: ignore[arg-type]
        return "STATIC_CONFLUENT" if ok else "STATIC_CHECK_FAILED"
    if rules and all(isinstance(r, DynamicRule) for r in rules):
        nfs = normal_forms_dynamic(rules, universe)  # type: ignore[arg-type]
        if len(nfs) > 1:
            return f"STATE_DEPENDENT_NOT_CONFLUENT: {len(nfs)} normal forms {sorted(map(sorted, nfs))}"
        return "STATE_DEPENDENT_CONFLUENT_ON_THIS_FIXTURE_ONLY"
    raise SpecViolation("mixed or empty rule set: declare one regime")


# ==========================================================================
# Morphisms between schools   [was institution.py]
# ==========================================================================
# School-fibre institution morphisms with typed loss witnesses.
#
# A morphism sigma_{m->n} must map EVERY sort of the source signature;
# an unmapped sort raises SpecViolation (silent deletion is forbidden).
# Lossy maps return a LossWitness: what was lost, of what kind, on whose
# authority. The pushout over Sigma0 identifies exactly the shared core
# sorts; school-specific sorts stay tagged by school. Satisfaction is
# checked, not asserted: for core sentences the target model must agree
# with the source model under sigma, or the disagreement is a violation.

CORE_SORTS = SIGMA0.sorts


class LossKind(Enum):
    NONE = "none"
    DEFINITIVENESS_LOSS = "definitiveness_loss"
    REJECTED_CATEGORY = "rejected_category"
    RENAMED = "renamed"


@dataclass(frozen=True)
class LossWitness:
    kind: LossKind
    source_sort: str
    target_sort: Optional[str]
    provenance: Optional[str] = None

    def __post_init__(self) -> None:
        if self.kind is LossKind.REJECTED_CATEGORY and self.target_sort is not None:
            raise SpecViolation("rejected category must map to None, not a sort")
        if self.kind is LossKind.NONE and self.source_sort != self.target_sort:
            raise SpecViolation("lossless witness must be identity")


@dataclass(frozen=True)
class Morphism:
    source_school: str
    target_school: str
    mapping: Tuple[Tuple[str, LossWitness], ...]  # (source_sort, witness)

    def __post_init__(self) -> None:
        mapped = dict(self.mapping)
        for s in CORE_SORTS:
            if s not in mapped:
                raise SpecViolation(f"{self.source_school}->{self.target_school}: "
                                    f"core sort {s!r} unmapped (silent deletion)")
            w = mapped[s]
            if w.kind is not LossKind.NONE or w.target_sort != s:
                raise SpecViolation(f"core sort {s!r} must map identically")

    def witness(self, sort: str) -> LossWitness:
        for s, w in self.mapping:
            if s == sort:
                return w
        raise SpecViolation(f"sort {sort!r} not in morphism domain")

    def losses(self) -> List[LossWitness]:
        return [w for _, w in self.mapping if w.kind is not LossKind.NONE]


def _core() -> List[Tuple[str, LossWitness]]:
    return [(s, LossWitness(LossKind.NONE, s, s)) for s in CORE_SORTS]


def hanafi_to_shafii() -> Morphism:
    m = _core() + [
        ("Mashhūr", LossWitness(LossKind.DEFINITIVENESS_LOSS, "Mashhūr", "Āḥād",
                                "Hanafi mashhur grade has no Shafi'i counterpart sort")),
    ]
    return Morphism("Hanafi", "Shafi'i", tuple(m))


def maliki_to_shafii() -> Morphism:
    m = _core() + [
        ("ʿAmalMadīnah", LossWitness(LossKind.REJECTED_CATEGORY, "ʿAmalMadīnah", None,
                                     "al-Shafi'i, Jimā' al-'Ilm: not a probative category")),
    ]
    return Morphism("Maliki", "Shafi'i", tuple(m))


@dataclass(frozen=True)
class SchoolSignature:
    school: str
    sorts: Tuple[str, ...]

    def __post_init__(self) -> None:
        missing = [s for s in CORE_SORTS if s not in self.sorts]
        if missing:
            raise SpecViolation(f"{self.school} signature lacks Sigma0 sorts {missing}")


def pushout_sort_count(a: SchoolSignature, b: SchoolSignature) -> int:
    """|Sigma_a +_Sigma0 Sigma_b| on sorts: core identified once, extras kept apart."""
    shared = set(CORE_SORTS)
    extra_a = [s for s in a.sorts if s not in shared]
    extra_b = [s for s in b.sorts if s not in shared]
    return len(shared) + len(extra_a) + len(extra_b)


@dataclass(frozen=True)
class SatisfactionReport:
    ok: bool
    violations: Tuple[str, ...]
    witnesses: Tuple[LossWitness, ...]


def check_satisfaction(morph: Morphism, source_model: Dict[str, bool],
                       target_model: Dict[str, bool]) -> SatisfactionReport:
    """Models map sort-name -> truth of the corresponding atomic sentence.

    Core sorts: target must agree with source. Non-core sorts with loss:
    agreement is undefined — reported as a witness, never silently passed.
    """
    violations: List[str] = []
    for sort in CORE_SORTS:
        if sort in source_model and sort in target_model:
            if source_model[sort] != target_model[sort]:
                violations.append(f"core sort {sort!r}: source={source_model[sort]} "
                                  f"target={target_model[sort]}")
    return SatisfactionReport(ok=not violations, violations=tuple(violations),
                              witnesses=tuple(morph.losses()))


def demo_institution() -> Dict[str, object]:
    sig_h = SchoolSignature("Hanafi", CORE_SORTS + ("Mashhūr",))
    sig_s = SchoolSignature("Shafi'i", CORE_SORTS + ("Āḥād",))
    m = hanafi_to_shafii()
    good = check_satisfaction(m, {"Text": True, "Rule": True},
                              {"Text": True, "Rule": True})
    bad = check_satisfaction(m, {"Text": True}, {"Text": False})
    return {"pushout_sorts": pushout_sort_count(sig_h, sig_s),
            "losses": [(w.kind.value, w.source_sort, w.target_sort) for w in m.losses()],
            "satisfaction_ok": good.ok, "satisfaction_bad_ok": bad.ok,
            "bad_violations": bad.violations}


# ==========================================================================
# Extraction error bounds   [was extraction_bounds.py]
# ==========================================================================
# Extraction error bounds by sampling — the honest replacement for
# "3.7M laundering opportunities" rhetoric.
#
# Claims enforced here:
#   * No sample checked -> no bound (unbounded=True), whatever the
#     population size. A population count without a checked sample
#     bounds nothing.
#   * Population count not on file -> the report says so on its face;
#     the bound applies to the sampling frame only.
#   * The bound is one-sided Clopper-Pearson (exact binomial), computed
#     by bisection on a log-space binomial CDF. Errors are never
#     rounded down.

def _binom_cdf_le(k: int, n: int, p: float) -> float:
    """P(X <= k) for X ~ Bin(n, p), log-space terms."""
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 1.0 if k >= n else 0.0
    total = 0.0
    lp, lq = math.log(p), math.log1p(-p)
    for i in range(k + 1):
        logpmf = (math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                  + i * lp + (n - i) * lq)
        total += math.exp(logpmf)
    return min(total, 1.0)


def clopper_pearson_upper(errors: int, n: int, confidence: float = 0.95) -> Optional[float]:
    """One-sided upper bound on the true error rate. None if n == 0."""
    if n == 0:
        return None
    if not (0 < errors <= n) and errors != 0:
        raise SpecViolation(f"errors {errors} outside [0, {n}]")
    if errors == 0:
        return 1.0 - (1.0 - confidence) ** (1.0 / n)
    alpha = 1.0 - confidence
    lo, hi = errors / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if _binom_cdf_le(errors, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def required_sample_zero_errors(target_rate: float, confidence: float = 0.95) -> int:
    """n so that 0 errors in n checks bounds the rate at target_rate:
    (1 - p)^n <= 1 - confidence  =>  n >= log(1-conf) / log(1-p)."""
    if not (0 < target_rate < 1):
        raise SpecViolation("target_rate must be in (0, 1)")
    return math.ceil(math.log(1.0 - confidence) / math.log(1.0 - target_rate))


@dataclass(frozen=True)
class BoundReport:
    population_on_file: Optional[int]
    sample_checked: int
    errors_found: int
    confidence: float
    upper_rate: Optional[float]
    unbounded: bool
    statement: str


def certify_by_sampling(population_on_file: Optional[int], sample_checked: int,
                        errors_found: int, confidence: float = 0.95) -> BoundReport:
    if sample_checked < 0 or errors_found < 0 or errors_found > sample_checked:
        raise SpecViolation("errors must satisfy 0 <= errors <= sample_checked")
    if population_on_file is not None and population_on_file < sample_checked:
        raise SpecViolation("population on file smaller than the sample checked")
    upper = clopper_pearson_upper(errors_found, sample_checked, confidence)
    if upper is None:
        return BoundReport(population_on_file, sample_checked, errors_found, confidence,
                           None, True,
                           "no claims checked; no error bound is claimed "
                           "(population size bounds nothing by itself)")
    pop_note = ("population count not on file; bound applies to the sampling "
                "frame that was actually checked" if population_on_file is None
                else f"population on file: {population_on_file}")
    return BoundReport(population_on_file, sample_checked, errors_found, confidence,
                       upper, False,
                       f"{errors_found}/{sample_checked} errors observed; "
                       f"upper bound {upper:.4f} at {confidence:.0%} confidence; {pop_note}")


# ==========================================================================
# Exhaustive grid and receipt   [was fatiha_exhaustive.py]
# ==========================================================================
# Exhaustive formalization of al-Fātiḥa: the full grid, cell by cell, with a receipt.
#
# This is the exhaustive companion to `cosmic()`. Where the cosmic module checks the
# machinery (two-stage admission, extension sets, metamorphic invariance), this module enumerates
# what the formal layer *contains*: every verse x layer cell, every counting part, every fibre,
# with each cell marked EXACT, OPEN, or Ω — and a receipt pinning frame, checks and coverage
# counts so that drift fails the release.
#
#     python -m research.cqrf.ml.fatiha_master --exhaustive            # build and print the receipt
#     python -m research.cqrf.ml.fatiha_master --exhaustive --check     # re-derive; exit 1 on drift
#
# Cell partition (from the model's own status, not invented here):
#
#     EXACT   glyph ⊤  (ATTESTED / STRUCTURAL): the cell names its evidence
#     OPEN    glyph ? / ∅ / ·  (UNMODELED / SOURCE_SILENT / BASE): nothing on file, honestly so
#     Ω       glyph Ω  (NOT_REPRESENTABLE): explicitly not representable in this model — the OPEN
#              domains (ijaz, maqasid, tadabbur, ishari, adabi_ijtimai, ijaz_ilmi) and anything else
#              marked NOT_REPRESENTABLE. This is the explicit boundary: not a gap to be filled by guesswork.
#
# The receipt is a digest over (frame, checks, tally, Ω inventory, fibres, endings) — generatedAt
# is excluded, so the digest is stable run to run. The Ω cells and the open points are published,
# never guessed. What the model does not settle — the empty cells, the open points, the unreviewed
# ontology labels — travels in the receipt as open inventory, not as a verdict.

ROOT = Path(__file__).resolve().parents[3]
RECEIPT = ROOT / "research" / "cqrf" / "data" / "fatiha_exhaustive.json"

READINGS = ("asim.hafs", "nafi.warsh")   # the two declared readings (fatiha_page.READINGS)
FORMAL_OPEN_DOMAINS = {"ijaz", "maqasid", "tadabbur", "ishari", "adabi_ijtimai", "ijaz_ilmi"}
OPEN_GLYPHS = {"?", "∅", "·"}             # UNMODELED, SOURCE_SILENT, BASE
EXACT_GLYPHS = {"⊤"}                      # ATTESTED, STRUCTURAL
OMEGA_GLYPHS = {"Ω"}                      # NOT_REPRESENTABLE


def _cells(m: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The cell grid: one record per (verse, layer, reading)."""
    records = []
    for v in m["verses"]:
        for c in v["layers"]:
            glyph = c["glyph"]
            part = "EXACT" if glyph in EXACT_GLYPHS else ("Ω" if glyph in OMEGA_GLYPHS else "OPEN")
            records.append({
                "verseKey": v["verseKey"], "layer": c["layer"], "reading": m["reading"],
                "domain": c["domain"], "status": c["status"], "glyph": glyph,
                "evidence": list(c["evidence"]), "openDomain": c["domain"] == "open",
                "part": part,
            })
    return records


def _endings_cells(m: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The endings grid: one record per (reading, counting, part)."""
    records = []
    for counting, parts in m["endings"].items():
        for i, part in enumerate(parts):
            records.append({
                "reading": m["reading"], "counting": counting, "partIndex": i,
                "partWords": len(part.get("paused", [])), "part": "EXACT",
                "note": "sound chain recomputed from the text (all punctuation/sound chains)",
            })
    return records


def _fibre_cells(c: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The fibre grid: one record per (reading, school) extension set."""
    records = []
    for school, fb in c["fibres"].items():
        records.append({
            "reading": c["reading"], "school": school, "part": "EXACT",
            "extensionSet": fb["extensions"]["extension set"],
            "metamorphicInvariant": fb["metamorphic_invariant"],
            "sigma0Carrying": True,  # checked by verify_cosmic
            "note": "two-stage admission/defeat; the extension set is computed, not asserted",
        })
    return records


def _emptying_inventory(m: Dict[str, Any]) -> Dict[str, Any]:
    """What the grid does not settle — the Ω cells and the open points, verbatim."""
    return {
        "cellsWithoutFile": sum(1 for c in _cells(m) if c["glyph"] == "?"),
        "cellsNotRepresentable": sum(1 for c in _cells(m) if c["glyph"] == "Ω"),
        "cellsOpenDomain": sum(1 for c in _cells(m) if c["openDomain"]),
        "openPoints": list(open_points(m)),
        "emptyCells": [{"verseKey": c["verseKey"], "layer": c["layer"], "reading": c["reading"],
                        "glyph": c["glyph"], "domain": c["domain"]}
                       for c in _cells(m) if c["glyph"] == "?"],
    }


def build_exhaustive(reading: str) -> Dict[str, Any]:
    """Enumerate the formal layer for one reading, with a receipt."""
    m = build(reading)
    c = cosmic(reading)
    cells = _cells(m)
    endings = _endings_cells(m)
    fibres = _fibre_cells(c)
    checks = {**verify(m), **verify_cosmic(c)}
    tally = {
        "EXACT": sum(1 for x in cells if x["part"] == "EXACT"),
        "OPEN": sum(1 for x in cells if x["part"] == "OPEN"),
        "Ω": sum(1 for x in cells if x["part"] == "Ω"),
        "en": len(endings),
        "fibres": len(fibres),
        "checks": sum(1 for v in checks.values() if v),
        "checksTotal": len(checks),
    }
    inv = _emptying_inventory(m)
    digest_input = {
        "reading": reading,
        "cells": cells,
        "endings": endings,
        "fibres": fibres,
        "checks": checks,
        "tally": tally,
        "emptyingInventory": inv,
    }
    digest = store.sha(json.dumps(digest_input, sort_keys=True, ensure_ascii=False))
    return {
        "reading": reading,
        "status": m.get("status"),
        "cells": cells,
        "endings": endings,
        "fibres": fibres,
        "checks": checks,
        "tally": tally,
        "emptyingInventory": inv,
        "digest": digest,
        "note": ("EXACT cells name their evidence; OPEN cells are honest holes; Ω cells are the explicit "
                 "boundary, not a gap to be filled by guesswork. The receipt does not certify the "
                 "content of the formal layer — only the coverage enumeration and the checks."),
    }


def build_both() -> Dict[str, Any]:
    """Enumerate both declared readings and pin the comparison."""
    by_reading = {r: build_exhaustive(r) for r in READINGS}
    digest_input = {
        "readings": {r: {"tally": v["tally"], "digest": v["digest"],
                         "emptyingInventory": {k: v["emptyingInventory"][k] for k in ("cellsWithoutFile", "cellsNotRepresentable", "cellsOpenDomain", "openPoints")}}
                     for r, v in by_reading.items()},
        "checks": {r: {k: v for k, v in vv["checks"].items()} for r, vv in by_reading.items()},
    }
    digest = store.sha(json.dumps(digest_input, sort_keys=True, ensure_ascii=False))
    return {
        "readings": by_reading,
        "digest": digest,
        "tally": {
            "EXACT": sum(v["tally"]["EXACT"] for v in by_reading.values()),
            "OPEN": sum(v["tally"]["OPEN"] for v in by_reading.values()),
            "Ω": sum(v["tally"]["Ω"] for v in by_reading.values()),
            "endings": sum(v["tally"]["en"] for v in by_reading.values()),
            "fibres": sum(v["tally"]["fibres"] for v in by_reading.values()),
        },
        "note": ("The receipt enumerates the formal layer cell by cell across both declared readings. "
                 "It does not certify the content of the layer — only that every cell is accounted for "
                 "and the checks pass."),
    }


def check_exhaustive(receipt: Dict[str, Any]) -> Dict[str, Any]:
    """Re-derive both readings and compare the digest. Exit 1 on drift."""
    fresh = build_both()
    drift = []
    for r, f in fresh["readings"].items():
        old = receipt["readings"].get(r)
        if old is None:
            drift.append(f"missing reading {r}")
            continue
        if old["digest"] != f["digest"]:
            drift.append(f"digest drift on {r}")
        if old["tally"] != f["tally"]:
            drift.append(f"tally drift on {r}")
    if receipt.get("digest") != fresh["digest"]:
        drift.append("top-level digest drift")
    return {"ok": not drift, "drift": drift, "digest": fresh["digest"]}


def report_exhaustive(receipt: Dict[str, Any]) -> str:
    lines = ["Exhaustive formalization of al-Fātiḥa — both declared readings", ""]
    for r, v in receipt["readings"].items():
        lines += [f"reading {r}",
                  f"  cells:  EXACT={v['tally']['EXACT']}  OPEN={v['tally']['OPEN']}  Ω={v['tally']['Ω']}",
                  f"  endings={v['tally']['en']}  fibres={v['tally']['fibres']}",
                  f"  empty cells: {v['emptyingInventory']['cellsWithoutFile']}",
                  f"  unrepresentable: {v['emptyingInventory']['cellsNotRepresentable']}",
                  f"  open-domain cells: {v['emptyingInventory']['cellsOpenDomain']}",
                  f"  checks: {v['tally']['checks']}/{v['tally']['checksTotal']}",
                  f"  Ω cells: {v['emptyingInventory']['cellsNotRepresentable']}",
                  ""]
    lines += [f"total checks passed: {sum(v['tally']['checks'] for v in receipt['readings'].values())} / "
               f"{sum(v['tally']['checksTotal'] for v in receipt['readings'].values())}",
              f"receipt digest: {receipt['digest'][:24]}…",
              "",
              "Ω inventory (published, never guessed):"]
    for r, v in receipt["readings"].items():
        lines.append(f"  {r}:")
        for p in v["emptyingInventory"]["openPoints"]:
            lines.append(f"    · {p}")
    return "\n".join(lines)


# ==========================================================================
# Command line
# ==========================================================================
def _main_exhaustive(write: bool, compare: bool) -> int:
    receipt = build_both()
    if compare:
        if not RECEIPT.is_file():
            raise SystemExit(f"no saved receipt to compare with: run --exhaustive --write first ({RECEIPT})")
        r = check_exhaustive(store.load_json(RECEIPT))
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    print(report_exhaustive(receipt))
    if write:
        RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=1), "utf-8")
        print(f"receipt written: {RECEIPT}")
    return 0 if all(all(v["checks"].values()) for v in receipt["readings"].values()) else 1


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Run the al-Fātiḥa model end to end.")
    ap.add_argument("--reading", default="asim.hafs")
    ap.add_argument("--math", action="store_true", help="symbols only")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--cosmic", action="store_true", help="school fibres and extension sets")
    ap.add_argument("--exhaustive", action="store_true", help="every cell, for both declared readings")
    ap.add_argument("--write", action="store_true", help="with --exhaustive: save the receipt")
    ap.add_argument("--check", action="store_true", help="with --exhaustive: compare with the saved receipt")
    a = ap.parse_args(argv)
    if a.exhaustive:
        return _main_exhaustive(a.write, a.check)
    if a.cosmic:
        c = cosmic(a.reading)
        c = {**c, "verify_cosmic": verify_cosmic(c)}
        print(json.dumps(c, ensure_ascii=False, indent=1) if a.json else report_cosmic(c))
        return 0 if all(c["verify_cosmic"].values()) else 1
    m = build(a.reading)
    checks = verify(m)
    print(math_only(m) if a.math else json.dumps({**m, "checks": checks, "open": open_points(m)}, ensure_ascii=False, indent=1)
          if a.json else report(m, checks))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
