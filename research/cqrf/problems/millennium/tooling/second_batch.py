#!/usr/bin/env python3.14
"""Verified data for the second-batch rank-3 candidates.

Collects PARI/GP invariants and, for curves with rational 3-torsion + 3-isogeny,
the true quotient via ellisogeny(E, T).  Output: evidence/second_batch_candidates.json.
"""
from __future__ import annotations

import argparse, hashlib, json, subprocess, sys, tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "evidence" / "second_batch_candidates.json"
MODELS = {
    "5077a1": [0, 0, 1, -7, 6],
    "N201042": [1, -1, 0, -3516, 81116],
    "N308691": [0, 0, 1, 306, 2135],
}


def _gp(script: str) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script); path = f.name
    r = subprocess.run(["gp", "-q", path], capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


def _script() -> str:
    L = ["default(realprecision, 80);"]
    for label, a in MODELS.items():
        vec = ",".join(map(str, a))
        L += [
            "{",
            f"E=ellinit([{vec}]);g=ellglobalred(E);T=elltors(E);rk=ellrank(E,10);",
            f'print("C\\t{label}\\t",g[1],"\\t",E.c4,"\\t",E.c6,"\\t",E.disc,"\\t",T[1],"\\t",T[2],"\\t",rk[1],"\\t",rk[2],"\\t",rk[4],"\\t",ellrootno(E),"\\t",#ellisomat(E,3,1)[1]);',
            f"fc=factor(g[1])[,1];",
            f'print("L\\t{label}\\t",fc);',
            "for(j=1,#fc,", 
            f'  print("R\\t{label}\\t",fc[j],"\\t",elllocalred(E,fc[j])[4],"\\t",elllocalred(E,fc[j])[2]);',
            ");",
            # if torsion has order divisible by 3, take first torsion point and ellisogeny
            "if(T[1]%3==0 && #T[3]>0,",
            "  P=T[3][1];",
            "  Q=ellisogeny(E,P); EQ=ellinit(Q[1]); gq=ellglobalred(EQ); Tq=elltors(EQ); rq=ellrank(EQ,10);",
            f'  print("Q\\t{label}\\t",P,"\\t",Q[1],"\\t",EQ.c4,"\\t",EQ.c6,"\\t",EQ.disc,"\\t",gq[1],"\\t",Tq[1],"\\t",rq[1],"\\t",rq[2],"\\t",Q[2]);',
            ");",
            "}",
        ]
    return "\n".join(L) + "\n"


def build() -> dict:
    rows = {}
    for line in _gp(_script()):
        p = line.split("\t")
        if len(p) < 3: continue
        kind, label = p[0], p[1]
        r = rows.setdefault(label, {"model": MODELS[label], "local": {}})
        if kind == "C":
            r.update({"N": int(p[2]), "c4": p[3], "c6": p[4], "disc": p[5],
                      "torsion": int(p[6]), "torsion_structure": p[7],
                      "rank_lower": int(p[8]), "rank_upper": int(p[9]),
                      "points": p[10], "root_number": int(p[11]),
                      "three_isogeny_classes": int(p[12])})
        elif kind == "L":
            r["bad_primes"] = p[2]
        elif kind == "R":
            r["local"][p[2]] = {"tamagawa": int(p[3]), "kodaira_code": int(p[4])}
        elif kind == "Q":
            r["quotient"] = {"torsion_point": p[2], "a_invariants": p[3],
                             "c4": p[4], "c6": p[5], "disc": p[6], "N": int(p[7]),
                             "torsion": int(p[8]), "rank_lower": int(p[9]),
                             "rank_upper": int(p[10]), "isogeny_map": p[11]}
    out = {"schema_version": "SECOND-BATCH-1.0", "curves": rows,
           "notes": ["Candidate verification only; no L''' certification or Selmer result.",
                     "true quotient computed by ellisogeny(E,T) where a rational 3-torsion point exists"]}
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
        errs.append("second_batch: rebuild is not byte-deterministic")
    body = {k: v for k, v in d1.items() if k != "digest"}
    expected = hashlib.sha256(json.dumps(_canonical(body), ensure_ascii=False,
                                         sort_keys=True).encode()).hexdigest()
    if d1["digest"] != expected:
        errs.append("second_batch: digest does not match canonical body")
    if OUT.is_file():
        written = json.loads(OUT.read_text(encoding="utf-8"))
        written_nod = {k: v for k, v in written.items() if k != "digest"}
        fresh_nod = {k: v for k, v in d1.items() if k != "digest"}
        fresh = hashlib.sha256(
            json.dumps(_canonical(fresh_nod), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if hashlib.sha256(
            json.dumps(_canonical(written_nod), ensure_ascii=False, sort_keys=True).encode()).hexdigest() != fresh:
            errs.append("second_batch: written file hash drifted from rebuild")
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
            print("second_batch check FAILED:")
            for e in errs:
                print("  ", e)
            return 1
        print(f"second_batch check OK: schema={d['schema_version']}, curves={len(d['curves'])}")
        return 0
    if a.write:
        OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(d, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
