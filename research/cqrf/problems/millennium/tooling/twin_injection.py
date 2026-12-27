"""Twin-injection recall check for the BSD Phase 1 minimality and saturation fixes.

Synthetic twins are injected to test that the fixed instrument catches the defects the
previous version missed. This is a recall check (does the detector catch injected bad
cases), not a survey and not a proof.

Fixtures:

  * minimality twins (caught by short_model_is_minimal -> gp ellglobalred[2][1] > 1):
      - (-11, 6) and (-16, 16): translation-type non-minimal short models. The old
        pure-scaling predicate accepted both because 2^4 does not divide a or 2^6 does
        not divide b; PARI/GP ellglobalred gives scaling u = 2.
      - (16, 64): the minimal curve y^2 = x^3 + x + 1 scaled by u = 2 (a' = u^4 a,
        b' = u^6 b). PARI/GP gives u = 2. The coefficients lie outside the R=10 survey
        box; this is a fixture only, not a radius expansion.
  * index-3 regulator twins (caught by ellsaturation before the height matrix):
      - (-8, 4) and (-7, -2): former R=10 curves whose raw ellrank points give the
        quotient 1/9 (sqrt 1/3) and whose ellsaturation points give 1 (sqrt 1/1).

For each fixture the report records the old pure-scaling predicate, gp scaling u,
short_model_is_minimal, whether the fixed filter rejects the model, and, for the
index-3 twins, the unsaturated and saturated regulators and the quotient before and
after saturation. Each record carries `caught`, and the report carries `all_caught`.

Nothing here establishes BSD or computes Sha; ledger status is unchanged.

Usage:
  python3.14 -m research.cqrf.problems.millennium.tooling.twin_injection --write
  python3.14 -m research.cqrf.problems.millennium.tooling.twin_injection --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from research.cqrf.problems.millennium.tooling import bsd_leading_coefficient as B
from research.cqrf.problems.millennium.tooling.minimality_audit import (
    old_pure_scaling_predicate,
)

OUT = Path(__file__).resolve().parents[1] / "evidence" / "bsd_twin_injection.json"
SCHEMA_VERSION = "BSD-TWIN-INJECTION-1.0"
GP = shutil.which("gp") or "/opt/homebrew/bin/gp"

FIXTURES: List[Dict[str, Any]] = [
    {
        "name": "translation_nonminimal_m11_6",
        "kind": "minimality",
        "a": -11,
        "b": 6,
        "description": (
            "short model y^2 = x^3 - 11x + 6 is not globally minimal: gp ellglobalred "
            "scaling u = 2. The old pure-scaling predicate accepted it (2^4 does not "
            "divide -11 and 2^6 does not divide 6)."
        ),
    },
    {
        "name": "translation_nonminimal_m16_16",
        "kind": "minimality",
        "a": -16,
        "b": 16,
        "description": (
            "short model y^2 = x^3 - 16x + 16 is not globally minimal: gp ellglobalred "
            "scaling u = 2. The old pure-scaling predicate accepted it."
        ),
    },
    {
        "name": "pure_scaled_1_1_by_u2",
        "kind": "minimality",
        "a": 16,
        "b": 64,
        "constructed_from": {"a": 1, "b": 1, "u": 2,
                             "rule": "a' = u^4 * a, b' = u^6 * b"},
        "description": (
            "minimal curve (1, 1) scaled by u = 2 to (16, 64); gp ellglobalred scaling "
            "u = 2. Outside the [-10, 10] survey box; fixture only."
        ),
    },
    {
        "name": "index3_regulator_m8_4",
        "kind": "index3_regulator",
        "a": -8,
        "b": 4,
        "description": (
            "former R=10 quotient 1/9 (conductor 404, rank 1): raw ellrank points give "
            "quotient 1/9 and ellsaturation points give 1."
        ),
    },
    {
        "name": "index3_regulator_m7_m2",
        "kind": "index3_regulator",
        "a": -7,
        "b": -2,
        "description": (
            "former R=10 quotient 1/9 (conductor 316, rank 1): raw ellrank points give "
            "quotient 1/9 and ellsaturation points give 1."
        ),
    },
]


# ---------------------------------------------------------------- helpers

def digest_body(doc: Dict[str, Any]) -> str:
    """Canonical sha256 over the document without digest/generatedAt."""
    body = {k: v for k, v in doc.items() if k not in ("digest", "generatedAt")}
    return hashlib.sha256(
        json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def gp_available() -> bool:
    return bool(GP and Path(GP).exists()) or shutil.which("gp") is not None


def gp_version() -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write('printf("VER\\t%d.%d.%d\\n", version()[1], version()[2], version()[3]);\n')
        path = f.name
    proc = subprocess.run([GP, "-q", path], capture_output=True, text=True, timeout=60)
    for line in proc.stdout.splitlines():
        if line.startswith("VER\t"):
            return line.split("\t")[1]
    raise RuntimeError(f"gp version() query failed: {proc.stderr[-500:]}")


# ---------------------------------------------------------------- gp: raw regulators

def build_raw_regulator_script(pairs: List[Tuple[int, int]]) -> str:
    """One flat block per curve printing the regulator of raw ellrank points only."""
    lines = ["default(realprecision, 80);"]
    for a, b in pairs:
        lines.append(
            "{my(E,rk,L,H,reg);"
            f"E=ellinit([0,0,0,{a},{b}]);rk=ellrank(E);L=rk[4];reg=1;"
            "if(#L>0,H=matrix(#L,#L,i,j,ellheight(E,L[i],L[j]));reg=matdet(H));"
            f'printf("RAW\\t{a}\\t{b}\\t%d\\t%s\\n",#L,Str(reg));}}'
        )
    return "\n".join(lines) + "\n"


def raw_regulators(pairs: List[Tuple[int, int]], timeout: int = 600) -> Dict[Tuple[int, int], dict]:
    """Unsaturated regulator (height determinant of raw ellrank(E)[4]) per pair."""
    if not pairs:
        return {}
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(build_raw_regulator_script(pairs))
        path = f.name
    proc = subprocess.run([GP, "-q", path], capture_output=True, text=True, timeout=timeout)
    found: Dict[Tuple[int, int], dict] = {}
    for line in proc.stdout.splitlines():
        p = line.split("\t")
        if len(p) == 5 and p[0] == "RAW":
            found[(int(p[1]), int(p[2]))] = {
                "n_points": int(p[3]),
                "regulator_raw": p[4],
            }
    absent = [pair for pair in pairs if pair not in found]
    if absent:
        raise RuntimeError(
            f"gp returned no raw regulator for {len(absent)} of {len(pairs)} pairs "
            f"(e.g. {absent[:5]}); stderr tail: {proc.stderr[-2000:]}"
        )
    return found


# ---------------------------------------------------------------- report assembly

def build() -> Dict[str, Any]:
    """Compute the live twin-injection recall report."""
    if not gp_available():
        raise RuntimeError("PARI/GP (gp) is required for the twin-injection check")
    pairs = [(fx["a"], fx["b"]) for fx in FIXTURES]
    u_map = B.minimality_u(pairs)
    version = gp_version()

    index_fixtures = [fx for fx in FIXTURES if fx["kind"] == "index3_regulator"]
    index_pairs = [(fx["a"], fx["b"]) for fx in index_fixtures]
    after_rows: Dict[Tuple[int, int], dict] = {}
    if index_pairs:
        # module's build_gp_script/run_gp: ellsaturation(E, L, 100) before the height matrix
        version_gp, rows = B.run_gp(B.build_gp_script(index_pairs),
                                    expected=len(index_pairs), timeout=900)
        version = version_gp or version
        after_rows = {(r["a"], r["b"]): r for r in rows}
    raw = raw_regulators(index_pairs) if index_pairs else {}

    records: List[Dict[str, Any]] = []
    for fx in FIXTURES:
        a, b = fx["a"], fx["b"]
        old_minimal = old_pure_scaling_predicate(a, b)
        gp_u = u_map[(a, b)]
        fixed_minimal = B.short_model_is_minimal(a, b)
        fixed_rejects = not fixed_minimal

        rec: Dict[str, Any] = {
            "name": fx["name"],
            "kind": fx["kind"],
            "a": a,
            "b": b,
            "description": fx["description"],
            "old_scaling_predicate_minimal": old_minimal,
            "old_predicate_would_accept": old_minimal,
            "gp_u": gp_u,
            "short_model_is_minimal": fixed_minimal,
            "fixed_filter_rejects": fixed_rejects,
        }
        if "constructed_from" in fx:
            rec["constructed_from"] = fx["constructed_from"]

        if fx["kind"] == "minimality":
            # caught when the fixed minimality filter rejects a model gp says is not minimal
            caught = fixed_rejects and gp_u > 1
            rec.update({
                "detector": "short_model_is_minimal",
                "caught": bool(caught),
            })
        else:
            row = after_rows[(a, b)]
            raw_rec = raw[(a, b)]
            omega, detail = B.real_period(a, b)

            # Before: same row, but the regulator of raw ellrank points (no saturation)
            before_row = dict(row)
            before_row["regulator_of_returned_points"] = raw_rec["regulator_raw"]
            before = B.leading_coefficient(before_row, omega, detail)
            after = B.leading_coefficient(row, omega, detail)

            with B._working_precision():
                ratio = (B._parse(raw_rec["regulator_raw"])
                         / B._parse(row["regulator_of_returned_points"]))
                ratio_is_9 = bool(abs(ratio - 9) < B._parse("1e-20"))

            caught = (
                before["sha_is_rational_square"]
                and not before["sha_is_integer_square"]
                and before["sha_predicted_sqrt"] == "1/3"
                and after["sha_is_integer_square"]
                and after["sha_predicted_sqrt"] == "1/1"
                and ratio_is_9
            )
            rec.update({
                "detector": "ellsaturation_regulator",
                "conductor": row["conductor"],
                "rank": row["rank"],
                "torsion_order": row["torsion_order"],
                "tamagawa_product": row["tamagawa_product"],
                "unsaturated_point_count": raw_rec["n_points"],
                "regulator_unsaturated": raw_rec["regulator_raw"],
                "regulator_saturated": row["regulator_of_returned_points"],
                "regulator_ratio_unsaturated_over_saturated": B._fmt(ratio),
                "regulator_ratio_is_9": ratio_is_9,
                "quotient_unsaturated": before["sha_predicted"],
                "quotient_unsaturated_enclosure": before["sha_predicted_enclosure"],
                "quotient_unsaturated_sqrt": before["sha_predicted_sqrt"],
                "quotient_unsaturated_is_rational_square": before["sha_is_rational_square"],
                "quotient_unsaturated_is_integer_square": before["sha_is_integer_square"],
                "quotient_saturated": after["sha_predicted"],
                "quotient_saturated_enclosure": after["sha_predicted_enclosure"],
                "quotient_saturated_sqrt": after["sha_predicted_sqrt"],
                "quotient_saturated_is_integer_square": after["sha_is_integer_square"],
                "real_period_enclosure": after["real_period_enclosure"],
                "caught": bool(caught),
            })
        records.append(rec)

    all_caught = all(r["caught"] for r in records)
    min_twins = [r for r in records if r["kind"] == "minimality"]
    idx_twins = [r for r in records if r["kind"] == "index3_regulator"]
    summary = {
        "total": len(records),
        "caught": sum(1 for r in records if r["caught"]),
        "all_caught": all_caught,
        "minimality_twins": len(min_twins),
        "minimality_caught": sum(1 for r in min_twins if r["caught"]),
        "index3_twins": len(idx_twins),
        "index3_caught": sum(1 for r in idx_twins if r["caught"]),
    }

    body: Dict[str, Any] = {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "scope": {
            "whatThisIs": (
                "twin-injection recall check for the BSD Phase 1 minimality and "
                "saturation detectors"
            ),
            "fixtures": (
                "synthetic minimality twins (translation-type and a pure u=2 scaling) "
                "and index-3 regulator twins"
            ),
            "surveyBoxNotice": (
                "(-16, 16) and (16, 64) lie outside the [-10, 10] survey box; they are "
                "fixtures only and do not expand the survey radius"
            ),
            "doesNotEstablish": [
                "BSD",
                "#Sha",
                "any radius expansion",
                "that the finite survey family is complete",
            ],
        },
        "tooling": {
            "gpBinary": GP,
            "gpVersion": version,
            "methods": [
                "PARI/GP ellglobalred (minimality scaling u)",
                "PARI/GP ellrank (raw points)",
                "PARI/GP ellsaturation(E, L, 100) (saturated points)",
                "PARI/GP ellheight (height pairing determinant)",
                "bsd_leading_coefficient.build_gp_script/run_gp/real_period/"
                "leading_coefficient (quotient before/after)",
            ],
        },
        "fixtures": records,
        "summary": summary,
        "all_caught": all_caught,
        "establishes": (
            f"On {summary['caught']} of {summary['total']} injected twins the fixed "
            f"detector catches the injected defect: {summary['minimality_caught']} of "
            f"{summary['minimality_twins']} minimality twins are rejected by "
            f"short_model_is_minimal (gp scaling u = 2), and "
            f"{summary['index3_caught']} of {summary['index3_twins']} index-3 regulator "
            f"twins move from quotient 1/9 (sqrt 1/3) before ellsaturation to 1 (sqrt "
            f"1/1) after it, with regulator ratio 9."
        ),
        "doesNotEstablish": (
            "This does not establish BSD or #Sha. A recall check on five fixtures "
            "shows the fixed instrument catches the injected minimality and saturation "
            "defects; it says nothing about defects not represented here, and does not "
            "justify a radius expansion. The quotient remains #Sha_pred under BSD."
        ),
    }
    body["validation"] = validate(body)
    body["digest"] = digest_body(body)
    return body


# ---------------------------------------------------------------- validation / receipt

def validate(doc: Dict[str, Any]) -> List[str]:
    errs: List[str] = []
    fixtures = doc.get("fixtures", [])
    if len(fixtures) != len(FIXTURES):
        errs.append(f"expected {len(FIXTURES)} fixtures, found {len(fixtures)}")
    names = {fx["name"] for fx in FIXTURES}
    got_names = {r.get("name") for r in fixtures}
    if got_names != names:
        errs.append(f"fixture names mismatch: {sorted(names ^ got_names)}")
    for r in fixtures:
        if r.get("kind") == "minimality":
            if not (r.get("gp_u", 0) > 1):
                errs.append(f"{r.get('name')}: expected gp_u > 1")
            if r.get("short_model_is_minimal") is not False:
                errs.append(f"{r.get('name')}: expected short_model_is_minimal false")
            if r.get("fixed_filter_rejects") is not True:
                errs.append(f"{r.get('name')}: expected fixed filter reject")
            if r.get("caught") is not True:
                errs.append(f"{r.get('name')}: minimality twin not caught")
        elif r.get("kind") == "index3_regulator":
            if r.get("gp_u") != 1:
                errs.append(f"{r.get('name')}: expected gp_u == 1")
            if r.get("short_model_is_minimal") is not True:
                errs.append(f"{r.get('name')}: expected minimal model")
            if r.get("quotient_unsaturated_sqrt") != "1/3":
                errs.append(f"{r.get('name')}: expected unsaturated sqrt 1/3")
            if r.get("quotient_saturated_sqrt") != "1/1":
                errs.append(f"{r.get('name')}: expected saturated sqrt 1/1")
            if r.get("regulator_ratio_is_9") is not True:
                errs.append(f"{r.get('name')}: expected regulator ratio 9")
            if r.get("caught") is not True:
                errs.append(f"{r.get('name')}: index-3 twin not caught")
        else:
            errs.append(f"{r.get('name')}: unknown kind {r.get('kind')!r}")
    if doc.get("all_caught") is not True:
        errs.append("all_caught is not true")
    if doc.get("summary", {}).get("all_caught") is not True:
        errs.append("summary.all_caught is not true")
    if not doc.get("doesNotEstablish"):
        errs.append("doesNotEstablish is empty")
    if "does not establish bsd" not in doc.get("doesNotEstablish", "").lower():
        errs.append("doesNotEstablish must state it does not establish BSD")
    return errs


def write() -> Dict[str, Any]:
    doc = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return doc


def check(live: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if not OUT.exists():
        return {"ok": False, "reason": "receipt missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = live if live is not None else build()
    drift: List[str] = []
    if stored.get("digest") != live["digest"]:
        drift.append("digest")
    if stored.get("schemaVersion") != live["schemaVersion"]:
        drift.append("schemaVersion")
    if stored.get("all_caught") is not True:
        drift.append("stored_all_caught")
    return {
        "ok": not drift and not live["validation"],
        "drift": drift,
        "errors": live["validation"],
        "digest": live["digest"],
        "stored_digest": stored.get("digest"),
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--write", action="store_true",
                    help="write evidence/bsd_twin_injection.json")
    ap.add_argument("--check", action="store_true",
                    help="rebuild, compare digest with stored receipt, do not write")
    args = ap.parse_args(argv)
    if args.check:
        result = check()
        print(json.dumps(result, ensure_ascii=False, indent=1))
        return 0 if result["ok"] else 1
    doc = write() if args.write else build()
    summary = {
        "schemaVersion": doc["schemaVersion"],
        "summary": doc["summary"],
        "all_caught": doc["all_caught"],
        "validation": doc["validation"],
        "digest": doc["digest"][:16],
        "fixtures": [
            {k: f[k] for k in (
                "name", "kind", "a", "b", "old_scaling_predicate_minimal",
                "gp_u", "short_model_is_minimal", "fixed_filter_rejects", "caught",
                "quotient_unsaturated_sqrt", "quotient_saturated_sqrt",
                "regulator_ratio_is_9",
            ) if k in f}
            for f in doc["fixtures"]
        ],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0 if not doc["validation"] else 1


if __name__ == "__main__":
    sys.exit(main())
