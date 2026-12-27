#!/usr/bin/env python3.14
"""Step A5: write candidates.tsv (runner format, no Sha field), oracle.jsonl and ORACLE_SHA256.
Must run BEFORE the descent (step B). The oracle is BSD-CONDITIONAL (analytic Sha).
Inputs: work/queue.tsv, work/oracle/raw_*.tsv (PARI), work/sage/verify.jsonl (Sage/mwrank),
work/tors.tsv (torsion structure for every candidate, from gp)."""
import json, math, hashlib, sys, time, subprocess
from decimal import Decimal, getcontext
from pathlib import Path
getcontext().prec = 80
O = Path(sys.argv[1]).resolve(); W = O / "work"
queue = {q[1]: q for q in (l.rstrip("\n").split("\t") for l in open(W / "queue.tsv"))}
raw = {}
for f in sorted((W / "oracle").glob("raw_*.tsv")):
    for l in open(f):
        if not l.startswith("#"):
            p = l.rstrip("\n").split("\t"); raw[p[0]] = p
sage = {}
if (W / "sage" / "verify.jsonl").exists():
    for l in open(W / "sage" / "verify.jsonl"):
        r = json.loads(l); sage[r["label"]] = r
cands = sorted(raw, key=lambda k: int(queue[k][0]))
# torsion structure for the runner's torsion column (not used by the descent arithmetic)
tin = W / "tors_in.gp"; tout = W / "tors.tsv"
if not tout.exists() or sum(1 for _ in open(tout)) != len(cands):
    if tout.exists(): tout.rename(W / f"tors_old_{int(time.time())}.tsv")
    tin.write_text("[" + ",".join(f'["{k}",{queue[k][4]},{queue[k][5]}]' for k in cands) + "]")
    (W / "tors_run.gp").write_text(f'V=read("{tin}"); for(k=1,#V, write("{tout}", Str(V[k][1],"\\t",elltors(ellinit([V[k][2],0,V[k][3],0,0]))[2])));\nquit;\n')
    subprocess.run(["/opt/homebrew/bin/gp", "-q", "-s", "512M", str(W / "tors_run.gp")], check=True)
tors = dict(l.rstrip("\n").split("\t") for l in open(tout))
def v3(n):
    v = 0
    while n and n % 3 == 0: n //= 3; v += 1
    return v
def near(s):
    x = Decimal(s); n = int(x.to_integral_value()); return n, float(abs(x - n))
with open(O / "candidates.tsv", "w") as f:
    for k in cands:
        q = queue[k]
        f.write(f"{k}\t[{q[4]}, 0, {q[5]}, 0, 0]\t[0, 0]\t2\t{q[8]}\t1\t{tors[k]}\n")
recs = []
for k in cands:
    q, p = queue[k], raw[k]; t = int(q[7])
    r = {"label": k, "a": [int(q[4]), 0, int(q[5]), 0, 0], "T": [0, 0], "N": int(q[6]), "t": t,
         "queue_position": int(q[0]), "queued_by_arm": q[2], "arm_T_member": abs(t) >= 3,
         "forced": abs(t) > 3, "pari_status": p[3], "bsd_conditional": True}
    if p[3] == "ok":
        sE, dE = near(p[9]); sP, dP = near(p[12])
        sq = lambda n: n > 0 and math.isqrt(n) ** 2 == n
        r.update({"L2_over_2_pari": p[6], "reg_E_pari": p[7], "bsd_const_E": p[8], "sha_an_E_pari": p[9],
                  "reg_Ep_pari": p[10], "bsd_const_Ep": p[11], "sha_an_Ep_pari": p[12],
                  "tors_E": int(p[13]), "tors_Ep": int(p[14]), "saturation_bound_pari": int(p[20]),
                  "sha_an_E": sE, "sha_an_Ep": sP, "dist_int_E": dE, "dist_int_Ep": dP,
                  "integral_1e-10": dE < 1e-10 and dP < 1e-10, "squares": sq(sE) and sq(sP)})
        r["s"] = v3(sE) + v3(sP) if r["integral_1e-10"] else None
        r["pari_positive"] = bool(r["integral_1e-10"] and r["squares"] and (sE * sP) % 3 == 0)
    else:
        r["pari_positive"] = None
    if k in sage:
        sv = sage[k]; r["sage"] = sv; chk = {}
        if "error" not in sv:
            for side, regk, lk, shak in (("E", "reg_E_pari", "L2_over_2_pari", "sha_an_E_pari"),
                                         ("Ep", "reg_Ep_pari", "L2_over_2_pari", "sha_an_Ep_pari")):
                d = sv[side]
                lpp_p = 2 * Decimal(r[lk]); lpp_s = Decimal(d["Lpp_dokchitser"])
                # Full checks use rank_mwrank=2. For the one control where mwrank's
                # 2-descent stalled, the Sage record certifies the same rank by
                # PARI ellrank lower=upper=2 (rank_pari=2) and leaves rank_mwrank None.
                if d.get("rank_mwrank") is None:
                    chk[f"{side}_rank_pari_is_2"] = d.get("rank_pari") == 2
                else:
                    chk[f"{side}_rank_mwrank_is_2"] = int(d["rank_mwrank"]) == 2
                chk[f"{side}_root_number_plus1"] = d["root_number"] == 1
                chk[f"{side}_regulator_rel_diff"] = float(abs(Decimal(d["regulator_sage"]) / Decimal(r[regk]) - 1))
                chk[f"{side}_regulator_agrees_1e-20"] = chk[f"{side}_regulator_rel_diff"] < 1e-20
                chk[f"{side}_Lpp_rel_diff"] = float(abs(lpp_s / lpp_p - 1))
                chk[f"{side}_Lpp_agrees_20_digits"] = chk[f"{side}_Lpp_rel_diff"] < 1e-20
                chk[f"{side}_L1_modsym_zero"] = d["L1_over_Omega_modsym_num"] == "0"
                chk[f"{side}_sha_an_sage_rel_diff"] = float(abs(Decimal(d["sha_an_numerical_sage"]) / Decimal(r[shak]) - 1))
                chk[f"{side}_sha_an_sage_agrees_1e-20"] = chk[f"{side}_sha_an_sage_rel_diff"] < 1e-20
            r["checks"] = chk
            r["all_checks_pass"] = all(v for kk, v in chk.items() if isinstance(v, bool))
        else:
            r["all_checks_pass"] = False
    if r.get("pari_positive"):
        r["oracle"] = ("control_" + ("forced" if r["forced"] else "unforced")) if r.get("all_checks_pass") else "positive_unverified"
    elif r.get("pari_positive") is False:
        r["oracle"] = "negative" if r["integral_1e-10"] and r["squares"] else "unresolved_nonintegral"
    else:
        r["oracle"] = "unresolved_" + p[3]
    recs.append(r)
with open(O / "oracle.jsonl", "w") as f:
    for r in recs: f.write(json.dumps(r, sort_keys=True) + "\n")
h = hashlib.sha256((O / "oracle.jsonl").read_bytes()).hexdigest()
(O / "ORACLE_SHA256").write_text(f"{h}  oracle.jsonl\n# written {time.strftime('%F %T %Z')} before the descent run (step B); candidates.tsv sha256 {hashlib.sha256((O / 'candidates.tsv').read_bytes()).hexdigest()}\n")
from collections import Counter
print(len(recs), Counter(r["oracle"] for r in recs), h)
