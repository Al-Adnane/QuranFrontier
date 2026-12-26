"""The al-Fātiḥa model, end to end: text -> 31 layers -> formulas, sound and links -> checks.

    python -m research.cqrf.ml.fatiha_model [--reading nafi.warsh] [--math | --json]

Exits 1 if any check fails. The formulas are translated by hand from the text and its sources.
"""
from __future__ import annotations

import argparse
import json
from functools import lru_cache
from itertools import combinations
from typing import Any, Dict, List, Optional, Tuple

from research.cqrf.qmath import layers as qlayers
from research.cqrf.qmath import model as qmodel
from research.cqrf.qmath import store
from research.cqrf.qmath.dispute import Attack, Graph
from research.cqrf.qmath.formula import show, symbols
from research.cqrf.qmath.kernel import Prover, theory
from research.cqrf.qmath.errors import SpecViolation
from research.cqrf.qmath.records import Status
from research.cqrf.qmath.text import expand, normalize_sigma28

from . import fatiha_math, fatiha_protocol
from .fatiha_sound import DOT, syllables, weight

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
SOURCES = fatiha_math.SOURCES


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
    sig, out, ths = fatiha_math.signature(), [], json.loads(premises)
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
    maths = {r["verseKey"]: fatiha_math.translate(r["verseKey"], reading) for r in recs}

    sig = fatiha_math.signature()
    terms = {v: set().union(*(symbols(l["tree"], sig) for l in m["lines"])) for v, m in maths.items()}
    everywhere = set.intersection(*terms.values())
    raw = fatiha_math._raw()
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
            "protocol": fatiha_protocol.build(reading, COMMENTATORS, verses),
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
    if verse_key not in fatiha_math.VERSES:
        raise SpecViolation(f"not a verse of al-Fātiḥa: {verse_key!r}")
    return next(v for v in json.loads(_built(reading))["verses"] if v["verseKey"] == verse_key)


def _proofs_hold(m: Dict[str, Any]) -> bool:
    lines = {v["verseKey"]: v["math"]["lines"] for v in m["verses"]}
    return _rechecked(json.dumps({s: _premises(lines, m["reading"], s) for s in COMMENTATORS}),
                      json.dumps(m["conclusions"]))


@lru_cache(maxsize=None)
def _rechecked(premises: str, conclusions: str) -> bool:
    """Prove each conclusion again from only the premises it names, and check none is spare."""
    ths, p = json.loads(premises), Prover(fatiha_math.signature())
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
    p = Prover(fatiha_math.signature())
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
        and all(fatiha_protocol.grounded(SAADI, q) for q in CELLS.values()),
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
        **fatiha_protocol.verify(m["protocol"]),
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
    p, claims = Prover(fatiha_math.signature()), qmodel.load(1, qmodel.signature()).claims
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
    out += [f"{who} is against the protocol's {k}: {passage}" for k, (who, passage, _) in fatiha_protocol.AGAINST.items()]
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
    out += fatiha_protocol.report(m["protocol"], COMMENTATORS)
    out += [""] + [f"  {'pass' if ok else 'FAIL'}  {CHECK_BASIS.get(n, 'computed'):8}  {n}" for n, ok in checks.items()]
    left = open_points(m)
    out += ["", f"{sum(checks.values())} of {len(checks)} checks pass. {len(left)} points open:"]
    out += [f"  open  {x}" for x in left]
    return "\n".join(out)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Run the al-Fātiḥa model end to end.")
    ap.add_argument("--reading", default="asim.hafs")
    ap.add_argument("--math", action="store_true", help="symbols only")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    m = build(a.reading)
    checks = verify(m)
    print(math_only(m) if a.math else json.dumps({**m, "checks": checks, "open": open_points(m)}, ensure_ascii=False, indent=1)
          if a.json else report(m, checks))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
