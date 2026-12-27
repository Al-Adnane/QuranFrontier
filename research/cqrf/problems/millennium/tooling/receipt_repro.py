"""Receipt U-2: one-command reproducible counterexample for the u = 2 defect.

The radius sweep found stored short models at u = 2 whose BSD leading-coefficient
quotient comes back as 2 instead of 1: the survey path divides by the stored model's
real period, while PARI's ellbsd is built from the minimal model's period. This repro
runs four named curves (two defect, two anchor) through the survey's own code path plus
a PARI witness block, checks the mechanism, and writes a one-page receipt — only when
every check passes.

Scope: a receipt about the instrument, never about the BSD conjecture. #Sha is not
computed anywhere here; the ledger status is unchanged (BSD OPEN).

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/receipt_repro.py          # check + write
  python3.14 research/cqrf/problems/millennium/tooling/receipt_repro.py --check   # re-render, compare, never write
  python3.14 ... --force-fail C2                                                 # emission-refusal test
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[5]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.cqrf.problems.millennium.tooling import bsd_leading_coefficient as B
from research.cqrf.tools.proof_ledger import GRADES

RECEIPT = Path(__file__).resolve().parents[1] / "evidence" / "receipt_u2.md"
REPRODUCE = "python3.14 research/cqrf/problems/millennium/tooling/receipt_repro.py"

DEFECTS = [(-11, 6), (13, 14)]
ANCHORS = [(-1, 0), (0, 1)]
PAIRS = DEFECTS + ANCHORS

# Enforced, not documentary: a hit in the receipt body refuses emission (after
# core/guardrails.py, which raises instead of softening).
FORBIDDEN_CLAIMS = (
    "proves BSD",
    "proves #Sha",
    "independent confirmation",
    "passes at 1e-",
    "test passes",
)

# Each check declares its discriminating power (after core/nulls.py): a check that
# would pass even with the defect present is labeled regression-only rather than
# sold as detection.
CHECK_POWER = {
    "C1": "regression-only: would pass with the defect present; pins the convention, "
          "does not detect",
    "C2": "distance from 2 to the nearest rational square is O(1) — a collapsed "
          "check cannot hide it",
    "C3": "cross-tool (Arb period vs PARI ellbsd); assumes no conjecture: ellbsd = "
          "Omega_min * prod c_p / t^2 by PARI's own definition, #Sha cancels",
    "C4": "rank 0: L/ellbsd is #Sha under BSD; 80-digit GP output parsed at "
          "PREC = 192 (about 58 digits), so 1e-50 sits about 8 orders above the "
          "parse floor",
}


class EmissionRefused(Exception):
    """A body-level rule failed; nothing is written."""


# ---------------------------------------------------------------- computation

def build_witness_script(pairs: list[tuple[int, int]]) -> str:
    """Block B: ellglobalred (N, exact v vector) and ellbsd per curve, pinned precision."""
    lines = ["default(realprecision, 80);"]
    for a, b in pairs:
        lines.append(
            "{my(E,g);"
            f"E=ellinit([0,0,0,{a},{b}]);g=ellglobalred(E);"
            f'printf("WIT\\t{a}\\t{b}\\t%d\\t%s\\t%s\\n",g[1],Str(g[2]),Str(ellbsd(E)));}}'
        )
    return "\n".join(lines) + "\n"


def _run_gp(script: str, timeout: int = 1200) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    proc = subprocess.run(["gp", "-q", path], capture_output=True, text=True,
                          timeout=timeout)
    return proc.stdout.splitlines()


def _inputs() -> dict:
    """Inputs header: an absent input is recorded, not failed (release_receipt style)."""
    def git(*args: str) -> str:
        try:
            return subprocess.run(["git", *args], cwd=_ROOT, capture_output=True,
                                  text=True, timeout=60).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return ""
    commit = git("rev-parse", "HEAD") or "absent"
    try:
        import flint
        flint_version = getattr(flint, "__version__", "absent")
    except Exception:
        flint_version = "absent"
    return {
        "commit": commit,
        "pari_gp": None,                 # filled from run_gp's version query
        "pari_realprecision_digits": "80",
        "arb_precision_bits": str(B.PREC),
        "python_flint": flint_version,
        "python": sys.version.split()[0],
        "digest_algorithm": "sha256",
    }


def compute() -> dict:
    """Both GP blocks, the survey path, and every enclosure the receipt quotes."""
    inputs = _inputs()
    version, rows_a = B.run_gp(B.build_gp_script(PAIRS), expected=len(PAIRS))
    inputs["pari_gp"] = version or "absent"

    wit: dict[tuple[int, int], dict] = {}
    for line in _run_gp(build_witness_script(PAIRS)):
        p = line.split("\t")
        if p[0] == "WIT" and len(p) == 6:
            _, a, b, n, v_str, ell_str = p
            # GP prints "[1, 0, 0, 0]" with spaces; normalize to the repo's
            # canonical "[1,0,0,0]" form for both the exact check and the display.
            wit[(int(a), int(b))] = {"n": int(n), "v": v_str.replace(" ", ""),
                                     "ellbsd": ell_str}
    if len(wit) != len(PAIRS):
        raise RuntimeError(f"witness block returned {len(wit)} of {len(PAIRS)} curves")

    curves = []
    for row in rows_a:
        a, b = row["a"], row["b"]
        omega, detail = B.real_period(a, b)
        lc = B.leading_coefficient(row, omega, detail)
        w = wit[(a, b)]
        u = int(w["v"].strip("[]").split(",")[0])
        delta = -16 * (4 * a**3 + 27 * b**2)
        with B._working_precision():
            before = B._parse(lc["sha_predicted_enclosure"])
            after = before / u
            ell = B._parse(w["ellbsd"])
            Lval = B._parse(row["l_derivative_raw"])
            t, c = row["torsion_order"], row["tamagawa_product"]
            ratio = Lval / ell
            mech_lhs = u * omega
            mech_rhs = ell * t * t / c
            mech_diff = abs(mech_lhs - mech_rhs)
            after_diff = abs(after - 1)
            ratio_diff = abs(ratio - 1)
            before_minus_2 = abs(before - 2) if u > 1 else None
            mech_ok = bool(mech_diff <= B.arb("1e-45") * mech_lhs)
            after_ok = bool(after_diff <= B.arb("1e-45"))
            ratio_ok = bool(ratio_diff <= B.arb("1e-50"))
            before_2_ok = (bool(before_minus_2 <= B.arb("1e-45"))
                           if before_minus_2 is not None else True)
        curves.append({
            "a": a, "b": b, "pair": f"({a},{b})",
            "status": "STAMPED" if u == 1 else "PLATED",
            "N": w["n"], "v": w["v"], "u": u, "delta": delta,
            "rank": row["rank"], "tors": row["torsion_order"],
            "c": row["tamagawa_product"],
            "L_str": row["l_derivative_raw"], "ellbsd_str": w["ellbsd"],
            "components": detail["components"],
            "omega_str": B._fmt(omega),
            "before_str": B._fmt(before), "after_str": B._fmt(after),
            "ratio_str": B._fmt(ratio), "sqrt": lc["sha_predicted_sqrt"],
            "is_rational_square": bool(lc["sha_is_rational_square"]),
            "before_minus_2_str": (B._fmt(before_minus_2)
                                   if before_minus_2 is not None else "-"),
            "after_diff_str": B._fmt(after_diff),
            "ratio_diff_str": B._fmt(ratio_diff),
            "mech": {"lhs_str": B._fmt(mech_lhs), "rhs_str": B._fmt(mech_rhs),
                     "diff_str": B._fmt(mech_diff), "pass": mech_ok},
            "pass_after": after_ok, "pass_ratio": ratio_ok,
            "pass_before_2": before_2_ok,
        })
    period = B.period_validation()
    return {"inputs": inputs, "curves": curves, "period": period}


# ---------------------------------------------------------------- checks

def run_checks(data: dict, force_fail: str | None = None) -> list[dict]:
    curves, period = data["curves"], data["period"]
    by_pair = {c["pair"]: c for c in curves}

    # C1 anchors: u = 1, v = [1,0,0,0], before = after, square 1/1, period validation.
    c1_subs, c1_ok = [], True
    for pair in [f"({a},{b})" for a, b in ANCHORS]:
        c = by_pair[pair]
        v_ok = c["v"] == "[1,0,0,0]" and c["u"] == 1
        ba_ok = c["after_str"] == c["before_str"]
        sq_ok = c["sqrt"] == "1/1" and c["is_rational_square"]
        c1_subs.append(f"{pair}: v_ok={v_ok} before_eq_after={ba_ok} square_1_1={sq_ok}")
        c1_ok = c1_ok and v_ok and ba_ok and sq_ok
    pv_n = len(period)
    pv_pass = sum(1 for p in period if p["check_passed"])
    c1_ok = c1_ok and pv_n == 2 and pv_pass == pv_n
    c1_detail = ("; ".join(c1_subs) +
                 f"; period_validation {pv_pass}/{pv_n} passed")

    # C2 defects: u = 2, |delta| = 4096*N exactly, before = 2 within 1e-45,
    # before is not a rational square.
    c2_subs, c2_ok = [], True
    for pair in [f"({a},{b})" for a, b in DEFECTS]:
        c = by_pair[pair]
        u_ok = c["u"] == 2
        d_ok = abs(c["delta"]) == 4096 * c["N"]
        b_ok = c["pass_before_2"]
        sq_ok = not c["is_rational_square"]
        c2_subs.append(
            f"{pair}: u_ok={u_ok} abs(delta)={abs(c['delta'])}==4096*N "
            f"{d_ok} |before-2|={c['before_minus_2_str']}<=1e-45 {b_ok} "
            f"rational_square={c['is_rational_square']} {sq_ok}")
        c2_ok = c2_ok and u_ok and d_ok and b_ok and sq_ok

    # C3 mechanism: u*Omega_ours = ellbsd * t^2 / c within 1e-45 relative.
    c3_pass = sum(1 for c in curves if c["mech"]["pass"])
    c3_ok = c3_pass == len(curves)

    # C4 correction: after = 1 within 1e-45; L/ellbsd = 1 within 1e-50.
    c4_after = sum(1 for c in curves if c["pass_after"])
    c4_ratio = sum(1 for c in curves if c["pass_ratio"])
    c4_ok = c4_after == len(curves) and c4_ratio == len(curves)

    checks = [
        {"id": "C1", "name": "anchors", "degenerate": True, "pass": c1_ok,
         "detail": c1_detail},
        {"id": "C2", "name": "defects", "degenerate": False, "pass": c2_ok,
         "detail": "; ".join(c2_subs)},
        {"id": "C3", "name": "mechanism", "degenerate": False, "pass": c3_ok,
         "detail": (f"{c3_pass}/{len(curves)} curves |u*Omega - ellbsd*t^2/c| "
                    f"<= 1e-45*(u*Omega)")},
        {"id": "C4", "name": "correction", "degenerate": False, "pass": c4_ok,
         "detail": (f"{c4_after}/{len(curves)} |after-1| <= 1e-45; "
                    f"{c4_ratio}/{len(curves)} |L/ellbsd-1| <= 1e-50")},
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
    for c in data["curves"]:
        out.append(
            f"CURVE\t{c['pair']}\tstatus={c['status']}\tN={c['N']}\tv={c['v']}"
            f"\tu={c['u']}\tdelta={c['delta']}\trank={c['rank']}\ttors={c['tors']}"
            f"\tc={c['c']}\tcomponents={c['components']}\tL={c['L_str']}"
            f"\tellbsd={c['ellbsd_str']}\tOmega={c['omega_str']}"
            f"\tbefore={c['before_str']}\tafter={c['after_str']}"
            f"\tL_over_ellbsd={c['ratio_str']}\tsqrt={c['sqrt']}"
            f"\tbefore_minus_2={c['before_minus_2_str']}"
            f"\tafter_diff={c['after_diff_str']}\tratio_diff={c['ratio_diff_str']}")
        m = c["mech"]
        out.append(f"MECH\t{c['pair']}\tu_times_Omega={m['lhs_str']}"
                   f"\tellbsd_t2_over_c={m['rhs_str']}\tdiff={m['diff_str']}"
                   f"\tpass={m['pass']}")
    for p in data["period"]:
        out.append(f"PERIOD\t{p['curve']}\tpassed={p['check_passed']}")
    for c in checks:
        deg = "regression-only" if c["degenerate"] else "false"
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
    defects = [c for c in data["curves"] if c["status"] == "PLATED"]
    d = defects[0]
    return [
        ("The value 2 cannot be #Sha(E/Q)", "cited",
         "Cassels' theorem: a finite #Sha is a perfect square, and 2 is not one; "
         "literature, not re-proved here"),
        (f"The stored model is non-minimal at u = {d['u']}: v = {d['v']}, "
         f"delta = {d['delta']} (= 4096*N)", "machine_bounded",
         "PARI ellglobalred on the four named curves — bounded, not general; "
         "the exact v vector is the witness"),
        ("dx/(2y) picks up 1/u under the model change", "hand_proof",
         "two-line algebra; never machine-checked"),
        ("before = 2, after = 1 +/- ball", "measured",
         "repro run, Arb enclosures, quoted via _fmt"),
        ("the two routes agree", "measured",
         "numerical agreement at stated balls; agreement, not independence"),
        ("BSD itself", "assumption", "status OPEN; never claimed by this receipt"),
    ]


NOT_CHECKED = [
    "#Sha itself is never computed — the quotient is a prediction under the "
    "conjecture.",
    "The L-value is PARI in both routes; no independent L implementation ran here "
    "(axis blocked: no second toolchain installed).",
    "Tamagawa product, torsion order and rank are PARI single-source.",
    "General u > 2 models (u = 3 needs |a| >= 81, outside every surveyed radius).",
    "Any statement about the truth of BSD.",
]


def does_not_establish() -> str:
    return (
        "Agreement, not independence: both routes consume PARI's L-value, "
        "Tamagawa product, torsion and rank; only the period is cross-tool "
        "(Arb vs PARI). #Sha is not computed — the quotient is a prediction "
        "under the conjecture. The defect is exhibited on four named curves "
        "only. Nothing here is evidence about the truth of BSD: the ledger "
        "status is unchanged (BSD OPEN)."
    )


def render(data: dict, checks: list[dict], digest: str) -> str:
    """The one-page receipt. Every figure is rendered from this run's own values."""
    inp = data["inputs"]
    curves = data["curves"]
    L: list[str] = []
    add = L.append
    add("# Receipt U-2 — the u = 2 before/after counterexample")
    add("")
    add("## What this is / is not")
    add("")
    add("A one-command reproducible counterexample for the instrument's "
        "non-minimal-model defect: the stored short model at u = 2 returns a "
        "leading-coefficient quotient of 2 through the survey's own path, and 1 "
        "after dividing by u. This is a receipt about the instrument, never about "
        "the BSD conjecture; the ledger status is unchanged (BSD OPEN).")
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
    add(f"| repro stdout {inp['digest_algorithm']} | {digest} |")
    add("")
    add("## BEFORE — the survey path's own quotient")
    add("")
    add("| curve | status | N | v | u | delta | before | rational square |")
    add("|---|---|---|---|---|---|---|---|")
    for c in curves:
        sq = c["sqrt"] if c["sqrt"] else "none"
        add(f"| {c['pair']} | {c['status']} | {c['N']} | {c['v']} | {c['u']} | "
            f"{c['delta']} | {c['before_str']} | {sq} |")
    add("")
    add("## WITNESS — PARI ellglobalred and ellbsd")
    add("")
    add("| curve | rank | tors | c | L | ellbsd | L/ellbsd |")
    add("|---|---|---|---|---|---|---|")
    for c in curves:
        add(f"| {c['pair']} | {c['rank']} | {c['tors']} | {c['c']} | {c['L_str']} | "
            f"{c['ellbsd_str']} | {c['ratio_str']} |")
    add("")
    add("## MECHANISM — u * Omega_ours = ellbsd * t^2 / c")
    add("")
    add("Under the change of variables to the minimal model dx/(2y) picks up 1/u, "
        "so the stored period is the minimal period over u and the quotient — "
        "which divides by the period — returns u * Sha_true. PARI's ellbsd is "
        "the minimal model's period times the Tamagawa product over the torsion "
        "squared (#Sha cancels in its definition), so u * Omega_ours must equal "
        "ellbsd * t^2 / c. Cross-tool: Arb period against PARI ellbsd.")
    add("")
    add("| curve | u * Omega_ours | ellbsd * t^2 / c | abs diff | bound |")
    add("|---|---|---|---|---|")
    for c in curves:
        m = c["mech"]
        add(f"| {c['pair']} | {m['lhs_str']} | {m['rhs_str']} | {m['diff_str']} | "
            f"1e-45 * (u * Omega_ours) |")
    add("")
    add("## AFTER — before / u")
    add("")
    add("| curve | after | abs(after - 1) | bound |")
    add("|---|---|---|---|")
    for c in curves:
        add(f"| {c['pair']} | {c['after_str']} | {c['after_diff_str']} | 1e-45 |")
    add("")
    add("## CLAIM GRADES")
    add("")
    add("| claim | grade | evidence |")
    add("|---|---|---|")
    for claim, grade, evidence in CLAIM_GRADES(data):
        add(f"| {claim} | {grade} | {evidence} |")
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
    add("## SCOPE — doesNotEstablish")
    add("")
    add(f"- {does_not_establish()}")
    add("")
    return "\n".join(L)


