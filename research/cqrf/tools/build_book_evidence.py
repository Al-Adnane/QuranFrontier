"""Which verses each named book takes up, per layer, with volume and page.

Writes ``data/book_evidence_snapshot.json`` from the books under ``research/data/turath/``.
The snapshot holds verse keys, locators and the quoted Qurʾānic words; none of the
editions' prose.

What an entry means: the book quotes the verse (or, for al-Ḥujja, heads a section with
it) in the part that treats the layer's subject. It does not mean the verse *has* the
property. A quotation that fits several verses puts all of them under ``ambiguous``:
they are neither attested nor silent. So are verses quoted as parallels under another sūrah.

``python3.14 -m research.cqrf.tools.build_book_evidence``
"""
from __future__ import annotations

import collections
import hashlib
import json
import re

from research.cqrf.tools import match_books as M

OUT = M.CQRF / "data" / "book_evidence_snapshot.json"

_SEGMENT = re.compile(r"\.{2,}|…|\*|\(\s*[٠-٩\d]{1,3}\s*\)|۝")
_BRACED = M._QUOTE
_PLAIN = re.compile(r'"\s*([^"]{8,600}?)\s*"')
_SAID = re.compile(r"قَ?وْ?لُ?هُ?\s*تَ?عَ?الَ?ى?\s*[:：]\s*([^\n.]{8,160})")
_HUJJA = re.compile(r"^\[?\s*(?P<name>[^:\[\]]+?)\s*:\s*(?P<n>[٠-٩][٠-٩ ،,و/–—-]*)")
_RANGE = re.compile(r"([٠-٩]+)(?:\s*[-–—]\s*([٠-٩]+))?")
_SURA_HEAD = re.compile(r"(?:سورة|السورة التي (?:تذكر|يذكر) فيها)\s+(?P<name>[ء-ي]+(?:\s+[ء-ي]+)?)")
#: books arranged by sūrah: a verse of another sūrah quoted in a section is a parallel
BY_SURA = {704, 1477, 18007, 23600}
#: books whose treatment of the subject ends before the last page
ENDS = {8671: "الموضوعات وكتب التفسير"}

#: book id → (layer, short name, how the text quotes, heading the body starts at)
BOOKS = {
    704: (8, "Ibn Jinnī, al-Muḥtasab", _BRACED, "سورة فاتحة"),
    6334: (21, "Ibn al-Jawzī, Nuzhat al-Aʿyun al-Nawāẓir", _BRACED, "كتاب الألف"),
    1477: (27, "Ibn al-Qayyim, al-Jāmiʿ fī Amthāl al-Qurʾān (comp. al-Kurdī)", _BRACED, "سورة"),
    18337: (28, "Ibn al-Qayyim, al-Tibyān fī Aymān al-Qurʾān", _BRACED, "مقدمة المؤلف"),
    18007: (33, "al-Shinqīṭī, Dafʿ Īhām al-Iḍṭirāb", _SAID, "سورة"),
    8671: (35, "Abū Shahba, al-Isrāʾīliyyāt wa al-Mawḍūʿāt", _BRACED, "الإسرائيليات في القرآن"),
    23600: (38, "Tafsīr al-Tustarī", _BRACED, "سورة فاتحة"),
    13073: (41, "al-Naḥḥās, al-Nāsikh wa al-Mansūkh", _BRACED, "باب"),
    932: (48, "Ibn Kathīr, Qiṣaṣ al-Anbiyāʾ", _PLAIN, None),
}
#: books with long digressions: only the parts whose main heading names the subject count
SUBJECT = {18337: ("قسم", "مقدمة المؤلف")}
#: al-Itqān: a chapter stops here when a later part of it treats another subject
ITQAN_STOPS = {1: "في الأحرف السبعة"}
#: al-Itqān: each layer reads only its own chapters (matched on the heading's words)
ITQAN = 11728
ITQAN_CHAPTERS = {1: ("في كيفية إنزاله",), 4: ("أول ما نزل", "آخر ما نزل"),
                  5: ("الحضري والسفري", "النهاري والليلي"), 6: ("في جمعه وترتيبه",),
                  18: ("بغير لغة العرب",), 42: ("المحكم والمتشابه",)}
