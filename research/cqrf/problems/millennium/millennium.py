"""The Millennium folder: the seven Clay problems, each with its own dossier spec.

`research/cqrf/core/open_problem_ledger.py` stays the single source of truth for every
statement and status. This folder does not copy them: it derives one dossier per
Millennium problem (`SEVEN`), attaches the domain folder, the receipt (if any) and the
per-problem spec file, validates the set, and pins the whole thing with a digest in
`research/cqrf/data/millennium_specs.json`.

    python3.14 -m research.cqrf.problems.millennium.millennium --write
    python3.14 -m research.cqrf.problems.millennium.millennium --check

A dossier is a statement of record, not evidence of a solution. `status` is copied from
the ledger; no entry here upgrades it.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SPECS = HERE / "specs"
DATA = ROOT / "research" / "cqrf" / "data"
OUT = DATA / "millennium_specs.json"

SCHEMA_VERSION = "M-1.0"

#: Clay listing order. The ids are the ledger ids; Poincaré is the resolved contrast case.
SEVEN: Tuple[str, ...] = ("PNP", "HODGE", "RH", "BSD", "YM", "NS", "POINCARE")

#: Required section headings in every spec file under `specs/`.
REQUIRED_HEADINGS: Tuple[str, ...] = (
    "## Statement",
    "## Status",
    "## Status basis",
    "## Formalisation",
    "## Domain map",
    "## Probes",
    "## Receipts",
    "## What would count as a solution",
    "## Open items",
)


def _ledger() -> Dict[str, Dict[str, Any]]:
    from research.cqrf.core import open_problem_ledger as L
    return {p["id"]: p for p in L.PROBLEMS}


def _domain_folders() -> Dict[str, str]:
    from research.cqrf.core import open_problem_ledger as L
    return L.DOMAIN_FOLDERS


def _receipt(pid: str) -> Optional[Dict[str, Any]]:
    p = DATA / f"problem_{pid}.json"
    return json.loads(p.read_text("utf-8")) if p.is_file() else None


def _domain_facts(folder: Optional[str], pid: str) -> Dict[str, Any]:
    """Read the domain module a folder owns (node/edge counts, whether pid is mapped)."""
    if not folder:
        return {"folder": None, "nodes": None, "edges": None, "nodeInMap": None}
    mod = importlib.import_module(folder.strip("/").replace("/", ".") + ".domain")
    ids = [n["id"] for n in getattr(mod, "NODES", [])]
    return {"folder": folder, "nodes": len(ids), "edges": len(getattr(mod, "EDGES", [])),
            "nodeInMap": pid in ids}


def dossier(pid: str) -> Dict[str, Any]:
    """One Millennium problem's dossier, derived from the ledger and the files on disk."""
    p = _ledger()[pid]
    folder = _domain_folders().get(p["field"])
    rc = _receipt(pid)
    spec = SPECS / f"{pid}.md"
    return {
        "id": pid,
        "name": p["name"],
        "field": p["field"],
        "statement": p["statement"],
        "status": p["status"],
        "statusBasis": p["statusBasis"],
        "sources": list(p.get("sources") or []),
        "formalStatement": p.get("formalStatement"),
        "formalisationGap": p.get("formalisationGap"),
        "domainFolder": folder,
        "domainMap": _domain_facts(folder, pid),
        "receipt": (str((DATA / f"problem_{pid}.json").relative_to(ROOT)) if rc else None),
        "receiptDigest": rc.get("digest") if rc else None,
        "probes": sorted((rc.get("probes") or {}).keys()) if rc else [],
        "specFile": str(spec.relative_to(ROOT)) if spec.is_file() else None,
        "specPresent": spec.is_file(),
    }


def validate() -> List[str]:
    """Return the list of spec violations; empty means the folder meets SPEC.md."""
    errors: List[str] = []
    led = _ledger()
    if len(SEVEN) != 7 or len(set(SEVEN)) != 7:
        errors.append("SEVEN must name seven distinct ids")
    for pid in SEVEN:
        p = led.get(pid)
        if p is None:
            errors.append(f"{pid}: not in open_problem_ledger.PROBLEMS")
            continue
        for field in ("name", "statement", "status", "statusBasis", "sources"):
            if not p.get(field):
                errors.append(f"{pid}: ledger field {field!r} is empty")
        if p.get("formalStatement") is None and not p.get("formalisationGap"):
            errors.append(f"{pid}: formalStatement is null but no formalisationGap is given")
        d = dossier(pid)
        spec = SPECS / f"{pid}.md"
        if not spec.is_file():
            errors.append(f"{pid}: spec file missing ({spec.relative_to(ROOT)})")
        else:
            text = spec.read_text("utf-8")
            for h in REQUIRED_HEADINGS:
                if h not in text:
                    errors.append(f"{pid}: spec file lacks heading {h!r}")
            if p["statement"].rstrip(".") not in text:
                errors.append(f"{pid}: spec file does not carry the ledger statement")
        if d["domainFolder"]:
            f = ROOT / d["domainFolder"]
            if not f.is_dir():
                errors.append(f"{pid}: domainFolder does not exist: {d['domainFolder']}")
            elif d["domainMap"].get("nodeInMap") is not True:
                errors.append(f"{pid}: not a node of its domain map {d['domainFolder']}")
        rc = _receipt(pid)
        if rc is not None:
            if rc.get("problem") != pid:
                errors.append(f"{pid}: receipt declares problem {rc.get('problem')!r}")
            if rc.get("status") != p["status"]:
                errors.append(
                    f"{pid}: receipt status {rc.get('status')!r} != ledger {p['status']!r}")
    return errors


def build() -> Dict[str, Any]:
    body: Dict[str, Any] = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "schemaVersion": SCHEMA_VERSION,
        "producer": "research.cqrf.problems.millennium.millennium",
        "problems": [dossier(pid) for pid in SEVEN],
        "validation": validate(),
        "note": ("One dossier per Clay problem, derived from open_problem_ledger.PROBLEMS. "
                 "A dossier records the statement, status and the files on disk (map, "
                 "receipt, probes, spec); it is not a solution and grants no status."),
    }
    hashed = {k: v for k, v in body.items() if k not in ("digest", "generatedAt")}
    body["digest"] = hashlib.sha256(
        json.dumps(hashed, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return body


def check() -> Dict[str, Any]:
    if not OUT.exists():
        return {"ok": False, "reason": "receipt missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = build()
    drift = []
    if stored.get("schemaVersion") != live["schemaVersion"]:
        drift.append("schemaVersion")
    if stored.get("digest") != live["digest"]:
        drift.append("digest")
    stored_ids = [p["id"] for p in stored.get("problems") or []]
    if stored_ids != list(SEVEN):
        drift.append("problems")
    return {"ok": not drift and not live["validation"], "drift": drift,
            "errors": live["validation"], "digest": live["digest"]}


def main(argv: Optional[List[str]] = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "--check" in args:
        r = check()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    doc = build()
    if "--write" in args:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
    summary = {p["id"]: {"status": p["status"], "spec": p["specPresent"],
                         "probes": len(p["probes"]), "receipt": p["receipt"] is not None}
               for p in doc["problems"]}
    print(json.dumps({"schemaVersion": doc["schemaVersion"], "problems": summary,
                      "errors": doc["validation"], "digest": doc["digest"][:16]},
                     ensure_ascii=False, indent=1))
    return 0 if not doc["validation"] else 1


if __name__ == "__main__":
    sys.exit(main())
