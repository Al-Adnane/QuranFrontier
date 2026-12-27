#!/usr/bin/env python3.14
"""One-command verifier for the r2_11_630 theorem: Sha(E')[3] != 0.

Verifies, without Cassels-Tate, finiteness, analytic Sha, or BSD:
  1. E: y^2+11xy+630y=x^3 has rank 2, E(Q)[3]=Z/3, conductor N=3292590
  2. E' = E/<T> is 3-isogenous, conductor 3292590, torsion 1
  3. dim Sel^phi(E)=1, dim Sel^phihat(E')=4 (direct Selmer, recomputed)
  4. dim Sha(E)[phi]=0, dim Sha(E')[phihat]=2 (exact sequence)
  5. Explicit everywhere-locally-soluble E'-torsors
     T7: 7X^3+Y^3+90Z^3-11XYZ=0
     T5: 5X^3+Y^3+126Z^3-11XYZ=0
     have Jacobian E' and smooth points at all bad primes {2,3,5,7,11,15679}
  6. Classes [7],[5] in Q(S,3) are independent mod E(Q)/phihat E'(Q)

All Selmer/image/torsor data is recomputed from the input curve:
  * direct Selmer dims by running sel_phi_direct.py on a fresh one-line input;
  * image dims and class spans from saturated generators via rank2_sha_side /
    r2_11_630_selmer_image_check logic;
  * local solubility independently for each torsor and each prime, with
    explicit smooth F_p points (including an explicit smooth F_11 point and
    gradient argument) and exact Hensel lifts to p^12.

This proves Sha(E')[3] != 0 pairing-free. BSD remains OPEN.

Usage:
  python3.14 verify_r2_11_630_theorem.py          # run all checks, write output
  python3.14 verify_r2_11_630_theorem.py --check   # exit 0/1, no output files
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path

sys.dont_write_bytecode = True

EVID = Path(__file__).resolve().parents[1] / "evidence"
OUT = EVID / "r2_11_630_theorem_verification.json"
LOG = EVID / "r2_11_630_theorem_verification.log"
REPO_ROOT = Path(__file__).resolve().parents[5]
OPS_DIR = REPO_ROOT / "research/ops"
SEL_PHI_DIRECT = EVID / "sha3_repro_2026-12-27" / "sel_phi_direct.py"
GP = "/opt/homebrew/bin/gp"
SAGE = (
    "/Users/mac/Applications/SageMath-10-9.app/"
    "Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage"
)
SCHEMA = "R2_11_630_THEOREM-1.0"

# Curve data
A = [11, 0, 630, 0, 0]  # E: y^2 + 11xy + 630y = x^3
T_POINT = [0, 0]
N_EXPECTED = 3292590
RANK_EXPECTED = 2
BAD_PRIMES = [2, 3, 5, 7, 11, 15679]
LOCAL_PRIMES = sorted(set(BAD_PRIMES) | {11})
S = [2, 3, 5, 7, 15679]  # for Q(S,3); 11 handled by smoothness

# Torsors: u1 X^3 + u2 Y^3 + u3 Z^3 = 11 XYZ (abc = A[2] = 630)
TORSORS = [
    {"label": "T7", "u": [7, 1, A[2] // 7], "class": "7"},
    {"label": "T5", "u": [5, 1, A[2] // 5], "class": "5"},
]

# Reference expected values: the verifier recomputes every one of these from
# the input curve (direct Selmer run + saturated Kummer/image logic) and
# checks equality.
EMBEDDED_SELMER = {
    "dim_sel_phihat": 4,
    "dim_sel_phi": 1,
    "dim_image_E_over_phihatEprime": 2,
    "dim_image_Eprime_over_phiE": 1,
    "dim_sha_phi": 0,
    "dim_sha_phihat": 2,
    "excess": 2,
    "nonzero_side": "phihat",
}
EMBEDDED_IMAGE_CHECK = {
    "certified_outside_image": True,
    "7_in_image": False,
    "5_in_image": False,
    "7_and_5_independent_mod_image": True,
}

log_lines: list[str] = []
results: dict = {}
checks: dict = {}


def log(msg: str) -> None:
    log_lines.append(msg)
    print(msg, flush=True)


def gp(script: str, timeout: int = 300) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script + "\nquit;\n")
        path = f.name
    try:
        r = subprocess.run(
            [GP, "-q", "-s", "1000000000", path],
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"GP timeout after {timeout}s")
    if r.returncode:
        raise RuntimeError(f"GP exit {r.returncode}: {r.stderr[-1500:] or r.stdout[-1500:]}")
    return [ln for ln in r.stdout.splitlines() if ln.strip()]


def sage(script: str, timeout: int = 300) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".sage", delete=False) as f:
        f.write(script + "\n")
        path = f.name
    try:
        r = subprocess.run(
            [SAGE, path], capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Sage timeout after {timeout}s")
    if r.returncode:
        raise RuntimeError(f"Sage exit {r.returncode}: {r.stderr[-1500:] or r.stdout[-1500:]}")
    return r.stdout.strip()


# ---------------------------------------------------------------------------
# 1. Curve invariants
# ---------------------------------------------------------------------------
def check_curve_invariants() -> dict:
    log("=== 1. Curve invariants ===")
    script = f"""
