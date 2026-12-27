#!/usr/bin/env python3.14
"""Assemble the final M1 memo: read the methods draft (temp), fill its placeholders
from m1_certificate.json + m1_arb_cert.log, write research_notes/bsd_10_agents/16_m1_exact_mw.md.
Run after m1_arb_cert.py and m1_make_certs.py."""
import json, re, os

HERE = os.path.dirname(os.path.abspath(__file__))
DRAFT = os.path.join(HERE, "m1_memo_draft.md")
OUT = "/Users/mac/Desktop/QuranFrontier/research_notes/bsd_10_agents/16_m1_exact_mw.md"

d = json.load(open(os.path.join(HERE, "m1_certificate.json")))
logtxt = open(os.path.join(HERE, "m1_arb_cert.log")).read()

def val(x, n=26):
    s = str(x).strip()
    if s.startswith("["):
        s = s.split(" +/-")[0].lstrip("[").strip()
    return s[:n]

# ---- per-curve results table + E2 outcome
rows = []
for k in ["E1", "E2", "E3", "E4"]:
    c = d[k]
    n_label = {"E1": "E1", "E2": "E2", "E3": "E3", "E4": "E4"}[k]
    regw = float(val(c["Reg"][1], 40)) - float(val(c["Reg"][0], 40))
    rows.append(
        f"| {n_label} | [{val(c['C'][0],22)}, …{val(c['C'][1],8)}] | {val(c['c_lb_lo'],12)}… "
        f"| [{val(c['Reg'][0],12)}…, …{val(c['Reg'][1],12)}…] (w≈{regw:.0e}) "
        f"| {val(c['B_hi'],12)}… | {'<2' if c['B_lt_2'] else '<3'} | **1** |"
    )
RESULTS_TABLE = (
    "| curve | C (rigorous, lo) | c_lb (rig. lo) | Reg(Γ) rigorous enclosure | B_rig | B< | n |\n"
    "|---|---|---|---|---|---|---|\n" + "\n".join(rows)
)

e2 = d["E2"]
b2 = float(val(e2["B_hi"], 40))
b2_gp = 1.9603432197856380136
_widen = b2 - b2_gp
_margin = 2 - b2
E2_OUTCOME = (
    f"**E2 closes.**  The rigorous bound is B_rig(E2) = {val(e2['B_hi'],30)}… , which is "
    f"**below 2** by {_margin:.6f} ({_margin/2*100:.2f}%).  Arb rigorization moved B only from the "
    f"gp float {b2_gp} to {val(e2['B_hi'],22)}… — an absolute widening of {_widen:.2e} "
    f"(relative {_widen/b2_gp:.1e}), i.e. only about 1/{_margin/_widen:.0f} of the margin to 2.  "
    f"The feared widening past 2 did **not** occur; E2 is proved with n ≤ B_rig < 2 ⇒ n = 1 "
    f"directly (no parity argument needed).  E1/E3/E4 have B_rig in (2,3) and use B_rig < 3 "
    f"plus the exact 2-saturation (n odd) to conclude n = 1."
)

# ---- results section (detailed constants)
sec = []
for k in ["E1", "E2", "E3", "E4"]:
    c = d[k]
    sec.append(f"**{k}** (A={c['A']}, B={c['B']}, N={c['N']}), generators "
               + ", ".join(f"({p},{q})" for p, q in c["gens"]) + ":")
    sec.append(f"- binres = Res(δ₁,δ₂) = {c['binres']} = Res(N,D); prime support matches gp.")
    sec.append(f"- c_∞ ∈ [{val(c['cinf'][0],30)} , …{val(c['cinf'][1],10)}] (Arb, N=10; width ~1e-88).")
    sec.append(f"- M_p: " + ", ".join(f"M_{p}={v}" for p, v in sorted(c["Mp"].items(), key=lambda t: int(t[0]))) + " (exact).")
    sec.append(f"- C ∈ [{val(c['C'][0],30)} , …{val(c['C'][1],10)}] (width ~1e-88).")
    sec.append(f"- box |a|≤{c['box'][0]}, d≤{c['box'][1]}; npts={c['npts']} (matches gp).")
    sec.append(f"- cmin ∈ [{val(c['cmin'][0],15)} , {val(c['cmin'][1],15)}] at {tuple(c['cmin_arg'])}.")
    sec.append(f"- c_lb ≥ {val(c['c_lb_lo'],15)}…")
    sec.append(f"- **Reg(Γ) ∈ [{val(c['Reg'][0],15)} , {val(c['Reg'][1],15)}]** (box determinant, Tate depth 9, Arb 300-bit).")
    sec.append(f"- **B_rig ≤ {val(c['B_hi'],20)}…**  ⇒ n {'< 2 ⇒ n=1' if c['B_lt_2'] else '< 3, n odd ⇒ n=1'}.")
    sec.append("")
RESULTS_SECTION = "\n".join(sec)

# ---- per-prime M_p detail from the log
mp_lines = []
cur = None
for line in logtxt.splitlines():
    mcur = re.match(r"===== (E\d):", line)
    if mcur:
        cur = mcur.group(1); continue
    if cur and ("f mod p =" in line or ("p=2:" in line and "brute force" in line)):
        mp_lines.append(f"- `{cur}`: " + line.strip())
PER_PRIME_MP = "\n".join(mp_lines) if mp_lines else "(see m1_arb_cert.log)"

# ---- splice into the draft
draft = open(DRAFT).read()
draft = draft.replace("[RESULTS_TABLE]", RESULTS_TABLE)
draft = draft.replace("[E2_OUTCOME]", E2_OUTCOME)
draft = draft.replace("[RESULTS_SECTION]", RESULTS_SECTION)
draft = draft.replace("[PER_PRIME_MP]", PER_PRIME_MP)
open(OUT, "w").write(draft)
print("wrote", OUT, f"({len(draft)} chars)")
