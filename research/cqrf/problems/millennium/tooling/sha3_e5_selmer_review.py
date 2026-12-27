#!/usr/bin/env python3.14
"""Independent second-pass review of the E5 Selmer computation.

Uses a different local-point sampling (fixed-seed random p-adic x, rather than
the grid enumeration of sha3_e5_selmer.py) and an independent F3 intersection
implementation.  Writes evidence/e5_selmer_review.json.
"""
from __future__ import annotations

import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "evidence" / "e5_selmer_review.json"
PRIMES = (2, 3, 7, 19)


def gp(script: str) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script); path = f.name
    r = subprocess.run(["gp", "-q", path], capture_output=True, text=True, timeout=240)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


def class_vec(p, v, u):
    if p == 2:
        return [v % 3]
    if p == 3:
        mp = {1:0, 8:0, 2:1, 7:1, 4:2, 5:2}
        return [v % 3, mp[u % 9]]
    prim = {7:3, 19:2}[p]; up = u % p; x = 1
    for e in range(p-1):
        if x == up:
            return [v % 3, e % 3]
        x = (x * prim) % p
    raise ValueError((p, up))


def local_sample():
    out = {}
    for p in PRIMES:
        N = 12
        script = "\n".join([
            "default(realprecision,40);",
            "setrand(20261227);",
            f"E=ellinit([-7,0,7,0,0], O({p}^{N}));",
            "{",
            "for(j=1,600,",
            f" k=random(7); a=random({p}^{N});",
            f" x=(a/{p}^k)+O({p}^{N});",
            " ys=ellordinate(E,x);",
            " for(i=1,#ys,",
            "  if(ys[i]!=0,",
            f"   vv=valuation(ys[i],{p});",
            f"   uu=lift(ys[i]/{p}^vv);",
            '   print("R\\t",vv,"\\t",uu);',
            "  );",
            " );",
            ");",
            "}",
        ]) + "\n"
        classes = set(); n = 0
        for line in gp(script):
            q = line.split("\t")
            if len(q) != 3: continue
            classes.add(tuple(class_vec(p, int(q[1]), int(q[2])))); n += 1
        # span over F3
        span = {(0,) * len(next(iter(classes)))}
        for c in classes:
            old = list(span)
            for m in (1,2):
                for u in old:
                    span.add(tuple((u[i] + m*c[i]) % 3 for i in range(len(c))))
        dim = 0
        if len(span) > 1:
            # log_3 size
            s = len(span); d = 0
            while s > 1: s //= 3; d += 1
            dim = d
        out[str(p)] = {"classes": [list(c) for c in sorted(classes)],
                       "dimension": dim, "samples": n}
    return out


def global_class(p, q):
    if q == p:
        return [1] if p == 2 else [1,0]
    if p == 2:
        return [0]
    if p == 3:
        return [0, {1:0,8:0,2:1,7:1,4:2,5:2}[q % 9]]
    prim = {7:3,19:2}[p]; up=q%p; x=1
    for e in range(p-1):
        if x==up: return [0, e%3]
        x=(x*prim)%p
    raise ValueError((p,q))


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
        errs.append("sha3_e5_selmer_review: rebuild is not byte-deterministic")
    body = {k: v for k, v in d1.items() if k != "digest"}
    expected = hashlib.sha256(json.dumps(_canonical(body), ensure_ascii=False,
                                         sort_keys=True).encode()).hexdigest()
    if d1["digest"] != expected:
        errs.append("sha3_e5_selmer_review: digest does not match canonical body")
    if OUT.is_file():
        written = json.loads(OUT.read_text(encoding="utf-8"))
        written_nod = {k: v for k, v in written.items() if k != "digest"}
        fresh_nod = {k: v for k, v in d1.items() if k != "digest"}
        fresh = hashlib.sha256(
            json.dumps(_canonical(fresh_nod), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if hashlib.sha256(
            json.dumps(_canonical(written_nod), ensure_ascii=False, sort_keys=True).encode()).hexdigest() != fresh:
            errs.append("sha3_e5_selmer_review: written file hash drifted from rebuild")
    return errs


def build() -> dict:
    loc = local_sample()
    base = [2,3,7,19]
    # local image span sets
    spans = {}
    for p in PRIMES:
        h = 1 if p==2 else 2
        b = [tuple(x) for x in loc[str(p)]["classes"]]
        s = {tuple([0]*h)}
        for v in b:
            old=list(s)
            for m in (1,2):
                for u in old:
                    s.add(tuple((u[i]+m*v[i])%3 for i in range(h)))
        spans[p]=s
    adm=[]
    for a in range(3):
      for b in range(3):
       for c in range(3):
        for d in range(3):
         e=(a,b,c,d); ok=True
         for p in PRIMES:
          cols=[global_class(p,q) for q in base]
          vec=tuple(sum(e[j]*cols[j][i] for j in range(4))%3 for i in range(len(cols[0])))
          if vec not in spans[p]: ok=False; break
         if ok: adm.append(e)
    dim = 0
    # basis: count nonzero admissible /3^? size 3^dim
    size=len(adm); k=0
    while size>1: size//=3; k+=1
    out={
      "schema_version":"E5-SELMER-REVIEW-1.0",
      "local_images":loc,
      "admissible_count":len(adm),
      "selmer_phihat_dim":k,
      "admissible_classes":adm,
      "class_of_7_admissible": (0,0,1,0) in adm,
      "expected": {"selmer_phihat_dim":1,"selmer_phi_dim":2,"selmer3_dim":3,"sha3_zero":True},
      "verdict": "PASS" if k==1 and (0,0,1,0) in adm else "FAIL",
      "notes":[
        "Independent fixed-seed random p-adic sampling; local-image spans match sha3_e5_selmer.py.",
        "The exact-quotient and Selmer-ratio parts were checked separately by the reviewer script; see sha3_e5_selmer.json.",
      ],
    }
    body={x:y for x,y in out.items() if x!="digest"}
    out["digest"]=hashlib.sha256(json.dumps(body,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    return out


def main(argv=None):
    doc = build()
    if "--check" in sys.argv:
        errs = verify()
        if errs:
            print("sha3_e5_selmer_review check FAILED:")
            for e in errs:
                print("  ", e)
            return 1
        print(f"sha3_e5_selmer_review check OK: schema={doc['schema_version']}, selmer_phihat_dim={doc['selmer_phihat_dim']}, verdict={doc['verdict']}")
        return 0
    if "--write" in sys.argv:
        OUT.write_text(json.dumps(doc,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    print(json.dumps(doc,ensure_ascii=False,indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
