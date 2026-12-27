"""Occlusion receipt M-16: the compositional case (u = 2 AND index = 3).

The single surveyed curve where two defects stack: the stored model is non-minimal
(u = 2) and the points ellrank returns span a proper sublattice (index 3 in the
direction of the diagnosed generator Q), so the leading-coefficient quotient comes
back as 2/9 — not a rational square, which is exactly why the survey's bucket
routing never runs its index diagnosis on it. This repro runs the curve through the
survey's own path, a PARI witness block, the index diagnosis called directly, and a
two-axis precision sweep, then writes a one-page receipt — only when every check
passes.

Scope: a receipt about the instrument's occlusion behavior, never about BSD.
#Sha is not computed anywhere here; the ledger status is unchanged (BSD OPEN).

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/occlusion_repro.py          # check + write
  python3.14 research/cqrf/problems/millennium/tooling/occlusion_repro.py --check   # re-render, compare, never write
  python3.14 ... --force-fail O2                                                   # emission-refusal test
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from decimal import Decimal, localcontext
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[5]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.cqrf.problems.millennium.tooling import bsd_leading_coefficient as B
from research.cqrf.tools.proof_ledger import GRADES

RECEIPT = Path(__file__).resolve().parents[1] / "evidence" / "receipt_m16.md"
REPRODUCE = "python3.14 research/cqrf/problems/millennium/tooling/occlusion_repro.py"

PAIR = (-16, 16)

# Enforced, not documentary: a hit in the receipt body refuses emission (after
# core/guardrails.py). The REFUSAL PAYLOAD section is the one place a forbidden
# string may appear — it names the claim in order to cap it, which is a refusal,
# not an assertion; the scan therefore covers everything outside that section.
FORBIDDEN_CLAIMS = (
    "proves BSD",
    "proves #Sha",
    "independent confirmation",
    "passes at 1e-",
    "test passes",
)

# Each check declares its discriminating power (after core/nulls.py).
CHECK_POWER = {
    "O1": "discriminating: exact integer arithmetic and PARI's own reduction data "
          "on one named curve; a collapsed check cannot invent v = [2,0,0,4]",
    "O2": "discriminating: O(1) power against clean, pure-u and pure-index classes "
          "— only the joint repair lands on 1",
    "O3": "discriminating: exact GP coordinate equality (3Q = -P) plus two height "
          "ratios at 1e-55, single-source PARI",
    "O4": "discriminating, cross-tool: Arb period against PARI ellbsd; assumes no "
          "conjecture (ellbsd = Omega_min * prod c_p / t^2, #Sha cancels)",
    "O5": "discriminating, single-source: PARI's ellbsd against PARI's ellheight "
          "of the diagnosed generator; discriminates assembly errors, not tool "
          "independence — declared as such",
    "O6": "classifier, degenerate by design: composition-locked values pass the "
          "precision sweep; it only screens drift and the 53-bit display control",
}

# The typed refusal payload, attached at emission (after agent/epistemic.py:
# a finding that fails a rule raises rather than being softened into prose).
REFUSAL = {
    "type": "UNMODELED",
    "refuses": [
        {"claim": "#Sha(E/Q) = 1", "grade_cap": "assumption",
         "why": ("the joint correction equals 1 within its ball under the "
                 "assumption that Q generates E(Q)/tors; a further index-3 "
                 "enlargement fits the same measured inputs with #Sha = 9 "
                 "(quotient 9, also a square). Not computed, not established.")},
        {"claim": "independent confirmation", "grade_cap": "measured",
         "why": ("L, ellbsd, ellrank and ellheight are single-source PARI 2.19.1; "
                 "only the period is cross-tool (Arb vs PARI).")},
        {"claim": "index = 3 (unqualified)", "grade_cap": "machine_bounded",
         "why": ("exact in the Q-direction only (3Q = -P as a coordinate "
                 "equality); the global generation claim stays assumption.")},
    ],
    "emits_instead": ["the graded number table", "the classification",
                      "doesNotEstablish", "NOT_CHECKED"],
}


class EmissionRefused(Exception):
    """A body-level rule failed; nothing is written."""


def _radius(enclosure: str) -> float:
    """Declared radius of an _fmt enclosure string; inf if it has none."""
    m = re.search(r"\+/-\s*([0-9.e+-]+)", enclosure)
    return float(m.group(1)) if m else float("inf")


# ---------------------------------------------------------------- computation

def build_witness_script(pair: tuple[int, int]) -> str:
    """Block B: ellglobalred (N, v), ellbsd, eltors, rank bounds — pinned precision."""
    a, b = pair
    return (
        "default(realprecision, 80);setrand(42);\n"
        "{my(E,g,T,rk,an);"
        f"E=ellinit([0,0,0,{a},{b}]);g=ellglobalred(E);T=elltors(E);"
        "rk=ellrank(E);an=ellanalyticrank(E);"
        f'printf("WIT\\t{a}\\t{b}\\t%d\\t%s\\t%s\\t%d\\t%d\\t%d\\t%d\\n",'
        "g[1],Str(g[2]),Str(ellbsd(E)),T[1],rk[1],rk[2],an[1]);}\n"
    )


def _run_gp(script: str, timeout: int = 1200) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    proc = subprocess.run(["gp", "-q", path], capture_output=True, text=True,
                          timeout=timeout)
    return proc.stdout.splitlines()


def _inputs() -> dict:
    def git(*args: str) -> str:
        try:
            return subprocess.run(["git", *args], cwd=_ROOT, capture_output=True,
                                  text=True, timeout=60).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return ""
    try:
        import flint
        flint_version = getattr(flint, "__version__", "absent")
    except Exception:
        flint_version = "absent"
    return {
        "commit": git("rev-parse", "HEAD") or "absent",
        "pari_gp": None,                 # filled from run_gp's version query
        "pari_realprecision_digits": "80",
        "arb_precision_bits": str(B.PREC),
        "python_flint": flint_version,
        "python": sys.version.split()[0],
        "digest_algorithm": "sha256",
    }


def _t1_sweep(pair: tuple[int, int], before_str: str) -> dict:
    """Recompute the full before-number on a second precision axis (384, 160).

    T1 screens drift: precision-sensitive iff the two balls fail to overlap. The
    known display-artifact contrast case is quarantined elsewhere; here the value
    is composition-locked, so the sweep passes by design (O6 is flagged
    degenerate for exactly that reason).
    """
    old = B.PREC
    B.PREC = 384
    try:
        script = B.build_gp_script([pair]).replace(
            "default(realprecision, 80);",
            "default(realprecision, 160);setrand(42);")
        _, rows = B.run_gp(script, expected=1)
        row = rows[0]
        omega2, detail2 = B.real_period(row["a"], row["b"])
        lc2 = B.leading_coefficient(row, omega2, detail2)
        before2_str = lc2["sha_predicted_enclosure"]
        l2, reg2 = row["l_derivative_raw"], row["regulator_of_returned_points"]
    finally:
        B.PREC = old
    with B._working_precision():
        b1 = B._parse(before_str)
        b2 = B._parse(before2_str)
        d = b1 - b2
        # Closed-interval overlap: not certainly above, not certainly below.
        overlap = not (d > 0) and not (d < 0)
        diff_ball = B._fmt(d)

    def _center(enc: str) -> Decimal:
        return Decimal(enc.split("+/-")[0].strip("[ ").strip())

    # float() cannot resolve a 1e-51 shift at magnitude 0.2 (double has 16
    # digits); the printed midpoints carry 53+ digits, so subtract them exactly.
    with localcontext() as ctx:
        ctx.prec = 80
        shift = abs(_center(before_str) - _center(before2_str))
    return {"before_192_80": before_str, "before_384_160": before2_str,
            "overlap": bool(overlap),
            "midpoint_shift": "0" if shift == 0 else f"{shift:.3E}",
            "diff_ball": diff_ball,
            "center_digits": len(before_str.split("+/-")[0].strip("[ ").strip()),
            "l_derivative_160": l2, "regulator_160": reg2}


def compute() -> dict:
    inputs = _inputs()
    # ellrank's generator search draws from PARI's RNG (the default seed varies
    # between processes): without the pin, the returned point — hence the
    # regulator and the before-number — changes between runs. setrand(42)
    # reproduces the spec's measured basis P = [-4,4].
    row_script = B.build_gp_script([PAIR]).replace(
        "default(realprecision, 80);", "default(realprecision, 80);setrand(42);")
    version, rows = B.run_gp(row_script, expected=1)
    inputs["pari_gp"] = version or "absent"
    row = rows[0]
    a, b = PAIR

    # Block A through the survey's own path.
    omega, detail = B.real_period(a, b)
    lc = B.leading_coefficient(row, omega, detail)
    delta = -16 * (4 * a**3 + 27 * b**2)

    # Block B: the PARI witness.
    wit = None
    for line in _run_gp(build_witness_script(PAIR)):
        p = line.split("\t")
        # WIT <a> <b> N v ellbsd tors rank upper analytic — 10 fields.
        if p[0] == "WIT" and len(p) == 10:
            wit = {"n": int(p[3]), "v": p[4].replace(" ", ""), "ellbsd": p[5],
                   "tors": int(p[6]), "rank_lower": int(p[7]),
                   "rank_upper": int(p[8]), "analytic": int(p[9])}
    if wit is None:
        raise RuntimeError("witness block returned no WIT line for (-16,16)")
    u = int(wit["v"].strip("[]").split(",")[0])

    # Block C: the index diagnosis, called directly on this row (the survey never
    # does — 2/9 is not a rational square, so the row lands in not_a_square and
    # survey() only feeds fractional rows to the diagnosis).
    # Same RNG pin for the diagnosis's own ellrank call — its returned points are
    # the 3Q = -P witness. Injected at this call site; the shared instrument is
    # not edited (a pin inside bsd_leading_coefficient.py is a separate decision).
    _orig_diag = B.build_diagnosis_script
    B.build_diagnosis_script = lambda curves: _orig_diag(curves).replace(
        "default(realprecision, 80);", "default(realprecision, 80);setrand(42);", 1)
    try:
        diagnosis = B.regulator_diagnosis([lc])
    finally:
        B.build_diagnosis_script = _orig_diag
    rec = diagnosis["records"][0]
    if not rec.get("diagnosed") or not rec.get("returned_points"):
        raise RuntimeError("index diagnosis did not run on (-16,16)")

    with B._working_precision():
        before = B._parse(lc["sha_predicted_enclosure"])
        divu = before / u
        diag = B._parse(rec["quotient_with_diagnosed_basis_enclosure"])
        joint = diag / u
        ell = B._parse(wit["ellbsd"])
        Lval = B._parse(row["l_derivative_raw"])
        t, c = row["torsion_order"], row["tamagawa_product"]
        ratio = Lval / ell
        hq = B._parse(rec["diagnosed_point_height"])
        ratio_diff = abs(ratio - hq)
        mech_lhs = u * omega
        mech_rhs = ell * t * t / c
        mech_diff = abs(mech_lhs - mech_rhs)
        mech_ok = bool(mech_diff <= B.arb("1e-49") * mech_lhs)
        ratio_ok = bool(ratio_diff <= B.arb("1e-55"))
        divu_19 = abs(divu - (B.arb(1) / 3) ** 2)
        diag_2 = abs(diag - 2)
        joint_1 = abs(joint - 1)
        shadow_divu_ok = bool(divu_19 <= B.arb("1e-45"))
        shadow_diag_ok = bool(diag_2 <= B.arb("1e-45"))
        joint_ok = bool(joint_1 <= B.arb("1e-49"))
        divu_sq = B.rational_square(divu)
        joint_sq = B.rational_square(joint)

    sweep = _t1_sweep(PAIR, lc["sha_predicted_enclosure"])

    return {
        "inputs": inputs, "row": row, "lc": lc, "omega": omega,
        "detail": detail, "u": u, "delta": delta, "wit": wit,
        "diagnosis": diagnosis, "rec": rec,
        "before_str": lc["sha_predicted_enclosure"],
        "divu_str": B._fmt(divu),
        "diag_str": rec["quotient_with_diagnosed_basis_enclosure"],
        "joint_str": B._fmt(joint),
        "omega_str": lc["real_period_enclosure"],
        "ratio_str": B._fmt(ratio),
        "hq_str": rec["diagnosed_point_height"],
        "mech": {"lhs_str": B._fmt(mech_lhs), "rhs_str": B._fmt(mech_rhs),
                 "diff_str": B._fmt(mech_diff)},
        "ratio_diff_str": B._fmt(ratio_diff),
        "divu_19_str": B._fmt(divu_19),
        "diag_2_str": B._fmt(diag_2),
        "joint_1_str": B._fmt(joint_1),
        "L_str": row["l_derivative_raw"],
        "reg_str": row["regulator_of_returned_points"],
        "divu_sqrt": f"{divu_sq[0]}/{divu_sq[1]}" if divu_sq else None,
        "joint_sqrt": f"{joint_sq[0]}/{joint_sq[1]}" if joint_sq else None,
        "pass": {"mech": mech_ok, "ratio": ratio_ok,
                 "shadow_divu": shadow_divu_ok, "shadow_diag": shadow_diag_ok,
                 "joint": joint_ok},
        "sweep": sweep,
    }


# ---------------------------------------------------------------- checks

def _enclosures_fmt_clean(strings: list[str]) -> list[str]:
    """The 53-bit display control: every enclosure must look like _fmt output.

    _fmt renders at PREC: a long center, or a residual ball whose center sits inside
    its own radius (printed radius-only). str(arb) at python-flint's 53-bit default
    renders a 1e-57 ball as a 3.4e-15 radius — absent/short center with a fat radius,
    which fails both branches and is named here.
    """
    bad = []
    for s in strings:
        if " +/- " not in s:
            continue
        parts = s.strip("[]").split(" +/- ")
        center_digits = len(re.sub(r"[^0-9]", "", parts[0])) if len(parts) == 2 else 0
        if center_digits >= 20 or _radius(s) <= 1e-45:
            continue
        bad.append(s)
    return bad


def _all_enclosures(data: dict) -> list[str]:
    m, rec, sw = data["mech"], data["rec"], data["sweep"]
    return [data["before_str"], data["divu_str"], data["diag_str"], data["joint_str"],
            data["omega_str"], data["ratio_str"], m["lhs_str"], m["rhs_str"],
            m["diff_str"], data["ratio_diff_str"], data["divu_19_str"],
            data["diag_2_str"], data["joint_1_str"],
            rec["regulator_ratio_returned_over_diagnosed"],
            sw["before_192_80"], sw["before_384_160"]]


def run_checks(data: dict, force_fail: str | None = None) -> list[dict]:
    row, wit, rec, lc = data["row"], data["wit"], data["rec"], data["lc"]
    u, delta, n = data["u"], data["delta"], data["wit"]["n"]
    if not rec.get("diagnosed") or not rec.get("returned_points"):
        raise RuntimeError("index diagnosis did not run on (-16,16)")
    ret = rec["returned_points"][0]
    sw = data["sweep"]

    # O1 — witness: exact integers and PARI's own reduction data on one named curve.
    o1_parts = [
        ("N=37", n == 37),
        ("v=[2,0,0,4]", wit["v"] == "[2,0,0,4]"),
        ("u=2", u == 2),
        ("delta=151552", delta == 151552),
        ("delta=4096*N", delta == 4096 * n),
        ("delta/u^12=N", delta % u ** 12 == 0 and delta // u ** 12 == n),
        ("tam=1", row["tamagawa_product"] == 1),
        ("tors=1", row["torsion_order"] == 1),
        ("rank=upper=analytic=1",
         row["rank"] == row["rank_upper_bound"] == row["analytic_rank"] == 1),
        ("witness_rank_agrees",
         wit["rank_lower"] == wit["rank_upper"] == wit["analytic"] == 1),
        ("witness_tors_agrees", wit["tors"] == row["torsion_order"]),
    ]
    o1_ok = all(v for _, v in o1_parts)
    o1_detail = " ".join(f"{k}={v}" for k, v in o1_parts)

    # O2 — ladder: each rung's square classification and both shadowing equalities.
    o2_parts = [
        ("before_not_square", not lc["sha_is_rational_square"]),
        ("divu_sqrt=1/3", data["divu_sqrt"] == "1/3"),
        ("diagnosed_not_square", not rec["quotient_is_rational_square"]),
        ("joint_sqrt=1/1", data["joint_sqrt"] == "1/1"),
        ("joint_within_1e-49", data["pass"]["joint"]),
        ("shadow_divu=1/9", data["pass"]["shadow_divu"]),
        ("shadow_diagnosed=2", data["pass"]["shadow_diag"]),
    ]
    o2_ok = all(v for _, v in o2_parts)
    o2_detail = " ".join(f"{k}={v}" for k, v in o2_parts)

    # O3 — index witness: exact GP coordinate equality plus two height ratios.
    with B._working_precision():
        h_ratio = B._parse(ret["height_over_diagnosed_point"])
        reg_ratio = B._parse(rec["regulator_ratio_returned_over_diagnosed"])
        h_diff, r_diff = abs(h_ratio - 9), abs(reg_ratio - 9)
        h_ok = bool(h_diff <= B.arb("1e-55"))
        r_ok = bool(r_diff <= B.arb("1e-55"))
    o3_parts = [
        ("3Q=-P exact", bool(ret["three_q_equals_negated_point"])),
        ("h(P)/h(Q)=9 within 1e-55", h_ok),
        ("reg_ratio=9 within 1e-55", r_ok),
    ]
    o3_ok = all(v for _, v in o3_parts)
    o3_detail = (" ".join(f"{k}={v}" for k, v in o3_parts) +
                 f" |h(P)/h(Q)-9|={B._fmt(h_diff)} |reg_ratio-9|={B._fmt(r_diff)}")

    # O4 — mechanism, cross-tool (Arb period against PARI ellbsd; #Sha cancels).
    o4_ok = data["pass"]["mech"]
    o4_detail = (f"|2*Omega - ellbsd*t^2/c|={data['mech']['diff_str']} "
                 f"<= 1e-49*value pass={o4_ok}")

    # O5 — consistency, single-source (PARI ellbsd against PARI ellheight).
    o5_ok = data["pass"]["ratio"]
    o5_detail = (f"|L/ellbsd - h(Q)|={data['ratio_diff_str']} <= 1e-55 "
                 f"pass={o5_ok} (declared single-source, not independence)")

    # O6 — sweep: value invariance across both axes plus the _fmt display control.
    l_pref = data["L_str"][:80] == sw["l_derivative_160"][:80]
    r_pref = data["reg_str"][:80] == sw["regulator_160"][:80]
    bad_enc = _enclosures_fmt_clean(_all_enclosures(data))
    o6_ok = bool(sw["overlap"]) and l_pref and r_pref and not bad_enc
    o6_detail = (f"overlap={sw['overlap']} midpoint_shift={sw['midpoint_shift']} "
                 f"center_digits={sw['center_digits']} diff_ball={sw['diff_ball']} "
                 f"L_prefix_78={l_pref} reg_prefix_78={r_pref} "
                 f"fmt_control_bad={bad_enc or 'none'}")

    checks = [
        {"id": "O1", "name": "witness", "degenerate": False, "pass": o1_ok,
         "detail": o1_detail},
        {"id": "O2", "name": "ladder", "degenerate": False, "pass": o2_ok,
         "detail": o2_detail},
        {"id": "O3", "name": "index witness", "degenerate": False, "pass": o3_ok,
         "detail": o3_detail},
        {"id": "O4", "name": "mechanism", "degenerate": False, "pass": o4_ok,
         "detail": o4_detail},
        {"id": "O5", "name": "consistency", "degenerate": False, "pass": o5_ok,
         "detail": o5_detail},
        {"id": "O6", "name": "sweep", "degenerate": True, "pass": o6_ok,
         "detail": o6_detail},
    ]
    if force_fail:
        for c in checks:
            if c["id"] == force_fail:
                c["pass"] = False
                c["detail"] += f"; FORCED FAILURE ({force_fail}) — emission-refusal test"
    return checks


def stdout_lines(data: dict, checks: list[dict]) -> list[str]:
    """The deterministic part of stdout: every figure the receipt may quote lives here."""
    out = []
    for k, v in data["inputs"].items():
        out.append(f"INPUTS\t{k}={v}")
    row, wit, rec, lc = data["row"], data["wit"], data["rec"], data["lc"]
    u, delta = data["u"], data["delta"]
    out.append(
        f"CURVE\t(-16,16)\tN={row['conductor']}\tv={wit['v']}\tu={u}\tdelta={delta}"
        f"\tdelta_over_u_pow_12={delta // u ** 12}\trank={row['rank']}"
        f"\trank_upper={row['rank_upper_bound']}\tanalytic={row['analytic_rank']}"
        f"\ttam={row['tamagawa_product']}\ttors={row['torsion_order']}"
        f"\tcomponents={data['detail']['components']}\tL={data['L_str']}"
        f"\treg={data['reg_str']}\tellbsd={wit['ellbsd']}\tOmega={data['omega_str']}")
    out.append(
        f"WIT\tN={wit['n']}\tv={wit['v']}\tellbsd={wit['ellbsd']}\ttors={wit['tors']}"
        f"\trank={wit['rank_lower']}\trank_upper={wit['rank_upper']}"
        f"\tanalytic={wit['analytic']}")
    ret = rec["returned_points"][0]
    out.append(
        f"DIAG\tpoint={rec['diagnosed_point']}\thQ={rec['diagnosed_point_height']}"
        f"\treturned={ret['point']}\theight_ratio={ret['height_over_diagnosed_point']}"
        f"\t3Q_neg_P={ret['three_q_equals_negated_point']}"
        f"\treg_returned={rec['regulator_of_returned_points']}"
        f"\treg_diagnosed={rec['regulator_of_diagnosed_basis']}"
        f"\treg_ratio={rec['regulator_ratio_returned_over_diagnosed']}"
        f"\tsearch_bound=20000"
        f"\tbecame_squares={data['diagnosis']['became_integer_squares']}")
    out.append(
        f"LADDER\tnone={data['before_str']}\tdivu={data['divu_str']}"
        f"\tdivu_sqrt={data['divu_sqrt']}\tdiagnosed={data['diag_str']}"
        f"\tdiagnosed_sqrt={rec['quotient_sqrt']}\tjoint={data['joint_str']}"
        f"\tjoint_sqrt={data['joint_sqrt']}")
    out.append(
        f"LADDER_CHECK\tbefore_square={lc['sha_is_rational_square']}"
        f"\tdivu_sqrt={data['divu_sqrt']}"
        f"\tdiagnosed_square={rec['quotient_is_rational_square']}"
        f"\tjoint_ok={data['pass']['joint']}\tshadow_divu={data['pass']['shadow_divu']}"
        f"\tshadow_diagnosed={data['pass']['shadow_diag']}\tbound=1e-45")
    m = data["mech"]
    out.append(f"MECH\t2Omega={m['lhs_str']}\tellbsd_t2_over_c={m['rhs_str']}"
               f"\tdiff={m['diff_str']}\tbound=1e-49\tpass={data['pass']['mech']}")
    out.append(f"O5\tL_over_ellbsd={data['ratio_str']}\thQ={data['hq_str']}"
               f"\tdiff={data['ratio_diff_str']}\tbound=1e-55"
               f"\tpass={data['pass']['ratio']}")
    sw = data["sweep"]
    out.append(f"SWEEP\taxes=192/80+384/160\tbefore_192_80={sw['before_192_80']}"
               f"\tbefore_384_160={sw['before_384_160']}\toverlap={sw['overlap']}"
               f"\tmidpoint_shift={sw['midpoint_shift']}"
               f"\tcenter_digits={sw['center_digits']}\tdiff_ball={sw['diff_ball']}"
               f"\tL_prefix_78={data['L_str'][:80] == sw['l_derivative_160'][:80]}"
               f"\treg_prefix_78={data['reg_str'][:80] == sw['regulator_160'][:80]}")
    out.append("NOTE\tintegrate_tol=1e-40\tprecision_axes=192/80+384/160"
               "\trng_pin=setrand(42)_ellrank_generator_search"
               "\tdisplay_artifact=str(arb)_53bit_renders_1e-57_as_radius_3.4e-15"
               "\tsearch=20000")
    for c in checks:
        deg = "true" if c["degenerate"] else "false"
        out.append(f"CHECK\t{c['id']}\t{c['name']}\tdegenerate={deg}"
                   f"\tpass={c['pass']}\tpower={CHECK_POWER[c['id']]}"
                   f"\tdetail={c['detail']}")
    for claim, grade, evidence in CLAIM_GRADES(data):
        out.append(f"CLAIM\t{claim}\t{grade}\t{evidence}")
    for item in NOT_CHECKED:
        out.append(f"NOT_CHECKED\t{item}")
    out.append(f"DOES_NOT_ESTABLISH\t{does_not_establish()}")
    out.append(f"REPRODUCE\t{REPRODUCE}")
    return out


# ---------------------------------------------------------------- receipt body

def CLAIM_GRADES(data: dict) -> list[tuple[str, str, str]]:
    """Every claim of the receipt, graded with a value from proof_ledger.GRADES."""
    rec, sw = data["rec"], data["sweep"]
    n, v, delta = data["wit"]["n"], data["wit"]["v"], data["delta"]
    return [
        (f"N = {n}, v = {v}, delta = {delta} = 4096*N, tam = 1, tors = 1, rank = 1 "
         f"(one named curve)", "machine_bounded",
         "PARI ellglobalred/elltors/ellrank/ellanalyticrank on (-16,16); exact "
         "integer delta arithmetic — bounded, not general"),
        ("Omega, before = 2/9, ÷u = 1/9, diagnosed = 2, joint = 1 (enclosed)",
         "machine_bounded",
         "Arb enclosures via _fmt from this run; the four ladder values"),
        ("3Q = -P exact; height and regulator ratios = 9", "machine_bounded",
         "GP exact coordinate equality and ellheight, single-source PARI"),
        (f"2*Omega = ellbsd*t^2/c within {data['mech']['diff_str']}", "machine_bounded",
         "cross-tool: Arb period against PARI ellbsd; #Sha cancels in ellbsd's "
         "definition, so this assumes no conjecture"),
        (f"T1 value-invariance (midpoint shift {sw['midpoint_shift']}, difference "
         f"ball {sw['diff_ball']}); the joint correction "
         f"= {data['joint_str']}", "measured",
         "two precision axes, balls overlap; an assembly, never a claim about #Sha"),
        ("2/9 cannot be #Sha(E/Q)", "cited",
         "Cassels: a finite #Sha is a perfect square, and 2/9 is not even an "
         "integer; literature, not re-proved here"),
        ("dx/(2y) picks up 1/u", "hand_proof",
         "two-line algebra; never machine-checked"),
        ("Q generates E(Q)/tors; index = 3 globally", "assumption",
         "explicitly not established — a further index-3 fits the same measured "
         "inputs with #Sha = 9 (quotient 9, also a square)"),
        ("BSD itself", "assumption", "status OPEN; never claimed by this receipt"),
    ]


NOT_CHECKED = [
    "Whether Q' = Q/3 exists in E(Q): the diagnosis scans integral points "
    "|x| <= 20000 only; a non-integral or larger generator is not excluded.",
    "#Sha by descent; an independent L-value computation (blocked: no second "
    "toolchain installed).",
    "The other five R=20 non-squares (separate decision; not in this receipt).",
    "Tamagawa product, torsion, rank: PARI single-source.",
]


def does_not_establish() -> str:
    return (
        "#Sha is never computed; the ladder is an assembly, and the generation "
        "assumption is exactly what refuses the \"#Sha = 1\" reading. Route "
        "independence: only the period is cross-tool; the L-value is PARI in both "
        "routes. BSD; the ledger status is unchanged (BSD OPEN). Anything beyond "
        "this one curve (N = 37, one model, one family member)."
    )


def render(data: dict, checks: list[dict], digest: str) -> str:
    """The one-page receipt. Every figure is rendered from this run's own values."""
    inp = data["inputs"]
    rec, sw, m = data["rec"], data["sweep"], data["mech"]
    row, wit, lc = data["row"], data["wit"], data["lc"]
    ret = rec["returned_points"][0]
    n, v, delta, u = data["wit"]["n"], data["wit"]["v"], data["delta"], data["u"]
    L: list[str] = []
    add = L.append
    add("# Occlusion receipt M-16 — (−16,16), the compositional case")
    add("")
    add("## What this is / is not")
    add("")
    add("A receipt about the instrument's occlusion behavior on one named curve: "
        "at u = 2 AND index = 3 the leading-coefficient quotient comes back as "
        "2/9, which is not a rational square, so the survey's bucket routing never "
        "runs its index diagnosis on the curve. It is never about the BSD "
        "conjecture; the ledger status is unchanged (BSD OPEN).")
    add("")
    add("## Inputs")
    add("")
    add("| input | value |")
    add("|---|---|")
    add(f"| git commit | {inp['commit']} |")
    add(f"| PARI/GP | {inp['pari_gp']} (realprecision {inp['pari_realprecision_digits']}) |")
    add(f"| Arb working precision | {inp['arb_precision_bits']} bits |")
    add(f"| python-flint | {inp['python_flint']} |")
    add(f"| python | {inp['python']} |")
    add(f"| digest algorithm | {inp['digest_algorithm']} |")
    add("| GP RNG pin | setrand(42) (ellrank generator search) |")
    add(f"| repro stdout {inp['digest_algorithm']} | {digest} |")
    add("")
    add("## GRADED NUMBERS")
    add("")
    add("| quantity | value | grade |")
    add("|---|---|---|")
    add(f"| N, v, u, delta (one named curve) | N = {n}, v = {v}, u = {u}, "
        f"delta = {delta} = 4096*N; delta/u^12 = {delta // u ** 12} "
        f"| machine_bounded |")
    add(f"| tam, tors, rank = upper = analytic | {row['tamagawa_product']}, "
        f"{row['torsion_order']}, {row['rank']} | machine_bounded |")
    add(f"| Omega_ours (2 components) | {data['omega_str']} | machine_bounded |")
    add(f"| before (returned basis) | {data['before_str']} = 2/9, "
        f"not a rational square | machine_bounded |")
    add(f"| ÷u | {data['divu_str']} = 1/9 = (1/3)^2 | machine_bounded |")
    add(f"| diagnosed basis (Q = [0,4]) | {data['diag_str']} = 2, "
        f"not a rational square | machine_bounded |")
    add(f"| joint (diagnosed ÷ u) | {data['joint_str']} = 1 = (1/1)^2 "
        f"| machine_bounded |")
    add(f"| h(P)/h(Q) (GP height ratio) | {ret['height_over_diagnosed_point']} "
        f"| machine_bounded |")
    add(f"| regulator ratio returned/diagnosed | "
        f"{rec['regulator_ratio_returned_over_diagnosed']} | machine_bounded |")
    add(f"| L/ellbsd = h(Q) | {data['ratio_str']} = {data['hq_str']} "
        f"(PARI vs PARI) | machine_bounded |")
    add(f"| mechanism abs(2*Omega − ellbsd*t^2/c) | {m['diff_str']} "
        f"<= 1e-49*value (Arb vs PARI) | machine_bounded |")
    add(f"| consistency abs(L/ellbsd − h(Q)) | {data['ratio_diff_str']} "
        f"<= 1e-55 (PARI vs PARI) | machine_bounded |")
    add(f"| T1 sweep (192/80 vs 384/160) | midpoint shift {sw['midpoint_shift']} "
        f"through {sw['center_digits']} printed digits; difference ball "
        f"{sw['diff_ball']}; balls overlap | measured |")
    add("")
    add("## THE LADDER (the shadowing matrix)")
    add("")
    add("| repair applied | value | what a single-layer detector sees |")
    add("|---|---|---|")
    add(f"| none (before) | {data['before_str']} = 2/9, not a rational square "
        f"| routed to not_a_square — the survey's index diagnosis never runs on "
        f"this curve |")
    add(f"| ÷u only | {data['divu_str']} = 1/9 = (1/3)^2 | the same rational a "
        f"pure-index repair emits — center-equal, a pipeline keyed on a square "
        f"with denominator 3 cannot tell them apart |")
    add(f"| diagnose only | {data['diag_str']} = 2 | the same value the pure-u "
        f"defect class reports — a u-only pipeline sees its own known class |")
    add(f"| joint | {data['joint_str']} = 1 = (1/1)^2 | only the joint lands on 1 |")
    add("")
    add("## CLASSIFICATION (T1–T3)")
    add("")
    add(f"- T1 precision-sensitive — no. Two axes: (Arb 192, GP 80) "
        f"{sw['before_192_80']} and (Arb 384, GP 160) {sw['before_384_160']}; "
        f"midpoint shift {sw['midpoint_shift']} (identical through all "
        f"{sw['center_digits']} printed digits), difference ball "
        f"{sw['diff_ball']} contains 0 → balls overlap → value invariant. "
        f"degenerate: true — composition-locked values pass T1 by design; it only "
        f"screens drift. The known precision-sensitive instance stays quarantined "
        f"as the contrast case: str(arb) at python-flint's 53-bit default renders "
        f"a 1e-57 ball with a 3.4e-15 radius; it evaporates under _fmt.")
    add("- T2 composition-locked — yes. Neither single-layer repair lands on 1: "
        "÷u-only gives 1/9 (the other class's raw signature) and diagnose-only "
        "gives 2 (the other class's raw signature); only the joint gives 1. "
        "degenerate: false — O(1) power against clean, pure-u and pure-index "
        "classes.")
    add("- T3 missing-witness — not triggered: the diagnosis found Q = [0,4] with "
        "3Q = -P as an exact coordinate equality. If it had not, the receipt would "
        "refuse typed SILENT with a provenance cap instead of classifying.")
    add("- Verdict: composition-locked; one precision-sensitive instance "
        "quarantined (the display artifact), no missing-witness case.")
    add("")
    add("## REFUSAL PAYLOAD")
    add("")
    add(f"`type: {REFUSAL['type']}` — attached at emission; every refused claim "
        "carries a `grade_cap`.")
    add("")
    add("| refused claim | grade_cap | why |")
    add("|---|---|---|")
    for r in REFUSAL["refuses"]:
        add(f"| {r['claim']} | {r['grade_cap']} | {r['why']} |")
    add("")
    add("Emits instead: " + ", ".join(REFUSAL["emits_instead"]) + ".")
    add("")
    add("## CLAIM GRADES")
    add("")
    add("| claim | grade | evidence |")
    add("|---|---|---|")
    for claim, grade, evidence in CLAIM_GRADES(data):
        add(f"| {claim} | {grade} | {evidence} |")
    add("")
    add("## doesNotEstablish")
    add("")
    add(does_not_establish())
    add("")
    add("## NOT_CHECKED")
    add("")
    for item in NOT_CHECKED:
        add(f"- {item}")
    add("")
    add("## REPRODUCE")
    add("")
    add(f"`{REPRODUCE}`")
    add("")
    add("## SCOPE")
    add("")
    add("A receipt about the instrument on one named curve; it is not evidence "
        "about the truth of BSD. The ledger status is unchanged (BSD OPEN).")
    add("")
    return "\n".join(L)


