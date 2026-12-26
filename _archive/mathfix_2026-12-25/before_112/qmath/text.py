"""T_r: the letters of a sura in each reading, with word spans and alignment."""
from __future__ import annotations

from typing import Any, Dict, FrozenSet, List, Mapping, Sequence, Tuple

from research.cqrf.core.normalizer import normalize_sigma28

from .errors import SpecViolation

#: The ten readers, two transmitters each.
READINGS: Tuple[str, ...] = (
    "nafi.qalun", "nafi.warsh", "ibnkathir.bazzi", "ibnkathir.qunbul",
    "abuamr.duri", "abuamr.susi", "ibnamir.hisham", "ibnamir.ibndhakwan",
    "asim.shuba", "asim.hafs", "hamza.khalaf", "hamza.khallad",
    "kisai.abualharith", "kisai.duri", "abujafar.ibnwardan", "abujafar.ibnjammaz",
    "yaqub.ruways", "yaqub.rawh", "khalaf.ishaq", "khalaf.idris",
)
Span = Tuple[int, int]


def expand(spec: Sequence[str] | str, groups: Mapping[str, Sequence[str]]) -> FrozenSet[str]:
    if spec == "all":
        return frozenset(READINGS)
    out: set = set()
    for s in ([spec] if isinstance(spec, str) else spec):
        if s.startswith("!"):
            out |= set(READINGS) - set(expand(s[1:], groups))
        elif s in groups:
            out |= set(expand(groups[s], {}))
        elif s in READINGS:
            out.add(s)
        else:
            raise SpecViolation(f"unknown reading or group {s!r}")
    return frozenset(out)


class SuraText:
    def __init__(self, records: Sequence[Mapping[str, Any]], variants: Sequence[Mapping[str, Any]],
                 groups: Mapping[str, Sequence[str]]):
        self.base: Dict[str, str] = {}
        self.order: List[str] = []
        self.expected: Dict[str, int] = {}
        for r in records:
            toks = [normalize_sigma28(t) for t in r["level1_textualFoundation"]["textUthmani"].split()]
            for i, w in enumerate([t for t in toks if t], 1):
                k = f"{r['verseKey']}#{i}"
                self.base[k] = w
                self.order.append(k)
            self.expected[r["verseKey"]] = r["level4_auxiliaryMetrics"]["letterCount_sigma28"]
        self.subs: Dict[str, Dict[str, str]] = {}
        for v in variants:
            if v["word"] not in self.base:
                raise SpecViolation(f"variant at unknown word {v['word']}")
            for r in expand(v["readings"], groups):
                self.subs.setdefault(r, {})[v["word"]] = normalize_sigma28(v["form"])

    def words(self, r: str) -> List[Tuple[str, str]]:
        if r not in READINGS:
            raise SpecViolation(f"unknown reading {r!r}")
        s = self.subs.get(r, {})
        return [(k, s.get(k, self.base[k])) for k in self.order]

    def letters(self, r: str) -> str:
        return "".join(w for _, w in self.words(r))

    def span(self, r: str, locus: str) -> Span:
        """``1:4``, ``1:4#1`` or ``1:4#1-3`` as a half-open letter span of T_r."""
        verse, _, ws = locus.partition("#")
        lo, _, hi = ws.partition("-")
        start = end = None
        at = 0
        for k, w in self.words(r):
            v, n = k.split("#")
            inside = v == verse and (not ws or int(lo) <= int(n) <= int(hi or lo))
            if inside:
                start = at if start is None else start
                end = at + len(w)
            at += len(w)
        if start is None or end is None:
            raise SpecViolation(f"no such locus {locus}")
        return start, end

    def align(self, r: str, s: str, span: Span) -> Span:
        """Carry a word-bounded span from T_r to T_s."""
        i = j = 0
        cut: Dict[int, int] = {0: 0}
        for (_, a), (_, b) in zip(self.words(r), self.words(s)):
            i, j = i + len(a), j + len(b)
            cut[i] = j
        if span[0] not in cut or span[1] not in cut:
            raise SpecViolation(f"span {span} does not fall on word boundaries")
        return cut[span[0]], cut[span[1]]
