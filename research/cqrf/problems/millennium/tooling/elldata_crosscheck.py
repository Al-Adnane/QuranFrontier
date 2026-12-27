"""External cross-check of the R=10 BSD family against local Cremona `elldata`.

For every non-singular curve y^2 = x^3 + a*x + b with a, b in [-10, 10] (438 pairs)
this queries PARI/GP 2.19.1's local Cremona database (the 500 `ell*.gz` files under
`/opt/homebrew/share/pari/elldata`, package version 20210301) and compares:

  * conductor/name: script `ellglobalred(E)[1]` vs the conductor encoded in the table
    name and the conductor of the table's minimal model;
  * rank: script `ellrank(E)[1]` vs the number of free generators in the table record;
  * torsion: script `elltors(E)[1]` vs `elltors` computed from the table's minimal model;
  * Tamagawa product: script `ellglobalred(E)[3]` vs `ellglobalred` computed from the
    table's minimal model.

What the compact elldata table actually records, and what it does not: PARI's `ellsearch`
returns `[name, [a1,a2,a3,a4,a6], G]` and `ellidentify` returns `[[name, M, G], C]`, where
`G` is a Z-basis of the free part of E(Q). The table stores no torsion order, no Tamagawa
product and no Sha order. Torsion and Tamagawa are therefore compared against values
computed by PARI from the table's minimal-model equation, and that provenance is recorded
in the JSON; the table itself does not supply those fields. Sha order is not compared
because the table does not list it.

Also reports what the table records for `571b1` (plan claim: Sha = 4) and `389a1` (the
known index-3 regulator example): name, minimal model, rank from G, and the free-part
generators. The table records no Sha order for 571b1.

This checks the instrument against a third-party table; it does not establish BSD.
BSD stays OPEN.

Usage:
  python3.14 -m research.cqrf.problems.millennium.tooling.elldata_crosscheck --write
  python3.14 -m research.cqrf.problems.millennium.tooling.elldata_crosscheck --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

OUT = Path(__file__).resolve().parents[1] / "evidence" / "bsd_elldata_crosscheck.json"
SCHEMA_VERSION = "BSD-ELLDATA-XCHECK-1.0"
RADIUS = 10
GP = shutil.which("gp") or "/opt/homebrew/bin/gp"
ELDDATA_DIR = Path("/opt/homebrew/share/pari/elldata")
SPECIAL_CURVES = ("571b1", "389a1")

TABLE_FIELD_AVAILABILITY: Dict[str, Any] = {
    "exposed_by_elldata": ["name", "minimal_model [a1,a2,a3,a4,a6]", "mw_free_basis G"],
    "derivable_from_record": ["conductor (from name and from minimal model)",
                              "rank (= number of generators in G)"],
    "not_exposed_by_elldata": ["torsion_order", "tamagawa_product", "sha_order"],
    "help": ("PARI/GP 2.19.1 ?ellsearch: [N, [a1,a2,a3,a4,a6], G]; "
             "?ellidentify: [[N, M, G], C]; G is a Z-basis of the free part of E(Q)."),
}

COMPARISON_BASIS = {
    "conductor": "script ellglobalred(E)[1] vs conductor from table name and ellglobalred(M)[1]",
    "rank": "script ellrank(E)[1] vs number of generators in table G",
    "torsion": ("script elltors(E)[1] vs PARI elltors on the table's minimal model M "
                "(elldata does not record torsion)"),
    "tamagawa_product": ("script ellglobalred(E)[3] vs PARI ellglobalred on the table's "
                         "minimal model M[3] (elldata does not record Tamagawa product)"),
    "sha_order": "not compared: compact elldata records no Sha order",
}

SPECIAL_NOTES = {
    "571b1": (
        "The plan says Sha = 4 for 571b1. The local Cremona elldata record for 571b1 "
        "records only name, minimal model [0,1,1,-4,2] and the free-part basis "
        "G = [[1,0],[0,1]]: rank 2, and no Sha order, torsion order or Tamagawa product. "
        "The Sha = 4 claim is therefore not present in the table and cannot be confirmed "
        "from elldata; torsion 1 and Tamagawa product 1 appear under "
        "derived_from_table_model only because PARI computes them from the table model."
    ),
    "389a1": (
        "Known index-3 regulator example (bsd_leading_coefficient docstring: ellrank "
        "points generate an index-3 sublattice). The table gives rank 2 with free-part "
        "generators [[0,0],[1,0]]. Torsion is not recorded by elldata; PARI's elltors on "
        "the table model gives order 1, and ellglobalred gives conductor 389 and Tamagawa "
        "product 1. Those derived values are labelled separately from the table record."
    ),
}


# ---------------------------------------------------------------- family / helpers

def is_singular(a: int, b: int) -> bool:
    """y^2 = x^3 + a x + b is singular iff 4a^3 + 27b^2 == 0."""
    return 4 * a**3 + 27 * b**2 == 0


def family(radius: int = RADIUS) -> List[Tuple[int, int]]:
    """All non-singular coefficient pairs in [-radius, radius]^2 (438 at radius 10)."""
    return [(a, b) for a in range(-radius, radius + 1)
            for b in range(-radius, radius + 1)
            if not is_singular(a, b)]


def parse_name_conductor(name: str) -> Optional[int]:
    """Cremona name '571b1' -> conductor 571; None if no leading integer."""
    m = re.match(r"^\s*(\d+)", name or "")
    return int(m.group(1)) if m else None


def parse_gp_json(raw: str) -> Any:
    """Parse a GP list that is also JSON (integer vectors/matrices); else None."""
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return None


def digest_body(doc: Dict[str, Any]) -> str:
    """Canonical sha256 over the document without digest/generatedAt."""
    body = {k: v for k, v in doc.items() if k not in ("digest", "generatedAt")}
    return hashlib.sha256(
        json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def gp_and_elldata_available() -> bool:
    return bool(GP and Path(GP).exists() and ELDDATA_DIR.is_dir())


# ---------------------------------------------------------------- PARI/GP scripts

def build_gp_script(pairs: List[Tuple[int, int]]) -> str:
    """Flat GP blocks (one per curve; no loops) printing one ROW per curve.

    ROW fields (tab separated):
    ROW a b conductor torsion tamagawa rank_lower rank_upper matched
        table_name table_model table_free_basis table_rank
        table_conductor table_torsion table_tamagawa
    """
    lines = ["default(realprecision, 38);"]
    for a, b in pairs:
        block = (
            "{my(E,id,g,T,rk,name,model,G,tabE,table_cond,table_tors,table_tam,"
            "gen_count,matched);"
            f"E=ellinit([0,0,0,{a},{b}]);"
            "g=ellglobalred(E);T=elltors(E);rk=ellrank(E);"
            "id=iferr(ellidentify(E), E, 0);"
            'matched=0;name="";model="";G="[]";gen_count=0;'
            "table_cond=-1;table_tors=-1;table_tam=-1;"
            'if(type(id)=="t_VEC" && #id>0,'
            "name=id[1][1];model=Str(id[1][2]);G=Str(id[1][3]);gen_count=#id[1][3];"
            "tabE=ellinit(id[1][2]);table_cond=ellglobalred(tabE)[1];"
            "table_tors=elltors(tabE)[1];table_tam=ellglobalred(tabE)[3];matched=1);"
            "printf(\"ROW\\t%d\\t%d\\t%d\\t%d\\t%d\\t%d\\t%d\\t%d\\t%s\\t%s\\t%s\\t"
            "%d\\t%d\\t%d\\t%d\\n\","
            f"{a},{b},g[1],T[1],g[3],rk[1],rk[2],matched,name,model,G,gen_count,"
            "table_cond,table_tors,table_tam);"
            "}"
        )
        lines.append(block)
    return "\n".join(lines) + "\n"


def build_special_gp_script(names: Tuple[str, ...] = SPECIAL_CURVES) -> str:
    """Look up named table curves with ellsearch and collect their raw table records."""
    lines = ["default(realprecision, 38);"]
    for name in names:
        block = (
            f'{{my(r,E,g,T,rk);r=ellsearch("{name}");E=ellinit(r[2]);'
            "g=ellglobalred(E);T=elltors(E);rk=ellrank(E);"
            "printf(\"SPEC\\t%s\\t%s\\t%s\\t%d\\t%d\\t%d\\t%d\\t%d\\t%d\\t%s\\t%s\\n\","
            f'"{name}",Str(r[2]),Str(r[3]),#r[3],g[1],T[1],g[3],rk[1],rk[2],'
            "Str(T),Str(g));"
            "}"
        )
        lines.append(block)
    return "\n".join(lines) + "\n"


def run_gp_script(script: str, timeout: int = 600) -> Tuple[str, List[str]]:
    """Run a GP script; return (stdout lines, stderr). Raises on non-zero exit."""
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    proc = subprocess.run([GP, "-q", path], capture_output=True, text=True,
                          timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(f"gp exited {proc.returncode}: {proc.stderr[-2000:]}")
    return proc.stdout, proc.stderr.splitlines()


def gp_version() -> str:
    """PARI/GP version string, e.g. '2.19.1'."""
    proc = subprocess.run([GP, "--version-short"], capture_output=True, text=True,
                          timeout=60)
    out = proc.stdout.strip()
    if proc.returncode == 0 and out and len(out.split()) == 1 and out[0].isdigit():
        return out
    proc = subprocess.run([GP, "-q"], input="print(version())", capture_output=True,
                          text=True, timeout=60)
    m = re.search(r"\[\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\]", proc.stdout)
    return ".".join(m.groups()) if m else "unknown"


# ---------------------------------------------------------------- parsing

def parse_gp_rows(stdout: str) -> List[Dict[str, Any]]:
    """Parse ROW lines from the family GP output into typed dicts."""
    rows: List[Dict[str, Any]] = []
    for line in stdout.splitlines():
        p = line.split("\t")
        if len(p) == 16 and p[0] == "ROW":
            rows.append({
                "a": int(p[1]),
                "b": int(p[2]),
                "conductor": int(p[3]),
                "torsion_order": int(p[4]),
                "tamagawa_product": int(p[5]),
                "rank": int(p[6]),
                "rank_upper_bound": int(p[7]),
                "matched": int(p[8]) == 1,
                "table_name": p[9],
                "table_model": p[10],
                "table_mw_free_basis": p[11],
                "table_rank": int(p[12]),
                "table_conductor": int(p[13]),
                "table_torsion_order": int(p[14]),
                "table_tamagawa_product": int(p[15]),
            })
    return rows


def parse_special_rows(stdout: str) -> List[Dict[str, Any]]:
    """Parse SPEC lines from the special-curve GP output."""
    rows: List[Dict[str, Any]] = []
    for line in stdout.splitlines():
        p = line.split("\t")
        if len(p) == 12 and p[0] == "SPEC":
            rows.append({
                "name": p[1],
                "model_raw": p[2],
                "free_basis_raw": p[3],
                "generator_count": int(p[4]),
                "conductor": int(p[5]),
                "torsion_order": int(p[6]),
                "tamagawa_product": int(p[7]),
                "rank_lower": int(p[8]),
                "rank_upper": int(p[9]),
                "torsion_raw": p[10],
                "globalred_raw": p[11],
            })
    return rows


def compare_rows(rows: List[Dict[str, Any]],
                 pairs: List[Tuple[int, int]]) -> Dict[str, Any]:
    """Compare script values against table records for all pairs in `pairs`."""
    by_pair = {(r["a"], r["b"]): r for r in rows}
    mismatches: List[Dict[str, Any]] = []
    unmatched: List[Dict[str, Any]] = []
    counts = {
        "curves_in_family": len(pairs),
        "matched_in_table": 0,
        "matched_by_conductor": 0,
        "unmatched_in_table": 0,
        "conductor_matches": 0,
        "conductor_mismatches": 0,
        "rank_matches": 0,
        "rank_mismatches": 0,
        "torsion_matches": 0,
        "torsion_mismatches": 0,
        "tamagawa_matches": 0,
        "tamagawa_mismatches": 0,
        "sha_order_records_in_table": 0,
    }
    for a, b in pairs:
        r = by_pair.get((a, b))
        if r is None:
            unmatched.append({"a": a, "b": b, "conductor": None,
                              "reason": "no row returned by gp"})
            continue
        if not r["matched"]:
            unmatched.append({"a": a, "b": b, "conductor": r["conductor"],
                              "reason": "not found by ellidentify"})
            continue
        counts["matched_in_table"] += 1
        name_cond = parse_name_conductor(r["table_name"])
        cond_ok = (r["conductor"] == r["table_conductor"] == name_cond)
        if cond_ok:
            counts["conductor_matches"] += 1
            counts["matched_by_conductor"] += 1
        else:
            counts["conductor_mismatches"] += 1
            mismatches.append({
                "a": a, "b": b, "conductor": r["conductor"],
                "table_name": r["table_name"], "field": "conductor",
                "script": r["conductor"],
                "table": {"name_conductor": name_cond,
                          "model_conductor": r["table_conductor"]},
            })
        if r["rank"] == r["table_rank"]:
            counts["rank_matches"] += 1
        else:
            counts["rank_mismatches"] += 1
            mismatches.append({
                "a": a, "b": b, "conductor": r["conductor"],
                "table_name": r["table_name"], "field": "rank",
                "script": r["rank"], "table": r["table_rank"],
            })
        if r["torsion_order"] == r["table_torsion_order"]:
            counts["torsion_matches"] += 1
        else:
            counts["torsion_mismatches"] += 1
            mismatches.append({
                "a": a, "b": b, "conductor": r["conductor"],
                "table_name": r["table_name"], "field": "torsion_order",
                "script": r["torsion_order"],
                "table": r["table_torsion_order"],
                "table_basis": "PARI elltors on table minimal model",
            })
        if r["tamagawa_product"] == r["table_tamagawa_product"]:
            counts["tamagawa_matches"] += 1
        else:
            counts["tamagawa_mismatches"] += 1
            mismatches.append({
                "a": a, "b": b, "conductor": r["conductor"],
                "table_name": r["table_name"], "field": "tamagawa_product",
                "script": r["tamagawa_product"],
                "table": r["table_tamagawa_product"],
                "table_basis": "PARI ellglobalred on table minimal model",
            })
    counts["unmatched_in_table"] = len(unmatched)
    return {"counts": counts, "mismatches": mismatches, "unmatched": unmatched}


def build_special_records(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Shape the raw special-curve rows into table-record vs derived sections."""
    by_name = {r["name"]: r for r in rows}
    out: Dict[str, Any] = {}
    for name in SPECIAL_CURVES:
        r = by_name.get(name)
        if r is None:
            out[name] = {"error": "not returned by ellsearch"}
            continue
        model = parse_gp_json(r["model_raw"])
        basis = parse_gp_json(r["free_basis_raw"])
        out[name] = {
            "table_record": {
                "name": r["name"],
                "minimal_model_raw": r["model_raw"],
                "minimal_model": model,
                "mw_free_basis_raw": r["free_basis_raw"],
                "mw_free_basis": basis,
                "conductor_from_name": parse_name_conductor(r["name"]),
                "rank_from_generator_count": r["generator_count"],
                "absent_fields": ["torsion_order", "tamagawa_product", "sha_order"],
            },
            "derived_from_table_model": {
                "basis": "PARI computations on the table's minimal model equation; "
                         "not recorded by elldata",
                "conductor": r["conductor"],
                "torsion_order": r["torsion_order"],
                "tamagawa_product": r["tamagawa_product"],
                "rank_lower": r["rank_lower"],
                "rank_upper": r["rank_upper"],
                "torsion_raw": r["torsion_raw"],
                "globalred_raw": r["globalred_raw"],
            },
            "note": SPECIAL_NOTES[name],
        }
    return out


