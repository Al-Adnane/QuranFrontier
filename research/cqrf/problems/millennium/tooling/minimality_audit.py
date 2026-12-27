"""Audit the minimality filter of the bounded BSD family against PARI/GP.

Compares the old pure-scaling predicate (u^4 | a and u^6 | b for an integer u >= 2) with
the true minimality of the short Weierstrass model y^2 = x^3 + a*x + b, read from
PARI/GP as ellglobalred(ellinit([0,0,0,a,b]))[2][1] == 1.

The audit covers every non-singular pair (a, b) in [-R, R]^2 (default R = 10) and the two
known witnesses (-11, 6) and (-16, 16), whose short models have ellglobalred scaling
u = 2, so the old predicate wrongly calls them minimal.

Usage:
  python3.14 -m research.cqrf.problems.millennium.tooling.minimality_audit [--radius N] \
      [--write] [--check]

--check exits non-zero when the live audit finds a disagreement, a witness is not flagged
non-minimal, or the stored evidence file is missing or does not match the live audit.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from research.cqrf.problems.millennium.tooling import bsd_leading_coefficient as B

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence" / "bsd_minimality_audit.json"
WITNESSES = [(-11, 6), (-16, 16)]
RADIUS = 10


def old_pure_scaling_predicate(a: int, b: int) -> bool:
    """The pre-fix short_model_is_minimal logic: only tests pure scalings u^4|a, u^6|b."""
    u = 2
    while u**4 <= max(abs(a), 1) or u**6 <= max(abs(b), 1):
        if a % u**4 == 0 and b % u**6 == 0:
            return False
        u += 1
    return True


def gp_version() -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write('printf("VER\\t%d.%d.%d\\n", version()[1], version()[2], version()[3]);\n')
        path = f.name
    proc = subprocess.run(["gp", "-q", path], capture_output=True, text=True, timeout=60)
    for line in proc.stdout.splitlines():
        if line.startswith("VER\t"):
            return line.split("\t")[1]
    raise RuntimeError(f"gp version() query failed: {proc.stderr[-500:]}")


def audit(radius: int = RADIUS) -> dict:
    """Compare the old pure-scaling predicate with gp ellglobalred on a box and witnesses."""
    if shutil.which("gp") is None:
        raise RuntimeError("PARI/GP (gp) is required for the minimality audit")
    box = [(a, b) for a in range(-radius, radius + 1)
           for b in range(-radius, radius + 1)]
    singular = [pair for pair in box if B.is_singular(*pair)]
    pairs = [pair for pair in box if not B.is_singular(*pair)]
    u_map = B.minimality_u(pairs + WITNESSES)
    disagreements = []
    old_minimal_count = 0
    gp_minimal_count = 0
    for a, b in pairs:
        old = old_pure_scaling_predicate(a, b)
        u = u_map[(a, b)]
        gp_minimal = u == 1
        old_minimal_count += int(old)
        gp_minimal_count += int(gp_minimal)
        if old != gp_minimal:
            disagreements.append({
                "a": a, "b": b, "old_predicate_minimal": old,
                "gp_u": u, "gp_minimal": gp_minimal,
            })
    witnesses = []
    for a, b in WITNESSES:
        old = old_pure_scaling_predicate(a, b)
        u = u_map[(a, b)]
        fixed = B.short_model_is_minimal(a, b)  # cached; exercises the real predicate
        witnesses.append({
            "a": a, "b": b,
            "old_predicate_minimal": old,
            "gp_u": u,
            "gp_minimal": u == 1,
            "short_model_is_minimal": fixed,
            "flagged_non_minimal": (not fixed) and u != 1,
        })
    witnesses_ok = all(w["flagged_non_minimal"] for w in witnesses)
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "radius": radius,
        "box_pairs": len(box),
        "singular_pairs": [list(pair) for pair in singular],
        "audited_pairs": len(pairs),
        "gp_version": gp_version(),
        "old_predicate_minimal": old_minimal_count,
        "gp_minimal": gp_minimal_count,
        "disagreement_count": len(disagreements),
        "disagreements": disagreements,
        "witnesses": witnesses,
        "witnesses_flagged_non_minimal": witnesses_ok,
        "check_passed": len(disagreements) == 0 and witnesses_ok,
        "establishes": (
            f"On the {len(pairs)} non-singular pairs of [-{radius},{radius}]^2, the old "
            f"pure-scaling predicate and PARI/GP ellglobalred[2][1] == 1 agree with "
            f"{len(disagreements)} disagreement(s). The witnesses (-11,6) and (-16,16) "
            "have gp scaling u = 2 and are flagged non-minimal by "
            "short_model_is_minimal."),
        "doesNotEstablish": (
            "BSD or anything about the arithmetic of the curves beyond minimality of the "
            "given short model. The audit covers only a finite box and the two witnesses; "
            "minimality is delegated to PARI/GP ellglobalred, not re-proved here."),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit minimality filter against PARI/GP.")
    ap.add_argument("--radius", type=int, default=RADIUS)
    ap.add_argument("--write", action="store_true", help="write the evidence JSON file")
    ap.add_argument("--check", action="store_true",
                    help="fail unless the live audit and stored evidence are clean")
    args = ap.parse_args(argv)
    record = audit(args.radius)
    summary = {k: v for k, v in record.items() if k not in ("disagreements", "witnesses")}
    print(json.dumps(summary, indent=2))
    print(f"\ndisagreements ({record['disagreement_count']}):")
    print(json.dumps(record["disagreements"], indent=2) if record["disagreements"] else "[]")
    print("\nwitnesses:")
    print(json.dumps(record["witnesses"], indent=2))
    if args.write:
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        EVIDENCE.write_text(json.dumps(record, indent=2) + "\n")
        print(f"\nwrote {EVIDENCE}")
    if args.check:
        ok = record["check_passed"]
        if not EVIDENCE.exists():
            print(f"check failed: evidence file not found: {EVIDENCE}", file=sys.stderr)
            return 1
        stored = json.loads(EVIDENCE.read_text())
        keys = ("radius", "audited_pairs", "old_predicate_minimal", "gp_minimal",
                "disagreement_count", "disagreements", "witnesses_flagged_non_minimal")
        if any(stored.get(k) != record[k] for k in keys):
            print("check failed: stored evidence does not match the live audit", file=sys.stderr)
            ok = False
        if not ok:
            print("check failed: minimality audit not clean", file=sys.stderr)
            return 1
        print("check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