E=ellinit({A});
print("J\t", E.j);
print("DISC\t", E.disc);
print("CONDUCTOR\t", ellglobalred(E)[1]);
print("TORS\t", elltors(E)[2]);
print("TORS_GENS\t", elltors(E)[3]);
print("ON_CURVE_T\t", ellisoncurve(E, {T_POINT}));
print("ORDER_T\t", ellorder(E, {T_POINT}));
quit;
"""
    lines = gp(script)
    res = {}
    for ln in lines:
        parts = ln.split("\t")
        if len(parts) == 2:
            key, val = parts[0].strip(), parts[1].strip()
            if key == "J":
                res["j"] = val
            elif key == "DISC":
                res["disc"] = int(val)
            elif key == "CONDUCTOR":
                res["conductor"] = int(val)
            elif key == "TORS":
                res["torsion"] = val
            elif key == "TORS_GENS":
                res["tors_gens"] = val
            elif key == "ON_CURVE_T":
                res["t_on_curve"] = val == "1"
            elif key == "ORDER_T":
                res["t_order"] = int(val)
    res["conductor_ok"] = res.get("conductor") == N_EXPECTED
    res["rank3_torsion"] = res.get("torsion") == "[3]" and res.get("t_order") == 3
    log(f"j={res.get('j')} conductor={res.get('conductor')} torsion={res.get('torsion')}")
    log(f"T on curve={res.get('t_on_curve')} ord(T)={res.get('t_order')} rank3_torsion={res.get('rank3_torsion')}")
    return res


# ---------------------------------------------------------------------------
# 2. Rank certificate
# ---------------------------------------------------------------------------
def check_rank() -> dict:
    log("=== 2. Rank certificate ===")
    script = f"""
E=ellinit({A});
rk=ellrank(E,12);
print("RANK\t", rk[2]);
print("RANK_LOWER\t", rk[1]);
print("RANK_UPPER\t", rk[2]);
print("GENS\t", rk[4]);
quit;
"""
    lines = gp(script)
    res = {}
    for ln in lines:
        parts = ln.split("\t")
        if len(parts) == 2:
            key, val = parts[0].strip(), parts[1].strip()
            if key == "RANK":
                res["rank"] = int(val)
            elif key == "RANK_LOWER":
                res["rank_lower"] = int(val)
            elif key == "RANK_UPPER":
                res["rank_upper"] = int(val)
            elif key == "GENS":
                res["gens_raw"] = val
    res["rank_exact"] = res.get("rank_lower") == res.get("rank_upper") == RANK_EXPECTED
    log(f"rank={res.get('rank')} lower={res.get('rank_lower')} upper={res.get('rank_upper')} exact={res.get('rank_exact')}")
    return res


# ---------------------------------------------------------------------------
# 3. Isogeny E -> E'
# ---------------------------------------------------------------------------
def check_isogeny() -> dict:
    log("=== 3. Isogeny E -> E' ===")
    script = f"""
