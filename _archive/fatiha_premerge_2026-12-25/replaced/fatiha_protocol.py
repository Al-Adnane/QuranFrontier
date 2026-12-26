"""The ascending protocol, Layers 0 to 4: physics, numbers, logic, existence, al-Fātiḥa.

Source: the "Cosmic Quranic Transmission Protocol" from Ansari web, supplied on 2026-12-24. Its claims form a theory
of their own. Each one is compared with every commentator by the solver, and a quotation is given where one was found.
Numbers are computed here, not typed in, except the two measured constants of Layer 0.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from typing import Any, Dict, List

from research.cqrf.qmath import model as qmodel
from research.cqrf.qmath import store
from research.cqrf.qmath.formula import show
from research.cqrf.qmath.kernel import Prover, theory

from . import fatiha_math

HYDROGEN_HZ, LIGHT, INVERSE_ALPHA = 1420405751, 299792458, 137.035999
VALUES = {"⊤": "proved", "⊥": "refuted", "?": "open", "Ω": "outside proof"}
#: Asserted, given no truth value, and never a premise.
OMEGA = ["iʿjāz", "ghayb", "hidāyah", "barakah"]

_U = [["u", "B"]]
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
    here = store.load_json(fatiha_math.SOURCES)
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
def _built(reading: str, commentators: str) -> str:
    sig = fatiha_math.signature()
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


def build(reading: str, commentators: Dict[str, str], verses: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"source": "Cosmic Quranic Transmission Protocol, Ansari web, 2026-12-24",
            "physics": physics(), "primes": primes(), "values": VALUES, "omega": OMEGA,
            "checksum": {"rhyme": [v["sound"]["coda"] for v in verses],
                         "weights": [v["sound"]["weightPaused"] for v in verses]},
            "transmission": "?", **json.loads(_built(reading, json.dumps(list(commentators))))}


def verify(b: Dict[str, Any]) -> Dict[str, bool]:
    n, ph, p = numbers(), b["physics"], Prover(fatiha_math.signature())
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


def report(b: Dict[str, Any], names: Dict[str, str]) -> List[str]:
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
