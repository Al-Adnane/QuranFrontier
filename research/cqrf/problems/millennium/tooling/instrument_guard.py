#!/usr/bin/env python3.14
"""Stage 0 gate: instrument hashes and edit blast radius (no proof claims).

Purpose (owner-approved 2026-12-27): before any receipt builds on an instrument,
record what the instrument is (sha256 of every script and receipt), assert the
derived invariants each receipt's stored numbers depend on, and show the blast
radius of any edit since the recorded epoch.

This is hygiene, not mathematics: it prevents false arithmetic conclusions and
gives regression archaeology an epoch to point at. It establishes nothing about
BSD; the ledger status is unchanged (BSD OPEN).

Modes:
  bare run        compute hashes, evaluate invariants and artifact dependencies,
                  print the report; bootstrap evidence/instrument_epoch.json on
                  first run; exit 1 if any declared dependency does not hold.
  --refresh       re-baseline the epoch to the current tree, printing exactly
                  which files changed since the previous epoch.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

MILLENNIUM = Path(__file__).resolve().parents[1]
TOOLING = MILLENNIUM / "tooling"
EVIDENCE = MILLENNIUM / "evidence"
EPOCH_PATH = EVIDENCE / "instrument_epoch.json"

# What counts as an instrument: every script and every receipt on disk. New
# files (from any lane) are picked up automatically; a file that disappears is
# reported as removed since epoch.
SCRIPT_GLOB = "*.py"
RECEIPT_GLOB = "receipt_*.md"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def instrument_hashes() -> dict[str, str]:
    files = sorted(TOOLING.glob(SCRIPT_GLOB)) + sorted(EVIDENCE.glob(RECEIPT_GLOB))
    return {str(p.relative_to(MILLENNIUM)): _sha256(p) for p in files}


def _function_source(module: str, name: str) -> str:
    """Source of one top-level def, extracted without importing (importing a
    changed module under a running interpreter can mask the very edit under
    audit)."""
    text = (TOOLING / module).read_text()
    m = re.search(rf"^def {re.escape(name)}\(.*?(?=^\S)", text, re.S | re.M)
    if not m:
        raise RuntimeError(f"{module}: def {name} not found")
    return m.group(0)


# ---------------------------------------------------------------- invariants
# Each invariant is derived from source text, never re-derived from output.
# `required` lists the artifacts that cannot be trusted if it changes.

def _invariants() -> dict[str, object]:
    row = _function_source("bsd_leading_coefficient.py", "build_gp_script")
    diag = _function_source("bsd_leading_coefficient.py", "build_diagnosis_script")
    module = (TOOLING / "bsd_leading_coefficient.py").read_text()
    occ = (TOOLING / "occlusion_repro.py").read_text()

    # Count calls, not prose: docstrings mention ellsaturation by name, so the
    # paren form is what distinguishes code from comment.
    row_calls = row.count("ellsaturation(")
    guarded = row.count("if(#L>0,L=ellsaturation(")
    return {
        # Rank-0 neutrality: every saturation call in the ROW script must stay
        # inside if(#L>0, ...), so a rank-0 receipt's numbers cannot move when
        # the saturation machinery changes (the 2026-12-26 edit class).
        "row_ellsaturation_calls": row_calls,
        "row_ellsaturation_all_guarded": row_calls == guarded,
        "row_realprecision_pin": "default(realprecision, 80);" in row,
        # The diagnosis path (index witness) carries no saturation call; V9 of
        # BSD_PHASE1_SPEC records this as a precondition.
        "diag_ellsaturation_calls": diag.count("ellsaturation("),
        "diag_realprecision_pin": "default(realprecision, 80);" in diag,
        # Enclosure and period facts the receipts' printed balls rest on.
        "fmt_precision": 192 if re.search(r"^PREC = 192$", module, re.M) else None,
        "integrate_tolerance": "1e-40" if 'rel_tol=arb("1e-40"), abs_tol=arb("1e-40")'
                               in module else None,
        # The RNG pin in the occlusion tool (recorded count; >= 1 required).
        "occlusion_rng_pin_sites": occ.count("setrand(42)"),
    }


# ------------------------------------------------------- artifact dependencies
# A receipt is an artifact of a specific instrument epoch. These are the
# invariants its stored numbers were measured under; if the current instrument
# no longer satisfies them, the receipt is STALE and must be rebuilt, not
# reinterpreted.

ARTIFACT_DEPS: dict[str, dict[str, object]] = {
    "evidence/receipt_u2.md": {
        "note": "rank 0: saturation never executes; guarded-call invariant is "
                "what keeps it that way",
        "required": {
            "row_ellsaturation_all_guarded": True,
            "row_realprecision_pin": True,
            "fmt_precision": 192,
            "integrate_tolerance": "1e-40",
        },
        "epoch_from_body": False,
    },
    "evidence/receipt_m16.md": {
        "note": "emitted under the unsaturated ROW epoch; the emitted epoch is "
                "derived from the stored before-number, not assumed",
        "required": {
            "row_ellsaturation_all_guarded": True,
            "row_realprecision_pin": True,
            "diag_ellsaturation_calls": 0,
            "fmt_precision": 192,
            "integrate_tolerance": "1e-40",
        },
        "epoch_from_body": True,
    },
}


def _emitted_epoch(body: str) -> tuple[int | None, str]:
    """Derive which saturation epoch a stored receipt came from, from its own
    before-number. Epoch 0 (ROW unsaturated, basis P): before = 2/9. Epoch 1
    (ROW saturated, basis -Q): before = 2. The two epochs straddle 1; the
    classification is recorded with the value that produced it.
    """
    m = re.search(r"\| before \(returned basis\) \| \[([0-9.]+)", body)
    if not m:
        return None, "no 'before (returned basis)' line in stored body"
    center = float(m.group(1))
    epoch = 0 if center < 1 else 1
    return epoch, f"before center = {m.group(1)} -> epoch {epoch}"


# ---------------------------------------------------------------------- report

def _line(label: str, value: object, hold: str) -> str:
    return f"{label}\t{value}\t{hold}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true",
                    help="re-baseline evidence/instrument_epoch.json to the "
                         "current tree (prints what changed)")
    args = ap.parse_args()

    hashes = instrument_hashes()

    # ---- epoch / blast radius
    epoch_state = "bootstrapped (first run)"
    changed: list[str] = []
    if EPOCH_PATH.exists():
        epoch = json.loads(EPOCH_PATH.read_text())
        old = epoch.get("hashes", {})
        changed = sorted(
            [k for k in old if k in hashes and old[k] != hashes[k]]
            + [f"{k} (new)" for k in hashes if k not in old]
            + [f"{k} (removed since epoch)" for k in old if k not in hashes])
        epoch_state = f"compared against {EPOCH_PATH.relative_to(MILLENNIUM)}"
    if args.refresh or not EPOCH_PATH.exists():
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        EPOCH_PATH.write_text(json.dumps(
            {"purpose": "Stage 0 epoch: instrument hashes at baseline",
             "hashes": hashes}, indent=1, sort_keys=True) + "\n")
        epoch_state = ("refreshed" if args.refresh else
                       "bootstrapped (first run)")

    print("INSTRUMENT_HASHES")
    for path, digest in hashes.items():
        print(f"{digest}\t{path}")

    print("\nINVARIANTS")
    inv = _invariants()
    for key, value in inv.items():
        print(_line(key, value, "derived"))

    print("\nBLAST_RADIUS")
    print(f"epoch\t{epoch_state}")
    if changed:
        for item in changed:
            print(f"changed\t{item}")
    else:
        print("changed\tnone")

    print("\nARTIFACTS")
    failures: list[str] = []
    for artifact, spec in ARTIFACT_DEPS.items():
        path = MILLENNIUM / artifact
        if not path.exists():
            failures.append(f"{artifact}: missing on disk")
            print(f"{artifact}\tMISSING\tdeclared but absent")
            continue
        problems = []
        for key, want in spec["required"].items():
            got = inv.get(key, "<absent>")
            if got != want:
                problems.append(f"{key}: required {want!r}, current {got!r}")
        detail = []
        if spec.get("epoch_from_body"):
            emitted, how = _emitted_epoch(path.read_text())
            detail.append(how)
            current = 0 if inv["row_ellsaturation_calls"] == 0 else 1
            if emitted is None:
                problems.append(f"emitted epoch undetermined: {how}")
            elif emitted != current:
                problems.append(
                    f"emitted epoch {emitted} (instrument at write time) != "
                    f"current instrument epoch {current}: rebuild required, "
                    f"not reinterpretation")
        if problems:
            failures.append(f"{artifact}: " + "; ".join(problems))
            print(f"{artifact}\tSTALE\t" + "; ".join(problems))
        else:
            extra = f" ({'; '.join(detail)})" if detail else ""
            print(f"{artifact}\tok\tdeps hold{extra}")

    print()
    if failures:
        print(f"RESULT\t{len(failures)} artifact dependency failure(s); "
              "no receipt written; nothing established about BSD")
        return 1
    print("RESULT\tall declared artifact dependencies hold; "
          "nothing established about BSD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
