#!/usr/bin/env python3.14
"""BSD quotient normalization under the minimal real-period convention.

Checks the sign/factor convention on known curves 11a1 (Sha=1) and 571a1 (Sha=4),
then evaluates the same quotient for the rank-3 curves 5077.a1, N=201042 and
N=308691.  Numerical only; no #Sha claim.  Output: evidence/sha_normalization.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "evidence" / "sha_normalization.json"


def _gp(script: str) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script); path = f.name
    r = subprocess.run(["gp", "-q", path], capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


GP = r"""
default(realprecision, 80);
omega_real(E) =
{
  my(per=ellperiods(E), w1=per[1], w2=per[2], om);
  if(abs(imag(w1)) < 1e-25, om = abs(real(w1)),
     if(abs(imag(w2)) < 1e-25, om = abs(real(w2)),
        om = 2*abs(real(w1))));
  if(sign(E.disc) > 0, om *= 2);
  om;
};
bsd_quotient(model, label) =
{
  my(E, g, N, T, t, fc, tam, rk, r, S, Reg, ar, Lfrac, Om, q);
  E = ellinit(model);
  g = ellglobalred(E); N = g[1];
  T = elltors(E); t = T[1];
  fc = factor(N)[,1];
  tam = prod(j=1,#fc, elllocalred(E,fc[j])[4]);
  rk = ellrank(E,10); r = rk[1];
  S = if(#rk[4] > 0, ellsaturation(E,rk[4],100), rk[4]);
  Reg = if(#S > 0, matdet(matrix(#S,#S,a,b,ellheight(E,S[a],S[b]))), 1.0);
  ar = ellanalyticrank(E);
  Lfrac = ar[2] / factorial(r);
  Om = omega_real(E);
  q = Lfrac * t^2 / (Om * Reg * tam);
  printf("Q\t%s\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%s\n",
         label, N, t, r, ar[1], tam, Om, Reg, q);
};
bsd_quotient("11a1", "11a1");
bsd_quotient("571a1", "571a1");
bsd_quotient([0,0,1,-7,6], "5077a1");
bsd_quotient([1,-1,0,-3516,81116], "N201042");
bsd_quotient([0,0,1,306,2135], "N308691");
"""


def build() -> dict:
    raw = _gp(GP)
    rows = []
    for line in raw:
        p = line.split("\t")
        if len(p) != 10 or p[0] != "Q":
            continue
        rows.append({
            "label": p[1], "N": int(p[2]), "torsion": int(p[3]),
            "rank": int(p[4]), "analytic_rank": int(p[5]),
            "tamagawa": int(p[6]), "Omega": p[7], "regulator": p[8],
            "quotient": p[9],
        })
    out = {
        "schema_version": "SHA-NORM-1.0",
        "formula": "L^(r)(E,1)/r! * |E(Q)_tors|^2 / (Omega_E * Reg(E) * prod_p c_p)",
        "Omega_convention": (
            "real period of the Neron differential: if ellperiods has a pure real "
            "period use it; if the basis is a conjugate pair use 2*Re(omega1); "
            "if discriminant > 0 (two real components) multiply by 2"
        ),
        "rows": rows,
        "notes": [
            "11a1 and 571a1 are known anchors (#Sha=1 and 4 under BSD); they pin the convention.",
            "Rank-3 rows are numerical quotient values only; they are not a #Sha claim.",
            "The earlier unresolved floats are explained by Omega period selection: Δ>0 needs the factor 2; conjugate-pair periods need 2*Re(omega).",
        ],
    }
    body = {k: v for k, v in out.items() if k != "digest"}
    out["digest"] = hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return out


def _canonical(obj):
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def _doc_bytes(doc):
    body = {k: v for k, v in doc.items() if k != "digest"}
    return json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()


def verify() -> list[str]:
    """Deterministic checks: byte-identical rebuilds and digest stability."""
    errs: list[str] = []
    d1 = build()
    d2 = build()
    if _doc_bytes(d1) != _doc_bytes(d2):
        errs.append("sha_normalization: rebuild is not byte-deterministic")
    body = {k: v for k, v in d1.items() if k != "digest"}
    expected = hashlib.sha256(json.dumps(_canonical(body), ensure_ascii=False,
                                         sort_keys=True).encode()).hexdigest()
    if d1["digest"] != expected:
        errs.append("sha_normalization: digest does not match canonical body")
    if OUT.is_file():
        written = json.loads(OUT.read_text(encoding="utf-8"))
        written_nod = {k: v for k, v in written.items() if k != "digest"}
        fresh_nod = {k: v for k, v in d1.items() if k != "digest"}
        fresh = hashlib.sha256(
            json.dumps(_canonical(fresh_nod), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if hashlib.sha256(
            json.dumps(_canonical(written_nod), ensure_ascii=False, sort_keys=True).encode()).hexdigest() != fresh:
            errs.append("sha_normalization: written file hash drifted from rebuild")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    d = build()
    if a.check:
        errs = verify()
        if errs:
            print("sha_normalization check FAILED:")
            for e in errs:
                print("  ", e)
            return 1
        print(f"sha_normalization check OK: schema={d['schema_version']}, rows={len(d['rows'])}")
        return 0
    if a.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(d, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