def _without_payload(body: str) -> str:
    """The REFUSAL PAYLOAD section quotes the forbidden strings to cap them.

    A refusal that names a claim is not an assertion of it, so the scan covers
    everything outside that section (the section itself is validated by the
    grade_cap rule instead).
    """
    m = re.search(r"^## REFUSAL PAYLOAD.*?(?=^## )", body, re.S | re.M)
    return body[:m.start()] + body[m.end():] if m else body


def validate_body(body: str, data: dict, checks: list[dict],
                  stdout_text: str) -> None:
    """Refusal at emission: every rule runs before a byte is written."""
    hits = [f for f in FORBIDDEN_CLAIMS if f in _without_payload(body)]
    if hits:
        raise EmissionRefused(f"FORBIDDEN_CLAIMS hits outside the payload: {hits}")
    bad_grades = sorted({g for _, g, _ in CLAIM_GRADES(data)} - set(GRADES))
    if bad_grades:
        raise EmissionRefused(f"grades not in proof_ledger.GRADES: {bad_grades}")
    if not NOT_CHECKED:
        raise EmissionRefused("NOT_CHECKED is empty")
    dne = does_not_establish()
    if not dne or "PARI" not in dne:
        raise EmissionRefused("doesNotEstablish must be non-empty and name the "
                              "shared PARI dependency")
    if (REFUSAL.get("type") != "UNMODELED" or not REFUSAL.get("refuses")
            or not REFUSAL.get("emits_instead")):
        raise EmissionRefused("refusal payload must be attached and typed UNMODELED")
    for r in REFUSAL["refuses"]:
        if r.get("grade_cap") not in set(GRADES):
            raise EmissionRefused(f"refused claim lacks a grade_cap in GRADES: "
                                  f"{r.get('claim')}")
    expect = {"O1": False, "O2": False, "O3": False, "O4": False, "O5": False,
              "O6": True}
    for c in checks:
        if c["degenerate"] != expect[c["id"]]:
            raise EmissionRefused(f"{c['id']} must be flagged degenerate: "
                                  f"{expect[c['id']]}")
    # Figure-as-fact: every digit printed in the body appears in this run's output.
    tokens = sorted(set(re.findall(r"[0-9]+(?:\.[0-9]+)?", body)))
    missing = [t for t in tokens if t not in stdout_text]
    if missing:
        raise EmissionRefused(f"body digits absent from repro output: {missing}")
    # The display control, re-run over the rendered body (O6's third component).
    bad = _enclosures_fmt_clean(re.findall(r"\[[^\[\]]*\]", body))
    if bad:
        raise EmissionRefused(f"enclosures not through _fmt: {bad}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="re-render and compare; never write")
    ap.add_argument("--force-fail", default=None, metavar="CHECK_ID",
                    help="force one check to fail (emission-refusal test)")
    args = ap.parse_args()

    data = compute()
    checks = run_checks(data, args.force_fail)
    lines = stdout_lines(data, checks)
    stdout_text = "\n".join(lines) + "\n"
    digest = hashlib.sha256(stdout_text.encode()).hexdigest()
    stdout_text += f"STDOUT_SHA256\t{digest}\n"
    print(stdout_text, end="")

    failed = [c for c in checks if not c["pass"]]
    if failed:
        for c in failed:
            print(f"FAIL\t{c['id']}\t{c['name']}\t{c['detail']}")
        print(f"{len(failed)} check(s) failed; no receipt written.")
        return 1

    body = render(data, checks, digest)
    try:
        validate_body(body, data, checks, stdout_text)
    except EmissionRefused as exc:
        print(f"EMISSION REFUSED: {exc}; no receipt written.")
        return 1

    if args.check:
        if not RECEIPT.exists():
            print("EMISSION REFUSED: --check but the receipt is missing; run "
                  "without --check to write it.")
            return 1
        stored = RECEIPT.read_text()
        if stored != body:
            s_lines, b_lines = stored.splitlines(), body.splitlines()
            for i in range(min(len(s_lines), len(b_lines))):
                if s_lines[i] != b_lines[i]:
                    print(f"DRIFT line {i + 1}: stored={s_lines[i]!r} "
                          f"rerendered={b_lines[i]!r}")
                    break
            else:
                print(f"DRIFT: stored has {len(s_lines)} lines, rerender has "
                      f"{len(b_lines)}")
            print("receipt_m16.md does not match a fresh render; nothing written.")
            return 1
        print("receipt_m16.md matches a fresh render (figure-as-fact dual path).")
    else:
        RECEIPT.parent.mkdir(parents=True, exist_ok=True)
        RECEIPT.write_text(body)
        print(f"wrote {RECEIPT}")
    print("ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
