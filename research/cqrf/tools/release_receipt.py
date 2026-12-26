"""One JSON per release: what the claims rest on, in a form a stranger can diff.

The three stages are already machine-executable; this tool is the receipt that records their
verdicts together with the inputs they were computed under — commit, Lean build, store
digests, headline figures. Without it, two releases of this repository can differ only in
prose, and prose is what the whole exercise is meant to stop trusting.

    python3 -m research.cqrf.tools.release_receipt            # write data/receipts/<date>[-n].json
    python3 -m research.cqrf.tools.release_receipt --fresh    # also replay the Lean kernel
    python3 -m research.cqrf.tools.release_receipt --stdout   # print, do not write

`ok` means: every *present* store matched its recorded digest, every documented figure
recomputes and is quoted as rendered, and — when a Lean toolchain is present — no declaration
rests on an axiom outside {propext, Classical.choice, Quot.sound}. An absent store (a missing
download) is recorded and does not fail the receipt, because it is not a property of the code.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable

from research.cqrf.core import facts
from research.cqrf.core import open_problem_ledger
from research.cqrf.problems.complexity import pnp as problem_pnp
from research.cqrf.problems.number_theory import rh as problem_rh
from research.cqrf.tools import store_manifest

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "data" / "receipts"


def _git() -> Dict[str, Any]:
    def run(*args: str) -> str:
        try:
            return subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                                  text=True, timeout=60).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return ""
    return {"commit": run("rev-parse", "HEAD"), "branch": run("rev-parse", "--abbrev-ref", "HEAD"),
            "dirty": bool(run("status", "--porcelain"))}


def _lean(fresh: bool) -> Dict[str, Any]:
    try:
        from research.math.formal import axiom_audit as A
    except Exception as exc:                              # pragma: no cover - import guard
        return {"available": False, "reason": str(exc)}
    try:
        verdicts = A.audit_all()
    except Exception as exc:
        return {"available": True, "ok": False, "reason": f"audit failed: {exc}"}
    counts = A.summarise(verdicts)
    out: Dict[str, Any] = {
        "available": True,
        "toolchain": A.toolchain(),
        "declarations": len(verdicts),
        "counts": counts,
        "nonKernelSafe": [{"file": v.file, "name": v.name, "status": v.status,
                           "axioms": v.axioms} for v in verdicts if not v.ok],
        "ok": counts["KERNEL_SAFE"] == len(verdicts),
    }
    if fresh:
        try:
            res = A.fresh_kernel()
            out["freshKernel"] = res
            out["ok"] = out["ok"] and all(v == "ok" for v in res.values())
        except Exception as exc:
            out["freshKernel"] = {"error": str(exc)}
            out["ok"] = False
    return out


def build(*, fresh: bool = False) -> Dict[str, Any]:
    stores = store_manifest.verify()
    figures = facts.check()
    problems = open_problem_ledger.check()
    rh = problem_rh.check()
    pnp = problem_pnp.check()
    lean = _lean(fresh)
    body: Dict[str, Any] = {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "git": _git(),
        "stores": {"ok": stores["ok"], "absent": stores["absent"],
                   "stores": [{"id": s["id"], "ok": s["ok"], "present": s["present"],
                               "files": s["files"], "landed": s["landed"],
                               "missing": s["missing"], "changed": s["changed"],
                               "added": s["added"]} for s in stores["stores"]]},
        "figures": {"ok": figures["ok"], "stale": figures["stale"],
                    "missingInDocs": figures["missingInDocs"],
                    "independentPathsAgree": figures["independentPathsAgree"]},
        "openProblems": {"ok": problems.get("ok", False),
                         "changed": problems.get("changedProblems", []),
                         "staleProbes": problems.get("staleProbes", []),
                         "digest": problems.get("digest", "")[:16]},
        "problemFolders": {
            "RH": {"ok": rh.get("ok", False), "drift": rh.get("drift", []),
                   "digest": rh.get("digest", "")[:16]},
            "PNP": {"ok": pnp.get("ok", False), "drift": pnp.get("drift", []),
                    "digest": pnp.get("digest", "")[:16]}},
        "lean": lean,
    }
    body["ok"] = bool(stores["ok"] and figures["ok"] and problems.get("ok", False)
                      and rh.get("ok", False) and pnp.get("ok", False)
                      and lean.get("ok", True))
    hashed = {k: v for k, v in body.items() if k not in ("digest", "generatedAt")}
    body["digest"] = hashlib.sha256(
        json.dumps(hashed, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return body


def _path(now: datetime) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = OUT_DIR / f"receipt-{now.strftime('%Y-%m-%d')}"
    candidate, n = base.with_suffix(".json"), 1
    while candidate.exists():
        candidate = base.with_name(f"{base.name}-{n}").with_suffix(".json")
        n += 1
    return candidate


def main(argv: Iterable[str]) -> int:
    args = list(argv)
    doc = build(fresh="--fresh" in args)
    text = json.dumps(doc, ensure_ascii=False, indent=1)
    if "--stdout" not in args:
        path = _path(datetime.now(timezone.utc))
        path.write_text(text, "utf-8")
        print(f"wrote {path.relative_to(ROOT)}", file=sys.stderr)
    print(text)
    return 0 if doc["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