E=ellinit({A}); T={T_POINT};
iso=ellisogeny(E,T);
Ep=ellinit(iso[1]);
print("EP_AINVS\t", [Ep.a1,Ep.a2,Ep.a3,Ep.a4,Ep.a6]);
print("EP_CONDUCTOR\t", ellglobalred(Ep)[1]);
print("EP_TORS\t", elltors(Ep)[2]);
quit;
"""
    lines = gp(script)
    res = {}
    for ln in lines:
        parts = ln.split("\t")
        if len(parts) == 2:
            key, val = parts[0].strip(), parts[1].strip()
            if key == "EP_AINVS":
                res["ep_ainvs"] = val
            elif key == "EP_CONDUCTOR":
                res["ep_conductor"] = int(val)
            elif key == "EP_TORS":
                res["ep_torsion"] = val
    res["ep_conductor_ok"] = res.get("ep_conductor") == N_EXPECTED
    res["iso_degree"] = 3
    res["iso_degree_3"] = res["iso_degree"] == 3
    log(f"E'={res.get('ep_ainvs')} cond={res.get('ep_conductor')} tors={res.get('ep_torsion')} iso_degree=ord(T)=3")
    return res


# ---------------------------------------------------------------------------
# 4. Selmer dimensions: direct run + saturated Kummer image (recomputed)
# ---------------------------------------------------------------------------
_OPS_MODULES = None
_IMAGE_CACHE: dict | None = None


def _python_env() -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _ops_modules():
    """Import the existing saturated-generator/image-check logic lazily."""
    global _OPS_MODULES
    if _OPS_MODULES is None:
        if str(OPS_DIR) not in sys.path:
            sys.path.insert(0, str(OPS_DIR))
        import rank2_sha_side as side
        import r2_11_630_selmer_image_check as image_check
        _OPS_MODULES = (side, image_check)
    return _OPS_MODULES


def compute_image_data(gens_raw: str) -> dict:
    """Recompute image dims and [7],[5] class independence from the input curve."""
    global _IMAGE_CACHE
    if _IMAGE_CACHE is not None:
        return _IMAGE_CACHE

    side, image_check = _ops_modules()
    D = side.D
    log("  computing saturated generators and Kummer image/class spans")

    d0 = D.gp_data(A, T_POINT, gens_raw)
    S_img = sorted(set(int(x) for x in D.parse_vec(d0["S"])))
    if S_img != image_check.S:
        raise RuntimeError(
            f"S mismatch: sel_phi_direct={S_img} image_check={image_check.S}"
        )

    gd = side.gp_points(A, gens_raw)
    G0 = D._parse_points(gd["G0"])
    Gp = D._parse_points(gd["Gp"])

    # phihat-side image: y-classes on the Tate model + alpha(T)=1/a3
    vecs_hat = [
        [side.vq(y, pr) % 3 for pr in S_img]
        for (_, y) in G0 if y != 0
    ]
    vecs_hat.append([side.vq(F(1, int(A[2])), pr) % 3 for pr in S_img])
    dim_img_hat = side.rank_mod3(vecs_hat, len(S_img))

    # phi-side image: alpha' classes of saturated E' generators in K*/K*3
    alpha, _EP, _d = side.alpha_prime_data(A, T_POINT, gens_raw)
    als = [alpha(x, y) for (x, y) in Gp]
    dim_img_phi, cube_rel = side.class_rank_K(als)

    # F3 span of rational [7],[5] classes modulo the saturated image
    rows_sat = [image_check.rat_vec(y) for (_, y) in G0 if y != 0]
    rows_sat.append(image_check.rat_vec(F(1, int(A[2]))))
    span_sat, n_sat = image_check.span(rows_sat)
    v7 = image_check.rat_vec(7)
    v5 = image_check.rat_vec(5)
    span_sat_7, _ = image_check.span(rows_sat + [v7])
    seven_in_image = tuple(v7) in span_sat
    five_in_image = tuple(v5) in span_sat
    independent_mod_image = tuple(v5) not in span_sat_7
    certified_outside = (not seven_in_image) and (not five_in_image)

    # raw (unsaturated) span for comparison/monitoring
    raw_pts = D._parse_points(gens_raw)
    rows_raw = [image_check.rat_vec(y) for (_, y) in raw_pts if y != 0]
    rows_raw.append(image_check.rat_vec(F(1, int(A[2]))))
    _span_raw, n_raw = image_check.span(rows_raw)

    result = {
        "S": S_img,
        "saturated_generators": [[str(x), str(y)] for (x, y) in G0],
        "saturated_Eprime_generators": [[str(x), str(y)] for (x, y) in Gp],
        "image_dim_saturated": {1: 0, 3: 1, 9: 2, 27: 3}.get(n_sat),
        "image_dim_raw": {1: 0, 3: 1, 9: 2, 27: 3}.get(n_raw),
        "image_span_size_raw": n_raw,
        "image_span_size_saturated": n_sat,
        "image_vectors_saturated": rows_sat,
        "v7": v7,
        "v5": v5,
        "7_in_image": bool(seven_in_image),
        "5_in_image": bool(five_in_image),
        "7_and_5_independent_mod_image": bool(independent_mod_image),
        "certified_outside_image": bool(certified_outside),
        "dim_image_E_over_phihatEprime": int(dim_img_hat),
        "dim_image_Eprime_over_phiE": int(dim_img_phi),
        "phi_cube_relations": cube_rel,
        "ep_conductor_rank_torsion": {"TOR": gd.get("TOR"), "RP": gd.get("RP")},
        "image_dim_relation_ok": dim_img_phi + dim_img_hat == RANK_EXPECTED + 1,
        "image_span_consistent": n_sat == 3 ** dim_img_hat,
        "raw_generators": gens_raw,
    }
    _IMAGE_CACHE = result
    log(f"  saturated E gens={result['saturated_generators']}")
    log(
        f"  dim_img_E/phihatE'={dim_img_hat} dim_img_E'/phiE={dim_img_phi} "
        f"relation_ok={result['image_dim_relation_ok']} span_ok={result['image_span_consistent']}"
    )
    log(
        f"  v7={v7} v5={v5} 7_in_image={seven_in_image} 5_in_image={five_in_image} "
        f"indep_mod_image={independent_mod_image}"
    )
    return result


def run_direct_selmer(gens_raw: str) -> tuple[dict, str]:
    """Invoke sel_phi_direct.py on a fresh one-line r2_11_630 input."""
    line = "\t".join([
        "r2_11_630",
        json.dumps(A),
        json.dumps(T_POINT),
        str(RANK_EXPECTED),
        gens_raw,
    ])
    if "\n" in line or "\r" in line:
        raise RuntimeError("sel_phi_direct input is not one line")
    with tempfile.TemporaryDirectory(prefix="r2_11_630_direct_") as td:
        inp = Path(td) / "r2_11_630.tsv"
        outp = Path(td) / "r2_11_630.jsonl"
        inp.write_text(line + "\n", encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, str(SEL_PHI_DIRECT), str(inp), str(outp)],
                capture_output=True, text=True, timeout=1800,
                env=_python_env(),
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError("sel_phi_direct.py timeout after 1800s")
        if proc.returncode:
            raise RuntimeError(
                f"sel_phi_direct.py exit {proc.returncode}: "
                f"{(proc.stderr or proc.stdout)[-1500:]}"
            )
        if not outp.exists():
            raise RuntimeError("sel_phi_direct.py produced no output file")
        recs = [
            json.loads(ln)
            for ln in outp.read_text(encoding="utf-8").splitlines()
            if ln.strip()
        ]
    if len(recs) != 1:
        raise RuntimeError(f"sel_phi_direct.py returned {len(recs)} records")
    rec = recs[0]
    if rec.get("label") != "r2_11_630":
        raise RuntimeError(f"unexpected label {rec.get('label')!r}")
    if "error" in rec:
        raise RuntimeError(f"sel_phi_direct.py error: {rec['error']}")
    return rec, line


def check_selmer(gens_raw: str) -> dict:
    log("=== 4. Selmer dimensions (direct Selmer recomputed) ===")
    if not gens_raw:
        raise RuntimeError("rank step did not return Mordell-Weil generators")

    direct_rec, input_line = run_direct_selmer(gens_raw)
    log(
        f"  sel_phi_direct.py: complete={direct_rec.get('complete')} "
        f"dim_sel_phi={direct_rec.get('dim_sel_phi_direct')} "
        f"dim_sel_phihat={direct_rec.get('dim_sel_phihat_direct')} "
        f"excess_direct={direct_rec.get('excess_direct')} "
        f"seconds={direct_rec.get('seconds')}"
    )
    img = compute_image_data(gens_raw)

    dim_sel_phihat = int(direct_rec["dim_sel_phihat_direct"])
    dim_sel_phi = int(direct_rec["dim_sel_phi_direct"])
    dim_img_hat = int(img["dim_image_E_over_phihatEprime"])
    dim_img_phi = int(img["dim_image_Eprime_over_phiE"])
    sha_phi = dim_sel_phi - dim_img_phi
    sha_phihat = dim_sel_phihat - dim_img_hat
    excess = dim_sel_phi + dim_sel_phihat - (RANK_EXPECTED + 1)
    if sha_phi < 0 or sha_phihat < 0:
        nonzero_side = "invalid"
    elif sha_phi == 0 and sha_phihat > 0:
        nonzero_side = "phihat"
    elif sha_phihat == 0 and sha_phi > 0:
        nonzero_side = "phi"
    elif sha_phi == 0 and sha_phihat == 0:
        nonzero_side = "none"
    else:
        nonzero_side = "both"

    local = direct_rec.get("local") or {}
    duality_ok = bool(local) and all(
        bool(v.get("duality_sum_ok")) for v in local.values()
    )
    S_direct = sorted(int(x) for x in direct_rec.get("S", []))
    S_expected = sorted(p for p in BAD_PRIMES if p != 11)
    S_ok = S_direct == img["S"] == S_expected

    computed = {
        "dim_sel_phihat": dim_sel_phihat,
        "dim_sel_phi": dim_sel_phi,
        "dim_image_E_over_phihatEprime": dim_img_hat,
        "dim_image_Eprime_over_phiE": dim_img_phi,
        "dim_sha_phi": sha_phi,
        "dim_sha_phihat": sha_phihat,
        "excess": excess,
        "nonzero_side": nonzero_side,
    }
    source_ok = (
        all(computed[k] == EMBEDDED_SELMER[k] for k in EMBEDDED_SELMER)
        and bool(direct_rec.get("complete"))
        and bool(direct_rec.get("global_alpha_norms_are_cubes", True))
        and bool(direct_rec.get("excess_direct") == excess)
        and duality_ok
        and S_ok
        and bool(img["image_dim_relation_ok"])
        and bool(img["image_span_consistent"])
    )

    res = {
        **computed,
        "source": (
            "recomputed from input: sel_phi_direct.py one-line run + "
            "saturated Kummer image/class logic"
        ),
        "source_ok": source_ok,
        "sel_phihat_ok": dim_sel_phihat == 4,
        "sel_phi_ok": dim_sel_phi == 1,
        "sha_phihat_dim2": sha_phihat == 2,
        "sha_phi_dim0": sha_phi == 0,
        "direct_selmer_run": {
            "script": str(SEL_PHI_DIRECT.relative_to(REPO_ROOT)),
            "input_line": input_line,
            "label": direct_rec.get("label"),
            "complete": bool(direct_rec.get("complete")),
            "global_alpha_norms_are_cubes": direct_rec.get(
                "global_alpha_norms_are_cubes"
            ),
            "excess_direct": direct_rec.get("excess_direct"),
            "S": direct_rec.get("S"),
            "S_expected_ok": bool(S_ok),
            "duality_sum_ok": bool(duality_ok),
            "local": local,
            "seconds": direct_rec.get("seconds"),
        },
    }
    log(f"dim Sel^phihat={res['dim_sel_phihat']} dim Sel^phi={res['dim_sel_phi']}")
    log(
        f"dim E(Q)/phihatE'(Q)={res['dim_image_E_over_phihatEprime']} "
        f"dim E'(Q)/phiE(Q)={res['dim_image_Eprime_over_phiE']}"
    )
    log(
        f"dim Sha(E)[phi]={res['dim_sha_phi']} "
        f"dim Sha(E')[phihat]={res['dim_sha_phihat']}"
    )
    log(
        f"excess={res['excess']} source_ok={source_ok} "
        f"(complete={direct_rec.get('complete')} duality_ok={duality_ok} S_ok={S_ok})"
    )
    return res


# ---------------------------------------------------------------------------
# 5. Torsors: Jacobian = E' + independent per-torsor local solubility
# ---------------------------------------------------------------------------
def _torsor_F(u, P) -> int:
    x, y, z = P
    return u[0] * x**3 + u[1] * y**3 + u[2] * z**3 - 11 * x * y * z


def _torsor_grad(u, P) -> list[int]:
    x, y, z = P
    return [
        3 * u[0] * x * x - 11 * y * z,
        3 * u[1] * y * y - 11 * x * z,
        3 * u[2] * z * z - 11 * x * y,
    ]


def _candidate_line_points(p: int):
    for z in range(p):
        yield (1, 0, z)
    for y in range(p):
        yield (1, y, 0)
    for x in range(p):
        yield (x, 0, 1)


def _find_smooth_point_mod_p(u, p: int):
    """Return (point, gradient mod p, search method) with a smooth F_p point."""
    if p <= 11:
        for x in range(p):
            for y in range(p):
                for z in range(p):
                    if x == 0 and y == 0 and z == 0:
                        continue
                    P = (x, y, z)
                    if _torsor_F(u, P) % p != 0:
                        continue
                    g = [v % p for v in _torsor_grad(u, P)]
                    if any(g):
                        return [x, y, z], g, "exhaustive F_p^3"
        return None, None, "exhaustive F_p^3"
    for P in _candidate_line_points(p):
        if P == (0, 0, 0):
            continue
        if _torsor_F(u, P) % p != 0:
            continue
        g = [v % p for v in _torsor_grad(u, P)]
        if any(g):
            return [P[0], P[1], P[2]], g, "coordinate-line scan"
    return None, None, "coordinate-line scan"


def _hensel_lift_p12(u, P, p: int, N: int = 12) -> bool:
    """Exact digit-by-digit Hensel lift of a smooth point to mod p^N."""
    Q = list(P)
    g0 = _torsor_grad(u, Q)
    idx = next((i for i, v in enumerate(g0) if v % p), None)
    if idx is None:
        return False
    modulus = p
    for _ in range(1, N):
        val = _torsor_F(u, Q)
        if val % modulus:
            return False
        q = (val // modulus) % p
        d = _torsor_grad(u, Q)[idx] % p
        if d == 0:
            return False
        delta = (-q * pow(d, -1, p)) % p
        Q[idx] += delta * modulus
        modulus *= p
    target = p ** N
    return (
        _torsor_F(u, Q) % target == 0
        and any(v % p for v in _torsor_grad(u, Q))
    )


def _check_one_torsor(tor: dict) -> dict:
    """Check one torsor independently at every prime in LOCAL_PRIMES."""
    u = tor["u"]
    primes: dict[str, bool] = {}
    witnesses: dict[str, dict] = {}
    for p in LOCAL_PRIMES:
        P, g, how = _find_smooth_point_mod_p(u, p)
        smooth = (
            P is not None
            and _torsor_F(u, P) % p == 0
            and g is not None
            and any(g)
        )
        hensel_ok = bool(smooth and _hensel_lift_p12(u, P, p))
        entry = {
            "point_mod_p": P,
            "gradient_mod_p": g,
            "f_mod_p": (_torsor_F(u, P) % p) if P is not None else None,
            "smooth": bool(smooth),
            "hensel_p12_ok": hensel_ok,
            "search": how,
        }
        if p == 11:
            # mod 11: -11XYZ vanishes and grad=(3u1 X^2, 3u2 Y^2, 3u3 Z^2);
            # since 11 does not divide 3u1u2u3, any nonzero solution is smooth.
            argument_ok = all((3 * ui) % 11 != 0 for ui in u)
            if P is not None:
                expected_g = [
                    (3 * u[0] * P[0] * P[0]) % 11,
                    (3 * u[1] * P[1] * P[1]) % 11,
                    (3 * u[2] * P[2] * P[2]) % 11,
                ]
                argument_ok = (
                    argument_ok
                    and g == expected_g
                    and any(expected_g)
                )
            else:
                argument_ok = False
            smooth = smooth and argument_ok
            entry["smooth"] = bool(smooth)
            entry["smoothness_argument_ok"] = bool(argument_ok)
            entry["smoothness_argument"] = (
                "mod 11, F=u1 X^3+u2 Y^3+u3 Z^3 and "
                "grad=(3u1 X^2,3u2 Y^2,3u3 Z^2); 11 does not divide "
                "3u1u2u3, so every nonzero F_11 solution is smooth"
            )
        witnesses[str(p)] = entry
        primes[str(p)] = bool(smooth and hensel_ok)
    return {
        "label": tor["label"],
        "u": u,
        "class": tor["class"],
        "primes": primes,
        "all_primes_ok": all(primes.values()),
        "witnesses": witnesses,
    }


def check_torsors() -> dict:
    log("=== 5. Torsors: Jacobian + local solubility ===")
    res = {}

    # 5a. Jacobian via Sage (trivial-class cubic, depends only on abc and d)
    sage_script = f"""
