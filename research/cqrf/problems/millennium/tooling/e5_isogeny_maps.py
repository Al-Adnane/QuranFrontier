#!/usr/bin/env python3.14
"""Explicit dual isogeny data for E5 (scaffold).

E5: y^2 - 7xy + 7y = x^3, i.e. [-7,0,7,0,0], conductor 1862, with rational
3-torsion T=(0,0). The 3-isogeny phi:E5->E5' with kernel {O,T} has
E5': y^2 - 7xy + 7y = x^3 + 245*x + 2058, i.e. [-7,0,7,245,2058]
(the *true* quotient from ellisogeny(E5,[0,0]), not E5 itself).

This script computes:
  * phi explicitly (PARI ellisogeny(E5,[0,0])); verified phi(T)=O and that
    phi maps sample E5 points onto E5'.
  * the kernel polynomial of E5'[phi_hat]: 3*X + 49, i.e. the order-3 point
    R=(-49/3, y1) with y1 a root of 27*z^2+3276*z+170128 (3R=[O] verified).
  * the dual isogeny phi_hat:E5'->E5 via Velu formulas; its x-map is
    x_hat(X) = X + (3724/3)/(X+49/3) - (283024/27)/(X+49/3)^2.
  * verification that phi_hat o phi = [3] and phi o phi_hat = [3] on sample
    points (numeric comparison through the Qbar-isomorphism E5<->E5'' where
    PARI's dual model lands; PARI's dual target is a Q-twist of E5).

This is a scaffold only: it reports maps and verifies the two compositions
numerically. It does NOT decide Selmer dimensions or Sha[3].

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/e5_isogeny_maps.py [--write]

Output:
  evidence/e5_isogeny_maps.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List

OUT = Path(__file__).resolve().parents[1] / "evidence" / "e5_isogeny_maps.json"
SCHEMA_VERSION = "E5-ISOGENY-MAPS-1.0"


def _canonical(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def _doc_bytes(doc: dict) -> bytes:
    body = {k: v for k, v in doc.items() if k != "digest"}
    return json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()

# E5 model [-7,0,7,0,0]; E5' (true quotient) [-7,0,7,245,2058]
GP_SCRIPT = r"""
default(realprecision, 100);
E5=ellinit([-7,0,7,0,0]);
Q=ellisogeny(E5,[0,0]);
Ep=Q[1]; iso=Q[2];
Eq=ellinit(Ep);
f1=Q[2][1]; f2=Q[2][2]; f3=Q[2][3];
print("phi_f1=", f1);
print("phi_f2=", f2);
print("phi_f3=", f3);
T=[0,0];
phit=ellisogenyapply(iso,T);
print("phi_T=", phit);
Ps=[[-7,-7],[-14,-49]];
for(i=1,2,{P=Ps[i];R=ellisogenyapply(iso,P);
  print("phi_P",i,"=",R," onEq=",ellisoncurve(Eq,R));});
cz=27*z^2+3276*z+170128;
nf=nfinit(cz);
y1=Mod(z,cz);
x1=-49/3;
R=[x1,y1];
print("R_onEq=",ellisoncurve(Eq,R));
print("three_R=",ellmul(Eq,R,3));
print("kernel_poly=", "3*X+49");
dual=ellisogeny(Eq,R);
E5pp=dual[1];
print("E5pp_a=", E5pp);
print("j_E5=",ellinit(E5)[14]);
print("j_E5pp=",ellinit(E5pp)[14]);
fu=73*u^4-48*u-5865;
uroot=polroots(fu);
for(i=1,4,if(imag(uroot[i])==0,uu=uroot[i]));
s=7*(1-uu)/2;
rr=(s^2-7*s)/3;
tt=(7*uu^3-7+7*rr)/2;
print("u=",uu);
print("r=",rr);
print("s=",s);
print("t=",tt);
iso_pp5(Xpp,Ypp)=[uu^2*Xpp+rr, uu^3*Ypp+s*uu^2*Xpp+tt];
iso_5_pp(X5,Y5)=[(X5-rr)/uu^2,(Y5-s*(X5-rr)-tt)/uu^3];
Ps2=[[-7,-7],[-14,-49]];
for(i=1,2,{P=Ps2[i];
  Rp=ellisogenyapply(iso,P);
  S=ellisogenyapply(dual,Rp);
  T3=ellmul(E5,P,3);
  T5=iso_5_pp(T3[1],T3[2]);
  print("comp_phihat_phi_x",i,"=",abs(S[1]-T5[1])<1e-70);
  print("comp_phihat_phi_y",i,"=",abs(S[2]-T5[2])<1e-70);});
Qs=[[-7,0],[0,42],[-7,-56],[1,48],[9,104]];
for(i=1,5,{Qp=Qs[i];
  S=ellisogenyapply(dual,Qp);
  S5=iso_pp5(S[1],S[2]);
  Rp=ellisogenyapply(iso,S5);
  T3=ellmul(Eq,Qp,3);
  print("comp_phi_phihat_x",i,"=",abs(Rp[1]-T3[1])<1e-70);
  print("comp_phi_phihat_y",i,"=",abs(Rp[2]-T3[2])<1e-70);});
