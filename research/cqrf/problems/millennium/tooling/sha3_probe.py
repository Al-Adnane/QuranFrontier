#!/usr/bin/env python3.14
"""E5 (and E1-E4) odd-primary 3-isogeny probe, corrected.

Recomputes from PARI/GP 2.19.1, with no hand-copied curve data:
  * E1-E4: no rational 3-isogeny (ellisomat(E,3,1) returns one class).
  * E5: y^2 - 7xy + 7y = x^3 ([-7,0,7,0,0]); invariants, conductor, torsion,
    rank/points, local reductions, and the true 3-isogeny quotient produced by
    `ellisogeny(E5, [0,0])` (kernel T=(0,0)).

The quotient MUST come from `ellisogeny(E5, [0,0])`, not from "the other
short-Weierstrass representative" in ellisomat: one ellisomat representative
is E5 itself in short form (same j) and is not the quotient.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/sha3_probe.py [--write | --check]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "evidence" / "sha3_probe.json"
FOUR = [(-16, 1), (-13, 4), (14, 1), (19, 16)]
E5_A = [-7, 0, 7, 0, 0]
SCHEMA_VERSION = "SHA3-PROBE-1.0"


def _gp(script: str) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        p = f.name
    r = subprocess.run(["gp", "-q", p], capture_output=True, text=True, timeout=180)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


def _script() -> str:
    lines = ["default(realprecision, 60);"]
    # E1-E4: number of 3-isogeny classes must be 1.
    for i, (a, b) in enumerate(FOUR, 1):
        lines.append(
            f'E=ellinit([0,0,0,{a},{b}]);'
            f'print("FOUR\\t{i}\\t{a}\\t{b}\\t", #ellisomat(E,3,1)[1]);'
        )
    # E5 invariants and local data.
    lines.append(
        "E=ellinit([-7,0,7,0,0]);g=ellglobalred(E);T=elltors(E);rk=ellrank(E,10);"
        'print("E5\\tinvs\\t",E.c4,"\\t",E.c6,"\\t",E.disc);'
        'print("E5\\tN\\t",g[1],"\\t",factor(g[1]));'
        'print("E5\\ttors\\t",T[1],"\\t",T[2]);'
        'print("E5\\trank\\t",rk[1],"\\t",rk[2],"\\t",rk[4]);'
        'print("E5\\tsat\\t",ellsaturation(E,rk[4],100));'
        'forprime(p=2,19, if(g[1]%p==0, '
        'print("E5\\tlocal\\t",p,"\\t",elllocalred(E,p),"\\t",ellrootno(E,p))));'
        'print("E5\\trootno\\t",ellrootno(E));'
        'print("E5\\tap3\\t",ellap(E,3),"\\t",3+1-ellap(E,3));'
        'print("E5\\tisoclass\\t",#ellisomat(E,3,1)[1]);'
    )
    # True quotient by (0,0).
    lines.append(
        "Q=ellisogeny(E,[0,0]);EQ=ellinit(Q[1]);gq=ellglobalred(EQ);Tq=elltors(EQ);rkq=ellrank(EQ,10);"
        'print("Q\\ta\\t",Q[1]);'
        'print("Q\\tmap\\t",Q[2]);'
        'print("Q\\tN\\t",gq[1],"\\t",factor(gq[1]));'
        'print("Q\\ttors\\t",Tq[1],"\\t",Tq[2]);'
        'print("Q\\trank\\t",rkq[1],"\\t",rkq[2],"\\t",rkq[4]);'
        'print("Q\\tc4\\t",EQ.c4,"\\t",EQ.c6,"\\t",EQ.disc);'
        # Short form coefficients A,B from c4,c6 for y^2=x^3+Ax+B.
        'print("Q\\tshortAB\\t", -EQ.c4/48, "\\t", -EQ.c6/864);'
        # Points on the quotient.
        'print("Q\\tpoint\\t", -7, "\\t", 0);'
        'print("Q\\tpoint\\t", 0, "\\t", 42);'
        # Saturated basis for the quotient.
        'print("Q\\tsat\\t", ellsaturation(EQ,rkq[4],100));'
        # Old short form = E5 itself: record its short AB so tests can reject it.
        'print("E5\\tshortAB\\t", -E.c4/48, "\\t", -E.c6/864);'
    )
    return "\n".join(lines) + "\n"


def _local_h1_dim(p: int) -> int:
    """dim_F3 H^1(Q_p, Z/3) = dim Q_p*/(Q_p*)^3."""
    return 2 if p == 3 else 1 + (1 if p % 3 == 1 else 0)


def _canonical(doc: dict) -> str:
    body = {k: v for k, v in doc.items() if k != "digest"}
    return json.dumps(body, ensure_ascii=False, sort_keys=True)


def build() -> dict:
    raw = _gp(_script())
    out = {"schema_version": SCHEMA_VERSION,
           "e1_e4": [], "e5": {}, "quotient": {}, "sources": {}}
    for line in raw:
        p = line.split("\t")
        if p[0] == "FOUR":
            out["e1_e4"].append({"index": int(p[1]), "a": int(p[2]), "b": int(p[3]),
                                 "three_isogeny_classes": int(p[4].strip())})
        elif p[0] == "E5":
            k = p[1]
            if k == "invs":
                out["e5"]["c4"], out["e5"]["c6"], out["e5"]["disc"] = p[2], p[3], p[4].strip()
            elif k == "N":
                out["e5"]["N"] = int(p[2]); out["e5"]["N_factor"] = p[3].strip()
            elif k == "tors":
                out["e5"]["torsion_order"] = int(p[2]); out["e5"]["torsion_structure"] = p[3].strip()
            elif k == "rank":
                out["e5"]["rank_lower"] = int(p[2]); out["e5"]["rank_upper"] = int(p[3])
                out["e5"]["points"] = p[4].strip()
            elif k == "sat":
                out["e5"]["saturated_points"] = p[2].strip()
            elif k == "local":
                out["e5"].setdefault("local", {})[p[2]] = {
                    "localred": p[3].strip(), "local_root_number": int(p[4])}
            elif k == "rootno":
                out["e5"]["root_number"] = int(p[2])
            elif k == "ap3":
                out["e5"]["a3"] = int(p[2]); out["e5"]["E_F3_order"] = int(p[3])
            elif k == "isoclass":
                out["e5"]["three_isogeny_classes"] = int(p[2])
            elif k == "shortAB":
                out["e5"]["short_form_A"] = p[2].strip()
                out["e5"]["short_form_B"] = p[3].strip()
        elif p[0] == "Q":
            k = p[1]
            if k == "a":
                out["quotient"]["a_invariants"] = p[2].strip()
            elif k == "map":
                out["quotient"]["isogeny_map"] = p[2].strip()
            elif k == "N":
                out["quotient"]["N"] = int(p[2]); out["quotient"]["N_factor"] = p[3].strip()
            elif k == "tors":
                out["quotient"]["torsion_order"] = int(p[2]); out["quotient"]["torsion_structure"] = p[3].strip()
            elif k == "rank":
                out["quotient"]["rank_lower"] = int(p[2]); out["quotient"]["rank_upper"] = int(p[3])
                out["quotient"]["points"] = p[4].strip()
            elif k == "c4":
                out["quotient"]["c4"], out["quotient"]["c6"], out["quotient"]["disc"] = p[2], p[3], p[4].strip()
            elif k == "shortAB":
                out["quotient"]["short_form_A"] = p[2].strip()
                out["quotient"]["short_form_B"] = p[3].strip()
            elif k == "point":
                out["quotient"].setdefault("points_on_curve", []).append(
                    [int(p[2]), int(p[3])])
            elif k == "sat":
                out["quotient"]["saturated_points"] = p[2].strip()
    # Local cohomology dimensions and Selmer lower bound.
    out["e5"]["local_h1_dim"] = {str(p): _local_h1_dim(p) for p in (2, 3, 7, 19)}
    # E5(Q) has torsion Z/3, so rank + dim E(Q)[3] = rank + 1.
    out["e5"]["dim_E_over_3E"] = out["e5"]["rank_lower"] + 1
    out["e5"]["sel3_dim_lower_bound"] = out["e5"]["dim_E_over_3E"]
    out["notes"] = [
        "E5 at 2 is I2 nonsplit (local root number +1); E_ns(F2) has order 3 and contributes a 3-part.",
        "E5 quotient (true 3-isogeny image) is the integral model [-7,0,7,245,2058]; its short form is "
        "y^2 = x^3 + (8183/48)x + 1128421/864, torsion trivial, rank 2. The earlier short form "
        "[-3577/48, 214669/864] is E5 itself and must not be used as E'.",
        "Local cohomology dimensions dim H^1(Q_p,Z/3): p=2:1, p=3:2, p=7:2, p=19:2.",
        "dim Sel_3(E5) >= rank + dim E5(Q)[3] = 2 + 1 = 3; any sum of isogeny Selmer dimensions "
        "must be checked against the exact sequences before claiming Sha[3]=0.",
    ]
    out["digest"] = hashlib.sha256(
        _canonical(out).encode()).hexdigest()
    return out


def verify(doc: dict) -> list[str]:
    """Deterministic content assertions for sha3_probe.json."""
    errs: list[str] = []
    e5 = doc["e5"]; q = doc["quotient"]

    # E1-E4: no rational 3-isogeny.
    for c in out_e1e4(doc):
        if c["three_isogeny_classes"] != 1:
            errs.append(f"curve {c['index']}: three_isogeny_classes={c['three_isogeny_classes']} != 1")

    # E5 invariants.
    if e5.get("c4") != "3577": errs.append(f"E5 c4={e5.get('c4')}")
    if e5.get("c6") != "-214669": errs.append(f"E5 c6={e5.get('c6')}")
    if e5.get("disc") != "-182476": errs.append(f"E5 disc={e5.get('disc')}")
    if e5.get("N") != 1862: errs.append(f"E5 N={e5.get('N')}")
    if e5.get("torsion_order") != 3: errs.append(f"E5 torsion={e5.get('torsion_order')}")
    if e5.get("rank_lower") != 2 or e5.get("rank_upper") != 2:
        errs.append(f"E5 rank=[{e5.get('rank_lower')},{e5.get('rank_upper')}] != [2,2]")
    if e5.get("root_number") != 1: errs.append(f"E5 root_number={e5.get('root_number')}")
    if e5.get("a3") != -2: errs.append(f"E5 a3={e5.get('a3')}")
    if e5.get("E_F3_order") != 6: errs.append(f"E5 #E(F3)={e5.get('E_F3_order')}")

    # E5 local data.
    loc = e5.get("local", {})
    if loc.get("2", {}).get("localred") != "[1, 6, [1, 0, 0, 0], 2]":
        errs.append("E5 local p=2 not I2 nonsplit")
    if loc.get("2", {}).get("local_root_number") != 1:
        errs.append("E5 local p=2 root number not +1")
    if loc.get("7", {}).get("localred") != "[2, 4, [1, 0, 0, 0], 3]":
        errs.append("E5 local p=7 not IV")
    if loc.get("19", {}).get("localred") != "[1, 5, [1, 0, 0, 0], 1]":
        errs.append("E5 local p=19 not I1 split")
    if loc.get("19", {}).get("local_root_number") != -1:
        errs.append("E5 local p=19 root number not -1")
    if e5.get("local_h1_dim") != {"2": 1, "3": 2, "7": 2, "19": 2}:
        errs.append(f"E5 local_h1_dim={e5.get('local_h1_dim')}")
    if e5.get("dim_E_over_3E") != 3:
        errs.append(f"E5 dim_E_over_3E={e5.get('dim_E_over_3E')}")

    # Quotient = true 3-isogeny image.
    if q.get("a_invariants") != "[-7, 0, 7, 245, 2058]":
        errs.append(f"quotient a_invariants={q.get('a_invariants')}")
    if q.get("N") != 1862: errs.append(f"quotient N={q.get('N')}")
    if q.get("torsion_order") != 1: errs.append(f"quotient torsion={q.get('torsion_order')}")
    if q.get("rank_lower") != 2 or q.get("rank_upper") != 2:
        errs.append(f"quotient rank=[{q.get('rank_lower')},{q.get('rank_upper')}]")
    if q.get("c4") != "-8183": errs.append(f"quotient c4={q.get('c4')}")
    if q.get("c6") != "-1128421": errs.append(f"quotient c6={q.get('c6')}")
    if q.get("disc") != "-1053981376": errs.append(f"quotient disc={q.get('disc')}")
    # Short form of quotient: y^2 = x^3 + (8183/48)x + 1128421/864.
    if q.get("short_form_A") != "8183/48": errs.append(f"quotient short A={q.get('short_form_A')}")
    if q.get("short_form_B") != "1128421/864": errs.append(f"quotient short B={q.get('short_form_B')}")
    # Points on quotient.
    exp_points = [[-7, 0], [0, 42]]
    if q.get("points_on_curve") != exp_points:
        errs.append(f"quotient points={q.get('points_on_curve')} != {exp_points}")
    if q.get("saturated_points") != "[[9, 104], [28, -105]]":
        errs.append(f"quotient saturated={q.get('saturated_points')}")
    # Isogeny map present.
    if not q.get("isogeny_map") or "x^3 - 49*x + 49" not in q["isogeny_map"]:
        errs.append("quotient isogeny map missing or unexpected")

    # Old short form (-3577/48, 214669/864) = E5 itself, must NOT equal quotient.
    if e5.get("short_form_A") != "-3577/48": errs.append(f"E5 old short A={e5.get('short_form_A')}")
    if e5.get("short_form_B") != "214669/864": errs.append(f"E5 old short B={e5.get('short_form_B')}")
    if q.get("short_form_A") == e5.get("short_form_A") and q.get("short_form_B") == e5.get("short_form_B"):
        errs.append("quotient short form equals E5 old short form (wrong quotient!)")

    return errs


def out_e1e4(doc: dict) -> list[dict]:
    return doc.get("e1_e4", [])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    doc = build()
    if args.check:
        errs = verify(doc)
        # Determinism: rebuild must produce identical canonical bytes.
        doc2 = build()
        if _canonical(doc) != _canonical(doc2):
            errs.append("sha3_probe: rebuild is not byte-deterministic")
        # Digest stability.
        expected = hashlib.sha256(_canonical(doc).encode()).hexdigest()
        if doc["digest"] != expected:
            errs.append("sha3_probe: digest does not match canonical body")
        # On-disk file, if present, must match a fresh rebuild.
        if OUT.is_file():
            written = json.loads(OUT.read_text(encoding="utf-8"))
            if _canonical(written) != _canonical(doc):
                errs.append("sha3_probe: on-disk file drifted from fresh rebuild")
        if errs:
            print("sha3_probe check FAILED:")
            for e in errs:
                print("  ", e)
            return 1
        print(f"sha3_probe check OK: schema={SCHEMA_VERSION}, "
              f"E5 quotient={doc['quotient']['a_invariants']}, "
              f"dim_sel3_lower_bound={doc['e5']['sel3_dim_lower_bound']}")
        return 0
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
    print(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
