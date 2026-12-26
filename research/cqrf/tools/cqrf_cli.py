"""The CQRF command line.

    python3 -m research.cqrf.tools.cqrf_cli verse 2:183            # layered record, JSON
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183 --jsonld   # JSON-LD
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183 --no-text  # locators only
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183 --ar       # Arabic summary
    python3 -m research.cqrf.tools.cqrf_cli verse 2:183 --html     # Arabic RTL page
    python3 -m research.cqrf.tools.cqrf_cli analyse 2:183          # every framework on one verse
    python3 -m research.cqrf.tools.cqrf_cli analyse 112:3 --math   # the verse in symbols only
    python3 -m research.cqrf.tools.cqrf_cli prove '["sm","b1"]' --sources saadi   # over every surah entered
    python3 -m research.cqrf.tools.cqrf_cli analyse 2:183 --live   # also ask Ansari for hadiths
    python3 -m research.cqrf.tools.cqrf_cli fawasil 2              # al-Dānī's counting record
    python3 -m research.cqrf.tools.cqrf_cli mutashabih 2:49        # verbal-resemblance pairs
    python3 -m research.cqrf.tools.cqrf_cli state                  # measured discipline map
    python3 -m research.cqrf.tools.cqrf_cli export --out dist/cqrf.jsonl [--jsonld]
    python3 -m research.cqrf.tools.cqrf_cli serve --port 8765      # read-only HTTP API
    python3 -m research.cqrf.tools.cqrf_cli catalog --update       # write data/CATALOG.md + .json
    python3 -m research.cqrf.tools.cqrf_cli check [--fix]          # catalogue + receipts validation
    python3 -m research.cqrf.tools.cqrf_cli agent 2 60 [--offline] # autonomous runner (agent.autonomy)
    python3 -m research.cqrf.tools.cqrf_cli coverage [--json]      # 57-layer coverage summary
    python3 -m research.cqrf.tools.cqrf_cli rebuild 2 1 286 --force # rebuild one sūra (dev)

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
from research.cqrf.core import render_ar  # noqa: E402


def _key(s: str) -> Tuple[int, int]:
    a, b = s.split(":")
    return int(a), int(b)


def _out(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=1))


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="cqrf", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verse")
    v.add_argument("key")
    v.add_argument("--jsonld", action="store_true")
    v.add_argument("--no-text", action="store_true")
    v.add_argument("--ar", action="store_true", help="Arabic summary (Arabic first)")
    v.add_argument("--html", action="store_true", help="Arabic-first right-to-left page")
    n = sub.add_parser("analyse", help="run every framework on one verse")
    n.add_argument("key")
    n.add_argument("--live", action="store_true", help="also ask Ansari (MCP) for hadiths and check its citations")
    n.add_argument("--math", action="store_true", help="symbols only: no Arabic, no English")
    n.add_argument("--reading", default="asim.hafs", help="reader.transmitter, for the meaning formulas")
    q = sub.add_parser("prove", help="prove a formula over every surah entered")
    q.add_argument("formula", help='JSON, e.g. \'["sm","b1"]\'')
    q.add_argument("--sources", nargs="+", required=True)
    q.add_argument("--reading", default="asim.hafs")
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
    c = sub.add_parser("catalog", help="data catalogue: summary, --update (write) or --check")
    c.add_argument("--update", action="store_true", help="write CATALOG.md and CATALOG.json")
    c.add_argument("--check", action="store_true", help="exit 1 on drift / stray / unclassified / gaps")
    k = sub.add_parser("check", help="validate the data catalogue and receipts (read-only unless --fix)")
    k.add_argument("--fix", action="store_true", help="move stray files and refresh the catalogue")
    g = sub.add_parser("agent", help="autonomous runner for one verse (agent.autonomy.run)")
    g.add_argument("surah", type=int)
    g.add_argument("ayah", type=int)
    g.add_argument("--offline", action="store_true", help="deterministic path, no network")
    g.add_argument("--question", default=None)
    cv = sub.add_parser("coverage", help="57-layer coverage report from qmath/output/COVERAGE.json")
    cv.add_argument("--json", action="store_true", help="print COVERAGE.json verbatim")
    rb = sub.add_parser("rebuild", help="rebuild one sūra's verse records (dev; requires --force)")
    rb.add_argument("surah", type=int)
    rb.add_argument("start", type=int)
    rb.add_argument("end", type=int)
    rb.add_argument("--force", action="store_true", help="confirm the rewrite of one sūra receipt")
    a = ap.parse_args(argv)

    # Admin/read-only commands that do not need the tafsir store.
    _no_db = ("catalog", "check", "coverage", "agent", "rebuild")
    if a.cmd not in _no_db and not layers.DB.is_file():
        print(f"cqrf: the local store is missing ({layers.DB}).\n"
              "The stores are not part of the distribution: install from a repository "
              "checkout with `pip install -e research/cqrf`.", file=sys.stderr)
        return 2

    if a.cmd == "verse":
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
        from research.cqrf.qmath.text import READINGS
        if a.reading not in READINGS:
            print(f"unknown reading {a.reading}; one of: {', '.join(READINGS)}", file=sys.stderr)
            return 1
        if a.math:
            print(analyse_all.math_only(a.key, text, rec, a.reading))
            return 0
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
        _out({"verseKey": a.key, "quran": verse_inputs.quran_block(rec), **live,
              **analyse_all.formulas(a.key, rec, a.reading),
              "frameworks": analyse_all.analyse(text, verse_key=a.key, record=rec, freq=v["freq"],
                                                edges=v["edges"], dimrow=v["dimrow"],
                                                qiraat=v["qiraat"]),
              "taxonomy": per_verse_taxonomy.analyse_verse(
                  a.key, rec, words=v["words"], qiraat=v["qiraat"],
                  crossref_degree=v["edges"], cited=cited),
              "computableLayers": fillable.compute_available(
                  text, a.key, theme=v["theme"], theme_index=v["theme_index"],
                  words=v["words"])})
    elif a.cmd == "prove":
        from research.cqrf.ml import certify
        from research.cqrf.qmath.errors import QMathError
        try:
            r = certify.prove(json.loads(a.formula), a.sources, a.reading)
        except (QMathError, ValueError) as e:
            print(f"{type(e).__name__}: {e}", file=sys.stderr)
            return 1
        _out({"verdict": r.verdict.value, "from": [sorted(c) for c in r.cores], "checkedBy": ["Z3", "Lean"]})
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
    elif a.cmd == "catalog":
        from . import catalogue
        if a.check:
            r = catalogue.check()
            _out(r)
            return 0 if r["ok"] else 1
        doc = catalogue.write() if a.update else catalogue.scan()
        _out({"schemaVersion": doc["schemaVersion"], "digest": doc["digest"],
              "written": a.update,
              "inputs": len(doc["inputs"]), "receipts": len(doc["receipts"]),
              "stray": [e["path"] for e in doc["stray"]],
              "unclassified": [e["path"] for e in doc["unclassified"]],
              "missing": [e["path"] for e in doc["missing"]]})
    elif a.cmd == "check":
        from . import catalogue
        r = catalogue.fix() if a.fix else catalogue.check()
        _out(r)
        return 0 if r["ok"] else 1
    elif a.cmd == "agent":
        from research.cqrf.agent.autonomy import run as _autonomy_run
        r = _autonomy_run(a.surah, a.ayah, online=not a.offline, question=a.question)
        _out(r)
        return 0 if r.get("guardrailsOk") else 1
    elif a.cmd == "coverage":
        cov_path = _ROOT / "research" / "cqrf" / "qmath" / "output" / "COVERAGE.json"
        if not cov_path.is_file():
            print("cqrf coverage: COVERAGE.json missing; run "
                  "`python3.14 -m research.cqrf.qmath.coverage`", file=sys.stderr)
            return 1
        cov = json.loads(cov_path.read_text("utf-8"))
        if a.json:
            _out(cov)
        else:
            tot: dict = {}
            att_layers = []
            for layer, counts in cov.items():
                for k_, n_ in counts.items():
                    tot[k_] = tot.get(k_, 0) + n_
                if counts.get("attested"):
                    att_layers.append(layer)
            cells = sum(tot.values())
            _out({"layers": len(cov), "cells": cells, "totals": dict(sorted(tot.items())),
                  "attestedCells": tot.get("attested", 0),
                  "attestedShare": round(tot.get("attested", 0) / cells, 4) if cells else 0.0,
                  "layersWithAttested": sorted(att_layers, key=lambda x: int(x[1:]))})
    elif a.cmd == "rebuild":
        if not a.force:
            print("cqrf rebuild: pass --force to confirm rewriting one sūra receipt", file=sys.stderr)
            return 2
        if not (1 <= a.surah <= 114):
            print("cqrf rebuild: surah must be 1..114", file=sys.stderr)
            return 2
        from . import build_corpus
        doc = build_corpus.build(a.surah, a.start, a.end)
        build_corpus.assert_epistemologically_safe(doc["records"])
        out = build_corpus._OUT / f"surah_{a.surah:03d}_{a.start}_{a.end}_cqrf.json"
        out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        from . import catalogue
        refreshed = catalogue.write() if catalogue.CATALOG_JSON.exists() else None
        _out({"built": str(out.relative_to(_ROOT)),
              "records": doc["manifest"]["recordCount"],
              "datasetSha256": doc["manifest"]["datasetSha256"],
              "catalogueRefreshed": refreshed is not None,
              "catalogueIssues": catalogue._issues(refreshed) if refreshed else []})
    return 0


if __name__ == "__main__":
    sys.exit(main())
