#!/usr/bin/env python3.14
"""Assemble exact BSD local data for E5=1862a1 and its 3-isogenous E'=1862a2.

Exact integers: conductor, discriminant, torsion order/structure, Tamagawa numbers
via PARI elllocalred, Tamagawa product. Transcendental real period: PARI at 100-digit
precision, cross-checked against ellbsd = Omega*prod(c)/#tors^2. Not an interval
certificate for the transcendental period.
"""
from __future__ import annotations

import json
import subprocess
from decimal import Decimal, getcontext
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
OUT = ROOT / "research/cqrf/problems/millennium/evidence/e5_bsd_local_data_2026-12-27"
GP = "/opt/homebrew/bin/gp"
getcontext().prec = 100


def gp_run():
    code = r'''
default(realprecision,100);
E=ellinit([1,0,1,-75,242]);
Ep=ellinit([1,0,1,170,1320]);
print("E|",E.disc,"|",elltors(E)[1],"|",E.omega[1],"|",ellbsd(E));
print("Ep|",Ep.disc,"|",elltors(Ep)[1],"|",Ep.omega[1],"|",ellbsd(Ep));
print("EL|2|",elllocalred(E,2)[1],"|",elllocalred(E,2)[2],"|",elllocalred(E,2)[4]);
print("EL|7|",elllocalred(E,7)[1],"|",elllocalred(E,7)[2],"|",elllocalred(E,7)[4]);
print("EL|19|",elllocalred(E,19)[1],"|",elllocalred(E,19)[2],"|",elllocalred(E,19)[4]);
print("EPL|2|",elllocalred(Ep,2)[1],"|",elllocalred(Ep,2)[2],"|",elllocalred(Ep,2)[4]);
print("EPL|7|",elllocalred(Ep,7)[1],"|",elllocalred(Ep,7)[2],"|",elllocalred(Ep,7)[4]);
print("EPL|19|",elllocalred(Ep,19)[1],"|",elllocalred(Ep,19)[2],"|",elllocalred(Ep,19)[4]);
quit;
'''
    r = subprocess.run([GP, "-q", "-s", "512M"], input=code, text=True,
                       capture_output=True, check=True)
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    return lines


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lines = gp_run()
    rec = {"E": {}, "Ep": {}, "local_E": {}, "local_Ep": {}}
    for l in lines:
        p = l.split("|")
        if p[0] == "E":
            rec["E"].update(disc=int(p[1]), torsion_order=int(p[2]), omega1=p[3], ellbsd=p[4])
        elif p[0] == "Ep":
            rec["Ep"].update(disc=int(p[1]), torsion_order=int(p[2]), omega1=p[3], ellbsd=p[4])
        elif p[0] == "EL":
            rec["local_E"][p[1]] = {"type_code": int(p[2]), "localred_second_entry": int(p[3]), "c_p": int(p[4])}
        elif p[0] == "EPL":
            rec["local_Ep"][p[1]] = {"type_code": int(p[2]), "localred_second_entry": int(p[3]), "c_p": int(p[4])}
    for key in ("E", "Ep"):
        loc = rec["local_" + key]
        prod = 1
        for p, v in loc.items():
            prod *= v["c_p"]
        rec[key]["tamagawa_product"] = prod
        omega = Decimal(rec[key]["omega1"])
        tors = rec[key]["torsion_order"]
        bsd = Decimal(rec[key]["ellbsd"])
        rhs = omega * Decimal(prod) / Decimal(tors * tors)
        rec[key]["ellbsd_equals_omega_prod_tors"] = abs(rhs - bsd) < Decimal("1e-80")
        rec[key]["rhs_computed"] = str(rhs)
    rec["labels"] = {"E": "1862a1", "Ep": "1862a2"}
    rec["minimal_models"] = {"E": [1, 0, 1, -75, 242], "Ep": [1, 0, 1, 170, 1320]}
    rec["bad_primes"] = [2, 7, 19]
    rec["kodaira_known_from_E5_audit"] = {
        "E": {"2": "I2 nonsplit", "7": "IV", "19": "I1 split"},
        "note": "E' Kodaira labels not inferred here; raw PARI type_code recorded"
    }
    rec["period_note"] = "omega1 at 100-digit decimal precision; transcendental, not interval-certified here"
    rec["E"]["omega_definition"] = "real period Omega_E = integral over E(R) of |dx/(2y+a1x+a3)| = 3.215194... for connected E(R)"
    (OUT / "e5_bsd_local_data.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    print(json.dumps(rec, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
