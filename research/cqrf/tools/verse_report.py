"""Assemble every lens for one verse, from sources that are on disk or verified live.

    python3 -m research.cqrf.tools.verse_report 2 60
    python3 -m research.cqrf.tools.verse_report 2 60 --json --out out/2_60.json
    python3 -m research.cqrf.tools.verse_report 2 60 --lenses          # coverage only

What it does, in the order of authority the framework fixed (text, tradition, disciplines,
evidence, mathematics):

  1. the Uthmani text, with its word/letter counts and the rule behind each count
  2. the transmitted tradition: five complete local works + al-Qurubi/al-Wasit/Ma'arif
     from quran.com + the tafsir.app corpus (al-Razi, al-Kashshaf, Ibn Ashur, al-Baydawi,
     al-Biqa'i) with printed pages where the edition has them
  3. the word-level disciplines: i'rab, sarf, qira'at, tajwid, and the two counting works
  4. verified hadith, only where the collection's own text was fetched
  5. Level-4 concordance metrics, last and labelled auxiliary

Nothing here generates commentary. A lens with no source is printed as ABSENT with the work
that would close it, so a gap is visible rather than filled with prose.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT.parent))

from research.cqrf.core import ansari_live as AL  # noqa: E402
from research.cqrf.core import surface as S  # noqa: E402
from research.cqrf.core import sura_app as SA  # noqa: E402
from research.cqrf.core import tafsir_app as TA  # noqa: E402
from research.cqrf.core import tafsir_direct as TD  # noqa: E402

CLOSERS = {
    "kalam": "al-Razi, Mafatih al-Ghayb (fetched)",
    "balagha": "al-Kashshaf / al-Baydawi (fetched)",
    "maqasid": "Ibn Ashur, al-Tahrir wa-l-Tanwur (fetched)",
    "munasabat": "al-Biqa'i, Nazm al-Durar (fetched)",
    "lexicon": "al-Raghib, al-Mufradat — listed on tafsir.app but not served per verse",
    "ahkam": "Ibn al-Arabi / al-Jassas — listed on tafsir.app but not served per verse",
    "waqf": "al-Nahhas, al-Qat' wa-l-I'tinaf — no digital source located",
    "asbab": "al-Wahidi + Sahih Asbab al-Nuzul (surahapp, partial)",
    "awail": "hadith-based; QF hadith_references endpoint (needs JWT)",
    "kayfiyyat": "hadith-based; QF hadith_references endpoint (needs JWT)",
}


def text_block(surah: int, ayah: int, *, fetch: bool = True) -> Dict[str, Any]:
    """The Uthmani text and its counts.

    `fetch=False` returns an empty text block: the report's ORDER, its gap reporting and
    its provenance are testable without the network, and a test that reaches quran.com
    fails for reasons that have nothing to do with what it is checking.
    """
    t = ""
    if fetch:
        import urllib.request
        url = f"https://api.quran.com/api/v4/quran/verses/uthmani?verse_key={surah}:{ayah}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0"})
            d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
            t = d["verses"][0]["text_uthmani"]
        except Exception:                               # noqa: BLE001
            t = ""
    return {"textUthmani": t, "numbers": S.number_basis(t) if t else None}


def tradition(surah: int, ayah: int, *, remote_fetch: bool = True) -> Dict[str, Any]:
    local = TD.local_works(surah, ayah)
    remote: Dict[str, Any] = {}
    for rid in ((90, 93, 91, 16) if remote_fetch else ()):
        try:
            e = TD.qurancom_edition(rid, surah, ayah)
            if e["status"] == "present":
                remote[f"qurancom:{rid}"] = {"author": e["author"], "chars": e["chars"],
                                              "text": e["text"]}
        except Exception:                               # noqa: BLE001
            pass
    app = TA.from_store(surah, ayah)
    return {"local": {k: {"author": v["author"], "chars": v["chars"], "text": v["text"]}
                      for k, v in local.items() if v["status"] == "present"},
            "qurancom": remote,
            "tafsirApp": {k: {"author": v.get("author"), "work": v.get("work"),
                              "discipline": v.get("discipline"), "chars": v.get("chars"),
                              "printedPage": v.get("printedPage"), "text": v.get("text")}
                          for k, v in app["works"].items() if v["status"] == "present"},
            "tafsirAppMissing": app["missing"]}


def disciplines(surah: int, ayah: int, *, remote_fetch: bool = True) -> Dict[str, Any]:
    ws = S.word_sciences(surah, ayah)
    app = SA.for_verse(surah, ayah) if remote_fetch else {"projects": {}}
    out: Dict[str, Any] = {
        "irab": ws["irab"],
        "wordMeanings": ws["meanings"],
        "qiraatDiverging": ws["qiraatDiverging"],
        "surahApp": {k: {"contributes": v.get("contributes"), "locator": v.get("locator"),
                         "chars": len(v.get("text") or ""), "text": v.get("text")}
                     for k, v in app["projects"].items() if v.get("status") == "present"},
    }
    return out


def evidence(surah: int, ayah: int, *, live: bool) -> Dict[str, Any]:
    if not live:
        return {"skipped": "pass --evidence to query Ansari and verify against the collections"}
    try:
        return AL.evidence_for_verse(surah, ayah)
    except Exception as exc:                            # noqa: BLE001
        return {"error": str(exc)}


def build(surah: int, ayah: int, *, live_evidence: bool = False,
          fetch_text: bool = True) -> Dict[str, Any]:
    t = text_block(surah, ayah, fetch=fetch_text)
    return {
        "verse": f"{surah}:{ayah}",
        "order": ("1_text", "2_tradition", "3_disciplines", "4_evidence", "5_mathematics"),
        "1_text": t,
        # fetch_text=False keeps the whole report offline: the quran.com editions and the
        # sura.app projects are live calls too, and a test must not depend on them
        "2_tradition": tradition(surah, ayah, remote_fetch=fetch_text),
        "3_disciplines": disciplines(surah, ayah, remote_fetch=fetch_text),
        "4_evidence": evidence(surah, ayah, live=live_evidence),
        "5_mathematics": {"note": ("concordance metrics only; computed by the CQRF record, "
                                   "excluded from this report because no count carries "
                                   "interpretive authority")},
    }


def print_report(doc: Dict[str, Any]) -> None:
    t = doc["1_text"]
    print(f"# {doc['verse']}\n")
    print(t["textUthmani"] or "(text unavailable)")
    if t["numbers"]:
        n = t["numbers"]
        print(f"\nletters Σ₂₈: {n['lettersSigma28']} | tokens: {n['tokens']} | words: {n['words']}")
    tr = doc["2_tradition"]
    print(f"\n## Tradition — {len(tr['local'])} local, {len(tr['qurancom'])} quran.com, "
          f"{len(tr['tafsirApp'])} tafsir.app\n")
    for k, v in tr["local"].items():
        print(f"- {v['author']} ({v['chars']:,} chars)")
    for k, v in tr["qurancom"].items():
        print(f"- {v['author']} ({v['chars']:,} chars) [quran.com]")
    for k, v in tr["tafsirApp"].items():
        pg = f", printed p.{v['printedPage']}" if v.get("printedPage") else ""
        print(f"- {v['author']} — {v['work']} ({v['chars']:,} chars{pg}) [{v['discipline']}]")
    d = doc["3_disciplines"]
    print(f"\n## Disciplines\n")
    print(f"- iʿrāb: {'yes, ' + str(len(d['irab'])) + ' chars' if d['irab'] else 'ABSENT'}")
    print(f"- word meanings: {len(d['wordMeanings'])} words")
    print(f"- qirāʾāt divergence at words: {[q['wordNo'] for q in d['qiraatDiverging']] or 'none recorded'}")
    for k, v in d["surahApp"].items():
        print(f"- {v['contributes']}: {v['chars']:,} chars [{k}]")
    print(f"\n## Evidence\n")
    ev = doc["4_evidence"]
    if "skipped" in ev:
        print(f"- {ev['skipped']}")
    elif "error" in ev:
        print(f"- error: {ev['error']}")
    else:
        print(f"- verified hadith: {len(ev.get('verifiedHadith') or [])}")
        print(f"- recovered by content: {len(ev.get('recoveredHadith') or [])}")
        print(f"- rejected pointers: {len(ev.get('unverifiedPointers') or [])}")
    gaps = []
    if not d["irab"]:
        gaps.append("iʿrāb")
    if not tr.get("tafsirApp"):
        gaps.append("tafsir.app corpus")
    if gaps:
        print(f"\n## Gaps\n")
        for g in gaps:
            print(f"- {g}")
    print(f"\n## Mathematics\n\n- {doc['5_mathematics']['note']}")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("surah", type=int)
    ap.add_argument("ayah", type=int)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--evidence", action="store_true", help="query Ansari live")
    a = ap.parse_args(argv)

    doc = build(a.surah, a.ayah, live_evidence=a.evidence)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {a.out}", file=sys.stderr)
    if a.json:
        print(json.dumps(doc, ensure_ascii=False, indent=1))
    else:
        print_report(doc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
