"""Λ: the 57 layers of `core/discipline_map.TAXONOMY`, typed, frozen and hashed."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Tuple

from research.cqrf.core.discipline_map import NOT_REPRESENTABLE, TAXONOMY

from .errors import SpecViolation
from .records import Cell, Status

PROPOSITIONAL, STRUCTURAL, BASE, NR = "propositional", "structural", "base", "not representable"

#: Layers whose data describes form and asserts nothing about meaning.
_STRUCTURAL = {
    "Tajwīd", "Waqf wa al-Ibtidāʾ", "Imālah, Tashīl, Naql", "Rasm al-Muṣḥaf",
    "Ḍabṭ wa al-Shakl", "ʿIlm al-Fawāṣil", "Takhzīb: Juzʾ, Ḥizb, Rubʿ, Rukūʿ",
    "Ishtiqāq wa Ṣarf", "Naḥw wa Iʿrāb", "Naẓm al-Durar / Ring Composition",
}
_BASE = {"Aḥruf Sabʿah wa Qirāʾāt"}


@dataclass(frozen=True)
class Layer:
    id: str
    name: str
    group: int
    kind: str
    key: Optional[str]


def _build() -> Tuple[Layer, ...]:
    names = {r["name"] for r in TAXONOMY}
    unknown = (_STRUCTURAL | _BASE) - names
    if unknown:
        raise SpecViolation(f"layer names not in the taxonomy: {sorted(unknown)}")
    out = []
    for i, r in enumerate(TAXONOMY, 1):
        kind = (NR if r["bucket"] == NOT_REPRESENTABLE else BASE if r["name"] in _BASE
                else STRUCTURAL if r["name"] in _STRUCTURAL else PROPOSITIONAL)
        out.append(Layer(f"L{i}", r["name"], r["layer"], kind, r.get("key")))
    return tuple(out)


LAYERS: Tuple[Layer, ...] = _build()
BY_ID: Dict[str, Layer] = {l.id: l for l in LAYERS}
BY_NAME: Dict[str, Layer] = {l.name: l for l in LAYERS}
DIGEST = hashlib.sha256(json.dumps(
    [[l.id, l.name, l.group, l.kind] for l in LAYERS], ensure_ascii=False).encode()).hexdigest()


def _nonempty(o: Any) -> bool:
    if isinstance(o, Mapping):
        return any(str(v).strip() not in ("", "-") for v in o.values())
    return bool(o)


_DIACRITIC = re.compile(
    "[\u064b-\u0652\u0670\u06d6-\u06dc\u06df-\u06e8\u06ea-\u06ed]")


#: one discipline id ("balagha") spans three layers, so each needs its own terms
_BY_TERMS = {"ʿIlm al-Maʿānī": "maani", "ʿIlm al-Bayān": "bayan", "ʿIlm al-Badīʿ": "badi"}


def _direct(rec: Mapping[str, Any]) -> Dict[str, Tuple[bool, str]]:
    """Layers whose evidence sits in its own field: name -> (present, where)."""
    ws, ly = rec.get("wordSciences") or {}, rec.get("layers") or {}
    faw = ly.get("fawasil") or {}
    text = ((rec.get("level1_textualFoundation") or {}).get("textUthmani") or "")
    div = ly.get("divisions") or {}
    return {
        **{name: (True, why) for name, why in (ly.get("sourced") or {}).items()},
        "Ishtiqāq wa Ṣarf": (_nonempty(ws.get("sarf")), "wordSciences.sarf"),
        "Rasm al-Muṣḥaf": (_nonempty(ws.get("rasm")), "wordSciences.rasm"),
        "ʿIlm al-Fawāṣil": (bool(faw.get("letter")), "layers.fawasil"),
        "Ḍabṭ wa al-Shakl": (bool(_DIACRITIC.search(text)),
                             "level1_textualFoundation.textUthmani"),
        "Takhzīb: Juzʾ, Ḥizb, Rubʿ, Rukūʿ": (bool(div.get("juz")), "layers.divisions"),
        **{name: (field in (ly.get("balaghaTerms") or {}), "layers.balaghaTerms")
           for name, field in _BY_TERMS.items()},
        "Imālah, Tashīl, Naql": (bool(ly.get("qiraatFeatures")), "layers.qiraatFeatures"),
        "Waqf wa al-Ibtidāʾ": (bool(ly.get("waqfPositions") or ly.get("waqfMarks")
                                    or ly.get("waqfTiers")), "layers.waqf"),
        "Tawjīh al-Qirāʾāt": (
            (True, "layers.tawjih") if (ly.get("tawjih") or {}).get("notes") else
            (True, ly["sourced"]["Tawjīh al-Qirāʾāt"]) if "Tawjīh al-Qirāʾāt" in (ly.get("sourced") or {})
            else (False, "layers.tawjih")),
    }


def cells(verse: str, rec: Optional[Mapping[str, Any]],
          claimed: Mapping[str, List[str]]) -> List[Cell]:
    """One cell per layer. ``rec`` is None when the store is missing: that yields
    UNMODELED, never silence. ``claimed`` maps a layer id to the claims attesting it."""
    out: List[Cell] = []
    direct = _direct(rec) if rec else {}
    rc = ((rec or {}).get("level2_classicalScholarship") or {}).get("reception") or {}
    per, src = rc.get("perDiscipline") or {}, rc.get("evidenceFromStores") or {}
    sci = (rec or {}).get("ayahSciences") or {}
    for l in LAYERS:
        yes = Status.STRUCTURAL if l.kind == STRUCTURAL else Status.ATTESTED
        if l.kind == NR:
            c = Cell(verse, l.id, Status.NOT_REPRESENTABLE)
        elif l.kind == BASE:
            c = Cell(verse, l.id, Status.BASE)
        elif claimed.get(l.id):
            c = Cell(verse, l.id, yes, tuple(claimed[l.id]))
        elif direct.get(l.name, (False, ""))[0]:
            c = Cell(verse, l.id, yes, (direct[l.name][1],))
        elif (l.name not in _BY_TERMS and l.key and per.get(l.key) == "covered"
              and src.get(l.key)):
            c = Cell(verse, l.id, yes, (src[l.key],))
        elif l.key == "asbab" and sci.get("asbabPresent") is False and sci.get("attribution"):
            c = Cell(verse, l.id, Status.SOURCE_SILENT, (sci["attribution"],))
        else:
            # Includes "silent" entries that name no searched source: that is not silence.
            c = Cell(verse, l.id, Status.UNMODELED)
        out.append(c)
    return out