HUJJA = 35101
NAMES = {HUJJA: "al-Fārisī, al-Ḥujja li-l-Qurrāʾ al-Sabʿa", ITQAN: "al-Suyūṭī, al-Itqān"}


def _load(book_id: int):
    ix = json.loads((M.BOOKS / f"{book_id}.index.json").read_text(encoding="utf-8"))["indexes"]
    return list(M.pages(book_id)), ix["headings"]


def _plain(title: str) -> str:
    return re.sub("[\u064b-\u065f\u0670]", "", title)


class Collector:
    def __init__(self) -> None:
        self.verses: dict = collections.defaultdict(dict)
        self.ambiguous: dict = collections.defaultdict(set)
        self.stats: dict = collections.defaultdict(collections.Counter)

    def attest(self, vk: str, layer: int, book: int, page: dict, quote: str) -> None:
        self.verses[vk].setdefault((layer, book), {
            "layer": layer, "book": book, "vol": page.get("vol"), "page": page.get("page"),
            "quote": quote[:80]})

    def quote(self, text: str, layer: int, book: int, page: dict, ref=None,
              section=None) -> None:
        """Attest a segment that fits one place, or the place the printed reference names.

        The sūrah section a quotation sits in is not used to choose: books quote other
        sūrahs inside a section.
        """
        for seg in _SEGMENT.split(text):
            if len(M.skeleton(seg)) < M.MIN_LETTERS:
                continue
            places = M.find(seg)
            if len(places) > 1 and ref:
                places = [p for p in places if ref in p] or places
            if section and places and not any(int(v.split(":")[0]) in section
                                             for p in places for v in p):
                self.stats[book]["parallel"] += 1
                for p in places:
                    for vk in p:
                        self.ambiguous[vk].add(layer)
            elif len(places) == 1:
                for vk in places[0]:
                    self.attest(vk, layer, book, page, seg.strip())
                self.stats[book]["matched"] += 1
            elif places:
                for p in places:
                    for vk in p:
                        self.ambiguous[vk].add(layer)
                self.stats[book]["ambiguous"] += 1
            else:
                self.stats[book]["unmatched"] += 1


def _reference(text: str, end: int):
    """The verse the editor names right after a quotation, if any."""
    r = M._REF.match(text, end)
    s = r and M.sura_of(r.group("name"))
    return f"{s}:{int(r.group('n'))}" if s else None


def _takes_up(vk: str, text: str) -> bool:
    """Whether some run of the verse's letters is in the text (guards a misprinted number)."""
    s, a = (int(x) for x in vk.split(":"))
    body, starts = M._index()
    for j, (off, n) in enumerate(starts.get(s, [])):
        if n == a:
            end = starts[s][j + 1][0] if j + 1 < len(starts[s]) else len(body[s])
            verse, seen = body[s][off:end], M.skeleton(text)
            width = min(M.MIN_LETTERS, len(verse))
            return any(verse[i:i + width] in seen for i in range(len(verse) - width + 1))
    return False


#: other names the editions use for a sūrah in their headings
_OTHER_NAMES = {"عسق": 42, "المنافقين": 63, "كورت": 81, "انشقت": 84, "اقرأ": 96, "الحافرة": 79,
                "المطففون": 83, "التطفيف": 83, "الانشراح": 94, "الدين": 107, "قد أفلح": 23,
                "القتال": 47, "سأل سائل": 70}


def _sections(heads) -> dict:
    """page number → the sūrahs whose section is open anywhere on that page."""
    starts: dict = collections.defaultdict(list)
    for h in heads:
        m = _SURA_HEAD.search(_plain(h["title"]))
        name = m.group("name") if m else ""
        s = m and (M.sura_of(name) or _OTHER_NAMES.get(name) or M.sura_of(name.split()[0])
                   or _OTHER_NAMES.get(name.split()[0]))
        if s:
            starts[h["page"]].append(s)
    out, open_ = {}, None
    for n in range(1, max(starts, default=0) + 2000):
        here = set(starts.get(n, ()))
        out[n] = here | ({open_} if open_ else set())
        if starts.get(n):
            open_ = starts[n][-1]
    return out