# ---------------------------------------------------------------- build / check

def lookup_specials() -> Dict[str, Any]:
    stdout, _ = run_gp_script(build_special_gp_script(), timeout=120)
    return build_special_records(parse_special_rows(stdout))


def validate(doc: Dict[str, Any]) -> List[str]:
    errs: List[str] = []
    c = doc.get("counts", {})
    if c.get("curves_in_family") != len(family()):
        errs.append("curves_in_family does not match family()")
    if c.get("matched_in_table", 0) + c.get("unmatched_in_table", 0) != c.get("curves_in_family"):
        errs.append("matched + unmatched != curves_in_family")
    for field in ("rank", "torsion", "tamagawa"):
        if c.get(f"{field}_matches", 0) + c.get(f"{field}_mismatches", 0) != c.get("matched_in_table"):
            errs.append(f"{field} matches + mismatches != matched_in_table")
    expected_details = sum(c.get(f"{f}_mismatches", 0)
                           for f in ("conductor", "rank", "torsion", "tamagawa"))
    if len(doc.get("mismatches", [])) != expected_details:
        errs.append("mismatch detail count does not equal total mismatches")
    if "does not establish BSD" not in doc.get("note", ""):
        errs.append("note missing 'does not establish BSD'")
    for name in SPECIAL_CURVES:
        if name not in doc.get("specialCurves", {}):
            errs.append(f"special curve {name} missing")
        else:
            absent = doc["specialCurves"][name].get("table_record", {}).get("absent_fields", [])
            if "sha_order" not in absent:
                errs.append(f"special curve {name} must mark sha_order absent")
    return errs


