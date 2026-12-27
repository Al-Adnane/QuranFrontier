#!/usr/bin/env python3.14
"""D-T1 cross-check of analytic Sha against Cremona's ecdata table allbigsha.00000-09999.

allbigsha lists every curve of conductor < 10000 with analytic Sha > 1, one line each:
  N class number [a1,a2,a3,a4,a6] r |T| sha
(github.com/JohnCremona/ecdata; same file, same SHA-256 f86b955d..., as the one archived in
sha3_family_2026-12-27/allbigsha_SHA256SUMS). A label absent from it has Sha_an = 1.
Compares Sha_an(E) and Sha_an(E') of curves.tsv (PARI lfun/ellbsd) with this table, and
checks that every allbigsha entry with N <= 2500, r <= 1, 3 | |T| is in curves.tsv.
Writes allbigsha_crosscheck.json.
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE / "allbigsha_input" / "allbigsha.00000-09999"
big = {}
for line in F.read_text().splitlines():
    p = line.split()
    if len(p) >= 7:
        big[p[0] + p[1] + p[2]] = {"N": int(p[0]), "r": int(p[4]), "T": int(p[5]), "sha": int(p[6])}
rows = [l.split("\t") for l in (HERE / "curves.tsv").read_text().splitlines() if l.strip()]
labels = {r[0] for r in rows}
mism = []
for r in rows:
    lab, labp, sE, sP = r[0], r[5], int(r[9]), int(r[10])
    tE = big.get(lab, {"sha": 1})["sha"]
    tP = big.get(labp, {"sha": 1})["sha"]
    if (tE, tP) != (sE, sP):
        mism.append({"label": lab, "Ep_label": labp, "pari": [sE, sP], "allbigsha": [tE, tP]})
expected = sorted(k for k, v in big.items() if v["N"] <= 2500 and v["r"] <= 1 and v["T"] % 3 == 0)
out = {"source": F.name, "sha256": hashlib.sha256(F.read_bytes()).hexdigest(),
       "entries_in_file": len(big), "n_curves_compared": len(rows), "n_values_compared": 2 * len(rows),
       "mismatches": mism,
       "allbigsha_entries_N_le_2500_r_le_1_3_divides_T": len(expected),
       "of_which_missing_from_curves_tsv": [k for k in expected if k not in labels],
       "with_3_dividing_sha": [k for k in expected if big[k]["sha"] % 3 == 0]}
(HERE / "allbigsha_crosscheck.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
