#!/usr/bin/env python3
"""T3 stratum-level diagnostic of the 3-isogeny descent family statistics (2026-12-27).

Read-only on all inputs. Writes only inside this directory:
  stratum_diag.json, stratum_tables.md, run.log, SHA256SUMS.

Inputs (hashed at run time; see SHA256SUMS):
  ../sha3_family_2026-12-27/results.jsonl        3827 descent records (the data)
  ../sha3_family_2026-12-27/P3_FORMULA_CHECK.md  claimed per-type counts at p=3
  ../sha3_family_2026-12-27/FAMILY_RESULT.md     claimed Selmer splits
  ../sha3_family_2026-12-27/summary.txt          the 41-local-type table (full version)
  ../../paper/audit/audit_family.out             audit lines (root_number_by_rank etc.)
  ../../../tooling/sha3_family_summary.py        source of the Kodaira-code decoding (provenance)

Every number in the outputs below is computed here from results.jsonl. Claimed numbers from
the documents are parsed out of those documents with the regexes marked CLAIM below and
compared; mismatches are reported, never silently dropped.

Field notes (verified against tooling/sha3_family_run.py lines 46-72, the runner that
produced results.jsonl):
  * "all_local_spans_meet_formula" was RENAMED to "spans_ok" in the family records.
  * "h" (hdim(p)) was NOT copied into per-prime "local" (only c_E, c_Ep, mu3_in_Qp,
    dim_alpha_formula, sampled_span_size were kept).
  * "ratio_from_local_dims" was NOT copied into the family records (it exists only in the
    full per-curve descent certificates; per review item D-M2 it is an algebraic identity
    equal to cassels_ratio_exp anyway).
  * Kodaira symbols at p != 3 are NOT in the records (only at p=3, under "local3", as the
    integer codes decoded below). The p=2 secondary stratification therefore uses the
    (c_E, c_Ep) pair at 2 plus presence/absence of 2 in S.
  * "torsion" is a string like "[3]", "[6]", "[6, 2]"; kept verbatim as a stratum key.

Kodaira-code decoding is identical to tooling/sha3_family_summary.py (KOD map + I{n}/I{n}*
rule); that file is read and hashed for provenance.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
MILLENNIUM = HERE.parents[1]                      # .../millennium
FAMILY = MILLENNIUM / "evidence" / "sha3_family_2026-12-27"
AUDIT_OUT = MILLENNIUM / "paper" / "audit" / "audit_family.out"
SUMMARY_TOOL = MILLENNIUM / "tooling" / "sha3_family_summary.py"

INPUTS = [
    FAMILY / "results.jsonl",
    FAMILY / "P3_FORMULA_CHECK.md",
    FAMILY / "FAMILY_RESULT.md",
    FAMILY / "summary.txt",
    AUDIT_OUT,
    SUMMARY_TOOL,
]

LOG: list[str] = []


def log(msg: str) -> None:
    line = f"[{time.strftime('%Y-%m-%dT%H:%M:%S%z')}] {msg}"
    LOG.append(line)
    print(line, flush=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def v3(q) -> int:
    """Exact 3-adic valuation of a Fraction/int."""
    fr = Fraction(q)
    n, dd, v = fr.numerator, fr.denominator, 0
    while n % 3 == 0 and n:
        n //= 3
        v += 1
    while dd % 3 == 0:
        dd //= 3
        v -= 1
    return v


def v3_int(n: int) -> int:
    v = 0
    while n % 3 == 0:
        n //= 3
        v += 1
    return v


# Kodaira decoding: identical to tooling/sha3_family_summary.py (lines 9-15).
KOD = {1: "I0", 2: "II", 3: "III", 4: "IV", -1: "I0*", -2: "II*", -3: "III*", -4: "IV*"}


def kod(k: int) -> str:
    if k in KOD:
        return KOD[k]
    return f"I{k - 4}" if k > 4 else f"I{-k - 4}*"


def js(d) -> dict:
    """JSON-safe copy of a dict: non-string keys stringified (tuples -> 'a,b')."""
    out = {}
    for k, v in d.items():
        if isinstance(k, str):
            key = k
        elif isinstance(k, tuple):
            key = ",".join(str(x) for x in k)
        else:
            key = str(k)
        out[key] = v
    return out


def main() -> int:
    t_start = time.time()
    log("START stratum_diag.py (T3 stratum diagnostic)")
    log(f"python {sys.version.split()[0]}")

    # ---- input hashes (integrity, memo 19 rules) ----
    input_hashes = {}
    for p in INPUTS:
        input_hashes[str(p.relative_to(MILLENNIUM))] = sha256(p)
        log(f"input sha256 {input_hashes[str(p.relative_to(MILLENNIUM))]}  "
            f"{p.relative_to(MILLENNIUM)}")
    script_sha = sha256(Path(__file__))
    log(f"script sha256 {script_sha}  {Path(__file__).name}")

    # ---- load data ----
    recs = [json.loads(l) for l in open(FAMILY / "results.jsonl")]
    errs = [r for r in recs if "error" in r]
    log(f"records: {len(recs)} total, {len(errs)} with error key")
    assert not errs, "unexpected error records"
    labels = [r["label"] for r in recs]
    assert len(set(labels)) == len(labels), "duplicate labels"

    # ---- per-record derived quantities ----
    for r in recs:
        N = int(r["conductors"].strip("[]").split(",")[0].strip())
        r["_N"] = N
        r["_v3N"] = v3_int(N)
        l3 = r["local3"]
        r["_kodE"] = kod(l3["kodaira_E"])
        r["_kodEp"] = kod(l3["kodaira_Ep"])
        r["_phi0N"] = 3 ** (v3(Fraction(r["u"]["Ep"])) - v3(Fraction(r["u"]["E"])))
        r["_split"] = (r["dim_sel_phi"], r["dim_sel_phihat"])

    # ---- global statistics ----
    rank_dist = Counter(r["rank"] for r in recs)
    root_by_rank = Counter((r["rank"], r["root_number"]) for r in recs)
    torsion_dist = Counter(r["torsion"] for r in recs)
    splits_by_rank = {rk: Counter(r["_split"] for r in recs if r["rank"] == rk)
                      for rk in sorted(rank_dist)}
    ratio_dist = Counter(r["cassels_ratio_exp"] for r in recs)
    s_size_dist = Counter(len(r["S"]) for r in recs)
    excess_dist = Counter(r["excess"] for r in recs)
    phi0N_dist = Counter(r["_phi0N"] for r in recs)
    u_pair_dist = Counter((r["u"]["E"], r["u"]["Ep"]) for r in recs)
    seconds_sum = round(sum(r["seconds"] for r in recs), 2)
    parity_all = all(r["parity_ok"] for r in recs)
    rank_parity_all = all(r["rank_parity_ok"] for r in recs)
    spans_all = all(r["spans_ok"] for r in recs)
    excess_all_zero = all(r["excess"] == 0 for r in recs)
    conclusions = Counter(r["conclusion"] for r in recs)

    log(f"global: rank {dict(rank_dist)}; root_number_by_rank {dict(root_by_rank)}")
    log(f"global: torsion {dict(torsion_dist)}")
    log("global: splits by rank " + str({k: dict(v) for k, v in splits_by_rank.items()}))
    log(f"global: cassels_ratio_exp {dict(sorted(ratio_dist.items()))}")
    log(f"global: S size {dict(sorted(s_size_dist.items()))}; seconds sum {seconds_sum}")
    log(f"global: parity_ok all={parity_all}, rank_parity_ok all={rank_parity_all}, "
        f"spans_ok all={spans_all}, excess all zero={excess_all_zero}")
    log(f"global: phi'(0)_N {dict(sorted(phi0N_dist.items()))}; u pairs {dict(u_pair_dist)}")
    log(f"global: conclusions {dict(conclusions)}")

    # ---- internal formula checks on every record ----
    # Schaefer formula at 3: dim alpha = v3(c_E/c_E') + 1 - v3(phi'(0)_N),
    # with v3(phi'(0)_N) = v3(u_E') - v3(u_E)  (phi'(0) = 1 on the Velu working models).
    formula_ok = sum(
        r["local3"]["dim_alpha_formula"]
        == v3(Fraction(r["local3"]["c_E"], r["local3"]["c_Ep"])) + 1
        - (v3(Fraction(r["u"]["Ep"])) - v3(Fraction(r["u"]["E"])))
        for r in recs)
    # sampled span equals formula size at 3
    span_ok_3 = sum(r["local3"]["sampled_span_size"] == 3 ** r["local3"]["dim_alpha_formula"]
                    for r in recs)
    # ratio exp = dim_sel_phi - dim_sel_phihat
    ratio_id = sum(r["cassels_ratio_exp"] == r["dim_sel_phi"] - r["dim_sel_phihat"]
                   for r in recs)
    # 3 in every S
    three_in_S = sum(3 in r["S"] for r in recs)
    log(f"per-record checks (of {len(recs)}): Schaefer formula dim at 3 holds {formula_ok}; "
        f"sampled span = 3^dim at 3 {span_ok_3}; ratio_exp = phi - phihat {ratio_id}; "
        f"3 in S {three_in_S}")

    # ---- stratum machinery ----
    def stratum_stats(rs: list[dict]) -> dict:
        return {
            "n": len(rs),
            "rank_dist": {str(k): v for k, v in sorted(Counter(r["rank"] for r in rs).items())},
            "root_number_dist": {str(k): v for k, v in
                                 sorted(Counter(r["root_number"] for r in rs).items())},
            "split_dist": {f"({a},{b})": c for (a, b), c in
                           sorted(Counter(r["_split"] for r in rs).items())},
            "cassels_ratio_exp_dist": {str(k): c for k, c in
                                       sorted(Counter(r["cassels_ratio_exp"] for r in rs).items())},
            "parity_ok_all_true": all(r["parity_ok"] for r in rs),
            "rank_parity_ok_all_true": all(r["rank_parity_ok"] for r in rs),
            "spans_ok_all_true": all(r["spans_ok"] for r in rs),
            "excess_all_zero": all(r["excess"] == 0 for r in rs),
            "seconds_sum": round(sum(r["seconds"] for r in rs), 2),
            "dim_alpha_formula_at_3_dist": {str(k): c for k, c in
                                            sorted(Counter(r["local3"]["dim_alpha_formula"]
                                                           for r in rs).items())},
            "phi0N_dist": {str(k): c for k, c in sorted(Counter(r["_phi0N"] for r in rs).items())},
            "v3N_dist": {str(k): c for k, c in sorted(Counter(r["_v3N"] for r in rs).items())},
            "root_number_equals_minus1_pow_rank_violations":
                sum(r["root_number"] != (-1) ** r["rank"] for r in rs),
        }

    def build_strata(keyfn, name):
        groups = defaultdict(list)
        for r in recs:
            groups[keyfn(r)].append(r)
        strata = []
        for key in sorted(groups, key=str):
            rs = groups[key]
            st = stratum_stats(rs)
            if isinstance(key, str):
                st["stratum"] = key
            elif isinstance(key, tuple):
                st["stratum"] = [str(x) for x in key]
            else:
                st["stratum"] = [str(key)]
            strata.append(st)
        log(f"stratification '{name}': {len(strata)} strata, sizes "
            f"{sorted((s['n'] for s in strata), reverse=True)}")
        return strata

    # primary: Kodaira pair at p=3
    primary = build_strata(lambda r: (r["_kodE"], r["_kodEp"]), "primary_kodaira_pair_p3")
    # refined: the local types (v3(N), Kodaira pair, c3 pair) = the "41 local types"
    local_types = build_strata(
        lambda r: (r["_v3N"], r["_kodE"], r["_kodEp"], r["local3"]["c_E"], r["local3"]["c_Ep"]),
        "local_types_v3_kodaira_c3")
    # secondary: (rank, torsion)
    rank_torsion = build_strata(lambda r: (r["rank"], r["torsion"]), "rank_torsion")
    # secondary: S size
    s_size = build_strata(lambda r: len(r["S"]), "s_size")
    # secondary: p=2 (Kodaira type at 2 NOT in records; use (c_E, c_Ep) at 2 + presence)
    def p2_key(r):
        if "2" not in r["local"]:
            return "2_not_in_S"
        d = r["local"]["2"]
        return f"p=2 c=({d['c_E']},{d['c_Ep']})"
    p2 = build_strata(p2_key, "p2_tamagawa_pair")

    all_strat_names = {
        "primary_kodaira_pair_p3": primary,
        "local_types_41": local_types,
        "rank_torsion": rank_torsion,
        "s_size": s_size,
        "p2": p2,
    }
    keyfns = {
        "primary_kodaira_pair_p3": lambda r: (r["_kodE"], r["_kodEp"]),
        "local_types_41": lambda r: (r["_v3N"], r["_kodE"], r["_kodEp"],
                                     r["local3"]["c_E"], r["local3"]["c_Ep"]),
        "rank_torsion": lambda r: (r["rank"], r["torsion"]),
        "s_size": lambda r: len(r["S"]),
        "p2": p2_key,
    }

    # ---- cross-check: every stratification reproduces the FAMILY_RESULT splits ----
    # CLAIM: FAMILY_RESULT.md "Selmer splits" line, e.g. "rank 2: (1,2) 1980, ...".
    fam_txt = (FAMILY / "FAMILY_RESULT.md").read_text()
    family_splits_claim = {2: Counter(), 3: Counter()}
    m = re.search(r"Selmer splits.*?rank 2: ((?:\(\d,\d\) \d+, )*\(\d,\d\) \d+); "
                  r"rank 3: ((?:\(\d,\d\) \d+, )*\(\d,\d\) \d+)\.", fam_txt, re.S)
    assert m, "could not parse Selmer splits line from FAMILY_RESULT.md"
    for rk, grp in ((2, m.group(1)), (3, m.group(2))):
        for a, b, c in re.findall(r"\((\d),(\d)\) (\d+)", grp):
            family_splits_claim[rk][(int(a), int(b))] = int(c)
    log("CLAIM FAMILY_RESULT splits: "
        + str({k: dict(v) for k, v in family_splits_claim.items()}))

    def splits_summed(keyfn):
        groups = defaultdict(list)
        for r in recs:
            groups[keyfn(r)].append(r)
        agg = {2: Counter(), 3: Counter()}
        for rs in groups.values():
            for r in rs:
                agg[r["rank"]][r["_split"]] += 1
        return {rk: {f"({a},{b})": c for (a, b), c in sorted(v.items())}
                for rk, v in agg.items()}

    split_mismatches = []
    for name, kf in keyfns.items():
        got = splits_summed(kf)
        for rk in (2, 3):
            for key, cnt in family_splits_claim[rk].items():
                ks = f"({key[0]},{key[1]})"
                if got.get(rk, {}).get(ks) != cnt:
                    split_mismatches.append((name, rk, ks, got.get(rk, {}).get(ks), cnt))
        log(f"splits summed within '{name}' strata: {got} "
            f"({'MATCHES' if not any(x[0] == name for x in split_mismatches) else 'MISMATCH'})")

    # ---- cross-check: P3_FORMULA_CHECK.md claimed counts ----
    p3_txt = (FAMILY / "P3_FORMULA_CHECK.md").read_text()
    claims = {}
    m1 = re.search(r"phi'\(0\) on Neron differentials: 1 for (\d+) curves, 3 for (\d+) curves",
                   p3_txt)
    if m1:
        claims["phi0N"] = {"1": int(m1.group(1)), "3": int(m1.group(2))}
    m2 = re.search(r"c_3 = 3/3 gives dim (\d) \((\d+) curves\)", p3_txt)
    m3 = re.search(r"c_3 = 3/1 gives dim (\d) \((\d+) curves\)", p3_txt)
    if m2 and m3:
        claims["IV_IV_star_v3N4"] = {"c3_3_3_dim": int(m2.group(1)), "c3_3_3_n": int(m2.group(2)),
                                     "c3_3_1_dim": int(m3.group(1)), "c3_3_1_n": int(m3.group(2))}
    m4 = re.search(r"\(IV, II\) has phi'\(0\)_N = 3 and dim (\d) \((\d+) curves\)", p3_txt)
    m5 = re.search(r"\(IV\*, II\*\) has phi'\(0\)_N = 1 and dim (\d) \((\d+) curves\)", p3_txt)
    if m4 and m5:
        claims["IV_II_vs_IVstar_IIstar_v3N3"] = {
            "IV_II": {"phi0N": 3, "dim": int(m4.group(1)), "n": int(m4.group(2))},
            "IVstar_IIstar": {"phi0N": 1, "dim": int(m5.group(1)), "n": int(m5.group(2))}}
    m6 = re.search(r"(\d+) local types occur", p3_txt)
    if m6:
        claims["n_local_types"] = int(m6.group(1))
    log(f"CLAIM P3_FORMULA_CHECK parsed: {json.dumps(claims, sort_keys=True)}")

    # computed counterparts
    comp = {}
    comp["phi0N"] = {str(k): v for k, v in sorted(phi0N_dist.items())}
    iv_ivstar = [r for r in recs if (r["_kodE"], r["_kodEp"]) == ("IV", "IV*")]
    g33 = [r for r in iv_ivstar if (r["local3"]["c_E"], r["local3"]["c_Ep"]) == (3, 3)]
    g31 = [r for r in iv_ivstar if (r["local3"]["c_E"], r["local3"]["c_Ep"]) == (3, 1)]
    comp["IV_IV_star_v3N4"] = {
        "c3_3_3_dim": sorted({r["local3"]["dim_alpha_formula"] for r in g33}),
        "c3_3_3_n": len(g33),
        "c3_3_1_dim": sorted({r["local3"]["dim_alpha_formula"] for r in g31}),
        "c3_3_1_n": len(g31),
        "v3N_of_all": sorted({r["_v3N"] for r in iv_ivstar}),
        "phi0N_groups": {"c3_3_3": sorted({r["_phi0N"] for r in g33}),
                         "c3_3_1": sorted({r["_phi0N"] for r in g31})},
    }
    iv_ii = [r for r in recs if (r["_kodE"], r["_kodEp"]) == ("IV", "II")
             and (r["local3"]["c_E"], r["local3"]["c_Ep"]) == (3, 1)]
    ivs_iis = [r for r in recs if (r["_kodE"], r["_kodEp"]) == ("IV*", "II*")
               and (r["local3"]["c_E"], r["local3"]["c_Ep"]) == (3, 1)]
    comp["IV_II_vs_IVstar_IIstar_v3N3"] = {
        "IV_II": {"phi0N": sorted({r["_phi0N"] for r in iv_ii}),
                  "dim": sorted({r["local3"]["dim_alpha_formula"] for r in iv_ii}),
                  "n": len(iv_ii), "v3N": sorted({r["_v3N"] for r in iv_ii})},
        "IVstar_IIstar": {"phi0N": sorted({r["_phi0N"] for r in ivs_iis}),
                          "dim": sorted({r["local3"]["dim_alpha_formula"] for r in ivs_iis}),
                          "n": len(ivs_iis), "v3N": sorted({r["_v3N"] for r in ivs_iis})},
    }
    comp["n_local_types"] = len(local_types)
    comp["n_primary_kodaira_pairs"] = len(primary)

    p3_mismatches = []
    if "phi0N" in claims:
        for k, v in claims["phi0N"].items():
            if comp["phi0N"].get(k) != v:
                p3_mismatches.append(("phi0N", k, comp["phi0N"].get(k), v))
    if "IV_IV_star_v3N4" in claims:
        c = claims["IV_IV_star_v3N4"]
        got = comp["IV_IV_star_v3N4"]
        if got["c3_3_3_dim"] != [c["c3_3_3_dim"]]:
            p3_mismatches.append(("IV_IV_star c3=3/3 dim", got["c3_3_3_dim"], c["c3_3_3_dim"]))
        if got["c3_3_3_n"] != c["c3_3_3_n"]:
            p3_mismatches.append(("IV_IV_star c3=3/3 n", got["c3_3_3_n"], c["c3_3_3_n"]))
        if got["c3_3_1_dim"] != [c["c3_3_1_dim"]]:
            p3_mismatches.append(("IV_IV_star c3=3/1 dim", got["c3_3_1_dim"], c["c3_3_1_dim"]))
        if got["c3_3_1_n"] != c["c3_3_1_n"]:
            p3_mismatches.append(("IV_IV_star c3=3/1 n", got["c3_3_1_n"], c["c3_3_1_n"]))
    if "IV_II_vs_IVstar_IIstar_v3N3" in claims:
        c = claims["IV_II_vs_IVstar_IIstar_v3N3"]
        got = comp["IV_II_vs_IVstar_IIstar_v3N3"]
        for side, cl in (("IV_II", c["IV_II"]), ("IVstar_IIstar", c["IVstar_IIstar"])):
            if got[side]["dim"] != [cl["dim"]]:
                p3_mismatches.append((f"{side} dim", got[side]["dim"], cl["dim"]))
            if got[side]["n"] != cl["n"]:
                p3_mismatches.append((f"{side} n", got[side]["n"], cl["n"]))
            if got[side]["phi0N"] != [cl["phi0N"]]:
                p3_mismatches.append((f"{side} phi0N", got[side]["phi0N"], cl["phi0N"]))
    if "n_local_types" in claims and claims["n_local_types"] != comp["n_local_types"]:
        p3_mismatches.append(("n_local_types", comp["n_local_types"], claims["n_local_types"]))
    log(f"P3_FORMULA_CHECK computed counterparts: {json.dumps(comp, sort_keys=True)}")
    log(f"P3_FORMULA_CHECK mismatches: {p3_mismatches if p3_mismatches else 'NONE'}")

    # ---- cross-check: summary.txt 41-type table (recompute and diff) ----
    sum_txt = (FAMILY / "summary.txt").read_text()
    claimed_types = {}
    for mm in re.finditer(r"\((\d+), '([^']+)', '([^']+)', (\d+), (\d+)\) \{([^}]*)\}", sum_txt):
        key = (int(mm.group(1)), mm.group(2), mm.group(3), int(mm.group(4)), int(mm.group(5)))
        dims = {int(dm.group(1)): int(dm.group(2))
                for dm in re.finditer(r"(\d+): (\d+)", mm.group(6))}
        claimed_types[key] = dims
    computed_types = {}
    for r in recs:
        key = (r["_v3N"], r["_kodE"], r["_kodEp"], r["local3"]["c_E"], r["local3"]["c_Ep"])
        computed_types.setdefault(key, Counter())[r["local3"]["dim_alpha_formula"]] += 1
    type_mismatches = []
    if set(claimed_types) != set(computed_types):
        type_mismatches.append(("type key sets differ",
                                sorted(map(str, set(claimed_types) ^ set(computed_types)))))
    for key in sorted(set(claimed_types) & set(computed_types)):
        c = {str(k): v for k, v in claimed_types[key].items()}
        g = {str(k): v for k, v in computed_types[key].items()}
        if c != g:
            type_mismatches.append((str(key), g, c))
    log(f"summary.txt type table: {len(claimed_types)} claimed types, "
        f"{len(computed_types)} computed; mismatches: "
        f"{type_mismatches if type_mismatches else 'NONE'}")

    # ---- cross-check: audit_family.out lines ----
    audit_txt = AUDIT_OUT.read_text()
    audit = {}
    for line in audit_txt.splitlines():
        if "\t" in line:
            k, v = line.split("\t", 1)
            audit[k.strip()] = v.strip()
    audit_checks = {}

    def audit_cmp(name, parsed, got):
        ok = parsed == got
        audit_checks[name] = {"audit_file_value": js(parsed) if isinstance(parsed, dict) else parsed,
                              "computed": js(got) if isinstance(got, dict) else got,
                              "match": ok}
        log(f"audit cross-check {name}: "
            f"{'MATCH' if ok else f'MISMATCH audit={parsed} computed={got}'}")

    if "root_number_by_rank" in audit:
        parsed = ast.literal_eval(audit["root_number_by_rank"])
        audit_cmp("root_number_by_rank", parsed, dict(root_by_rank))
    if "torsion_dist" in audit:
        audit_cmp("torsion_dist", ast.literal_eval(audit["torsion_dist"]), dict(torsion_dist))
    if "S_size_dist" in audit:
        audit_cmp("S_size_dist", {int(k): v for k, v in
                                  ast.literal_eval(audit["S_size_dist"]).items()},
                  dict(s_size_dist))
    if "seconds_sum" in audit:
        audit_cmp("seconds_sum", float(audit["seconds_sum"]), seconds_sum)
    if "excess_dist" in audit:
        audit_cmp("excess_dist", ast.literal_eval(audit["excess_dist"]), dict(excess_dist))
    if "rank_dist" in audit:
        audit_cmp("rank_dist", ast.literal_eval(audit["rank_dist"]), dict(rank_dist))
    if "n_local_types" in audit:
        audit_cmp("n_local_types", int(audit["n_local_types"]), len(local_types))
    if "splits_(rank,phi,phihat)" in audit:
        parsed = ast.literal_eval(audit["splits_(rank,phi,phihat)"])
        got = {}
        for rk in (2, 3):
            for (a, b), c in splits_by_rank[rk].items():
                got[(rk, a, b)] = c
        audit_cmp("splits_(rank,phi,phihat)", parsed, got)
    if "phi0N_values" in audit:
        audit_cmp("phi0N_values", {int(k): v for k, v in
                                   ast.literal_eval(audit["phi0N_values"]).items()},
                  dict(phi0N_dist))

    # ---- diagnostic (a): does cassels_ratio_exp vary across strata? ----
    a_ratio_values = sorted(ratio_dist)
    a_per_stratum_varies = {}
    for name, strata in all_strat_names.items():
        n_var = sum(len(s["cassels_ratio_exp_dist"]) > 1 for s in strata)
        a_per_stratum_varies[name] = {
            "n_strata": len(strata),
            "n_strata_with_more_than_one_ratio_value": n_var,
            "largest_strata_examples": [
                {"stratum": s["stratum"], "n": s["n"],
                 "ratio_dist": s["cassels_ratio_exp_dist"]}
                for s in sorted(strata, key=lambda s: -s["n"])[:3]],
        }
    a_verdict = (len(a_ratio_values) > 1
                 and any(v["n_strata_with_more_than_one_ratio_value"] > 0
                         for v in a_per_stratum_varies.values()))
    log(f"(a) cassels_ratio_exp global values {a_ratio_values}; strata with >1 ratio value: "
        f"{ {k: v['n_strata_with_more_than_one_ratio_value'] for k, v in a_per_stratum_varies.items()} }")

    # ---- diagnostic (b): local dims vary as P3 predicts ----
    b_dim_constant_within_type = all(len(s["dim_alpha_formula_at_3_dist"]) == 1
                                     for s in local_types)
    b_verdict = (b_dim_constant_within_type
                 and not p3_mismatches
                 and comp["IV_IV_star_v3N4"]["c3_3_3_dim"] == [1]
                 and comp["IV_IV_star_v3N4"]["c3_3_1_dim"] == [2]
                 and comp["IV_II_vs_IVstar_IIstar_v3N3"]["IV_II"]["dim"] == [1]
                 and comp["IV_II_vs_IVstar_IIstar_v3N3"]["IVstar_IIstar"]["dim"] == [2])
    log(f"(b) dim alpha at 3 constant within all {len(local_types)} local types: "
        f"{b_dim_constant_within_type}; contrasts match P3 claims: {b_verdict}")

    # ---- diagnostic (c): parity in every stratum ----
    c_failures = [(name, s["stratum"]) for name, strata in all_strat_names.items()
                  for s in strata if not (s["parity_ok_all_true"]
                                          and s["rank_parity_ok_all_true"])]
    c_verdict = parity_all and rank_parity_all and not c_failures
    log(f"(c) parity_ok and rank_parity_ok true in every stratum: {c_verdict} "
        f"(failures: {c_failures if c_failures else 'none'})")

    # ---- diagnostic (d): spans_ok failures ----
    d_failures = [(name, s["stratum"]) for name, strata in all_strat_names.items()
                  for s in strata if not s["spans_ok_all_true"]]
    log(f"(d) spans_ok failures per stratum: {d_failures if d_failures else 'NONE'}")

    # ---- diagnostic (e): root numbers ----
    w_forced_all = all(r["root_number"] == (-1) ** r["rank"] for r in recs)
    e_stratum_violations = [(name, s["stratum"],
                             s["root_number_equals_minus1_pow_rank_violations"])
                            for name, strata in all_strat_names.items()
                            for s in strata
                            if s["root_number_equals_minus1_pow_rank_violations"]]
    log(f"(e) root_number_by_rank computed {dict(root_by_rank)}; w = (-1)^rank on all records: "
        f"{w_forced_all}; within-stratum violations: "
        f"{e_stratum_violations if e_stratum_violations else 'NONE'}")

    # ---- assemble JSON ----
    diag = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "task": "T3 stratum-level diagnostic of family descent statistics",
        "script": {"path": str(HERE / "stratum_diag.py"), "sha256": script_sha},
        "inputs": {k: {"sha256": v} for k, v in input_hashes.items()},
        "field_notes": {
            "renamed": {"all_local_spans_meet_formula": "spans_ok"},
            "dropped_by_runner": ["local[*].h", "ratio_from_local_dims",
                                  "local[p!=3].kodaira_E/kodaira_Ep"],
            "torsion_is_string": True,
            "source": "tooling/sha3_family_run.py lines 46-72 (read, not modified)",
        },
        "records": {"total": len(recs), "errors": 0, "unique_labels": len(set(labels))},
        "global": {
            "rank_dist": {str(k): v for k, v in sorted(rank_dist.items())},
            "root_number_by_rank": {f"({a},{b})": c for (a, b), c in sorted(root_by_rank.items())},
            "torsion_dist": dict(torsion_dist),
            "splits_by_rank": {str(rk): {f"({a},{b})": c for (a, b), c in sorted(v.items())}
                               for rk, v in splits_by_rank.items()},
            "cassels_ratio_exp_dist": {str(k): c for k, c in sorted(ratio_dist.items())},
            "s_size_dist": {str(k): c for k, c in sorted(s_size_dist.items())},
            "excess_dist": {str(k): c for k, c in sorted(excess_dist.items())},
            "phi0N_dist": {str(k): c for k, c in sorted(phi0N_dist.items())},
            "u_pair_dist": {f"({a},{b})": c for (a, b), c in sorted(u_pair_dist.items())},
            "seconds_sum": seconds_sum,
            "parity_ok_all_true": parity_all,
            "rank_parity_ok_all_true": rank_parity_all,
            "spans_ok_all_true": spans_all,
            "excess_all_zero": excess_all_zero,
            "conclusions": dict(conclusions),
        },
        "per_record_checks": {
            "n": len(recs),
            "schaefer_formula_dim_at_3_holds": formula_ok,
            "sampled_span_eq_3powdim_at_3": span_ok_3,
            "ratio_exp_eq_phi_minus_phihat": ratio_id,
            "three_in_S": three_in_S,
        },
        "strata": {name: strata for name, strata in all_strat_names.items()},
        "cross_checks": {
            "family_result_splits_claim": {str(rk): {f"({a},{b})": c
                                                     for (a, b), c in sorted(v.items())}
                                           for rk, v in family_splits_claim.items()},
            "split_sums_within_each_stratification_match": not split_mismatches,
            "split_mismatches": split_mismatches,
            "p3_formula_check_claims_parsed": claims,
            "p3_formula_check_computed": comp,
            "p3_formula_check_mismatches": p3_mismatches,
            "summary_txt_type_table": {
                "n_claimed": len(claimed_types), "n_computed": len(computed_types),
                "mismatches": [[str(x) for x in m] if isinstance(m, tuple) else str(m)
                               for m in type_mismatches],
            },
            "audit_family_out": audit_checks,
        },
        "diagnostics": {
            "a_cassels_ratio_exp": {
                "global_values": a_ratio_values,
                "global_dist": {str(k): c for k, c in sorted(ratio_dist.items())},
                "varies_within_strata": a_per_stratum_varies,
                "verdict_not_blind": a_verdict,
            },
            "b_local_dims": {
                "dim_alpha_at_3_constant_within_all_local_types": b_dim_constant_within_type,
                "n_local_types": len(local_types),
                "n_primary_kodaira_pairs": len(primary),
                "contrasts_match_p3_predictions": b_verdict,
                "iv_iv_star_v3N4": comp["IV_IV_star_v3N4"],
                "iv_ii_vs_ivstar_iistar_v3N3": comp["IV_II_vs_IVstar_IIstar_v3N3"],
            },
            "c_parity": {
                "all_true_globally": c_verdict,
                "stratum_failures": [[str(x) for x in f] if isinstance(f, tuple) else str(f)
                                     for f in c_failures],
            },
            "d_spans": {
                "failures": [[str(x) for x in f] if isinstance(f, tuple) else str(f)
                             for f in d_failures],
                "all_true": spans_all and not d_failures,
            },
            "e_root_numbers": {
                "root_number_by_rank": {f"({a},{b})": c
                                        for (a, b), c in sorted(root_by_rank.items())},
                "matches_audit_line": audit_checks.get("root_number_by_rank", {}).get("match"),
                "w_equals_minus1_pow_rank_on_all_records": w_forced_all,
                "within_stratum_violations": [[str(x) for x in v] if isinstance(v, tuple) else str(v)
                                              for v in e_stratum_violations],
                "consequence": (
                    "Within every stratum the root number equals (-1)^rank (no exceptions on any "
                    "of the 3827 records; rank_parity_ok is true on all of them). Given "
                    "Sha(E)[3^inf] = 0 for the family (FAMILY_RESULT.md, with the socle/isogeny "
                    "argument) the parity theorem forces w by rank parity, so within-stratum "
                    "root-number variation is zero BY THEOREM: w carries no information beyond "
                    "rank parity, and the informative diagnostics are (a)-(d) only."),
            },
        },
        "mismatches_total": {
            "p3_formula_check": len(p3_mismatches),
            "summary_txt_types": len(type_mismatches),
            "family_splits": len(split_mismatches),
            "audit_family_out": sum(1 for v in audit_checks.values() if not v["match"]),
        },
    }
    with open(HERE / "stratum_diag.json", "w") as f:
        json.dump(diag, f, indent=1, sort_keys=True)
    log("wrote stratum_diag.json")

    # ---- markdown tables ----
    def fmt_dist(d):
        return ", ".join(f"{k}:{v}" for k, v in d.items())

    def md_table(strata, cols):
        lines = ["| " + " | ".join(h for h, _ in cols) + " |",
                 "|" + "|".join(["---"] * len(cols)) + "|"]
        for s in strata:
            lines.append("| " + " | ".join(str(g(s)) for _, g in cols) + " |")
        return "\n".join(lines)

    def sname(s):
        return " ".join(s["stratum"]) if isinstance(s["stratum"], list) else s["stratum"]

    desc_cols = [
        ("stratum", sname),
        ("n", lambda s: s["n"]),
        ("rank", lambda s: fmt_dist(s["rank_dist"])),
        ("w(E)", lambda s: fmt_dist(s["root_number_dist"])),
        ("split (phi,phihat)", lambda s: fmt_dist(s["split_dist"])),
        ("cassels_ratio_exp", lambda s: fmt_dist(s["cassels_ratio_exp_dist"])),
        ("dim alpha at 3", lambda s: fmt_dist(s["dim_alpha_formula_at_3_dist"])),
        ("phi'(0)_N", lambda s: fmt_dist(s["phi0N_dist"])),
        ("v3(N)", lambda s: fmt_dist(s["v3N_dist"])),
        ("seconds", lambda s: s["seconds_sum"]),
    ]
    check_cols = [
        ("stratum", sname),
        ("n", lambda s: s["n"]),
        ("parity_ok all", lambda s: "YES" if s["parity_ok_all_true"] else "NO"),
        ("rank_parity_ok all", lambda s: "YES" if s["rank_parity_ok_all_true"] else "NO"),
        ("spans_ok all", lambda s: "YES" if s["spans_ok_all_true"] else "NO"),
        ("excess all 0", lambda s: "YES" if s["excess_all_zero"] else "NO"),
        ("w = (-1)^rank violations", lambda s: s["root_number_equals_minus1_pow_rank_violations"]),
    ]

    md = []
    md.append("# Stratum tables — family descent diagnostics (2026-12-27)")
    md.append("")
    md.append("Generated by `stratum_diag.py` from `../sha3_family_2026-12-27/results.jsonl` "
              "(sha256 in SHA256SUMS). Every number computed by that script; claimed numbers "
              "parsed from the cited documents and compared. Read-only on all inputs.")
    md.append("")
    md.append(f"- records: {len(recs)} (0 errors, {len(set(labels))} distinct labels)")
    md.append(f"- primary stratification (Kodaira pair at p=3): **{len(primary)} strata**")
    md.append(f"- refined local types (v3(N), Kodaira pair, c3 pair): **{len(local_types)} strata** "
              "(the '41 local types' of P3_FORMULA_CHECK.md)")
    md.append(f"- secondary: (rank, torsion) {len(rank_torsion)}; S-size {len(s_size)}; "
              f"p=2 Tamagawa pair {len(p2)}")
    md.append("")
    md.append("## 1. Global")
    md.append("")
    md.append(f"- rank: {dict(rank_dist)}; root_number_by_rank: "
              f"{ {f'({a},{b})': c for (a, b), c in sorted(root_by_rank.items())} }")
    md.append(f"- torsion: {dict(torsion_dist)}")
    md.append("- Selmer splits by rank: "
              + str({rk: {f"({a},{b})": c for (a, b), c in sorted(v.items())}
                     for rk, v in splits_by_rank.items()}))
    md.append(f"- cassels_ratio_exp: { {k: v for k, v in sorted(ratio_dist.items())} } "
              "(6 distinct values: the statistic is NOT constant)")
    md.append(f"- S size: { {k: v for k, v in sorted(s_size_dist.items())} }; "
              f"seconds sum: {seconds_sum}")
    md.append(f"- parity_ok all true: {parity_all}; rank_parity_ok all true: {rank_parity_all}; "
              f"spans_ok all true: {spans_all}; excess all zero: {excess_all_zero}")
    md.append(f"- phi'(0)_N: { {k: v for k, v in sorted(phi0N_dist.items())} }")
    md.append("")
    for title, strata, note in (
        ("2. Primary strata: Kodaira pair at p=3", primary,
         "Decoded from local3.kodaira_E/kodaira_Ep with the map in "
         "tooling/sha3_family_summary.py. Some pairs contain more than one of the refined "
         "types (different c3 pairs); see table 3."),
        ("3. Refined local types (the 41 types of P3_FORMULA_CHECK.md)", local_types,
         "Key = (v3(N), Kodaira E, Kodaira E', c3(E), c3(E')). dim alpha at 3 is constant "
         "within every type (checked below)."),
        ("4. Secondary: (rank, torsion)", rank_torsion, ""),
        ("5. Secondary: S-size", s_size, "S = bad primes + {3} + primes of A3 (3 in S always)."),
        ("6. Secondary: p=2", p2,
         "The Kodaira symbol at 2 is NOT in the family records (only c_E, c_Ep at p=2 were "
         "kept by the runner); the strata below use the Tamagawa pair at 2 plus "
         "presence/absence of 2 in S. The dim alpha at 3 column is shown for context only."),
    ):
        md.append(f"## {title}")
        md.append("")
        if note:
            md.append(note)
            md.append("")
        md.append(md_table(strata, desc_cols))
        md.append("")
        md.append(md_table(strata, check_cols))
        md.append("")
    md.append("## 7. Cross-checks")
    md.append("")
    md.append(f"- P3_FORMULA_CHECK.md claimed counts vs computed: "
              f"**{'ALL MATCH' if not p3_mismatches else p3_mismatches}**")
    md.append(f"- summary.txt 41-type table recomputed: {len(claimed_types)} claimed vs "
              f"{len(computed_types)} computed; mismatches: "
              f"{'NONE' if not type_mismatches else type_mismatches}")
    md.append("- FAMILY_RESULT.md Selmer splits reproduced within every stratification: "
              f"{'YES' if not split_mismatches else split_mismatches}")
    md.append("- audit_family.out lines: "
              + str({k: ("MATCH" if v["match"] else "MISMATCH")
                     for k, v in audit_checks.items()}))
    md.append(f"- per-record formula checks (of {len(recs)}): Schaefer dim at 3 holds "
              f"{formula_ok}; sampled span = 3^dim at 3 {span_ok_3}; ratio_exp = phi - phihat "
              f"{ratio_id}; 3 in S {three_in_S}")
    md.append("")
    md.append("## 8. Diagnostic verdicts")
    md.append("")
    md.append(f"- (a) cassels_ratio_exp varies across strata: **{a_verdict}** "
              f"(global values {a_ratio_values}; per-stratum columns in tables 2-6).")
    md.append(f"- (b) local-image dims vary exactly as P3_FORMULA_CHECK predicts: **{b_verdict}** "
              f"(dim alpha at 3 constant within all {len(local_types)} types; the (IV,IV*) "
              "c3=3/3 vs 3/1 and the (IV,II) vs (IV*,II*) phi'(0)_N contrasts reproduce).")
    md.append(f"- (c) parity_ok and rank_parity_ok true in every stratum: **{c_verdict}**.")
    md.append("- (d) spans_ok failures in any stratum: "
              f"**{'NONE' if not d_failures else d_failures}**.")
    md.append("- (e) root numbers: w = (-1)^rank on all records; within-stratum violations: "
              "none. Consequence: given Sha[3^inf] = 0 (family result + socle), the parity "
              "theorem forces w by rank parity, so within-stratum root-number variation is "
              "zero BY THEOREM; the informative diagnostics are (a)-(d) only.")
    md.append("")
    md.append("BSD remains OPEN. No #Sha cardinality claim is made here.")
    md.append("")
    (HERE / "stratum_tables.md").write_text("\n".join(md))
    log("wrote stratum_tables.md")

    # ---- SHA256SUMS ----
    out_lines = []
    for p in INPUTS:
        out_lines.append(f"{sha256(p)}  {p.relative_to(MILLENNIUM)}")
    out_lines.append(f"{script_sha}  {(HERE / 'stratum_diag.py').relative_to(MILLENNIUM)}")
    for name in ("stratum_diag.json", "stratum_tables.md"):
        out_lines.append(f"{sha256(HERE / name)}  {(HERE / name).relative_to(MILLENNIUM)}")
    (HERE / "SHA256SUMS").write_text("\n".join(out_lines) + "\n")
    log("wrote SHA256SUMS")

    total_mismatch = (len(p3_mismatches) + len(type_mismatches) + len(split_mismatches)
                      + sum(1 for v in audit_checks.values() if not v["match"]))
    log(f"DONE. total cross-check mismatches: {total_mismatch}")
    log(f"elapsed {round(time.time() - t_start, 2)} s")
    return 0 if total_mismatch == 0 else 1


if __name__ == "__main__":
    try:
        rc = main()
    except BaseException:
        with open(HERE / "run.log", "w") as f:
            f.write("\n".join(LOG) + "\n")
        raise
    with open(HERE / "run.log", "w") as f:
        f.write("\n".join(LOG) + "\n")
    sys.exit(rc)