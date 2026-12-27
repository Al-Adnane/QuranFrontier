"""BSD-model auto pipeline: stages -> obligations -> guardrails -> refusal -> receipt.

One curve is run through PARI/GP with a bounded stack and the run is turned into
an obligation record in the repo's grid discipline (same status enum, provenance
enum and cell shape as tooling/bsd_obligation_grid.py):

    PROVED / DERIVED / CONDITIONAL / NUMERICAL / OPEN / UNMODELED

Stages (one bounded gp call each; default(parisizemax,1000000000),
default(realprecision,80), 300 s timeout, gp exit code recorded per stage):

    S1 exact disc via b2/b4/b6/c4/c6 (singular-safe; ellinit refuses singular
       input) + nonsingularity + ellidentify label + factor(disc)
    S2 ellglobalred             conductor N, Tamagawa product, factor(N)
    S3 elllocalred(E,p)         per bad prime: conductor exponent f, Kodaira
                                code (raw), Tamagawa c_p; product cross-check
    S4 ellrootno                root number
    S5 ellrank                  [r1, r2, s, L], r1 <= rank(E/Q) <= r2
    S6 ellsaturation(E,L,100)   index check via the regulator ratio
                                (only when #L > 0; guarded-call discipline)
    S7 elltors                  torsion order and structure
    S8 ellanalyticrank + lfun   analytic rank and raw L^(r)(E,1) (float, 80 digits)
    S9 ellisomat(E,3,1)         rational 3-isogeny presence (degree matrix)

Guardrails / refusals (recorded per run, never silently dropped):

    R1 singular input is refused: short form 4A^3 + 27B^2 == 0 is checked in
       exact integer arithmetic in Python before any gp curve stage; general
       models refuse when the S1 discriminant is 0. A refused run carries no
       obligations and exits 2.
    R2 no PROVED for any floating-point L-value: auto.analytic_rank and
       auto.leading_coefficient are NUMERICAL, blocked by the missing certified
       (Arb) non-vanishing receipts (G1-G4 are separate artifacts).
    R3 no #Sha claim of any kind: no cardinality/prediction cell is emitted.
       sha_3 is UNMODELED (no rational 3-isogeny: general 3-descent missing;
       3-isogeny present: phi-descent not implemented here); sha_finiteness is
       UNMODELED (rank <= 1, needs certified non-vanishing) or OPEN (rank >= 2).
       Sha[2] = 0 (s = 0 from ellrank) is a vanishing claim, not an order claim.
    R4 the saturation bound is pinned to 100: ellsaturation(E,L,100) only; a
       different bound, a failed call, or index != 1 refuses the PROVED cell
       (validated against the emitted gp script text).
    R5 machine_bounded cells never lift a general cell: every cell here sits in
       the stratum "single curve (auto)" (validated).
    R6 BSD stays OPEN: the auto.bsd cell is OPEN; the receipt establishes
       nothing about BSD.
    R7 any gp failure (non-zero exit / timeout) is recorded with its exit code
       and forces the dependent cells to UNMODELED; nothing is fabricated.

machine_bounded never lifts a general cell; BSD stays OPEN.

Usage:
  python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto <a> <b> [--write]
  python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto --model a1,a2,a3,a4,a6 [--write]

<a> <b> is the short Weierstrass curve y^2 = x^3 + A x + B (model [0,0,0,A,B]).
--model takes a general Weierstrass [a1,a2,a3,a4,a6]; it exists because some
curves have no integral short Weierstrass model (e.g. 11a1: Y^2 = X^3 -
(31/3)X - 2501/108, verified Q-isomorphic to [0,-1,1,-10,-20], same j and
disc). --write emits research_notes/bsd_10_agents/09_auto_<A>_<B>.json (or
09_auto_model_<a1>_..._<a6>.json for --model runs).

Exit codes: 0 receipt built, validation clean; 1 validation errors; 2 refused
(singular input; argparse usage errors also exit 2); 3 gp binary missing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCHEMA_VERSION = "BSD-AUTO-1.0"
GP_CANDIDATES = ("/opt/homebrew/bin/gp",)
PARISIZEMAX = 1000000000
REALPRECISION = 80
GP_TIMEOUT_SEC = 300
SAT_BOUND = 100

STATUSES = ("PROVED", "DERIVED", "CONDITIONAL", "NUMERICAL", "OPEN", "UNMODELED")
PROVENANCES = ("theoretical", "machine_bounded", "numerical")
STRATUM = "single curve (auto)"

#: Cells that would be a #Sha claim; R3 forbids them outright.
SHA_CLAIM_IDS = ("auto.sha_pred", "auto.sha_order", "auto.sha")


def repo_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "research_notes").is_dir():
            return p
    return here.parents[5]


OUT_DIR = repo_root() / "research_notes" / "bsd_10_agents"


# ---------------------------------------------------------------- gp plumbing

def gp_binary() -> Optional[str]:
    for cand in GP_CANDIDATES:
        if Path(cand).exists():
            return cand
    return shutil.which("gp")


def gp_version(gp: str) -> str:
    try:
        proc = subprocess.run([gp, "--version"], capture_output=True, text=True,
                              timeout=60)
        # this build prints the version banner on stderr, not stdout
        m = re.search(r"Version\s+(\d+\.\d+\.\d+)", proc.stdout + proc.stderr)
        if m:
            return m.group(1)
    except (OSError, subprocess.TimeoutExpired):
        pass
    return "unknown"


def run_gp(gp: str, script: str) -> Dict[str, Any]:
    """Run one gp script under the pinned stack; record exit code and timing.

    gp exits 0 even when a statement errors (it prints to stderr and moves
    on), so callers must also check for the expected output line; stderr is
    kept here (minus the constant stack-size warning) as failure evidence.
    """
    t0 = time.monotonic()
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    try:
        proc = subprocess.run([gp, "-q", path], capture_output=True, text=True,
                              timeout=GP_TIMEOUT_SEC)
        err_lines = [ln for ln in proc.stderr.splitlines()
                     if "new maximum stack size" not in ln]
        rec: Dict[str, Any] = {
            "gpExitCode": proc.returncode,
            "timedOut": False,
            "elapsedSec": round(time.monotonic() - t0, 3),
            "ok": proc.returncode == 0,
            "stdout": proc.stdout,
        }
        if err_lines:
            rec["stderrTail"] = "\n".join(err_lines)[-800:]
    except subprocess.TimeoutExpired:
        rec = {"gpExitCode": None, "timedOut": True,
               "elapsedSec": round(time.monotonic() - t0, 3), "ok": False,
               "stderrTail": f"timeout after {GP_TIMEOUT_SEC}s", "stdout": ""}
    finally:
        Path(path).unlink(missing_ok=True)
    return rec


def _header() -> str:
    return (f"default(parisizemax,{PARISIZEMAX});\n"
            f"default(realprecision,{REALPRECISION});\n")


def _init_call(model: List[int]) -> str:
    return "ellinit([" + ",".join(str(c) for c in model) + "])"


# ------------------------------------------------------------ gp script bodies
# {MODEL} is replaced by the ellinit call; literal braces in the GP blocks are
# untouched because substitution is str.replace, not format().

# S1 computes the discriminant in exact integer arithmetic from the
# a-invariants (b2,b4,b6,c4,c6), so it also works on a SINGULAR input, where
# ellinit itself refuses to build an elliptic structure and E.disc errors.
_S1 = """{my(a1,a2,a3,a4,a6,b2,b4,b6,c4,c6,disc,id,idlab);
a1={A1};a2={A2};a3={A3};a4={A4};a6={A6};
b2=a1^2+4*a2;b4=2*a4+a1*a3;b6=a3^2+4*a6;
c4=b2^2-24*b4;c6=-b2^3+36*b2*b4-216*b6;
disc=(c4^3-c6^2)/1728;id=0;idlab="";
if(disc!=0,id=iferr(ellidentify(ellinit([a1,a2,a3,a4,a6])),E,0));
if(type(id)=="t_VEC",if(#id>0,idlab=id[1][1],idlab=""),idlab="");
printf("S1\\t%s\\t%d\\t%s\\t%s\\n",Str(disc),disc!=0,
if(disc!=0,Str(factor(disc)),"[]"),Str(idlab));}
"""

_S2 = """{my(E,g);E={MODEL};g=ellglobalred(E);printf("S2\\t%d\\t%d\\t%s\\n",g[1],g[3],Str(g[4]));}
"""

_S3 = """{my(E,g,faN,i,loc,prod_cp);E={MODEL};g=ellglobalred(E);faN=g[4];prod_cp=1;
for(i=1,#faN~,loc=elllocalred(E,faN[i,1]);prod_cp=prod_cp*loc[4];printf("S3\\t%d\\t%d\\t%d\\t%d\\t%s\\n",faN[i,1],loc[1],loc[2],loc[4],Str(loc)));
printf("S3P\\t%d\\t%d\\n",prod_cp,g[3]);}
"""

_S4 = """{my(E);E={MODEL};printf("S4\\t%d\\n",ellrootno(E));}
"""

_S5 = """{my(E,rk,L,i);E={MODEL};rk=ellrank(E);L=rk[4];
printf("S5\\t%d\\t%d\\t%d\\n",rk[1],rk[2],rk[3]);
for(i=1,#L~,printf("S5P\\t%d\\t%d\\t%d\\t%d\\n",numerator(L[i][1]),denominator(L[i][1]),numerator(L[i][2]),denominator(L[i][2])));}
"""

_S6 = """{my(E,L,S,H1,H2,ratio);E={MODEL};L={BASIS};
S=ellsaturation(E,L,{BOUND});
H1=matrix(#L,#L,i,j,ellheight(E,L[i],L[j]));
H2=matrix(#S,#S,i,j,ellheight(E,S[i],S[j]));
ratio=matdet(H2)/matdet(H1);
printf("S6\\t%d\\t%d\\t%s\\t%d\\n",#L,#S,Str(ratio),ratio==1);}
"""

_S7 = """{my(E,T);E={MODEL};T=elltors(E);printf("S7\\t%d\\t%s\\n",T[1],Str(T));}
"""

_S8 = """{my(E,an,r,lv);E={MODEL};an=ellanalyticrank(E);r=an[1];lv=lfun(E,1,r);
printf("S8\\t%d\\t%s\\t%s\\t%d\\n",r,Str(an[2]),Str(lv),Str(an[2])==Str(lv));}
"""

_S9 = """{my(E,iso,M);E={MODEL};iso=ellisomat(E,3,1);M=iso[2];
printf("S9\\t%d\\t%s\\t%s\\n",#iso[1],Str(iso[1]),Str(M));}
"""


def _gp_frac(f: Fraction) -> str:
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def _gp_basis(pts: List[Tuple[Fraction, Fraction]]) -> str:
    return "[" + ",".join("[" + _gp_frac(x) + "," + _gp_frac(y) + "]"
                          for x, y in pts) + "]"


def _stage(gp: str, name: str, pari_call: str, template: str,
           model: List[int], expect: str, **subs: str) -> Dict[str, Any]:
    all_subs = {"MODEL": _init_call(model), "BOUND": str(SAT_BOUND)}
    all_subs.update(subs)
    script = _header() + template
    for k, v in all_subs.items():
        script = script.replace("{" + k + "}", v)
    leftover = re.search(r"\{[A-Z][A-Z0-9]*\}", script)
    if leftover:
        # a token typo would otherwise emit broken GP silently
        return {"name": name, "pariCall": pari_call, "gpScript": script,
                "parisizemax": PARISIZEMAX, "realprecision": REALPRECISION,
                "gpExitCode": None, "timedOut": False, "elapsedSec": 0.0,
                "ok": False, "rawLines": [],
                "gpError": f"unreplaced template token {leftover.group(0)}"}
    rec = run_gp(gp, script)
    out: Dict[str, Any] = {
        "name": name,
        "pariCall": pari_call,
        "gpScript": script,
        "parisizemax": PARISIZEMAX,
        "realprecision": REALPRECISION,
        "gpExitCode": rec["gpExitCode"],
        "timedOut": rec["timedOut"],
        "elapsedSec": rec["elapsedSec"],
        "ok": rec["ok"],
    }
    if "stderrTail" in rec:
        out["stderrTail"] = rec["stderrTail"]
    lines = [ln for ln in rec["stdout"].splitlines() if ln.strip()]
    out["rawLines"] = lines
    # gp exits 0 even when a statement errors; a missing output line means the
    # stage failed even though the process exited 0 (recorded, never hidden).
    if out["ok"] and not any(ln.startswith(expect + "\t") for ln in lines):
        out["ok"] = False
        out["gpError"] = out.get("stderrTail") or (
            f"gp exited {out['gpExitCode']} but produced no {expect} line")
    return out


# ------------------------------------------------------------------ parsing

def _rows(stdout_lines: List[str], tag: str) -> List[List[str]]:
    return [ln.split("\t") for ln in stdout_lines if ln.startswith(tag + "\t")]


_FACTOR_PAIR = re.compile(r"(-?\d+)\s*,\s*(-?\d+)")


def _factor_rows(s: str) -> List[Tuple[int, int]]:
    """Parse PARI Str(factor(n)): '[p, e; p, e; ...]', or 'Mat([p, e])' when a
    single prime (GP wraps 1-row/1-col matrices in Mat(...)), or '[]' when
    empty. Positive primes only."""
    out: List[Tuple[int, int]] = []
    for m in _FACTOR_PAIR.finditer(s or ""):
        p, e = int(m.group(1)), int(m.group(2))
        if p > 0:
            out.append((p, e))
    return out


def _deg_matrix_rows(s: str) -> Optional[List[List[int]]]:
    """Parse Str(degree matrix): 'Mat(1)' or '[1, 3; 3, 1]'; None if unparseable."""
    s = s.strip()
    if s.startswith("Mat(") and s.endswith(")"):
        inner = s[4:-1].strip()
        if not inner or not re.fullmatch(r"-?\d+", inner):
            return None
        return [[int(inner)]]
    if s.startswith("[") and s.endswith("]"):
        s = s[1:-1]
    if not s.strip():
        return None
    rows: List[List[int]] = []
    try:
        for row in s.split(";"):
            rows.append([int(x.strip()) for x in row.split(",")])
    except ValueError:
        return None
    return rows or None


# ----------------------------------------------------------------- pipeline

def run_pipeline(gp: str, model: List[int]) -> Dict[str, Any]:
    stages: List[Dict[str, Any]] = []

    s1 = _stage(gp, "init_nonsingular",
                "exact disc via b2/b4/b6/c4/c6 (singular-safe); ellidentify; "
                "factor(disc)", _S1, model, expect="S1",
                A1=str(model[0]), A2=str(model[1]), A3=str(model[2]),
                A4=str(model[3]), A6=str(model[4]))
    disc = nonsingular = None
    fac_disc: List[Tuple[int, int]] = []
    cremona = ""
    if s1["ok"]:
        r = _rows(s1["rawLines"], "S1")
        if r and len(r[0]) == 5:
            p = r[0]
            try:
                disc = int(p[1])
                nonsingular = p[2] == "1"
            except ValueError:
                pass
            fac_disc = _factor_rows(p[3])
            cremona = p[4]
    s1["parsed"] = {"disc": disc, "nonsingular": nonsingular,
                    "factorDisc": [list(x) for x in fac_disc],
                    "cremonaLabel": cremona}
    stages.append(s1)

    if disc == 0 or nonsingular is False:
        return {"stages": stages, "singular": True}

    s2 = _stage(gp, "globalred", "ellglobalred", _S2, model, expect="S2")
    cond = tam = None
    fac_n: List[Tuple[int, int]] = []
    if s2["ok"]:
        r = _rows(s2["rawLines"], "S2")
        if r and len(r[0]) == 4:
            p = r[0]
            try:
                cond, tam = int(p[1]), int(p[2])
            except ValueError:
                pass
            fac_n = _factor_rows(p[3])
    s2["parsed"] = {"conductor": cond, "tamagawaProduct": tam,
                    "factorN": [list(x) for x in fac_n]}
    stages.append(s2)

    s3 = _stage(gp, "localred",
                "elllocalred(E,p) per bad prime of factor(N); product cross-check",
                _S3, model, expect="S3")
    locals_: List[Dict[str, Any]] = []
    prod_cp = None
    if s3["ok"]:
        for p in _rows(s3["rawLines"], "S3"):
            if len(p) == 6:
                locals_.append({"p": int(p[1]), "f": int(p[2]), "kod": int(p[3]),
                                "c": int(p[4]), "raw": p[5]})
        rp = _rows(s3["rawLines"], "S3P")
        if rp and len(rp[0]) == 3:
            prod_cp = int(rp[0][1])
    s3["parsed"] = {"localData": locals_, "productCp": prod_cp}
    stages.append(s3)

    s4 = _stage(gp, "rootno", "ellrootno", _S4, model, expect="S4")
    rootno = None
    if s4["ok"]:
        r = _rows(s4["rawLines"], "S4")
        if r and len(r[0]) == 2:
            try:
                rootno = int(r[0][1])
            except ValueError:
                pass
    s4["parsed"] = {"rootNumber": rootno}
    stages.append(s4)

    s5 = _stage(gp, "rank", "ellrank", _S5, model, expect="S5")
    r1 = r2 = s_val = None
    pts: List[Tuple[Fraction, Fraction]] = []
    if s5["ok"]:
        r = _rows(s5["rawLines"], "S5")
        if r and len(r[0]) == 4:
            try:
                r1, r2, s_val = int(r[0][1]), int(r[0][2]), int(r[0][3])
            except ValueError:
                pass
        for p in _rows(s5["rawLines"], "S5P"):
            if len(p) == 5:
                pts.append((Fraction(int(p[1]), int(p[2])),
                            Fraction(int(p[3]), int(p[4]))))
    s5["parsed"] = {"r1": r1, "r2": r2, "s": s_val,
                    "points": [[_gp_frac(x), _gp_frac(y)] for x, y in pts]}
    stages.append(s5)

    # S6 only on a non-empty basis (guarded-call discipline, cf. instrument_guard
    # and bsd_leading_coefficient: saturation never executes on a rank-0 row).
    if r1 is None:
        s6: Dict[str, Any] = {"name": "saturation", "pariCall": "ellsaturation(E,L,100)",
                              "skipped": True, "ok": None,
                              "detail": "rank stage unavailable; no basis to saturate"}
    elif not pts:
        s6 = {"name": "saturation", "pariCall": "ellsaturation(E,L,100)",
              "skipped": True, "ok": None,
              "detail": "rank 0: empty basis; ellsaturation guarded off (#L > 0 guard)"}
    else:
        s6 = _stage(gp, "saturation", "ellsaturation(E,L,100) + regulator ratio",
                    _S6, model, expect="S6", BASIS=_gp_basis(pts))
        sat = None
        if s6["ok"]:
            r = _rows(s6["rawLines"], "S6")
            if r and len(r[0]) == 5:
                p = r[0]
                try:
                    sat = {"nL": int(p[1]), "nS": int(p[2]), "ratio": p[3],
                           "indexOne": p[4] == "1"}
                except ValueError:
                    pass
        s6["parsed"] = sat
    stages.append(s6)

    s7 = _stage(gp, "torsion", "elltors", _S7, model, expect="S7")
    tors_order = tors_raw = None
    if s7["ok"]:
        r = _rows(s7["rawLines"], "S7")
        if r and len(r[0]) == 3:
            try:
                tors_order = int(r[0][1])
                tors_raw = r[0][2]
            except ValueError:
                pass
    s7["parsed"] = {"torsionOrder": tors_order, "torsionRaw": tors_raw}
    stages.append(s7)

    s8 = _stage(gp, "analytic", "ellanalyticrank + lfun(E,1,r) cross-check",
                _S8, model, expect="S8")
    an_r = an_l = an_lfun = an_eq = None
    if s8["ok"]:
        r = _rows(s8["rawLines"], "S8")
        if r and len(r[0]) == 5:
            p = r[0]
            try:
                an_r = int(p[1])
                an_l, an_lfun = p[2], p[3]
                an_eq = p[4] == "1"
            except ValueError:
                pass
    s8["parsed"] = {"analyticRank": an_r, "lDerivRaw": an_l,
                    "lfunRaw": an_lfun, "lfunStringEqual": an_eq}
    stages.append(s8)

    s9 = _stage(gp, "isogeny3", "ellisomat(E,3,1)", _S9, model, expect="S9")
    iso_classes = None
    iso_reps = iso_mat = None
    iso_mat_rows: Optional[List[List[int]]] = None
    if s9["ok"]:
        r = _rows(s9["rawLines"], "S9")
        if r and len(r[0]) == 4:
            p = r[0]
            try:
                iso_classes = int(p[1])
            except ValueError:
                pass
            iso_reps, iso_mat = p[2], p[3]
            iso_mat_rows = _deg_matrix_rows(iso_mat)
    three_iso = None
    if iso_mat_rows is not None:
        three_iso = not (iso_mat_rows == [[1]])
    s9["parsed"] = {"nClasses": iso_classes, "repsRaw": iso_reps,
                    "degreeMatrixRaw": iso_mat, "degreeMatrixParsed": iso_mat_rows,
                    "threeIsogenyPresent": three_iso}
    stages.append(s9)

    return {"stages": stages, "singular": False}


# --------------------------------------------------------------- obligations

def _parsed_of(stages: List[Dict[str, Any]], name: str) -> Optional[Dict[str, Any]]:
    for st in stages:
        if st["name"] == name and st.get("ok"):
            return st.get("parsed")
    return None


def build_obligations(run: Dict[str, Any], gp_ver: str) -> List[Dict[str, Any]]:
    stages = run["stages"]
    cells: List[Dict[str, Any]] = []

    def add(cid: str, obligation: str, status: str, claim: str, source: str,
            *, provenance: str = "machine_bounded",
            blocked_by: Optional[List[str]] = None,
            derived_from: Optional[str] = None, note: str = "") -> None:
        cells.append({"id": "auto." + cid, "stratum": STRATUM,
                      "obligation": obligation, "status": status, "claim": claim,
                      "source": source, "provenance": provenance,
                      "blocked_by": blocked_by or [], "derivedFrom": derived_from,
                      "note": note})

    p1 = _parsed_of(stages, "init_nonsingular")
    p2 = _parsed_of(stages, "globalred")
    p3 = _parsed_of(stages, "localred")
    p4 = _parsed_of(stages, "rootno")
    p5 = _parsed_of(stages, "rank")
    p6 = next((st.get("parsed") for st in stages
               if st["name"] == "saturation" and st.get("ok")), None)
    sat_skipped = next((st for st in stages
                        if st["name"] == "saturation" and st.get("skipped")), None)
    p7 = _parsed_of(stages, "torsion")
    p8 = _parsed_of(stages, "analytic")
    p9 = _parsed_of(stages, "isogeny3")

    gp_src = f"PARI/GP {gp_ver} (stage "

    # -- nonsingularity (precondition cell)
    if p1 and p1["nonsingular"]:
        add("nonsingular", "curve is an elliptic curve", "PROVED",
            "E is non-singular: disc != 0 (disc recorded in stages).",
            gp_src + "S1: ellinit, E.disc, factor(E.disc), ellidentify).",
            note="Precondition cell. Guardrail R1 refuses a singular input "
                 "outright; this cell records the positive check (exact integer "
                 "arithmetic, no floating point).")
    else:
        add("nonsingular", "curve is an elliptic curve", "UNMODELED",
            "Non-singularity not established: stage S1 unavailable.",
            "stage S1 failed or produced no disc",
            provenance="numerical",
            blocked_by=["gp stage S1 (init_nonsingular) failed; see refusal R7; "
                        "no fabrication"])

    # -- conductor
    if p2 and p2["conductor"] is not None:
        exps = {p: e for p, e in p1["factorDisc"]} if p1 else {}
        add("conductor", "conductor N", "PROVED",
            f"conductor N = {p2['conductor']}.",
            gp_src + "S2: ellglobalred(E)[1]).",
            note="Conductor of the minimal model per PARI. Input model taken as "
                 f"minimal: disc exponents {sorted(exps.values())} all < 12 "
                 "(necessary condition; p=2,3 need a finer criterion), Cremona "
                 f"label {p1['cremonaLabel'] or '(none)'} recorded by ellidentify."
            if p1 else "")
    else:
        add("conductor", "conductor N", "UNMODELED",
            "Conductor not established: stage S2 unavailable.",
            "stage S2 failed", provenance="numerical",
            blocked_by=["gp stage S2 (globalred) failed; see refusal R7"])

    # -- tamagawa product (elllocalred per bad prime, cross-checked)
    loc_txt = ""
    tam_ok = False
    if p3 and p2 and p2["tamagawaProduct"] is not None and p3["localData"]:
        prod = 1
        for d in p3["localData"]:
            prod *= d["c"]
            loc_txt += f", c_{d['p']}={d['c']}"
        fac_exp = dict(p2["factorN"])
        f_ok = all(d["f"] == fac_exp.get(d["p"]) for d in p3["localData"])
        tam_ok = (prod == p2["tamagawaProduct"]
                  and p3["productCp"] == p2["tamagawaProduct"] and f_ok)
        if tam_ok:
            add("tamagawa", "Tamagawa product prod_p c_p", "PROVED",
                f"Tamagawa product prod_p c_p = {p2['tamagawaProduct']}"
                f" ({loc_txt.lstrip(', ')}).",
                gp_src + "S3: elllocalred(E,p)[4] per bad prime; cross-checked "
                         "against ellglobalred(E)[3] and factor(N)).",
                note="kod is PARI's internal Kodaira type code, not decoded here; "
                     "the verifiable invariants are the conductor exponent f per "
                     "prime (matches factor(N)) and the product cross-check "
                     "prod c_p == ellglobalred[3].")
    if not tam_ok:
        add("tamagawa", "Tamagawa product prod_p c_p", "UNMODELED",
            "Tamagawa product not established or cross-check failed.",
            "stage S3 / S2", provenance="numerical",
            blocked_by=["elllocalred data missing, or prod c_p != "
                        "ellglobalred[3], or conductor exponent mismatch; "
                        "PROVED refused until the cross-check holds"])

    # -- torsion
    if p7 and p7["torsionOrder"] is not None:
        add("torsion", "torsion E(Q)_tors", "PROVED",
            f"E(Q)_tors = {p7['torsionRaw']} (order {p7['torsionOrder']}).",
            gp_src + "S7: elltors).",
            note="PARI elltors returns the torsion structure with explicit "
                 "generator points; exact computation, no floating point.")
    else:
        add("torsion", "torsion E(Q)_tors", "UNMODELED",
            "Torsion not established: stage S7 unavailable.",
            "stage S7 failed", provenance="numerical",
            blocked_by=["gp stage S7 (torsion) failed; see refusal R7"])

    # -- root number
    if p4 and p4["rootNumber"] is not None:
        add("root_number", "root number W(E) = epsilon(E)", "PROVED",
            f"W(E) = {p4['rootNumber']}.",
            gp_src + "S4: ellrootno(E)).",
            note="PARI computation, not a derivation: the sign is taken from "
                 "PARI's ellrootno implementation, not from a local-root-number "
                 "calculation done here (grid caveat).")
    else:
        add("root_number", "root number W(E)", "UNMODELED",
            "Root number not established: stage S4 unavailable.",
            "stage S4 failed", provenance="numerical",
            blocked_by=["gp stage S4 (rootno) failed; see refusal R7"])

    # -- rank
    rank_determined = None
    if p5 and p5["r1"] is not None and p5["r2"] is not None:
        if p5["r1"] == p5["r2"]:
            rank_determined = p5["r1"]
            add("rank", "rank E(Q)", "PROVED",
                f"rank E(Q) = {p5['r1']}.",
                gp_src + f"S5: ellrank(E) = [{p5['r1']},{p5['r2']},"
                         f"{p5['s']},L], r1 = r2).",
                note="ellrank [r1,r2,s] with r1 = r2; relies on PARI's ellrank "
                     "implementation (2-descent), not an independent Lean/"
                     "second-descent cross-check (grid caveat).")
        else:
            add("rank", "rank E(Q)", "UNMODELED",
                f"rank E(Q) not determined: {p5['r1']} <= rank <= {p5['r2']}.",
                gp_src + "S5: ellrank).", provenance="numerical",
                blocked_by=[f"2-descent bounds disagree: r1={p5['r1']} < "
                            f"r2={p5['r2']}; higher descent required"])
    else:
        add("rank", "rank E(Q)", "UNMODELED",
            "Rank not established: stage S5 unavailable.",
            "stage S5 failed", provenance="numerical",
            blocked_by=["gp stage S5 (rank) failed; see refusal R7"])

    # -- Sha[2] vanishing (s = 0 from ellrank) and its 2-primary consequence
    if p5 and p5["s"] == 0 and rank_determined is not None:
        add("selmer2", "Sha(E)[2]", "PROVED",
            "Sha(E)[2] = 0 (s = 0 from ellrank; unconditional 2-descent "
            "quantity).",
            gp_src + f"S5: ellrank s = {p5['s']}).",
            note="s is ellrank's Sha[2]/2Sha[4] diagnostic; the grid's fuller "
                 "Sel_2 derivation (C = r2 + T + s) is not repeated here. "
                 "Vanishing claim, not an order claim: guardrail R3 refuses "
                 "#Sha cardinality/prediction claims.")
        add("sha_2inf", "Sha(E)[2^inf]", "DERIVED",
            "Sha(E)[2^inf] = 0.",
            "derived: any nontrivial 2-primary torsion group has a nonzero "
            "2-torsion subgroup; Sha[2] = 0 => Sha[2^inf] = 0 (grid "
            "derivation)", derived_from="auto.selmer2")
    elif p5 and p5["s"] not in (0, None):
        add("selmer2", "Sha(E)[2]", "UNMODELED",
            f"Sha(E)[2] not discharged: ellrank s = {p5['s']} != 0.",
            gp_src + "S5: ellrank).", provenance="numerical",
            blocked_by=["s != 0: the 2-descent diagnostic does not force "
                        "Sha[2] = 0; no 2-primary claim made"])

    # -- saturation (bound pinned to 100)
    if sat_skipped is not None:
        add("saturation", "index of the returned points", "PROVED",
            "Saturation obligation vacuous: no free part, ellsaturation guarded "
            "off (#L > 0 guard).",
            "stage S6 skipped; guard discipline per instrument_guard.py / "
            "bsd_leading_coefficient.py",
            note=f"{sat_skipped.get('detail', '')}. The guarded-call invariant "
                 "keeps rank-0 rows from executing the saturation machinery.")
    elif p6 and p6.get("indexOne"):
        add("saturation", "index of the returned points", "PROVED",
            f"[E(Q):L] of the ellrank basis has no prime factor < {SAT_BOUND} "
            f"(regulator ratio {p6['ratio']} to {REALPRECISION} digits; "
            f"ellsaturation(E,L,{SAT_BOUND})).",
            gp_src + f"S6: ellsaturation(E,L,{SAT_BOUND}) + regulator ratio).",
            note="What this buys: the index is not off by a small prime on L; "
                 "it is NOT a proof of global saturation against arbitrary-height "
                 "points. Method: regulator ratio matdet(H_S)/matdet(H_L) = 1; "
                 "ellsaturation returns a reordered basis, so list equality is "
                 "the wrong invariant (grid note).")
    else:
        add("saturation", "index of the returned points", "UNMODELED",
            "Saturation not discharged: ellsaturation call failed or index != 1.",
            "stage S6", provenance="numerical",
            blocked_by=["ellsaturation(E,L,100) failed (exit/timeout) or the "
                        "regulator ratio is not 1; PROVED refused (guardrail R4)"])

    # -- analytic rank and leading coefficient (floating point: NUMERICAL only)
    l_block = ["floating-point L-value: PROVED refused by guardrail R2; certified "
               "(Arb) non-vanishing receipts (G1-G4) are separate artifacts, "
               "absent in this auto run"]
    if p8 and p8["analyticRank"] is not None:
        r = p8["analyticRank"]
        val = p8["lDerivRaw"] or ""
        head = val[:24] + ("..." if len(val) > 24 else "")
        add("analytic_rank", "ord_{s=1} L(E,s)", "NUMERICAL",
            f"ord_(s=1) L(E,s) = {r} (numerical): "
            + (f"L(E,1) = {head} != 0" if r == 0
               else f"L^({r})(E,1) = {head} != 0")
            + f" at {REALPRECISION}-digit precision -- a numerical reading, "
              "not a proof.",
            gp_src + f"S8: ellanalyticrank(E); lfun(E,1,{r}) string-equal: "
                     f"{p8['lfunStringEqual']}).",
            provenance="numerical", blocked_by=l_block)
        add("leading_coefficient", "raw leading L-derivative L^(r)(E,1)",
            "NUMERICAL",
            f"raw L^({r})(E,1) = {val} ({REALPRECISION} digits; lfun(E,1,{r}) "
            f"string-equal: {p8['lfunStringEqual']}).",
            gp_src + f"S8: ellanalyticrank + lfun(E,1,{r})).",
            provenance="numerical", blocked_by=l_block,
            note="Never PROVED from a floating-point L-value (R2). Division by "
                 "r! happens only in the BSD leading-coefficient formula "
                 "(bsd_leading_coefficient.py), not here; this is the raw "
                 "derivative, matching the grid's certified-ball convention.")
    else:
        add("analytic_rank", "ord_{s=1} L(E,s)", "UNMODELED",
            "Analytic rank not established: stage S8 unavailable.",
            "stage S8 failed", provenance="numerical",
            blocked_by=["gp stage S8 (analytic) failed; see refusal R7"])
        add("leading_coefficient", "raw leading L-derivative", "UNMODELED",
            "Leading coefficient not established: stage S8 unavailable.",
            "stage S8 failed", provenance="numerical",
            blocked_by=["gp stage S8 (analytic) failed; see refusal R7"])

    # -- rank equality (analytic vs algebraic)
    ra = p8["analyticRank"] if p8 else None
    if rank_determined is not None and ra is not None and ra == rank_determined:
        if rank_determined >= 2:
            add("rank_equality", "analytic rank = algebraic rank", "OPEN",
                f"analytic rank = algebraic rank = {rank_determined}: not "
                "established here.",
                "Track T ledger (general.rank_eq_an_ge2)", provenance="theoretical",
                blocked_by=["theoretical boundary: analytic rank equality for "
                            "rank >= 2 is open; no general Gross-Zagier/"
                            "Kolyvagin analogue; not a compute ticket"])
        else:
            add("rank_equality", "analytic rank = algebraic rank", "UNMODELED",
                f"analytic rank = algebraic rank = {rank_determined}: not "
                "established here (Gross-Zagier/Kolyvagin would apply).",
                "stage S5 + S8; Gross-Zagier 1986; Kolyvagin 1988",
                provenance="numerical",
                blocked_by=["needs certified non-vanishing of the L-derivative "
                            "(Arb receipts, e.g. G1-G4) to apply Gross-Zagier/"
                            "Kolyvagin; this auto run records only an "
                            f"{REALPRECISION}-digit floating-point value; not "
                            "applied here"])
    else:
        add("rank_equality", "analytic rank = algebraic rank", "UNMODELED",
            "Rank equality not claimed: analytic rank and algebraic bounds do "
            "not coincide or are unavailable.",
            "stage S5 + S8", provenance="numerical",
            blocked_by=["analytic rank (numerical) vs algebraic bounds "
                        "(ellrank): not equal or not determined; no claim"])

    # -- Sha[3] (R3: never a cardinality claim)
    iso_note = ""
    if p9 and p9["threeIsogenyPresent"] is False:
        iso_block = ["no rational 3-isogeny: ellisomat(E,3,1) degree matrix = [1] "
                     "(single isogeny class) -- the phi / dual-phi 3-isogeny "
                     "descent shortcut is unavailable; general 3-descent via "
                     "cubic etale algebras / 3-coverings not implemented in "
                     "this pipeline",
                     "PARI ellrank is 2-descent only; Sage/Magma absent"]
        iso_note = "negative 3-isogeny check recorded in this run"
    elif p9 and p9["threeIsogenyPresent"] is True:
        iso_block = [f"rational 3-isogeny present: ellisomat(E,3,1) shows "
                     f"{p9['nClasses']} isogeny classes with degree matrix "
                     f"{p9['degreeMatrixRaw']}; the phi / dual-phi 3-isogeny "
                     "descent is available in principle but not implemented in "
                     "this pipeline (explicit Kummer covering equations + local "
                     "solubility at the bad primes and at 3 required); #Sha "
                     "claim refused by guardrail R3"]
        iso_note = "positive 3-isogeny check recorded in this run; no 3-descent faked"
    else:
        iso_block = ["stage S9 (ellisomat(E,3,1)) unavailable; 3-isogeny presence "
                     "unknown; see refusal R7"]
    add("sha_3", "Sha(E)[3]", "UNMODELED",
        "Sha(E)[3]: not computed; no cardinality claim is made by this "
        "pipeline.",
        gp_src + "S9: ellisomat(E,3,1); raw output recorded verbatim in "
                 "stages).", provenance="numerical", blocked_by=iso_block,
        note=iso_note + "; do not fake a 3-descent (grid note).")

    # -- Sha finiteness
    if rank_determined is not None and rank_determined <= 1 and ra == rank_determined:
        add("sha_finiteness", "Sha(E/Q) finite", "UNMODELED",
            "Sha(E/Q) finite: not established here.",
            "Track T ledger (general.sha_finite_an_le1); Kolyvagin 1988",
            provenance="theoretical",
            blocked_by=["Kolyvagin gives Sha finite for analytic rank <= 1, but "
                        "that needs certified non-vanishing of the L-derivative; "
                        "this auto run has only an 80-digit floating-point "
                        "value; the theorem is not applied here"])
    else:
        add("sha_finiteness", "Sha(E/Q) finite", "OPEN",
            "Sha(E/Q) finite: open boundary for this curve.",
            "Track T ledger (general.sha_finite_ge2)", provenance="theoretical",
            blocked_by=["theoretical boundary: Sha finiteness for analytic rank "
                        ">= 2 (or unestablished rank) is open; no #Sha claim"])

    # -- BSD itself
    add("bsd", "BSD order formula for this curve", "OPEN",
        "BSD for this curve: not established; this pipeline makes no BSD claim.",
        "Track T ledger (BSD_PROOF_PROGRAM.md); bsd_obligation_grid",
        provenance="theoretical",
        blocked_by=["theoretical boundary: BSD open in general; rank equality "
                    "for analytic rank >= 2 open; no certified non-vanishing in "
                    "this auto run; no #Sha claim"],
        note="machine_bounded cells here never lift a general cell (R5).")

    return cells


# ----------------------------------------------------------------- refusals

def build_refusals(run: Dict[str, Any], curve_desc: str) -> List[Dict[str, Any]]:
    stages = run["stages"]
    singular = run.get("singular", False)
    failed = [st["name"] for st in stages if st.get("ok") is False]
    sat = next((st for st in stages if st["name"] == "saturation"), None)
    sat_bad = False
    sat_detail = (f"rank 0: ellsaturation guarded off; bound pinning not "
                  f"exercised; bound stays pinned at {SAT_BOUND} in code")
    if sat is not None and not sat.get("skipped"):
        parsed = sat.get("parsed") or {}
        if sat.get("ok") and parsed.get("indexOne"):
            sat_detail = (f"ellsaturation(E,L,{SAT_BOUND}) index 1 (regulator "
                          f"ratio {parsed.get('ratio')} to {REALPRECISION} "
                          f"digits); PROVED allowed; bound pinned -- any other "
                          f"bound would have refused PROVED (R4)")
        else:
            sat_bad = True
            sat_detail = ("saturation stage failed or index != 1 at bound "
                          f"{SAT_BOUND}; PROVED refused (R4)")
    return [
        {"rule": "R1_singular_refusal", "fired": singular,
         "detail": ((f"singular input {curve_desc}: "
                     + run.get("preCheck", "disc = 0 (stage S1)")
                     + "; refused before any obligation was built; no BSD "
                       "obligation is defined for a singular cubic")
                    if singular else
                    f"non-singular input {curve_desc}: pipeline proceeded")},
        {"rule": "R2_floating_L_never_PROVED", "fired": True,
         "detail": "no PROVED assigned to a cell whose evidence includes a "
                   "floating-point L-value: auto.analytic_rank and "
                   "auto.leading_coefficient are NUMERICAL, blocked by the "
                   "missing certified (Arb) non-vanishing receipts"},
        {"rule": "R3_sha_claim_refused", "fired": True,
         "detail": "no #Sha cardinality or prediction cell emitted; sha_3 is "
                   "UNMODELED, sha_finiteness UNMODELED/OPEN; Sha[2] = 0 (s = 0) "
                   "is a vanishing claim, not an order claim"},
        {"rule": "R4_saturation_bound_pinned_100", "fired": sat_bad,
         "boundUsed": SAT_BOUND, "detail": sat_detail},
        {"rule": "R5_machine_bounded_never_lifts_general", "fired": False,
         "detail": "every cell sits in stratum 'single curve (auto)'; validated: "
                   "no machine_bounded cell in a general stratum"},
        {"rule": "R6_bsd_stays_open", "fired": False,
         "detail": "auto.bsd = OPEN; this receipt establishes nothing about BSD"},
        {"rule": "R7_gp_call_failures", "fired": bool(failed),
         "detail": (f"failed gp stages: {failed}; dependent cells forced to "
                    "UNMODELED; exit codes recorded per stage" if failed else
                    "all gp stages exited 0 within the 300 s timeout")},
    ]


# ---------------------------------------------------------------- validation

def validate(doc: Dict[str, Any]) -> List[str]:
    errs: List[str] = []
    cells = doc.get("obligations", [])
    ids = [c["id"] for c in cells]
    if len(ids) != len(set(ids)):
        errs.append("duplicate cell id")
    by_id = {c["id"]: c for c in cells}
    for c in cells:
        if c["status"] not in STATUSES:
            errs.append(f"{c['id']}: bad status {c['status']!r}")
        if c["provenance"] not in PROVENANCES:
            errs.append(f"{c['id']}: bad provenance {c['provenance']!r}")
        if not c.get("source"):
            errs.append(f"{c['id']}: empty source")
        if (c["status"] in ("OPEN", "UNMODELED", "CONDITIONAL", "NUMERICAL")
                and not c["blocked_by"]):
            errs.append(f"{c['id']}: {c['status']} cell needs a blocker")
        if c["status"] == "DERIVED":
            src = by_id.get(c.get("derivedFrom") or "")
            if src is None or src["status"] != "PROVED":
                errs.append(f"{c['id']}: DERIVED requires derivedFrom a PROVED cell")
        if (c["status"] == "PROVED" and c["provenance"] == "machine_bounded"
                and not c.get("note")):
            errs.append(f"{c['id']}: machine_bounded PROVED needs a note")
        # R5: machine_bounded never sits in a general stratum
        if c["stratum"] == "all E/Q" and c["provenance"] == "machine_bounded":
            errs.append(f"{c['id']}: machine_bounded cell cannot sit in a "
                        "general stratum")
    # R2: floating-L cells are never PROVED/DERIVED
    for cid in ("auto.analytic_rank", "auto.leading_coefficient"):
        c = by_id.get(cid)
        if c and c["status"] in ("PROVED", "DERIVED"):
            errs.append(f"{cid}: floating-point L-value cell must not be "
                        f"{c['status']} (R2)")
    # R3: no #Sha claim cells; sha_3 bounded; no literal "#Sha" in any claim
    for c in cells:
        if c["id"] in SHA_CLAIM_IDS:
            errs.append(f"{c['id']}: #Sha claim refused (R3)")
        if "#Sha" in c["claim"]:
            errs.append(f"{c['id']}: claim contains a #Sha token (R3)")
    c3 = by_id.get("auto.sha_3")
    if c3 and c3["status"] not in ("UNMODELED", "OPEN"):
        errs.append("auto.sha_3 must be UNMODELED or OPEN (R3)")
    # R1: singular refusal => no obligations
    r1 = [r for r in doc.get("refusals", [])
          if r["rule"] == "R1_singular_refusal"]
    refused = bool(r1 and r1[0]["fired"])
    if refused and cells:
        errs.append("singular refusal fired but obligations are present")
    # R6: BSD stays OPEN (checked on non-refused runs; a refused run carries
    # no cells at all, and its R6 entry plus the receipt note say the same)
    if not refused:
        cb = by_id.get("auto.bsd")
        if not cb or cb["status"] != "OPEN":
            errs.append("auto.bsd must be OPEN (R6)")
    # R4: the saturation stage script must pin bound 100
    for st in doc.get("stages", []):
        if st["name"] == "saturation" and not st.get("skipped"):
            if f"ellsaturation(E,L,{SAT_BOUND})" not in st.get("gpScript", ""):
                errs.append("saturation stage: ellsaturation(E,L,100) not found "
                            "in gp script (R4)")
        if (not st.get("skipped")
                and st.get("parisizemax") != PARISIZEMAX):
            errs.append(f"stage {st['name']}: parisizemax != {PARISIZEMAX}")
    # rank cell consistency: PROVED rank requires r1 == r2 in the stage data
    p5 = _parsed_of(doc.get("stages", []), "rank")
    crank = by_id.get("auto.rank")
    if (crank and crank["status"] == "PROVED" and p5
            and not (p5["r1"] == p5["r2"])):
        errs.append("auto.rank PROVED but ellrank r1 != r2")
    return errs


# ------------------------------------------------------------------- build

def digest_body(doc: Dict[str, Any]) -> str:
    """Canonical sha256 over the receipt without generatedAt/digest and without
    per-stage elapsedSec, so re-running the same curve reproduces the same
    digest (drift detection); timing stays in the record as evidence."""
    body = {k: v for k, v in doc.items() if k not in ("digest", "generatedAt")}
    stages = [
        {k: v for k, v in st.items() if k != "elapsedSec"}
        for st in body.get("stages", [])
    ]
    body["stages"] = stages
    return hashlib.sha256(
        json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def _equation(model: List[int], short: bool) -> str:
    if short:
        a, b = model[3], model[4]
        return f"y^2 = x^3 + ({a})x + ({b})"
    a1, a2, a3, a4, a6 = model
    return (f"y^2 + ({a1})xy + ({a3})y = x^3 + ({a2})x^2 + ({a4})x + ({a6})")


def build_doc(gp: str, model: List[int], curve_meta: Dict[str, Any],
              out_name: str) -> Dict[str, Any]:
    gp_ver = gp_version(gp)
    # R1 pre-check (short form): singular iff 4A^3 + 27B^2 == 0, checked in
    # exact integer arithmetic before any gp curve stage runs.
    pre_singular = False
    pre_detail = ""
    if curve_meta["shortWeierstrass"]:
        a, b = model[3], model[4]
        val = 4 * a**3 + 27 * b**2
        if val == 0:
            pre_singular = True
            pre_detail = (f"4A^3 + 27B^2 = {val} for y^2 = x^3 + ({a})x + ({b}) "
                          "(repeated-root cubic -- nodal or cuspidal; not an "
                          "elliptic curve)")
    if pre_singular:
        run: Dict[str, Any] = {"stages": [], "singular": True,
                               "preCheck": pre_detail}
        obligations = []
    else:
        run = run_pipeline(gp, model)
        if run.get("singular"):
            obligations = []
        else:
            obligations = build_obligations(run, gp_ver)
    desc = _equation(model, curve_meta["shortWeierstrass"])
    refusals = build_refusals(run, desc)
    doc: Dict[str, Any] = {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "curve": {
            "model": model,
            "equation": desc,
            "shortWeierstrass": curve_meta["shortWeierstrass"],
            "inputSource": curve_meta["source"],
            "outFileName": out_name,
        },
        "environment": {
            "gpBinary": gp,
            "gpVersion": gp_ver,
            "parisizemax": PARISIZEMAX,
            "realprecision": REALPRECISION,
            "timeoutPerGpCallSec": GP_TIMEOUT_SEC,
            "python": sys.version.split()[0],
            "machine": "shared 8.6 GB, 9 agents; gp calls sequential, one at a "
                       "time; stack pinned to 1 GB per call",
            "scriptSha256": hashlib.sha256(
                Path(__file__).read_bytes()).hexdigest(),
        },
        "stages": run["stages"],
        "obligations": obligations,
        "refusals": refusals,
        "exitCodePolicy": {"0": "receipt built, validation clean",
                           "1": "validation errors",
                           "2": "refused: singular input (or argparse usage "
                                "error)",
                           "3": "gp binary missing"},
        "note": "BSD-model auto pipeline receipt. Machine-bounded cells are "
                "bound to this curve, this PARI/GP version and this script; "
                "they never lift a general cell. BSD remains OPEN. No #Sha "
                "claim. Floating-point L-values are NUMERICAL, never PROVED.",
    }
    doc["validation"] = validate(doc)
    doc["digest"] = digest_body(doc)
    return doc


def _summary(doc: Dict[str, Any]) -> Dict[str, Any]:
    by_id = {c["id"]: c for c in doc.get("obligations", [])}
    p = {}
    for st in doc.get("stages", []):
        if st.get("parsed"):
            p.update({st["name"]: st["parsed"]})
    counts: Dict[str, int] = {}
    for c in doc.get("obligations", []):
        counts[c["status"]] = counts.get(c["status"], 0) + 1
    lval = (p.get("analytic", {}) or {}).get("lDerivRaw") or ""
    return {
        "schemaVersion": doc["schemaVersion"],
        "curve": doc["curve"]["equation"],
        "conductor": (p.get("globalred", {}) or {}).get("conductor"),
        "torsion": (p.get("torsion", {}) or {}).get("torsionOrder"),
        "rank": by_id.get("auto.rank", {}).get("claim"),
        "rootNumber": (p.get("rootno", {}) or {}).get("rootNumber"),
        "analyticRank": (p.get("analytic", {}) or {}).get("analyticRank"),
        "lValueHead": lval[:32],
        "threeIsogeny": (p.get("isogeny3", {}) or {}).get("threeIsogenyPresent"),
        "statusCounts": counts,
        "refusalsFired": [r["rule"] for r in doc.get("refusals", [])
                          if r.get("fired")],
        "validation": doc.get("validation"),
        "digest": doc["digest"][:16],
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("a", nargs="?", type=int,
                    help="short Weierstrass A of y^2 = x^3 + Ax + B")
    ap.add_argument("b", nargs="?", type=int,
                    help="short Weierstrass B of y^2 = x^3 + Ax + B")
    ap.add_argument("--model",
                    help="general Weierstrass a1,a2,a3,a4,a6 (for curves with "
                         "no integral short form, e.g. 11a1)")
    ap.add_argument("--write", action="store_true",
                    help="write the JSON obligation record under "
                         "research_notes/bsd_10_agents/")
    args = ap.parse_args(argv)

    if args.model:
        if args.a is not None or args.b is not None:
            ap.error("give either <a> <b> (short Weierstrass) or --model, not both")
        try:
            model = [int(x) for x in args.model.split(",")]
        except ValueError:
            ap.error("--model needs five comma-separated integers")
        if len(model) != 5:
            ap.error("--model needs exactly five integers a1,a2,a3,a4,a6")
        curve_meta = {"shortWeierstrass": False,
                      "source": "--model flag (general Weierstrass; the "
                                "positional form is short-Weierstrass-only)"}
        out_name = "09_auto_model_" + "_".join(str(c) for c in model) + ".json"
    else:
        if args.a is None or args.b is None:
            ap.error("<a> <b> required (short Weierstrass), or use --model")
        model = [0, 0, 0, args.a, args.b]
        curve_meta = {"shortWeierstrass": True, "a": args.a, "b": args.b,
                      "source": "positional <a> <b> (short Weierstrass)"}
        out_name = f"09_auto_{args.a}_{args.b}.json"

    gp = gp_binary()
    if gp is None:
        print("bsd_auto: no gp binary found (expected /opt/homebrew/bin/gp)",
              file=sys.stderr)
        return 3

    doc = build_doc(gp, model, curve_meta, out_name)

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out_path = OUT_DIR / out_name
        out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                            "utf-8")
        summ = _summary(doc)
        summ["outPath"] = str(out_path)
        print(json.dumps(summ, ensure_ascii=False, indent=1))
    else:
        print(json.dumps(doc, ensure_ascii=False, indent=1))

    if doc.get("refusals") and doc["refusals"][0]["fired"]:
        return 2
    return 0 if not doc["validation"] else 1


if __name__ == "__main__":
    sys.exit(main())
