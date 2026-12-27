#!/usr/bin/env python3.14
"""Status type-checker for BSD-lane evidence reports.

SCOPE (owner decision, 2026-12-27, memo 28 §1.4 / memo 29): this tool checks
BSD-LANE STATUS/PROVENANCE REPORTING — obligation-grid cells
(evidence/bsd_obligation_grid.json) and optional docket entries — against the
two-sorted typing schema B1–B7 (memo 28 §1.3). It does NOT check claims of
external frameworks (T9 / Omega_core / effective-n): those are proposed, not
proved, and are out of scope for this checker.

AUTHORITY: HARD FAIL (owner decision: "invalid typing is a bug, not a style
choice"). Any violation => exit code 1. Soft warnings are not permitted: a
warning would allow the 2026-12-27 incidents to recur behind "we saw the
warning and decided it was fine".

TWO SORTS. Content status (what is claimed about the mathematics) and
provenance (what kind of evidence supports it) are separate registers;
conflating them is the type error that produced all three 2026-12-27 incidents
(fabrication conflation; the retracted "fabricated" mislabel; stale status
lines).

RULES (memo 28 §1.3):
  register  status must be in the grid's `statuses` vocabulary; provenance in
            {theoretical, machine_bounded, numerical}. A negative/provenance
            judgment (e.g. "FABRICATED") typed as a CONTENT status is a
            register violation — it belongs to the quarantine layer.
  B1        PROVED(phi) requires a receipt: `source` non-empty;
            provenance=machine_bounded additionally requires `note` non-empty
            (the grid's pre-existing rule, generalized).
  B2        CONDITIONAL requires the conditional link named: `blocked_by`
            non-empty.
  B3        UNMODELED requires an explanation: `note` or `blocked_by`
            non-empty.
  B4        OPEN requires a named blocker or explanation: `blocked_by` or
            `note` non-empty.
  B5        quarantine typing (docket entries): QUARANTINED_REMEDIATION
            requires `remediation_required` AND `re_admission_predicate`
            non-empty (the T9-schema hook: the domain supplies the predicate,
            this checker enforces the typing).
  B6        no unproved cardinality: a claim asserting a numeric ORDER of Ш
            (e.g. "Sha(E5) = 1", "#Sha = 4") with status PROVED/DERIVED is a
            violation unless the source carries an allowed qualifier
            ("predicted by BSD", "conditional on", "conjecture", "BSD
            predicts"). Structural claims (Ш[3]=0, Ш(E/Q)[3^∞]) are NOT
            cardinality claims and do not trigger. Negated mentions ("no
            #Sha claim") do not trigger.
  B7        DERIVED requires `derivedFrom` to name an existing cell whose
            status is PROVED (the grid's pre-existing rule, generalized).
  STALE     status transitions require history, not silent overwrites:
            (a) a cell may carry optional `status_history`:
                [{"from":..,"to":..,"at":..,"why":..}, ...] — every entry
                must have all four fields non-empty and non-decreasing `at`;
            (b) STRONG retraction markers (RETRACTED, withdrawn) in a
                PROVED/DERIVED cell's note WITHOUT `status_history` are a
                violation; (c) soft markers (superseded, stale) are reported
                as informational findings, never violations (they usually
                reference other documents' corrections).
  docket    entries' `status` must be in the DocketStatus vocabulary
            (BSD_HEARING.md: ADMITTED, HEARING_OPEN, QUARANTINED_REMEDIATION,
            REFUSED); REFUSED entries carry a non-empty `reason` if the field
            is present.

FIXTURES: the three 2026-12-27 incidents plus one B5 docket violation and one
clean control are embedded as self-tests (`--fixtures`). If the checker does
not catch each incident fixture with the expected violation type(s), the
checker is incomplete — `--fixtures` exits 1.

USAGE:
  python3.14 tooling/status_typechecker.py --grid evidence/bsd_obligation_grid.json
  python3.14 tooling/status_typechecker.py --grid ... --docket docket.json
  python3.14 tooling/status_typechecker.py --fixtures
OUTPUT: JSON list of typed violations on stdout; human summary on stderr.
EXIT:   0 = clean, 1 = any violation (hard fail) or fixture self-test failure.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PROVENANCE_REGISTER = {"theoretical", "machine_bounded", "numerical"}
DOCKET_REGISTER = {"ADMITTED", "HEARING_OPEN", "QUARANTINED_REMEDIATION", "REFUSED"}
POSITIVE_STATUSES = {"PROVED", "DERIVED"}
STRONG_STALE = re.compile(r"\b(RETRACTED|withdrawn)\b", re.IGNORECASE)
SOFT_STALE = re.compile(r"\b(superseded|stale)\b", re.IGNORECASE)
ALLOWED_CARDINALITY_QUALIFIERS = re.compile(
    r"(predicted by BSD|BSD predicts|conditional on|conjectur|not a claim|no #?sha|forbidden)",
    re.IGNORECASE,
)
# Subscript-aware cardinality detection (redesigned after fixture-1 exposed the
# strip-then-match bug): a numeric "= N" applied to Ш WITH a subscript bracket
# is structural (Ш[3]=0, Ш(E/Q)[3^∞]=0, #Ш[3]=0 — the sprint's own proved-or-
# conditional statements); WITHOUT a subscript it is a cardinality claim
# (Sha(E5)=1, #Ш=4, |Ш|=9, order of Ш = 4) and B6 applies.
CARD_NAME = r"(?:\bШ|\bSha\b|\\Sha\b|\bX\b)"
CARD_EQ = re.compile(
    rf"(?:#)?\s*{CARD_NAME}\s*(?:\([^)]*\))?\s*(\[[^\]]*\])?\s*=\s*\d+", re.IGNORECASE)
CARD_ORDER = re.compile(
    rf"(?:order|cardinality|size)\s+of\s+{CARD_NAME}(?:\s*\([^)]*\))?\s*=\s*\d+", re.IGNORECASE)
CARD_ABS = re.compile(rf"\|\s*{CARD_NAME}(?:\s*\([^)]*\))?\s*\|\s*=\s*\d+", re.IGNORECASE)


def _nonempty(v) -> bool:
    if v is None:
        return False
    if isinstance(v, str):
        return bool(v.strip())
    if isinstance(v, (list, dict)):
        return len(v) > 0
    return True


def _cardinality_violation(text: str) -> bool:
    """True if `text` asserts a numeric ORDER of Ш (structural subscripted
    mentions like Ш[3]=0 do not count; qualifier phrases suppress)."""
    if not text:
        return False
    if ALLOWED_CARDINALITY_QUALIFIERS.search(text):
        return False
    m = CARD_EQ.search(text)
    if m and m.group(1) is None:  # no subscript => cardinality claim
        return True
    if CARD_ORDER.search(text) or CARD_ABS.search(text):
        return True
    return False


def check_cell(cell: dict, statuses: set, by_id: dict) -> list[dict]:
    v: list[dict] = []
    cid = cell.get("id", "<no id>")
    status = cell.get("status")
    prov = cell.get("provenance")
    claim = cell.get("claim") or ""
    source = cell.get("source") or ""
    note = cell.get("note") or ""
    blocked = cell.get("blocked_by")
    derived = cell.get("derivedFrom")
    history = cell.get("status_history")

    # register checks
    if status not in statuses:
        v.append({"cell": cid, "violation": "status-not-in-register",
                  "reason": f"status {status!r} is not in the grid vocabulary {sorted(statuses)}; "
                            "negative/provenance judgments (e.g. 'FABRICATED') belong to the "
                            "quarantine layer, not the content-status register"})
    if prov is not None and prov not in PROVENANCE_REGISTER:
        v.append({"cell": cid, "violation": "invalid-provenance",
                  "reason": f"provenance {prov!r} not in {sorted(PROVENANCE_REGISTER)}"})

    # B1
    if status == "PROVED" and not _nonempty(source):
        v.append({"cell": cid, "violation": "B1-proved-without-receipt",
                  "reason": "PROVED requires a non-empty source (receipt/certificate/citation)"})
    if prov == "machine_bounded":
        if status == "PROVED" and not _nonempty(note):
            v.append({"cell": cid, "violation": "B1-machine-bounded-without-note",
                      "reason": "PROVED + machine_bounded requires a non-empty note (grid pre-existing rule)"})
        elif status not in POSITIVE_STATUSES and not (_nonempty(note) or _nonempty(blocked)):
            v.append({"cell": cid, "violation": "B1-machine-bounded-undocumented",
                      "reason": "machine_bounded provenance requires documented bounds (note or blocked_by)"})

    # B2
    if status == "CONDITIONAL" and not _nonempty(blocked):
        v.append({"cell": cid, "violation": "B2-conditional-link-unnamed",
                  "reason": "CONDITIONAL requires blocked_by naming the conditional link"})

    # B3
    if status == "UNMODELED" and not (_nonempty(note) or _nonempty(blocked)):
        v.append({"cell": cid, "violation": "B3-unmodeled-unexplained",
                  "reason": "UNMODELED requires an explanation (note or blocked_by)"})

    # B4
    if status == "OPEN" and not (_nonempty(blocked) or _nonempty(note)):
        v.append({"cell": cid, "violation": "B4-open-unexplained",
                  "reason": "OPEN requires a named blocker or explanation"})

    # B6
    if status in POSITIVE_STATUSES:
        for field, text in (("claim", claim), ("source", source)):
            if _cardinality_violation(text):
                v.append({"cell": cid, "violation": "B6-unproved-cardinality",
                          "reason": f"{field} asserts a numeric order of Ш with status {status}; "
                                    "only 'predicted by BSD'/'conditional on'-qualified mentions are allowed "
                                    "(memo 28 B6; the sprint's no-#Sha rule)"})
                break

    # B7 (refined after the first live run: CONDITIONAL cells deriving from
    # CONDITIONAL sources with blocked_by are correctly typed — the dependency
    # chain is honestly conditional end-to-end. The grid's own rule constrains
    # DERIVED cells; we additionally forbid PROVED/DERIVED cells deriving from
    # anything weaker than PROVED.)
    if derived is not None:
        targets = derived if isinstance(derived, list) else [derived]
        for t in targets:
            tgt = by_id.get(t)
            if tgt is None:
                v.append({"cell": cid, "violation": "B7-derived-target-missing",
                          "reason": f"derivedFrom names {t!r} which is not an existing cell"})
            elif status in POSITIVE_STATUSES and tgt.get("status") != "PROVED":
                v.append({"cell": cid, "violation": "B7-derived-without-proved-source",
                          "reason": f"status {status} deriving from {t!r} whose status is "
                                    f"{tgt.get('status')!r}, not PROVED"})

    # STALE
    if history is not None:
        if not isinstance(history, list):
            v.append({"cell": cid, "violation": "stale-history-malformed",
                      "reason": "status_history must be a list of {from,to,at,why} entries"})
        else:
            last_at = ""
            for i, h in enumerate(history):
                if not isinstance(h, dict) or not all(_nonempty(h.get(k)) for k in ("from", "to", "at", "why")):
                    v.append({"cell": cid, "violation": "stale-history-incomplete",
                              "reason": f"status_history[{i}] must have non-empty from/to/at/why"})
                    continue
                if str(h.get("at", "")) < last_at:
                    v.append({"cell": cid, "violation": "stale-history-unordered",
                              "reason": f"status_history[{i}].at precedes previous entry"})
                last_at = str(h.get("at", ""))
    elif status in POSITIVE_STATUSES and STRONG_STALE.search(note):
        v.append({"cell": cid, "violation": "stale-status-without-history",
                  "reason": "note carries a strong retraction marker (RETRACTED/withdrawn) but status is "
                            "positive and no status_history is recorded — silent-overwrite pattern"})

    # informational (never a violation)
    info = []
    if SOFT_STALE.search(note) and not STRONG_STALE.search(note):
        info.append({"cell": cid, "info": "soft-stale-marker",
                     "reason": "note references superseded/stale material; verify the cell's own status "
                               "is current (informational only)"})
    return v, info


def check_docket(entries: list[dict]) -> list[dict]:
    v = []
    for i, e in enumerate(entries):
        eid = e.get("id", f"<docket[{i}]>")
        st = e.get("status")
        if st not in DOCKET_REGISTER:
            v.append({"cell": eid, "violation": "docket-status-not-in-register",
                      "reason": f"{st!r} not in {sorted(DOCKET_REGISTER)}"})
            continue
        if st == "QUARANTINED_REMEDIATION":
            if not _nonempty(e.get("remediation_required")):
                v.append({"cell": eid, "violation": "B5-quarantine-incomplete",
                          "reason": "QUARANTINED_REMEDIATION requires non-empty remediation_required"})
            if not _nonempty(e.get("re_admission_predicate")):
                v.append({"cell": eid, "violation": "B5-quarantine-incomplete",
                          "reason": "QUARANTINED_REMEDIATION requires non-empty re_admission_predicate "
                                    "(the T9-schema hook)"})
        if st == "REFUSED" and "reason" in e and not _nonempty(e.get("reason")):
            v.append({"cell": eid, "violation": "docket-refused-without-reason",
                      "reason": "REFUSED entries should carry a non-empty reason"})
    return v


def check_grid(grid: dict) -> tuple[list[dict], list[dict]]:
    statuses = set(grid.get("statuses") or
                   ["PROVED", "DERIVED", "CONDITIONAL", "NUMERICAL", "OPEN", "UNMODELED"])
    cells = grid.get("cells")
    if not isinstance(cells, list):
        return ([{"cell": "<grid>", "violation": "grid-malformed",
                  "reason": "top-level 'cells' must be a list"}], [])
    by_id = {c.get("id"): c for c in cells if isinstance(c, dict) and c.get("id")}
    violations, info = [], []
    for c in cells:
        if not isinstance(c, dict):
            violations.append({"cell": "<cell>", "violation": "cell-malformed",
                               "reason": "cell is not a dict"})
            continue
        v, i = check_cell(c, statuses, by_id)
        violations.extend(v)
        info.extend(i)
    return violations, info


# ---------------------------------------------------------------- fixtures --
FIXTURES = [
    # (name, record, kind, expected violation types)
    ("incident-1-conflation", {
        "id": "fixture.conflation", "claim": "Sha(E5) = 1", "status": "PROVED",
        "provenance": "computed", "source": "", "note": "", "blocked_by": [],
        "derivedFrom": None}, "cell",
        {"invalid-provenance", "B1-proved-without-receipt", "B6-unproved-cardinality"}),
    ("incident-2-status-without-decisive-test", {
        "id": "fixture.fabricated", "claim": "E5 Sha[3] = 0 (quarantine judgment)",
        "status": "FABRICATED", "provenance": "machine_bounded", "source": "s2.log",
        "note": "", "blocked_by": [], "derivedFrom": None, "test": None}, "cell",
        {"status-not-in-register", "B1-machine-bounded-undocumented"}),
    ("incident-3-stale-status", {
        "id": "fixture.stale", "claim": "exact lattice for 201042o1", "status": "PROVED",
        "provenance": "theoretical", "source": "memo 12", "note": "",
        "blocked_by": [], "derivedFrom": None,
        "status_history": None}, "cell", set()),  # populated below via note marker
    ("b5-quarantine-incomplete", {
        "id": "fixture.docket", "status": "QUARANTINED_REMEDIATION",
        "remediation_required": "", "re_admission_predicate": ""}, "docket",
        {"B5-quarantine-incomplete"}),
    ("clean-control", {
        "id": "fixture.clean", "claim": "L(E,s) is entire", "status": "PROVED",
        "provenance": "theoretical", "source": "Wiles 1995; Taylor-Wiles 1995",
        "note": "", "blocked_by": [], "derivedFrom": None}, "cell", set()),
]
# incident-3 fixture: strong retraction marker in note, positive status, no history
for name, rec, kind, expected in FIXTURES:
    if name == "incident-3-stale-status":
        rec["note"] = "RETRACTED by memo 27: the lattice claim was withdrawn; status not yet downgraded"
        expected.add("stale-status-without-history")


def run_fixtures() -> int:
    ok = True
    statuses = {"PROVED", "DERIVED", "CONDITIONAL", "NUMERICAL", "OPEN", "UNMODELED"}
    for name, rec, kind, expected in FIXTURES:
        if kind == "cell":
            got = {x["violation"] for x in check_cell(rec, statuses, {})[0]}
        else:
            got = {x["violation"] for x in check_docket([rec])}
        if kind == "docket" or expected:
            caught = expected.issubset(got)
        else:
            caught = not got  # clean control must produce nothing
        status = "PASS" if caught else "FAIL"
        if not caught:
            ok = False
        print(f"[{status}] fixture {name}: expected {sorted(expected) or 'NO violations'}; got {sorted(got)}")
    print("FIXTURES:", "ALL PASS" if ok else "FAILURE — checker is incomplete")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--grid", type=Path, help="path to bsd_obligation_grid.json")
    ap.add_argument("--docket", type=Path, help="optional docket JSON (list of entries)")
    ap.add_argument("--fixtures", action="store_true", help="run embedded incident self-tests")
    args = ap.parse_args(argv)

    if args.fixtures:
        return run_fixtures()
    if not args.grid:
        ap.error("--grid is required unless --fixtures")

    grid = json.loads(args.grid.read_text())
    violations, info = check_grid(grid)
    if args.docket:
        docket = json.loads(args.docket.read_text())
        entries = docket if isinstance(docket, list) else docket.get("entries", [])
        violations.extend(check_docket(entries))

    out = {"violations": violations, "informational": info,
           "hard_fail": bool(violations),
           "scope": "BSD-lane status/provenance reporting only; external-framework claims out of scope"}
    json.dump(out, sys.stdout, indent=1)
    print(file=sys.stdout)
    print(f"cells checked; violations: {len(violations)}; informational: {len(info)}", file=sys.stderr)
    for v in violations:
        print(f"  VIOLATION [{v['violation']}] {v['cell']}: {v['reason']}", file=sys.stderr)
    for i in info:
        print(f"  info [{i['info']}] {i['cell']}: {i['reason']}", file=sys.stderr)
    # HARD FAIL (owner decision): any violation blocks
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())