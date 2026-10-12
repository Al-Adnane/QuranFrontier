"""In-memory corpus + inverted-index concordance (Level 4 assistive index)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Union

from .models import CQRFVerseRecord
from .normalizer import normalize_sigma28, tokenize


class CQRFCorpus:
    """Ordered, de-duplicated collection of records."""

    def __init__(self) -> None:
        self._r: Dict[str, CQRFVerseRecord] = {}

    def add(self, record: CQRFVerseRecord) -> None:
        if record.verse_key in self._r:
            raise ValueError(f"verse {record.verse_key} already present")
        self._r[record.verse_key] = record

    def add_many(self, records: Iterable[CQRFVerseRecord]) -> None:
        for r in records:
            self.add(r)

    def get(self, verse_key: str) -> Optional[CQRFVerseRecord]:
        return self._r.get(verse_key)

    def keys(self) -> List[str]:
        return sorted(self._r, key=lambda k: tuple(map(int, k.split(":"))))

    def values(self) -> List[CQRFVerseRecord]:
        return [self._r[k] for k in self.keys()]

    def __len__(self) -> int:
        return len(self._r)

    def to_dict(self) -> Dict:
        return {"cqrfVersion": "1.1.0", "recordCount": len(self),
                "verses": [r.to_dict() for r in self.values()]}

    def to_json(self, path: Optional[Union[str, Path]] = None, *, indent: int = 2) -> str:
        text = json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)
        if path is not None:
            Path(path).write_text(text, encoding="utf-8")
        return text


class ConcordanceEngine:
    """Inverted index over normalized tokens and roots."""

    def __init__(self, corpus: CQRFCorpus) -> None:
        self.corpus = corpus
        self._tok: Dict[str, List[str]] = {}
        self._root: Dict[str, List[str]] = {}
        for rec in corpus.values():
            for t in set(tokenize(rec.text_uthmani)):
                key = normalize_sigma28(t)
                if key:
                    self._tok.setdefault(key, []).append(rec.verse_key)
            for r in set(rec.morphological_roots):
                self._root.setdefault(normalize_sigma28(r), []).append(rec.verse_key)

    def by_token(self, token: str) -> List[str]:
        return sorted(self._tok.get(normalize_sigma28(token), []))

    def by_root(self, root: str) -> List[str]:
        return sorted(self._root.get(normalize_sigma28(root), []))