def build() -> Dict[str, Any]:
    pairs = family(RADIUS)
    stdout, _ = run_gp_script(build_gp_script(pairs), timeout=600)
    rows = parse_gp_rows(stdout)
    if len(rows) != len(pairs):
        raise RuntimeError(f"gp returned {len(rows)} rows for {len(pairs)} pairs")
    cmp = compare_rows(rows, pairs)
    special = lookup_specials()
    gz_files = sorted(ELDDATA_DIR.glob("ell*.gz")) if ELDDATA_DIR.is_dir() else []
    body: Dict[str, Any] = {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "scope": {
            "family": "y^2 = x^3 + a x + b, a,b in [-10,10], non-singular",
            "radius": RADIUS,
            "whatThisIs": "cross-check of the BSD instrument against local Cremona elldata",
            "doesNotEstablish": ["BSD", "any proof of Sha order or rank equality"],
        },
        "tooling": {
            "gpBinary": GP,
            "gpVersion": gp_version(),
            "elldataPath": str(ELDDATA_DIR.resolve()) if ELDDATA_DIR.exists() else str(ELDDATA_DIR),
            "elldataGzFileCount": len(gz_files),
        },
        "coverage": {
            "radius": RADIUS,
            "pairs_in_family": len(pairs),
            "matched_in_table": cmp["counts"]["matched_in_table"],
            "unmatched_in_table": cmp["counts"]["unmatched_in_table"],
            "all_family_curves_found": cmp["counts"]["unmatched_in_table"] == 0,
            "min_conductor": min(r["conductor"] for r in rows),
            "max_conductor": max(r["conductor"] for r in rows),
            "note": ("Every R=10 family pair is checked; coverage is limited to the "
                     "local elldata 20210301 database, which contains all 438 curves."),
        },
        "tableFieldAvailability": TABLE_FIELD_AVAILABILITY,
        "comparisonBasis": COMPARISON_BASIS,
        "counts": cmp["counts"],
        "mismatches": cmp["mismatches"],
        "unmatched": cmp["unmatched"],
        "specialCurves": special,
        "note": ("This checks the computational instrument against a third-party table "
                 "(local Cremona elldata shipped with PARI/GP 2.19.1). It does not "
                 "establish BSD, does not prove rank equality, and does not compute Sha. "
                 "Torsion and Tamagawa product are not recorded in elldata; they are "
                 "compared against PARI values computed from the table's minimal model, "
                 "not read from a table column."),
    }
    body["validation"] = validate(body)
    body["digest"] = digest_body(body)
    return body