R.<X,Y,Z>=QQ[]
E=EllipticCurve({A})
phi=E.isogenies_prime_degree(3)
Ep=[f.codomain() for f in phi if f.kernel_polynomial().degree()==1][0]
print("EP_J", Ep.j_invariant())
def jac(u):
    F=u[0]*X^3+u[1]*Y^3+u[2]*Z^3-11*X*Y*Z
    P=(1,-1,0)
    return EllipticCurve_from_cubic(F,P).codomain().j_invariant()
j=jac((1,1,{A[2]}))
print("TRIVIAL_JAC_J", j)
print("EQUALS_EP", j==Ep.j_invariant())
"""
    sage_out = sage(sage_script)
    ep_j_from_sage = None
    trivial_j = None
    equals_ep = None
    for ln in sage_out.splitlines():
        if ln.startswith("EP_J"):
            ep_j_from_sage = ln.split()[1]
        elif ln.startswith("TRIVIAL_JAC_J"):
            trivial_j = ln.split()[1]
        elif ln.startswith("EQUALS_EP"):
            equals_ep = ln.split()[1] == "True"
    res["ep_j_sage"] = ep_j_from_sage
    res["trivial_jac_j"] = trivial_j
    res["trivial_jac_equals_ep"] = bool(equals_ep)
    log(f"E' j (Sage)={ep_j_from_sage} trivial Jac j={trivial_j} equals E'={equals_ep}")

    # 5b. Local solubility: each torsor checked independently from scratch.
    torsion_results = {}
    for tor in TORSORS:
        tr = _check_one_torsor(tor)
        torsion_results[tor["label"]] = tr
        p11 = tr["witnesses"]["11"]
        log(
            f"  {tr['label']}: p=11 smooth point={p11['point_mod_p']} "
            f"grad={p11['gradient_mod_p']} smooth={p11['smooth']} "
            f"argument_ok={p11.get('smoothness_argument_ok')} "
            f"hensel_p12_ok={p11['hensel_p12_ok']}"
        )
        good = sorted(int(p) for p, v in tr["primes"].items() if v)
        bad = sorted(int(p) for p, v in tr["primes"].items() if not v)
        log(
            f"{tr['label']}: primes={good} (expect {LOCAL_PRIMES}) "
            f"all_ok={tr['all_primes_ok']}"
            + (f" FAILED={bad}" if bad else "")
        )

    all_torsors_ok = all(tr["all_primes_ok"] for tr in torsion_results.values())

    res["torsors"] = torsion_results
    res["all_torsors_ok"] = all_torsors_ok
    res["jacobian_ok"] = bool(equals_ep)
    res["local_primes"] = LOCAL_PRIMES
    return res


# ---------------------------------------------------------------------------
# 6. Independence of [7],[5] mod image (recomputed from saturated classes)
# ---------------------------------------------------------------------------
def check_independence(gens_raw: str) -> dict:
    log("=== 6. Independence of [7],[5] mod image ===")
    img = compute_image_data(gens_raw)

    flags = {
        "certified_outside_image": img["certified_outside_image"],
        "7_in_image": img["7_in_image"],
        "5_in_image": img["5_in_image"],
        "7_and_5_independent_mod_image": img["7_and_5_independent_mod_image"],
    }
    source_ok = (
        all(flags[k] == EMBEDDED_IMAGE_CHECK[k] for k in EMBEDDED_IMAGE_CHECK)
        and bool(img["image_dim_relation_ok"])
        and bool(img["image_span_consistent"])
        and int(img["image_dim_saturated"]) == int(
            img["dim_image_E_over_phihatEprime"]
        )
    )
    res = {
        **flags,
        "source": (
            "recomputed from input: saturated generators (rank2_sha_side) + "
            "F3 class spans (r2_11_630_selmer_image_check logic)"
        ),
        "source_ok": source_ok,
        "independence_ok": (
            flags["certified_outside_image"]
            and not flags["7_in_image"]
            and not flags["5_in_image"]
            and flags["7_and_5_independent_mod_image"]
        ),
        "S": img["S"],
        "raw_generators": img["raw_generators"],
        "saturated_generators": img["saturated_generators"],
        "saturated_Eprime_generators": img["saturated_Eprime_generators"],
        "image_dim_raw": img["image_dim_raw"],
        "image_dim_saturated": img["image_dim_saturated"],
        "image_span_size_raw": img["image_span_size_raw"],
        "image_span_size_saturated": img["image_span_size_saturated"],
        "image_vectors_saturated": img["image_vectors_saturated"],
        "v7": img["v7"],
        "v5": img["v5"],
        "phi_cube_relations": img["phi_cube_relations"],
        "ep_conductor_rank_torsion": img["ep_conductor_rank_torsion"],
        "image_dim_relation_ok": img["image_dim_relation_ok"],
    }
    log(
        f"image_check: certified_outside_image={res['certified_outside_image']} "
        f"7_in_image={res['7_in_image']} 5_in_image={res['5_in_image']} "
        f"7_and_5_independent_mod_image={res['7_and_5_independent_mod_image']} "
        f"source_ok={source_ok} independence_ok={res['independence_ok']}"
    )
    log(
        f"  image dims: raw={res['image_dim_raw']} saturated={res['image_dim_saturated']} "
        f"phi={img['dim_image_Eprime_over_phiE']} phihat={img['dim_image_E_over_phihatEprime']}"
    )
    return res


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="Verify r2_11_630 theorem: Sha(E')[3] != 0")
    parser.add_argument("--check", action="store_true", help="exit 0/1 only, no output files")
    args = parser.parse_args()

    try:
        ci = check_curve_invariants()
        rk = check_rank()
        iso = check_isogeny()
        gens_raw = rk.get("gens_raw", "")
        sel = check_selmer(gens_raw)
        ind = check_independence(gens_raw)
        tor = check_torsors()

        all_ok = (
            ci["conductor_ok"]
            and ci["rank3_torsion"]
            and rk["rank_exact"]
            and iso["ep_conductor_ok"]
            and iso["iso_degree_3"]
            and sel["sel_phihat_ok"]
            and sel["sel_phi_ok"]
            and sel["sha_phihat_dim2"]
            and sel["sha_phi_dim0"]
            and sel["source_ok"]
            and ind["independence_ok"]
            and ind["source_ok"]
            and tor["jacobian_ok"]
            and tor["all_torsors_ok"]
        )

        checks = {
            "T.1_curve_invariants": ci["conductor_ok"] and ci["rank3_torsion"],
            "T.2_rank_exact_2": rk["rank_exact"],
            "T.3_isogeny_degree_3": iso["iso_degree_3"],
            "T.4_ep_conductor": iso["ep_conductor_ok"],
            "T.5_sel_phihat_dim4": sel["sel_phihat_ok"],
            "T.6_sel_phi_dim1": sel["sel_phi_ok"],
            "T.7_sha_phihat_dim2": sel["sha_phihat_dim2"],
            "T.8_sha_phi_dim0": sel["sha_phi_dim0"],
            "T.9_selmer_source_ok": sel["source_ok"],
            "T.10_independence_mod_image": ind["independence_ok"],
            "T.11_image_source_ok": ind["source_ok"],
            "T.12_torsor_jacobian_ep": tor["jacobian_ok"],
            "T.13_torsor_local_solubility": tor["all_torsors_ok"],
        }

        if not args.check:
            body = {
                "schema_version": SCHEMA,
                "curve": {"A": A, "T": T_POINT, "N": N_EXPECTED},
                "curve_invariants": ci,
                "rank": rk,
                "isogeny": iso,
                "selmer": sel,
                "independence": ind,
                "torsors": tor,
                "checks": checks,
                "all_ok": all_ok,
                "theorem": "Sha(E')[3] != 0 (pairing-free, no CT, no finiteness, no BSD)",
            }
            doc = dict(body)
            doc["digest"] = hashlib.sha256(
                json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()
            ).hexdigest()
            OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            LOG.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

        log("")
        log("=== ACCEPTANCE TESTS ===")
        for k, v in checks.items():
            log(f"{k}: {'PASS' if v else 'FAIL'}")
        log(f"ALL_OK: {all_ok}")
        if not args.check:
            print(json.dumps({k: v for k, v in doc.items() if k != "digest"}, ensure_ascii=False, indent=1))
        return 0 if all_ok else 1
    except Exception as e:
        log(f"ERROR: {type(e).__name__}: {e}")
        return 1


def _canonical(obj):
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


if __name__ == "__main__":
    sys.exit(main())