def validate_body(body: str, data: dict, checks: list[dict],
                  stdout_text: str) -> None:
    """Refusal at emission: every rule runs before a byte is written."""
    hits = [f for f in FORBIDDEN_CLAIMS if f in body]
    if hits:
        raise EmissionRefused(f"FORBIDDEN_CLAIMS hits: {hits}")
    bad_grades = sorted({g for _, g, _ in CLAIM_GRADES(data)} - set(GRADES))
    if bad_grades:
        raise EmissionRefused(f"grades not in proof_ledger.GRADES: {bad_grades}")
    if not NOT_CHECKED:
        raise EmissionRefused("NOT_CHECKED is empty")
    dne = does_not_establish()
    if not dne or "PARI" not in dne:
        raise EmissionRefused("doesNotEstablish must be non-empty and name the "
                              "shared PARI dependency")
    c1 = next(c for c in checks if c["id"] == "C1")
    if not (c1["degenerate"] and "regression-only" in CHECK_POWER["C1"]):
        raise EmissionRefused("C1 must be flagged degenerate: regression-only")
    for c in checks:
        if c["id"] != "C1" and c["degenerate"]:
            raise EmissionRefused(f"{c['id']} must be flagged degenerate: false")
    # Figure-as-fact: every digit printed in the body appears in this run's output.
    tokens = sorted(set(re.findall(r"[0-9]+(?:\.[0-9]+)?", body)))
    missing = [t for t in tokens if t not in stdout_text]
    if missing:
        raise EmissionRefused(f"body digits absent from repro output: {missing}")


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
            print("receipt_u2.md does not match a fresh render; nothing written.")
            return 1
        print("receipt_u2.md matches a fresh render (figure-as-fact dual path).")
    else:
        RECEIPT.parent.mkdir(parents=True, exist_ok=True)
        RECEIPT.write_text(body)
        print(f"wrote {RECEIPT}")
    print("ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