def write() -> Dict[str, Any]:
    doc = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return doc


def check() -> Dict[str, Any]:
    if not OUT.exists():
        return {"ok": False, "reason": "receipt missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = build()
    drift = []
    if stored.get("digest") != live["digest"]:
        drift.append("digest")
    if stored.get("schemaVersion") != live["schemaVersion"]:
        drift.append("schemaVersion")
    return {
        "ok": not drift and not live["validation"],
        "drift": drift,
        "errors": live["validation"],
        "digest": live["digest"],
        "stored_digest": stored.get("digest"),
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true",
                    help="write evidence/bsd_elldata_crosscheck.json")
    ap.add_argument("--check", action="store_true",
                    help="rebuild, compare digest with stored receipt, do not write")
    a = ap.parse_args(argv)
    if a.check:
        r = check()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    doc = write() if a.write else build()
    summary = {
        "schemaVersion": doc["schemaVersion"],
        "counts": doc["counts"],
        "validation": doc["validation"],
        "digest": doc["digest"][:16],
        "specialCurves": {
            k: {
                "table_record": v.get("table_record", {}),
                "derived_from_table_model": {
                    kk: vv for kk, vv in v.get("derived_from_table_model", {}).items()
                    if kk in ("conductor", "torsion_order", "tamagawa_product",
                              "rank_lower", "rank_upper")
                },
            } for k, v in doc["specialCurves"].items()
        },
    }
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0 if not doc["validation"] else 1


if __name__ == "__main__":
    sys.exit(main())
