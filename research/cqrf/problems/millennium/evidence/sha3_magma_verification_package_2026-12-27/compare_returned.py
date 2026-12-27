"""Compare a returned results file with curves.tsv.  Usage: python3 compare_returned.py returned.tsv
Returned columns: label, dim_Sel3_E, dim_Sel3_Eprime, dim_Sel_phi_E, dim_Sel_phihat_Eprime, software_and_version"""
import sys, csv
tab = {}
for r in csv.DictReader(open("curves.tsv"), delimiter="\t"):
    tab[r["label"]] = r
bad = ok = 0
for ln in open(sys.argv[1]):
    p = ln.rstrip("\n").split("\t")
    if p[0] == "label" or p[0] not in tab: continue
    r = tab[p[0]]; rk = int(r["rank_stored"])
    phi = int(r["dim_Sel_phi_E_first_implementation"]); phh = int(r["dim_Sel_phihat_Eprime_first_implementation"]); s = phi + phh
    msgs = []
    try:
        d3 = int(p[1]); d3p = int(p[2])
        if not (rk + 1 <= d3 <= s): msgs.append(f"Sel3(E)={d3} outside [{rk+1},{s}]")
        if d3p > s: msgs.append(f"Sel3(E')={d3p} > {s}")
    except Exception: msgs.append("Sel3 columns missing")
    if len(p) > 4 and p[3] != "" and int(p[3]) != phi: msgs.append(f"Sel^phi(E)={p[3]} expected {phi}")
    if len(p) > 4 and p[4] != "" and int(p[4]) != phh: msgs.append(f"Sel^phihat(E')={p[4]} expected {phh}")
    if msgs: bad += 1; print("DISAGREE", p[0], "; ".join(msgs))
    else: ok += 1
print(f"agree: {ok}  disagree: {bad}")
