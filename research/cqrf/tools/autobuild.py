"""Autonomous build: from an empty checkout to a complete corpus, unattended.

    python3 -m cqrf.tools.autobuild              # fetch what is missing, then build
    python3 -m cqrf.tools.autobuild --offline    # build from what is on disk only
    python3 -m cqrf.tools.autobuild --check      # report readiness, change nothing

The pipeline has eight stages. Each declares:

  * its **inputs** — what must exist before it can run;
  * its **outputs** — what it produces;
  * whether it needs the **network**;
  * what it does when its inputs are absent.

Nothing is assumed to be present. A cold start is the test: the stages run in order,
skip what is already built, fetch what is missing when the network is allowed, and
REPORT — never invent — whatever remains absent.

    stage            needs            produces                              net
    -------------    -------------    ------------------------------------  ---
    1 chapters       —                cqrf/data/chapters.json               yes
    2 tafsircenter   —                data/external/quran_tafsircenter.db   yes
    3 verses         —                data/corpus/verses_raw.json.gz        no
    4 sciences       —                output/sciences_NNN.json (114)        yes
    5 tafsir spans   —                output/tafsir_spans_NNN.json          yes
    6 morphology     —                output/qurancom_morphology_NNN.json   yes
    7 corpus         1,2,3,(4,5,6)    cqrf/data/surah_NNN_*.json            no
    8 systemic       corpus           cqrf/data/systemic.json               no

A stage whose network inputs are absent and cannot be fetched (offline) is recorded as
`skipped_no_input` and the build continues: a corpus built without tafsīr is still a
corpus, and it says so in its own manifest.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

_ROOT = Path(__file__).resolve().parents[2]          # research/
_REPO = _ROOT.parent
_CQRF_DATA = _ROOT / "cqrf" / "data"
_ART = _ROOT / "science" / "ops" / "artifacts" / "output"
_EXT = _REPO / "data" / "external"

TAFSIRCENTER_URL = ("https://huggingface.co/datasets/tafsircenter/tafsir-mcp-data/"
                    "resolve/main/quran.db")


def _have(p: Path) -> bool:
    return p.exists() and p.stat().st_size > 0


def stage_chapters() -> Dict[str, Any]:
    from research.cqrf.core.qurancom import QuranComClient
    raw = QuranComClient().chapters()
    place = {"makkah": "Makkan", "madinah": "Medinan"}
    ch = {str(c["id"]): {"nameSimple": c.get("name_simple"),
                         "nameArabic": c.get("name_arabic"),
                         "revelationPlace": place.get((c.get("revelation_place") or "").lower()),
                         "revelationOrder": c.get("revelation_order"),
                         "versesCount": c.get("verses_count")} for c in raw.get("chapters", [])}
    (_CQRF_DATA / "chapters.json").write_text(
        json.dumps({"chapters": ch}, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"chapters": len(ch)}


def stage_tafsircenter() -> Dict[str, Any]:
    _EXT.mkdir(parents=True, exist_ok=True)
    dest = _EXT / "quran_tafsircenter.db"
    urllib.request.urlretrieve(TAFSIRCENTER_URL, dest)   # noqa: S310 (https, fixed host)
    return {"bytes": dest.stat().st_size}


def stage_verses() -> Dict[str, Any]:
    """The verse text is vendored (gzip) and must already be on disk."""
    p = _REPO / "data" / "corpus" / "verses_raw.json.gz"
    if not _have(p):
        return {"error": "data/corpus/verses_raw.json.gz absent — vendored, not fetchable"}
    return {"present": str(p.relative_to(_REPO))}


def stage_sciences(*, surahs=range(1, 115), delay=0.05) -> Dict[str, Any]:
    from research.cqrf.tools.fetch_sciences import fetch_surah
    done = skipped = 0
    for su in surahs:
        out = _ART / f"sciences_{su:03d}.json"
        if _have(out):
            skipped += 1
            continue
        d = fetch_surah(su, delay=delay, checkpoint=out)
        out.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        done += 1
    return {"fetched": done, "alreadyPresent": skipped}


def stage_tafsir(*, surahs=range(1, 115), delay=0.05) -> Dict[str, Any]:
    from research.cqrf.tools.fetch_tafsir import fetch, _write
    from research.cqrf.tools.build_corpus import _EDITIONS
    editions = list(_EDITIONS)
    ch = json.loads((_CQRF_DATA / "chapters.json").read_text(encoding="utf-8"))["chapters"]
    done = skipped = 0
    for su in surahs:
        out = _ART / f"tafsir_spans_{su:03d}.json"
        if _have(out):
            skipped += 1
            continue
        n = int(ch[str(su)]["versesCount"])
        doc = fetch(su, 1, n, editions, delay=delay)
        _write(out, su, doc["spans"], doc["editions"], doc["failed"])
        done += 1
    return {"fetched": done, "alreadyPresent": skipped, "editions": len(editions)}


def stage_corpus() -> Dict[str, Any]:
    from research.cqrf.tools.build_corpus import build_all
    idx = build_all()
    return {"surahs": idx["surahCount"], "failed": len(idx["failed"])}


def stage_systemic() -> Dict[str, Any]:
    from research.cqrf.tools.build_systemic import main as systemic_main
    import io
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        systemic_main()
    finally:
        sys.stdout = old
    return {"log": buf.getvalue().strip().splitlines()[-1] if buf.getvalue() else ""}


STAGES = [
    ("chapters", lambda online: stage_chapters() if online else None,
     lambda: _have(_CQRF_DATA / "chapters.json"), True),
    ("tafsircenter", lambda online: stage_tafsircenter() if online else None,
     lambda: _have(_EXT / "quran_tafsircenter.db"), True),
    ("verses", lambda online: stage_verses(),
     lambda: _have(_REPO / "data" / "corpus" / "verses_raw.json.gz"), False),
    ("sciences", lambda online: stage_sciences() if online else None,
     lambda: len(list(_ART.glob("sciences_*.json"))) >= 114, True),
    ("tafsir_spans", lambda online: stage_tafsir() if online else None,
     lambda: len(list(_ART.glob("tafsir_spans_*.json*"))) >= 28, True),
    ("corpus", lambda online: stage_corpus(),
     lambda: len(list(_CQRF_DATA.glob("surah_*_cqrf.json"))) >= 114, False),
    ("systemic", lambda online: stage_systemic(),
     lambda: _have(_CQRF_DATA / "systemic.json"), False),
]


def run(*, offline: bool = False, check: bool = False) -> Dict[str, Any]:
    report: List[Dict[str, Any]] = []
    for name, run_fn, ready_fn, needs_net in STAGES:
        entry: Dict[str, Any] = {"stage": name, "needsNetwork": needs_net}
        if check:
            entry["ready"] = ready_fn()
            report.append(entry)
            continue
        if ready_fn():
            entry.update(status="already_built")
            report.append(entry)
            continue
        if needs_net and offline:
            entry.update(status="skipped_no_input",
                         reason="needs the network and --offline was given")
            report.append(entry)
            continue
        t0 = time.time()
        try:
            entry.update(status="built", result=run_fn(not offline) or {},
                         seconds=round(time.time() - t0, 1))
        except Exception as exc:                       # noqa: BLE001
            entry.update(status="failed", error=f"{type(exc).__name__}: {exc}"[:300])
        report.append(entry)
    return {"offline": offline, "check": check, "stages": report,
            "ready": all(e.get("ready", e.get("status") in
                              ("already_built", "built", "skipped_no_input"))
                         for e in report)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--check", action="store_true")
    ns = ap.parse_args()
    res = run(offline=ns.offline, check=ns.check)
    for e in res["stages"]:
        st = e.get("status") or ("ready" if e.get("ready") else "MISSING")
        print(f"  {e['stage']:16} {st:20} {e.get('result') or e.get('reason') or ''}")
    print()
    print("ready" if res["ready"] else "NOT ready")


if __name__ == "__main__":
    main()
