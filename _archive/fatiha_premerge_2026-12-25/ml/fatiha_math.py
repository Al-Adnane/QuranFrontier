"""al-Fātiḥa in mathematics: each verse as formulas, each formula tied to its words.

These renderings are written by hand from the wording of the verse, not learned: no
verse-to-formula training data exists. The commentary
formulas come from `qmath/data/sura_001.json`, where each carries its quotation.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from research.cqrf.qmath import store
from research.cqrf.qmath.formula import Signature, check, show
from research.cqrf.qmath.text import expand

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
