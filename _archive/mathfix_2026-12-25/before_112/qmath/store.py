"""Passages, quotations and record audit."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

from .errors import SpecViolation, StoreMissing

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RECORDS = HERE.parent / "data"


def load_json(path: Path) -> Any:
    if not path.is_file():
        raise StoreMissing(str(path))
    return json.loads(path.read_text(encoding="utf-8"))


def fold(text: str) -> str:
    """Drop markup, vowel marks, punctuation and spacing differences. Letters are untouched."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = "".join(c for c in unicodedata.normalize("NFC", text)
                   if unicodedata.category(c) not in ("Mn", "Cf") and c != "ـ")
    return " ".join(re.sub(r"[^\w]+", " ", text).split())


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@lru_cache(maxsize=1)
def passages() -> Dict[str, Dict[str, Any]]:
    out = load_json(DATA / "passages.json")
    for pid, p in out.items():
        if sha(p["text"]) != p["sha256"]:
            raise SpecViolation(f"passage {pid} was altered")
    return out


def verify_quotation(passage_id: str, quotation: str) -> None:
    """Raise unless every part of the quotation occurs in the passage, in order.
    Parts are separated by an ellipsis."""
    ps = passages()
    if passage_id not in ps:
        raise StoreMissing(f"passage {passage_id}")
    hay, at = f" {fold(ps[passage_id]['text'])} ", 0
    for part in quotation.split("…"):
        needle = f" {fold(part)} "
        if not needle.strip():
            raise SpecViolation("empty quotation")
        i = hay.find(needle, at)
        if i < 0:
            raise SpecViolation(f"quotation not found in {passage_id}: {part.strip()}")
        at = i + len(needle) - 1


def sura_records(sura: int) -> List[Dict[str, Any]]:
    hits = sorted(RECORDS.glob(f"surah_{sura:03d}_*_cqrf.json"))
    if not hits:
        raise StoreMissing(f"verse records for sura {sura}")
    return load_json(hits[0])["records"]


def naskh_records(sura: int) -> List[Dict[str, Any]]:
    """The graded naskh records filed under this sura. Contradicted ones are never evidence."""
    try:
        from research.cqrf.core import naskh_audit
        graded = naskh_audit.audit()["graded"]
    except FileNotFoundError as e:
        raise StoreMissing(str(e)) from e
    return [g for g in graded if str(g["mansukh"]).split(":")[0] == str(sura)]