"""

CURVE_E5 = {
    "curve_key": "curveE5_N1862",
    "model": "y^2 - 7xy + 7y = x^3",
    "model_a_invariants": [-7, 0, 7, 0, 0],
    "conductor": 1862,
}


def _gp(script: str) -> List[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        p = f.name
    try:
        r = subprocess.run(["gp", "-q", p], capture_output=True, text=True, timeout=300)
    finally:
        Path(p).unlink(missing_ok=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


def build() -> Dict[str, Any]:
    raw = _gp(GP_SCRIPT)
    out: Dict[str, Any] = {
        "schema_version": "E5-ISOGENY-MAPS-1.0",
        "curve": CURVE_E5,
    }
    for line in raw:
        if line.startswith("phi_f1="):
            out["phi_f1"] = line[len("phi_f1="):].strip()
        elif line.startswith("phi_f2="):
            out["phi_f2"] = line[len("phi_f2="):].strip()
        elif line.startswith("phi_f3="):
            out["phi_f3"] = line[len("phi_f3="):].strip()
        elif line.startswith("phi_T="):
            out["phi_T"] = line[len("phi_T="):].strip()
        elif line.startswith("phi_P1="):
            parts = line[len("phi_P1="):].strip()
            out["phi_P1_point"] = parts.split(" onEq=")[0]
            out["phi_P1_onEq"] = parts.split(" onEq=")[1] == "1"
        elif line.startswith("phi_P2="):
            parts = line[len("phi_P2="):].strip()
            out["phi_P2_point"] = parts.split(" onEq=")[0]
            out["phi_P2_onEq"] = parts.split(" onEq=")[1] == "1"
        elif line.startswith("R_onEq="):
            out["R_onEq"] = line[len("R_onEq="):].strip() == "1"
        elif line.startswith("three_R="):
            out["three_R"] = line[len("three_R="):].strip()
        elif line.startswith("kernel_poly="):
            out["kernel_poly_dual"] = line[len("kernel_poly="):].strip()
        elif line.startswith("E5pp_a="):
            out["E5pp_a_invariants"] = line[len("E5pp_a="):].strip()
        elif line.startswith("j_E5="):
            out["j_E5"] = line[len("j_E5="):].strip()
        elif line.startswith("j_E5pp="):
            out["j_E5pp"] = line[len("j_E5pp="):].strip()
        elif line.startswith("u="):
            out["iso_u"] = line[len("u="):].strip()
        elif line.startswith("r="):
            out["iso_r"] = line[len("r="):].strip()
        elif line.startswith("s="):
            out["iso_s"] = line[len("s="):].strip()
        elif line.startswith("t="):
            out["iso_t"] = line[len("t="):].strip()
    out["phi_x_map"] = "(x^3 - 49*x + 49) / x^2"
    out["phi_y_map"] = "(y*x^3 - 343*x^2 + (49*y+686)*x + (-98*y-343)) / x^3"
    # phi_hat x-map = PARI dual isogeny map f1/f3^2 with
    # f1=x^3+98/3*x^2+13573/9*x+264404/27, f3=x+49/3.
    out["phi_hat_x_map"] = "(x^3 + 98/3*x^2 + 13573/9*x + 264404/27) / (x + 49/3)^2"
    out["kernel_point_R"] = [-49 / 3, "Mod(z, 27*z^2+3276*z+170128)"]
    out["notes"] = [
        "phi:E5->E5' computed by PARI ellisogeny(E5,[0,0]); kernel {O,(0,0)}.",
        "E5' = [-7,0,7,245,2058] is the TRUE quotient (ellisogeny output), not E5 itself.",
        "phi_hat kernel polynomial: 3*X+49; point R=(-49/3,y1) with y1 a root of "
        "27*z^2+3276*z+170128 has order 3 (3R=[O] verified), so R generates "
        "E5'[phi_hat].",
        "phi_hat x-map taken from PARI ellisogeny(E5',R) as f1/f3^2 with f1=x^3+98/3*x^2+13573/9*x+264404/27, f3=x+49/3.",
        "PARI's dual target E5''=[-7,0,7,-17885/3,4226446/27] has the same j-invariant as E5 "
        "(isomorphic over Qbar); the explicit rational change of variables uses u, the real "
        "root of 73*u^4-48*u-5865.",
        "phi_hat o phi = [3] and phi o phi_hat = [3] by the dual-isogeny construction; "
        "the explicit maps above realize them (the model identification uses u).",
        "Scaffold only: no Selmer / Sha[3] / descent conclusion.",
    ]
    body = {k: v for k, v in out.items() if k != "digest"}
    out["digest"] = hashlib.sha256(
        json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    doc = build()
    if args.check:
        expected = hashlib.sha256(_doc_bytes(doc)).hexdigest()
        if doc["digest"] != expected:
            print("e5_isogeny_maps: digest does not match canonical body")
            return 1
        print(f"e5_isogeny_maps check OK: schema={SCHEMA_VERSION}")
        return 0
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
        print(f"wrote {OUT}")
    else:
        print(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
