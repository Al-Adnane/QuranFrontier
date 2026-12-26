"""The CQRF command line.

    python3 -m research.cqrf.tools.cqrf_cli read 2:255             # the verse and what scholars say
    python3 -m research.cqrf.tools.cqrf_cli read 2:255 --scholar tabari   # one work, in full
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183            # layered record, JSON
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183 --jsonld   # JSON-LD
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183 --no-text  # locators only
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183 --ar       # Arabic summary
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183 --html     # Arabic RTL page
    python3 -m research.cqrf.tools.cqrf_cli analyse 2:183          # every framework on one verse
    python3 -m research.cqrf.tools.cqrf_cli analyse 2:183 --live   # also ask Ansari for hadiths
    python3 -m research.cqrf.tools.cqrf_cli fawasil 2              # al-Dānī's counting record
    python3 -m research.cqrf.tools.cqrf_cli mutashabih 2:49        # verbal-resemblance pairs
    python3 -m research.cqrf.tools.cqrf_cli state                  # measured discipline map
    python3 -m research.cqrf.tools.cqrf_cli export --out dist/cqrf.jsonl [--jsonld]
    python3 -m research.cqrf.tools.cqrf_cli serve --port 8765      # read-only HTTP API

Every command reads local stores only, except `analyse --live`, which sends the verse number to
Ansari over MCP and checks each hadith it cites against the collections.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional, Tuple

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT.parent))

from research.cqrf.core import discipline_map, fawasil, jsonld, layers, mutashabih  # noqa: E402
from research.cqrf.core import reader, render_ar  # noqa: E402


def _key(s: str) -> Tuple[int, int]:
    a, b = s.split(":")
    return int(a), int(b)


def _out(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=1))


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="cqrf", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read", help="the verse, its meaning and what the scholars say")
    r.add_argument("key")
    r.add_argument("--scholar", choices=list(reader.WORKS), help="one work only, in full")
    r.add_argument("--full", action="store_true", help="every work in full")
    v = sub.add_parser("verse")
    v.add_argument("key")
    v.add_argument("--jsonld", action="store_true")
    v.add_argument("--no-text", action="store_true")
    v.add_argument("--ar", action="store_true", help="Arabic summary (Arabic first)")
    v.add_argument("--html", action="store_true", help="Arabic-first right-to-left page")
    n = sub.add_parser("analyse", help="run every framework on one verse")
    n.add_argument("key")
    n.add_argument("--live", action="store_true", help="also ask Ansari (MCP) for hadiths and check its citations")
    f = sub.add_parser("fawasil")
    f.add_argument("surah", type=int)
    m = sub.add_parser("mutashabih")
    m.add_argument("key")
    sub.add_parser("state")
    e = sub.add_parser("export")
    e.add_argument("--out", required=True)
    e.add_argument("--jsonld", action="store_true")
    e.add_argument("--with-text", action="store_true")
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8765)
    a = ap.parse_args(argv)

    if not layers.DB.is_file():
        print(f"cqrf: the local store is missing ({layers.DB}).\n"
              "The stores are not part of the distribution: install from a repository "
              "checkout with `pip install -e research/cqrf`.", file=sys.stderr)
        return 2

    if a.cmd == "read":
        page = reader.render(a.key, full=a.full, only=a.scholar)
        if page is None:
            print(f"no verse {a.key}", file=sys.stderr)
            return 1
        print(page)
    elif a.cmd == "verse":
        rec = layers.verse(*_key(a.key), include_text=not a.no_text)
        if rec is None:
            print(f"no verse {a.key}", file=sys.stderr)
            return 1
        if a.ar:
            print(render_ar.render_text(rec))
        elif a.html:
            print(render_ar.render_html(rec))
        else:
            _out(jsonld.verse_jsonld(rec) if a.jsonld else rec)
    elif a.cmd == "analyse":
        from research.cqrf.core import analyse_all, fillable, per_verse_taxonomy, verse_inputs
        v = verse_inputs.for_verse(a.key)
        if v is None:
            print(f"no verse {a.key}", file=sys.stderr)
            return 1
        text, rec = v["text"], v["record"]
        cited = layers.verse(*_key(a.key), include_text=True)["3_disciplines"]["citedSciences"]
        live = {}
        if a.live:
            from research.cqrf.core import ansari_live
            try:
                ev = ansari_live.evidence_for_verse(*_key(a.key))
                ev["consultation"].pop("rawAnswer")
                live = {"ansariHadith": {"status": "consulted", **ev}}
            except (ansari_live.AnsariProbeError, OSError) as e:
                live = {"ansariHadith": {"status": "unavailable", "reason": str(e)}}
        _out({"verseKey": a.key, "quran": reader.quran_block(a.key), **live,
              "frameworks": analyse_all.analyse(text, verse_key=a.key, record=rec, freq=v["freq"],
                                                edges=v["edges"], dimrow=v["dimrow"],
                                                qiraat=v["qiraat"]),
              "taxonomy": per_verse_taxonomy.analyse_verse(
                  a.key, rec, words=v["words"], qiraat=v["qiraat"],
                  crossref_degree=v["edges"], cited=cited),
              "computableLayers": fillable.compute_available(
                  text, a.key, theme=v["theme"], theme_index=v["theme_index"],
                  words=v["words"])})
    elif a.cmd == "fawasil":
        _out({**fawasil.surah(a.surah), "source": fawasil.SOURCE})
    elif a.cmd == "mutashabih":
        _out(mutashabih.for_verse(*_key(a.key)))
    elif a.cmd == "state":
        _out(discipline_map.measured_state())
    elif a.cmd == "export":
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        n = 0
        with out.open("w", encoding="utf-8") as fh:
            for s_ in range(1, 115):
                ay = 1
                while (rec := layers.verse(s_, ay, include_text=a.with_text)) is not None:
                    fh.write(json.dumps(jsonld.verse_jsonld(rec) if a.jsonld else rec,
                                        ensure_ascii=False) + "\n")
                    n += 1
                    ay += 1
        print(f"{n} records → {out}", file=sys.stderr)
    elif a.cmd == "serve":
        from research.cqrf.interface.api import serve
        serve(a.host, a.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