def collect() -> Collector:
    c = Collector()
    for bid, (layer, _, pattern, start) in BOOKS.items():
        pages, heads = _load(bid)
        first = next((h["page"] for h in heads
                      if start and _plain(h["title"]).startswith(start)), 1)
        last = next((h["page"] for h in heads
                     if bid in ENDS and _plain(h["title"]).startswith(ENDS[bid])), len(pages) + 1)
        sections = _sections(heads) if bid in BY_SURA else {}
        main_heads = [(h["page"], _plain(h["title"])) for h in heads if h.get("level") == 1]
        for n, (page, text) in enumerate(pages, 1):
            if n < first or n >= last:
                continue
            if bid in SUBJECT:
                opened = [t for p, t in main_heads if p <= n]
                if not (opened and any(w in opened[-1] for w in SUBJECT[bid])):
                    continue
            for m in pattern.finditer(text):
                c.quote(m.group(1), layer, bid, page, _reference(text, m.end()),
                        sections.get(n))

    pages, heads = _load(HUJJA)
    for h in heads:
        m = _HUJJA.match(_plain(h["title"]).strip())
        s = m and M.sura_of(m.group("name"))
        if not s:
            if m:
                c.stats[HUJJA]["unmatched"] += 1
            continue
        here = "\n".join(t for _, t in pages[h["page"] - 1:h["page"] + 2])
        numbers: set = set()
        for x, y in _RANGE.findall(m.group("n")):
            lo, hi = sorted((int(x), int(y or x)))
            numbers.update(range(lo, hi + 1) if hi - lo <= 20 else (int(x),))
        for n in sorted(numbers):
            if _takes_up(f"{s}:{n}", here):
                c.attest(f"{s}:{n}", 32, HUJJA, pages[h["page"] - 1][0], "")
                c.stats[HUJJA]["matched"] += 1
            else:
                c.stats[HUJJA]["unmatched"] += 1

    pages, heads = _load(ITQAN)
    for layer, wanted in ITQAN_CHAPTERS.items():
        for i, h in enumerate(heads):
            if not any(w in _plain(h["title"]) for w in wanted):
                continue
            end = heads[i + 1]["page"] if i + 1 < len(heads) else len(pages)
            for page, text in pages[h["page"] - 1:end - 1]:
                stop = ITQAN_STOPS.get(layer)
                cut = _plain(text).find(_plain(stop)) if stop else -1
                if cut >= 0:
                    text = _plain(text)[:cut]
                for m in _BRACED.finditer(text):
                    c.quote(m.group(1), layer, ITQAN, page, _reference(text, m.end()))
                if cut >= 0:
                    break
    return c


def main() -> None:
    c = collect()
    ids = list(BOOKS) + [HUJJA, ITQAN]
    books = {str(b): {
        "name": NAMES.get(b) or BOOKS[b][1],
        "sha256": hashlib.sha256((M.BOOKS / f"{b}.json").read_bytes()).hexdigest(),
        "source": f"https://files.turath.io/books-v3/{b}.json",
        **c.stats[b]} for b in ids}
    verses = {vk: sorted(e.values(), key=lambda x: x["layer"]) for vk, e in c.verses.items()}
    ambiguous = {vk: sorted(layers) for vk, layers in c.ambiguous.items()}
    key = lambda kv: tuple(int(x) for x in kv[0].split(":"))
    OUT.write_text(json.dumps({"books": books, "verses": dict(sorted(verses.items(), key=key)),
                               "ambiguous": dict(sorted(ambiguous.items(), key=key))},
                              ensure_ascii=False, indent=0), encoding="utf-8")
    per = collections.Counter(x["layer"] for v in verses.values() for x in v)
    for b, v in books.items():
        print(b, v["name"][:40], {k: v[k] for k in ("matched", "ambiguous", "unmatched", "parallel") if k in v})
    print("verses per layer:", dict(sorted(per.items())))


if __name__ == "__main__":
    main()
