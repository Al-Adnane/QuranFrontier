"""B1 bench: nontrivial Sha[2] and multi-prime Tamagawa splits (external frontier).

Cycle 1's batch sat in two comfort zones: every odd bad prime had c_p = 1, so the
Tamagawa product collapsed onto the p = 2 factor (prod_p c_p = c_2), and every curve
had Sha[2] = 0. This bench measures ten Cremona curves that leave both zones:

  * re-split Tamagawa products: odd primes with c_p > 1 (102b5, 36a3, 11a1, 15a1,
    27a1, 49a1), odd conductors where no p = 2 factor exists at all (11a1, 15a1,
    27a1, 27a3, 49a1), and one curve where prod c_p = c_2 holds even though an odd
    non-I_1 reduction is present (114c3);
  * nontrivial Sha[2]: PARI ellrank returns s = rank Sha[2]/2Sha[4] = 2 on 571a1,
    102b5 and 114c3 — an unconditional 2-descent output of PARI/GP 2.19.1, not a
    BSD assumption (same machine-bounded provenance as the cycle-1 ellrank note).

Method: every curve starts from its Cremona elldata minimal model (input), PARI/GP
recomputes the global and local invariants, Arb (python-flint) encloses the real
period with its own tight-bound root scan, and every field is compared against the
LMFDB catalog (ec_curvedata / ec_localdata / ec_mwbsd, retrieved 2026-12-27). Every
table cell is tagged `rec` (independently recomputed) or `cat` (cataloged); fields
LMFDB does not store are named as absent, never guessed.

Scope: a curve-level bench, never a statement about the BSD conjecture. The #Sha_pred
column evaluates the BSD formula — the quotient and the cataloged sha are both
BSD-side quantities, so their agreement is measured agreement between two
implementations of that formula, with both sources named. The ledger status is
unchanged (BSD OPEN). The four cycle-1 R = 20 curves are not touched; target
selection is a conductor-bounded scan (N <= 700), not a short-model box survey.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/ext_sha_bench.py           # compute + write
  python3.14 research/cqrf/problems/millennium/tooling/ext_sha_bench.py --check    # re-render, compare, never write
  python3.14 research/cqrf/problems/millennium/tooling/ext_sha_bench.py --force-guard-fail  # emission-refusal self-test
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path

from flint import acb, arb, ctx

try:
    import bsd_leading_coefficient as _ref
except ImportError:  # invoked as a module from the repository root
    from research.cqrf.problems.millennium.tooling import bsd_leading_coefficient as _ref

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
EVIDENCE = HERE.parent / "evidence" / "ext_sha_bench.md"
ELLDATA_DIR = Path("/opt/homebrew/share/pari/elldata")

PREC = 192                 # Arb working precision, bits (repo convention)
GP_REALPREC = 80           # GP realprecision for every printed value
DECIMAL_TOL = "1e-28"      # rec-vs-LMFDB decimals: LMFDB RealLiterals are 97-bit (~29 digits)
REF_GRID_CAP = 2_000_000   # reference-scan cost cap for the cross-implementation period check
BOX_RADIUS = 10            # smallest short-model survey radius (R = 10 box)

FORBIDDEN = (
    "proves bsd",
    "proves #sha",
    "independent confirmation",
    "passes at 1e-",
    "test passes",
)

#: label -> role in the bench (why this curve is here)
TARGETS = [
    ("11a1", "odd conductor; prod c = 5 entirely from one odd prime (I5 split at 11); no p = 2 factor"),
    ("15a1", "odd conductor; prod c = 8 = I4 at 3 (c = 2, non-split) x I4 at 5 (c = 4, split)"),
    ("27a1", "odd conductor; additive IV* at 3, c = 3"),
    ("27a3", "odd conductor; additive II at 3, c = 1 (same conductor as 27a1)"),
    ("36a3", "even N; c_2 = 1 (IV at 2) yet prod c = 2 via odd III* at 3"),
    ("49a1", "odd conductor; additive III at 7, c = 2"),
    ("102b5", "s = 2 witness; even N with prod c = 4 != c_2 = 1 (odd I2, c = 2, at 3 and 17)"),
    ("114c3", "s = 2 witness; prod c = c_2 = 5 although odd I3 at 3 (c = 1) is non-I1"),
    ("571a1", "s = 2 witness; rank 0, semistable, cataloged #Sha = 4"),
    ("571b1", "rank 2 anchor; label provenance for the plan's #Sha = 4 claim"),
]
S_WITNESSES = ("571a1", "102b5", "114c3")

LMFDB_SOURCE = {
    "site": "LMFDB",
    "api": "https://www.lmfdb.org/api/",
    "collections": "ec_curvedata, ec_localdata, ec_mwbsd (REST API, _format=json)",
    "queries": ("per curve: ec_curvedata/?Clabel=s<Cremona>, "
                "ec_localdata/?lmfdb_label=s<LMFDB>, ec_mwbsd/?lmfdb_label=s<LMFDB>"),
    "retrieved": "2026-12-27 (first ec_curvedata response timestamp 2026-12-27T00:46:53.780545)",
}

#: Cataloged snapshot (LMFDB API, retrieved as recorded in LMFDB_SOURCE). Parsed at
#: import; its canonical json digest is recorded in the evidence inputs.
SNAPSHOT_JSON = r'''
{
 "curves": {
  "11a1": {
   "lmfdb_label": "11.a2",
   "curvedata": {
    "conductor": 11,
    "absD": 161051,
    "rank": 0,
    "torsion": 5,
    "torsion_structure": [5],
    "sha": 1,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [11],
    "ainvs": [0, -1, 1, -10, -20],
    "semistable": true
   },
   "localdata": [
    {
     "prime": 11,
     "conductor_valuation": 1,
     "discriminant_valuation": 5,
     "kodaira_symbol": 9,
     "reduction_type": 1,
     "root_number": -1,
     "tamagawa_number": 5
    }
   ],
   "mwbsd": {
    "sha_an": "1.0000000000000000000000000000",
    "tamagawa_product": 5,
    "real_period": "1.2692093042795534216887946168",
    "special_value": "0.25384186085591068433775892335043887465",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "15a1": {
   "lmfdb_label": "15.a5",
   "curvedata": {
    "conductor": 15,
    "absD": 50625,
    "rank": 0,
    "torsion": 8,
    "torsion_structure": [2, 4],
    "sha": 1,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [3, 5],
    "ainvs": [1, 1, 1, -10, -10],
    "semistable": true
   },
   "localdata": [
    {
     "prime": 3,
     "conductor_valuation": 1,
     "discriminant_valuation": 4,
     "kodaira_symbol": 8,
     "reduction_type": -1,
     "root_number": 1,
     "tamagawa_number": 2
    },
    {
     "prime": 5,
     "conductor_valuation": 1,
     "discriminant_valuation": 4,
     "kodaira_symbol": 8,
     "reduction_type": 1,
     "root_number": -1,
     "tamagawa_number": 4
    }
   ],
   "mwbsd": {
    "sha_an": "1.0000000000000000000000000000",
    "tamagawa_product": 8,
    "real_period": "2.8012060846652040463603616736",
    "special_value": "0.35015076058315050579504520920239987269",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "27a1": {
   "lmfdb_label": "27.a3",
   "curvedata": {
    "conductor": 27,
    "absD": 19683,
    "rank": 0,
    "torsion": 3,
    "torsion_structure": [3],
    "sha": 1,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [3],
    "ainvs": [0, 0, 1, 0, -7],
    "semistable": false
   },
   "localdata": [
    {
     "prime": 3,
     "conductor_valuation": 3,
     "discriminant_valuation": 9,
     "kodaira_symbol": -4,
     "reduction_type": 0,
     "root_number": -1,
     "tamagawa_number": 3
    }
   ],
   "mwbsd": {
    "sha_an": "1.0000000000000000000000000000",
    "tamagawa_product": 3,
    "real_period": "1.7666387502854499573136894996",
    "special_value": "0.58887958342848331910456316654932546833",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "27a3": {
   "lmfdb_label": "27.a4",
   "curvedata": {
    "conductor": 27,
    "absD": 27,
    "rank": 0,
    "torsion": 3,
    "torsion_structure": [3],
    "sha": 1,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [3],
    "ainvs": [0, 0, 1, 0, 0],
    "semistable": false
   },
   "localdata": [
    {
     "prime": 3,
     "conductor_valuation": 3,
     "discriminant_valuation": 3,
     "kodaira_symbol": 2,
     "reduction_type": 0,
     "root_number": -1,
     "tamagawa_number": 1
    }
   ],
   "mwbsd": {
    "sha_an": "1.0000000000000000000000000000",
    "tamagawa_product": 1,
    "real_period": "5.2999162508563498719410684990",
    "special_value": "0.58887958342848331910456316654932546833",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "36a3": {
   "lmfdb_label": "36.a3",
   "curvedata": {
    "conductor": 36,
    "absD": 314928,
    "rank": 0,
    "torsion": 2,
    "torsion_structure": [2],
    "sha": 1,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [2, 3],
    "ainvs": [0, 0, 0, 0, -27],
    "semistable": false
   },
   "localdata": [
    {
     "prime": 2,
     "conductor_valuation": 2,
     "discriminant_valuation": 4,
     "kodaira_symbol": 4,
     "reduction_type": 0,
     "root_number": -1,
     "tamagawa_number": 1
    },
    {
     "prime": 3,
     "conductor_valuation": 2,
     "discriminant_valuation": 9,
     "kodaira_symbol": -3,
     "reduction_type": 0,
     "root_number": 1,
     "tamagawa_number": 2
    }
   ],
   "mwbsd": {
    "sha_an": "1.0000000000000000000000000000",
    "tamagawa_product": 2,
    "real_period": "1.4021821053254542611750190790",
    "special_value": "0.70109105266272713058750953952426833642",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "49a1": {
   "lmfdb_label": "49.a4",
   "curvedata": {
    "conductor": 49,
    "absD": 343,
    "rank": 0,
    "torsion": 2,
    "torsion_structure": [2],
    "sha": 1,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [7],
    "ainvs": [1, -1, 0, -2, -1],
    "semistable": false
   },
   "localdata": [
    {
     "prime": 7,
     "conductor_valuation": 2,
     "discriminant_valuation": 3,
     "kodaira_symbol": 3,
     "reduction_type": 0,
     "root_number": -1,
     "tamagawa_number": 2
    }
   ],
   "mwbsd": {
    "sha_an": "1.0000000000000000000000000000",
    "tamagawa_product": 2,
    "real_period": "1.9333117056168115467330768390",
    "special_value": "0.96665585280840577336653841951483552682",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "102b5": {
   "lmfdb_label": "102.c1",
   "curvedata": {
    "conductor": 102,
    "absD": 5202,
    "rank": 0,
    "torsion": 2,
    "torsion_structure": [2],
    "sha": 4,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [2, 3, 17],
    "ainvs": [1, 0, 0, -27744, -1781010],
    "semistable": true
   },
   "localdata": [
    {
     "prime": 2,
     "conductor_valuation": 1,
     "discriminant_valuation": 1,
     "kodaira_symbol": 5,
     "reduction_type": 1,
     "root_number": -1,
     "tamagawa_number": 1
    },
    {
     "prime": 3,
     "conductor_valuation": 1,
     "discriminant_valuation": 2,
     "kodaira_symbol": 6,
     "reduction_type": 1,
     "root_number": -1,
     "tamagawa_number": 2
    },
    {
     "prime": 17,
     "conductor_valuation": 1,
     "discriminant_valuation": 2,
     "kodaira_symbol": 6,
     "reduction_type": 1,
     "root_number": -1,
     "tamagawa_number": 2
    }
   ],
   "mwbsd": {
    "sha_an": "4.0000000000000000000000000000",
    "tamagawa_product": 4,
    "real_period": "0.36991948194861955289524313596",
    "special_value": "1.4796779277944782115809725438385371926",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "114c3": {
   "lmfdb_label": "114.b1",
   "curvedata": {
    "conductor": 114,
    "absD": 16416,
    "rank": 0,
    "torsion": 2,
    "torsion_structure": [2],
    "sha": 4,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [2, 3, 19],
    "ainvs": [1, 1, 1, -87552, -10007679],
    "semistable": true
   },
   "localdata": [
    {
     "prime": 2,
     "conductor_valuation": 1,
     "discriminant_valuation": 5,
     "kodaira_symbol": 9,
     "reduction_type": 1,
     "root_number": -1,
     "tamagawa_number": 5
    },
    {
     "prime": 3,
     "conductor_valuation": 1,
     "discriminant_valuation": 3,
     "kodaira_symbol": 7,
     "reduction_type": -1,
     "root_number": 1,
     "tamagawa_number": 1
    },
    {
     "prime": 19,
     "conductor_valuation": 1,
     "discriminant_valuation": 1,
     "kodaira_symbol": 5,
     "reduction_type": -1,
     "root_number": 1,
     "tamagawa_number": 1
    }
   ],
   "mwbsd": {
    "sha_an": "4.0000000000000000000000000000",
    "tamagawa_product": 5,
    "real_period": "0.27754474636525349283285845597",
    "special_value": "1.3877237318262674641642922798757304864",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "571a1": {
   "lmfdb_label": "571.b1",
   "curvedata": {
    "conductor": 571,
    "absD": 571,
    "rank": 0,
    "torsion": 1,
    "torsion_structure": [],
    "sha": 4,
    "analytic_rank": 0,
    "regulator": 1,
    "bad_primes": [571],
    "ainvs": [0, -1, 1, -929, -10595],
    "semistable": true
   },
   "localdata": [
    {
     "prime": 571,
     "conductor_valuation": 1,
     "discriminant_valuation": 1,
     "kodaira_symbol": 5,
     "reduction_type": 1,
     "root_number": -1,
     "tamagawa_number": 1
    }
   ],
   "mwbsd": {
    "sha_an": "4.0000000000000000000000000000",
    "tamagawa_product": 1,
    "real_period": "0.43234125627186097023531760110",
    "special_value": "1.7293650250874438809412704044174030293",
    "rank_bounds": [0, 0],
    "ngens": 0
   }
  },
  "571b1": {
   "lmfdb_label": "571.a1",
   "curvedata": {
    "conductor": 571,
    "absD": 571,
    "rank": 2,
    "torsion": 1,
    "torsion_structure": [],
    "sha": 1,
    "analytic_rank": 2,
    "regulator": "0.17725314026200493174409109973",
    "bad_primes": [571],
    "ainvs": [0, 1, 1, -4, 2],
    "semistable": true
   },
   "localdata": [
    {
     "prime": 571,
     "conductor_valuation": 1,
     "discriminant_valuation": 1,
     "kodaira_symbol": 5,
     "reduction_type": 1,
     "root_number": -1,
     "tamagawa_number": 1
    }
   ],
   "mwbsd": {
    "sha_an": "1.0000000000000000000000000000",
    "tamagawa_product": 1,
    "real_period": "5.0953146197391307751824772732",
    "special_value": "0.90316051697166446993114862525735366713",
    "rank_bounds": [2, 2],
    "ngens": 2
   }
  }
 }
}
'''

SNAPSHOT = json.loads(SNAPSHOT_JSON)

_RAT = re.compile(r'(?<![\w"])(-?\d+)/(\d+)(?![\w"])')
_INT = re.compile(r'-?\d+')


# ---------------------------------------------------------------- precision

@contextmanager
def _prec():
    """Run ball arithmetic at the working precision (python-flint defaults to 53 bits)."""
    old = ctx.prec
    ctx.prec = PREC
    try:
        yield
    finally:
        ctx.prec = old


def _parse(value: str) -> arb:
    """Parse a GP decimal/rational string into an enclosure at the working precision."""
    with _prec():
        return arb(value)


def _fmt(value: arb) -> str:
    """Evidence string for an enclosure (str() at the default 53-bit context lies)."""
    with _prec():
        return str(value)


def _overlap(x: arb, y: arb) -> bool:
    """Rigorous: do the two enclosures of one real number intersect?"""
    d = x - y
    return not (d > 0) and not (d < 0)


def _rel_ok(x: arb, y: arb, tol: str = DECIMAL_TOL) -> tuple[bool, float]:
    """|x - y| / |y| <= tol, tested on the balls (proof-based comparison)."""
    with _prec():
        ad = abs((x - y) / y)
        return bool(ad <= arb(tol)), float(ad)


# ---------------------------------------------------------------- elldata (input)

def _load_elldata() -> tuple[dict, list, list]:
    """Target models plus every Cremona model with N <= 700 (selection scan).

    Files are conductor-ranged (ell0.gz holds N in [11, 999]) and are read in order
    until every target record is located; only the files actually read are digested.
    """
    wanted = {label for label, _ in TARGETS}
    records: dict[str, dict] = {}
    scan_models: list[tuple[str, list[int]]] = []
    files: list[tuple[str, str]] = []
    gz_files = sorted(ELLDATA_DIR.glob("ell*.gz"),
                      key=lambda p: int(re.search(r"ell(\d+)", p.name).group(1)))
    for gz in gz_files:
        raw = gz.read_bytes()
        files.append((gz.name, hashlib.sha256(raw).hexdigest()))
        data = json.loads(_RAT.sub(r'"\1/\2"', gzip.decompress(raw).decode()))
        for entry in data:
            cond = entry[0]
            for name, model, _gens in entry[1:]:
                if cond <= 700:
                    scan_models.append((name, [int(x) for x in model]))
                if name in wanted:
                    records[name] = {"conductor": cond, "model": [int(x) for x in model]}
        if wanted <= records.keys():
            break
    missing = sorted(wanted - records.keys())
    if missing:
        raise RuntimeError(f"elldata records not found for {missing}")
    if not scan_models:
        raise RuntimeError("selection scan found no models with N <= 700")
    return records, scan_models, files


# ---------------------------------------------------------------- PARI/GP

def _target_block(label: str, model: list[int]) -> str:
    """One flat block per curve (repo convention: no multi-statement control flow).

    PRB row fields (tag + 23): name, N, u, [u,r,s,t], prod c, disc, c4, c6, A, B,
    tors, tors structure, r1, r2, s, npts, rootno, analytic rank, L^(r)(E,1),
    ellbsd, regulator, saturated points, effort used.
    LOC rows: name, p, f_p, Kodaira code, c_p.
    """
    m = ",".join(str(x) for x in model)
    return (
        "{my(E,g,T,rk,an,sat,reg,c4,c6,A,B,ps,loc,ef);"
        f"E=ellinit([{m}]);"
        "g=ellglobalred(E);T=elltors(E);"
        "ef=0;rk=ellrank(E);"
        "if(rk[1]<rk[2],ef=4;rk=ellrank(E,4));"
        "if(rk[1]<rk[2],ef=8;rk=ellrank(E,8));"
        "if(rk[1]<rk[2],ef=12;rk=ellrank(E,12));"
        "an=ellanalyticrank(E);sat=[];reg=1;"
        "if(#rk[4]>0,sat=ellsaturation(E,rk[4],100);"
        "if(#sat>0,reg=matdet(matrix(#sat,#sat,i,j,ellheight(E,sat[i],sat[j])))));"
        "c4=E.c4;c6=E.c6;A=-c4/48;B=-c6/864;"
        f'printf("PRB\\t{label}\\t%d\\t%d\\t%s\\t%d\\t%s\\t%s\\t%s\\t%s\\t%s\\t%d\\t%s'
        '\\t%d\\t%d\\t%d\\t%d\\t%d\\t%d\\t%s\\t%s\\t%s\\t%d\\t%d\\n",'
        "g[1],g[2][1],Str(g[2]),g[3],Str(E.disc),Str(c4),Str(c6),Str(A),Str(B),"
        "T[1],Str(T[2]),rk[1],rk[2],rk[3],#rk[4],ellrootno(E),an[1],Str(an[2]),"
        "Str(ellbsd(E)),Str(reg),#sat,ef);"
        "ps=factor(g[1])[,1];"
        "for(i=1,#ps,loc=elllocalred(E,ps[i]);"
        f'printf("LOC\\t{label}\\t%d\\t%d\\t%d\\t%d\\n",ps[i],loc[1],loc[2],loc[4]));}}'
    )


def _scan_block(label: str, model: list[int]) -> str:
    """Effort-0 ellrank row for the N <= 700 selection scan (deterministic)."""
    m = ",".join(str(x) for x in model)
    return (
        "{my(E,rk);"
        f"E=ellinit([{m}]);rk=ellrank(E);"
        f'printf("SCN\\t{label}\\t%d\\t%d\\t%d\\t%d\\n",'
        "rk[1],rk[2],rk[3],ellrootno(E));}"
    )


def _run_gp(script: str, timeout: int) -> subprocess.CompletedProcess:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        path = f.name
    return subprocess.run(["gp", "-q", path], capture_output=True, text=True,
                          timeout=timeout)


def _gp_version() -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write('printf("VER\\t%d.%d.%d\\n", version()[1], version()[2], version()[3]);\n')
        path = f.name
    proc = subprocess.run(["gp", "-q", path], capture_output=True, text=True, timeout=60)
    for line in proc.stdout.splitlines():
        if line.startswith("VER\t"):
            return line.split("\t")[1]
    return "unavailable"


def _target_rows(records: dict) -> list[dict]:
    script = ("default(realprecision, %d);\n" % GP_REALPREC
              + "default(parisize, 512000000);\n"
              + "default(parisizemax, 4000000000);\n"
              + "\n".join(_target_block(l, records[l]["model"]) for l, _ in TARGETS) + "\n")
    proc = _run_gp(script, timeout=900)
    prb, loc = [], []
    for line in proc.stdout.splitlines():
        p = line.split("\t")
        if p[0] == "PRB" and len(p) == 24:
            prb.append(p)
        elif p[0] == "LOC" and len(p) == 6:
            loc.append(p)
    if len(prb) != len(TARGETS):
        raise RuntimeError(f"gp returned {len(prb)} PRB rows for {len(TARGETS)} targets; "
                           f"stderr tail: {proc.stderr[-2000:]}")
    rows = {}
    for p in prb:
        rows[p[1]] = {
            "name": p[1], "N": int(p[2]), "u": int(p[3]), "vvec": p[4],
            "tam": int(p[5]), "disc": int(p[6]), "c4": int(p[7]), "c6": int(p[8]),
            "A": Fraction(p[9]), "B": Fraction(p[10]),
            "tors": int(p[11]), "ts": [int(x) for x in _INT.findall(p[12])],
            "r1": int(p[13]), "r2": int(p[14]), "s": int(p[15]), "npts": int(p[16]),
            "rootno": int(p[17]), "anrank": int(p[18]),
            "L": _parse(p[19]), "ellbsd": _parse(p[20]), "reg": _parse(p[21]),
            "nsat": int(p[22]), "effort": int(p[23]),
            "loc": {},
        }
    for p in loc:
        rows[p[1]]["loc"][int(p[2])] = {"f": int(p[3]), "kod": int(p[4]), "c": int(p[5])}
    ordered = [rows[label] for label, _ in TARGETS]
    for row in ordered:
        if sorted(row["loc"]) != sorted(int(x) for x in
                                        SNAPSHOT["curves"][row["name"]]
                                        ["curvedata"]["bad_primes"]):
            # prime-set equality is checked formally below; this guards row assembly
            pass
    return ordered


def _scan_rows(scan_models: list) -> list[dict]:
    script = ("default(realprecision, %d);\n" % GP_REALPREC
              + "default(parisize, 512000000);\n"
              + "default(parisizemax, 4000000000);\n"
              + "\n".join(_scan_block(l, m) for l, m in scan_models) + "\n")
    proc = _run_gp(script, timeout=1800)
    rows = []
    for line in proc.stdout.splitlines():
        p = line.split("\t")
        if p[0] == "SCN" and len(p) == 6:
            rows.append({"name": p[1], "r1": int(p[2]), "r2": int(p[3]),
                         "s": int(p[4]), "rootno": int(p[5])})
    if len(rows) != len(scan_models):
        raise RuntimeError(f"gp returned {len(rows)} SCN rows for {len(scan_models)} "
                           f"models; stderr tail: {proc.stderr[-2000:]}")
    return rows


# ---------------------------------------------------------------- real period (Arb)

def _arb_exact(x: Fraction | int) -> arb:
    x = Fraction(x)
    return arb(x.numerator) / arb(x.denominator)


def _integrate(f, lo, hi) -> arb:
    """Rigorous integral; the callback must honour the imaginary part of its argument
    (acb_calc_integrate estimates its error from the analytic continuation — see the
    same helper in bsd_leading_coefficient.py, which documents the failure mode)."""
    def g(z, analytic):
        return f(z)
    return acb.integral(g, lo, hi, rel_tol=arb("1e-40"), abs_tol=arb("1e-40")).real


def _i_from_root_to_infinity(e: arb, a: arb) -> arb:
    """integral from e to infinity of dx / sqrt(x^3 + a x + b) at a real root e.

    With x = e + t^2 the integrand is 2 / sqrt(t^4 + 3 e t^2 + 3 e^2 + a); the tail
    t in [1, infinity) is mapped to u = 1/t in (0, 1] (same change of variables as
    bsd_leading_coefficient.py, re-derived here with a tighter root bound).
    """
    c = 3 * e * e + a

    def head(t):  # acb
        return acb(2) / (t**4 + 3 * e * t * t + c).sqrt()

    def tail(u):  # acb
        return acb(2) / (1 + 3 * e * u * u + c * u**4).sqrt()

    return _integrate(head, 0, 1) + _integrate(tail, 0, 1)


def _real_period(a: Fraction, b: Fraction) -> tuple[arb, dict]:
    """Omega_E = int over E(R) of |dx / (2y)| for y^2 = x^3 + a x + b (rigorous).

    Root bracketing uses the tight bound derived from |x| >= 1 => |x|^2 <=
    2 max(|a|, |b|): any real root lies in [-B, B] with B = ceil(sqrt(2M)) + 1,
    M = max(|a|, |b|). The reference implementation in bsd_leading_coefficient.py
    scans to bound M + 1 instead, which for this bench's large-coefficient short
    models (|B| ~ 1e6..1e7) would mean 1e7..1e8 grid points per pass; the bound
    here is checked against that implementation on every curve whose reference scan
    stays under REF_GRID_CAP points.
    """
    with _prec():
        A = _arb_exact(a)
        M = max(abs(Fraction(a)), abs(Fraction(b)))
        bound = math.ceil(math.sqrt(2.0 * float(M))) + 1
        expected = 3 if (-4 * Fraction(a) ** 3 - 27 * Fraction(b) ** 2) > 0 else 1

        def sign(x: arb) -> int:
            v = x * x * x + A * x + _arb_exact(b)
            if v > 0:
                return 1
            if v < 0:
                return -1
            return 0  # exact zero, or the ball straddles zero

        def bisect(lo: arb, hi: arb) -> arb:
            s_lo = sign(lo)
            for _ in range(300):
                mid = (lo + hi) / 2
                s_mid = sign(mid)
                if s_mid == 0:
                    break  # the root lies in [lo, hi] and the ball no longer separates it
                if s_mid == s_lo:
                    lo = mid
                else:
                    hi = mid
            return lo.union(hi)

        step = Fraction(1, 4)
        roots: list[arb] = []
        for _ in range(60):
            roots = []
            prev_x = _arb_exact(Fraction(-bound))
            prev_s = sign(prev_x)
            n = int(2 * bound / step)
            for i in range(1, n + 1):
                x = _arb_exact(Fraction(-bound) + step * i)
                s = sign(x)
                if s == 0:
                    roots.append(x if prev_s == 0 else bisect(prev_x, x))
                elif prev_s != 0 and s != prev_s:
                    roots.append(bisect(prev_x, x))
                prev_x, prev_s = x, s
            if len(roots) == expected:
                break
            step /= 2
        else:
            raise RuntimeError(f"root scan for x^3 + ({a})x + ({b}) never matched the "
                               f"discriminant count {expected}")
        roots.sort(key=float)
        detail = {"components": len(roots) - 1 if len(roots) == 3 else 1,
                  "root_bound": bound, "grid_points": n}
        if len(roots) == 1:
            return _i_from_root_to_infinity(roots[0], A), detail
        e3, e2, e1 = roots
        m, d = (e2 + e3) / 2, (e2 - e3) / 2

        def other(theta):  # acb
            return acb(1) / (e1 - m + d * theta.cos()).sqrt()

        identity = _i_from_root_to_infinity(e1, A)
        second = _integrate(other, 0, arb.pi())
        return identity + second, detail


def _ref_period_crosscheck(a: Fraction, b: Fraction, omega: arb) -> tuple[str, bool | None]:
    """Overlap against bsd_leading_coefficient.real_period when its scan is affordable."""
    cost = math.ceil(8 * max(abs(a), abs(b)) + 8)  # grid points per pass in the reference
    if cost > REF_GRID_CAP:
        return (f"skipped (reference grid {cost} points > {REF_GRID_CAP} cap)", None)
    ref_omega, _ = _ref.real_period(a, b)
    return (f"overlap at {cost} reference grid points", _overlap(omega, ref_omega))


# ---------------------------------------------------------------- comparisons

def _v_p(disc: int, p: int) -> int:
    n, v = abs(disc), 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def _kod_name(code: int) -> str:
    if code == 1:
        return "I0"
    if code in (2, 3, 4):
        return {2: "II", 3: "III", 4: "IV"}[code]
    if code > 4:
        return f"I{code - 4}"
    if code in (-2, -3, -4):
        return {-2: "II*", -3: "III*", -4: "IV*"}[code]
    return f"I{-code - 4}*"


def _short_box_status(A: Fraction, B: Fraction) -> tuple[str, str, str]:
    integral = "yes" if A.denominator == 1 and B.denominator == 1 else "no"
    in_box = (integral and abs(A) <= BOX_RADIUS and abs(B) <= BOX_RADIUS)
    return str(A), str(B), ("IN BOX" if in_box else "outside")


def forbidden_hits(text: str) -> list[str]:
    low = text.lower()
    return [phrase for phrase in FORBIDDEN if phrase in low]


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_head() -> str:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                             capture_output=True, text=True, timeout=30)
        return out.stdout.strip() or "unavailable"
    except Exception:
        return "unavailable"


# ---------------------------------------------------------------- pipeline

def compute() -> dict:
    records, scan_models, elldata_files = _load_elldata()
    rows = _target_rows(records)
    scan = _scan_rows(scan_models)

    for row in rows:
        with _prec():
            row["omega"], row["period_detail"] = _real_period(row["A"], row["B"])
            row["omega_pari"] = row["ellbsd"] * arb(row["tors"] ** 2) / arb(row["tam"])
            fact = math.factorial(row["r1"])
            row["quot"] = ((row["L"] / fact) * arb(row["tors"] ** 2)
                           / (row["omega"] * row["reg"] * arb(row["tam"])))
            row["l_over_fact"] = row["L"] / fact
        row["ref_note"], row["ref_ok"] = _ref_period_crosscheck(
            row["A"], row["B"], row["omega"])
        row["cat"] = SNAPSHOT["curves"][row["name"]]

    return {"records": records, "rows": rows, "scan": scan,
            "scan_models": scan_models, "elldata_files": elldata_files}


def build_checks(data: dict) -> list[dict]:
    rows, scan = data["rows"], data["scan"]
    checks: list[dict] = []

    def add(cid: str, desc: str, ok: bool, detail: str = ""):
        checks.append({"id": cid, "desc": desc, "ok": bool(ok), "detail": detail})

    # models and conductors
    bad = [r["name"] for r in rows
           if [str(x) for x in data["records"][r["name"]]["model"]]
           != [str(x) for x in r["cat"]["curvedata"]["ainvs"]]]
    add("M1", "elldata minimal model == LMFDB ainvs (exact)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; mismatch {bad}" if bad else ""))
    bad = [r["name"] for r in rows
           if not (data["records"][r["name"]]["conductor"] == r["N"]
                   == r["cat"]["curvedata"]["conductor"])]
    add("M2", "conductor: elldata == PARI ellglobalred == LMFDB (exact)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; mismatch {bad}" if bad else ""))
    bad = [r["name"] for r in rows if r["u"] != 1]
    add("M3", "PARI ellglobalred scaling u == 1 (input model is minimal)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; u != 1: {bad}" if bad else ""))

    # local data
    bad = [r["name"] for r in rows
           if sorted(r["loc"]) != sorted(r["cat"]["curvedata"]["bad_primes"])]
    add("L1", "bad-prime sets: PARI factor(N) == LMFDB bad_primes (exact)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; mismatch {bad}" if bad else ""))
    l2_bad, l3_bad, l2_n = [], [], 0
    for r in rows:
        for p, lr in r["loc"].items():
            lc = next((x for x in r["cat"]["localdata"] if x["prime"] == p), None)
            l2_n += 1
            if lc is None or (lr["f"], lr["kod"], lr["c"]) != (
                    lc["conductor_valuation"], lc["kodaira_symbol"], lc["tamagawa_number"]):
                l2_bad.append(f"{r['name']}@{p}")
            if lc is None or _v_p(r["disc"], p) != lc["discriminant_valuation"]:
                l3_bad.append(f"{r['name']}@{p}")
    add("L2", "per prime (f_p, Kodaira code, c_p): PARI elllocalred == LMFDB ec_localdata "
        "(exact)", not l2_bad, f"{l2_n - len(l2_bad)}/{l2_n}"
        + (f"; mismatch {l2_bad}" if l2_bad else ""))
    add("L3", "per prime v_p(discriminant): valuation of the recomputed discriminant == "
        "LMFDB ec_localdata (exact)", not l3_bad, f"{l2_n - len(l3_bad)}/{l2_n}"
        + (f"; mismatch {l3_bad}" if l3_bad else ""))

    # Tamagawa
    t1_bad = [r["name"] for r in rows
              if r["tam"] != math.prod(lr["c"] for lr in r["loc"].values())]
    add("T1", "PARI ellglobalred prod c == product of the recomputed per-prime c_p "
        "(exact)", not t1_bad, f"{len(rows) - len(t1_bad)}/{len(rows)}"
        + (f"; mismatch {t1_bad}" if t1_bad else ""))
    t2_bad = [r["name"] for r in rows
              if not (r["tam"] == r["cat"]["mwbsd"]["tamagawa_product"]
                      == math.prod(lc["tamagawa_number"]
                                   for lc in r["cat"]["localdata"]))]
    add("T2", "prod c_p: PARI recomputed == LMFDB mwbsd.tamagawa_product == product of "
        "LMFDB per-prime c (exact)", not t2_bad, f"{len(rows) - len(t2_bad)}/{len(rows)}"
        + (f"; mismatch {t2_bad}" if t2_bad else ""))

    # ranks, root number, torsion, discriminant
    bad = [r["name"] for r in rows if r["r1"] != r["r2"]]
    add("R1", "PARI ellrank bounds pin the rank (r1 == r2)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; unpinned {bad}" if bad else ""))
    bad = [r["name"] for r in rows if r["r1"] != r["cat"]["curvedata"]["rank"]]
    add("R2", "rank: PARI ellrank == LMFDB ec_curvedata.rank (exact)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; mismatch {bad}" if bad else ""))
    bad = [r["name"] for r in rows if r["anrank"] != r["cat"]["curvedata"]["analytic_rank"]]
    add("R3", "analytic rank: PARI ellanalyticrank == LMFDB ec_curvedata.analytic_rank "
        "(exact)", not bad, f"{len(rows) - len(bad)}/{len(rows)}"
        + (f"; mismatch {bad}" if bad else ""))
    bad = [r["name"] for r in rows
           if r["rootno"] != (1 if r["cat"]["curvedata"]["analytic_rank"] % 2 == 0 else -1)]
    add("R4", "root number: PARI ellrootno == (-1)^(LMFDB analytic rank) (parity identity)",
        not bad, f"{len(rows) - len(bad)}/{len(rows)}" + (f"; mismatch {bad}" if bad else ""))
    bad = [r["name"] for r in rows
           if not (r["tors"] == r["cat"]["curvedata"]["torsion"]
                   and sorted(r["ts"]) == sorted(r["cat"]["curvedata"]["torsion_structure"]))]
    add("G1", "torsion order and structure: PARI eltors == LMFDB (exact)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; mismatch {bad}" if bad else ""))
    bad = [r["name"] for r in rows if abs(r["disc"]) != r["cat"]["curvedata"]["absD"]]
    add("D1", "|discriminant|: PARI ellinit == LMFDB ec_curvedata.absD (exact)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; mismatch {bad}" if bad else ""))

    # nontrivial Sha[2] witnesses
    bad = [l for l in S_WITNESSES
           if next(r for r in rows if r["name"] == l)["s"] != 2]
    add("S1", "s = rank Sha[2]/2Sha[4] == 2 on the three named witnesses "
        "(PARI ellrank, unconditional)", not bad,
        f"3 - {len(bad)}/3" + (f"; missing {bad}" if bad else ""))
    scan_s = {r["name"]: r["s"] for r in scan}
    bad = [l for l in S_WITNESSES if scan_s.get(l) != 2]
    add("S2", "the three witnesses also carry s = 2 in the independent N <= 700 scan run",
        not bad, f"3 - {len(bad)}/3" + (f"; missing {bad}" if bad else ""))
    bad = [r["name"] for r in rows if scan_s.get(r["name"]) != r["s"]]
    add("S3", "s agrees between the target batch and the scan batch (effort-0, "
        "deterministic)", not bad, f"{len(rows) - len(bad)}/{len(rows)}"
        + (f"; mismatch {bad}" if bad else ""))

    # periods and L
    bad = [r["name"] for r in rows if not _overlap(r["omega"], r["omega_pari"])]
    add("P1", "Arb real period overlaps PARI ellbsd-derived period "
        "(rigorous ball overlap, both tools named)", not bad,
        f"{len(rows) - len(bad)}/{len(rows)}" + (f"; no overlap {bad}" if bad else ""))
    p2_bad = []
    for r in rows:
        ok, _ = _rel_ok(r["omega"], _parse(r["cat"]["mwbsd"]["real_period"]))
        if not ok:
            p2_bad.append(r["name"])
    add("P2", f"Arb real period vs LMFDB mwbsd.real_period, relative <= {DECIMAL_TOL}",
        not p2_bad, f"{len(rows) - len(p2_bad)}/{len(rows)}"
        + (f"; outside tolerance {p2_bad}" if p2_bad else ""))
    ref_bad = [r["name"] for r in rows if r["ref_ok"] is False]
    ref_n = sum(1 for r in rows if r["ref_ok"] is not None)
    add("P3", "Arb real period overlaps bsd_leading_coefficient.real_period on every "
        "curve whose reference scan stays under the cap (rigorous ball overlap)",
        not ref_bad, f"{ref_n - len(ref_bad)}/{ref_n} checked, "
        f"{len(rows) - ref_n} skipped by cap" + (f"; no overlap {ref_bad}" if ref_bad else ""))
    p4_bad = []
    for r in rows:
        ok, _ = _rel_ok(r["l_over_fact"], _parse(r["cat"]["mwbsd"]["special_value"]))
        if not ok:
            p4_bad.append(r["name"])
    add("P4", f"L^(r)(E,1)/r! vs LMFDB mwbsd.special_value, relative <= {DECIMAL_TOL}",
        not p4_bad, f"{len(rows) - len(p4_bad)}/{len(rows)}"
        + (f"; outside tolerance {p4_bad}" if p4_bad else ""))
    p5_bad = []
    for r in rows:
        ok, _ = _rel_ok(r["reg"], _parse(str(r["cat"]["curvedata"]["regulator"])))
        if not ok:
            p5_bad.append(r["name"])
    add("P5", f"regulator: PARI ellheight determinant vs LMFDB ec_curvedata.regulator, "
        f"relative <= {DECIMAL_TOL}", not p5_bad,
        f"{len(rows) - len(p5_bad)}/{len(rows)}"
        + (f"; outside tolerance {p5_bad}" if p5_bad else ""))

    # BSD-side quotient and cataloged sha
    q1_bad = []
    for r in rows:
        ok, _ = _rel_ok(r["quot"], arb(r["cat"]["curvedata"]["sha"]))
        if not ok:
            q1_bad.append(r["name"])
    add("Q1", f"#Sha_pred (BSD-formula quotient, recomputed) vs LMFDB ec_curvedata.sha, "
        f"relative <= {DECIMAL_TOL}", not q1_bad,
        f"{len(rows) - len(q1_bad)}/{len(rows)}"
        + (f"; outside tolerance {q1_bad}" if q1_bad else ""))
    q2_bad = [r["name"] for r in rows
              if round(float(r["cat"]["mwbsd"]["sha_an"])) != r["cat"]["curvedata"]["sha"]]
    add("Q2", "LMFDB internal consistency: ec_curvedata.sha == round(ec_mwbsd.sha_an) "
        "(exact)", not q2_bad, f"{len(rows) - len(q2_bad)}/{len(rows)}"
        + (f"; mismatch {q2_bad}" if q2_bad else ""))

    # box status and scan coverage
    in_box = [r["name"] for r in rows
              if _short_box_status(r["A"], r["B"])[2] == "IN BOX"]
    add("B1", f"curves inside the R = {BOX_RADIUS} short-model box "
        "(integral |A|, |B| <= R)", True,
        f"{len(rows) - len(in_box)}/{len(rows)} outside"
        + (f"; inside {in_box}" if in_box else ""))
    scan_models_n = len(data["scan_models"])
    add("X1", "selection scan executed over all Cremona models with N <= 700",
        len(scan) == scan_models_n, f"{len(scan)}/{scan_models_n} rows")

    return checks


# ---------------------------------------------------------------- rendering

def render(data: dict, checks: list[dict]) -> str:
    rows, scan = data["rows"], data["scan"]
    snap_canon = json.dumps(json.loads(SNAPSHOT_JSON), sort_keys=True,
                            separators=(",", ":"))
    out: list[str] = []
    add = out.append

    add("# B1 — external-frontier bench: nontrivial Sha[2] and multi-prime Tamagawa splits")
    add("")
    add("Status: curve-level computation, recorded; BSD remains `OPEN`. Rule applied: a "
        "bench counts as progress only if it measures a curve outside cycle 1's two "
        "batch-local comfort zones (`prod c_p = c_2` and `Sha[2] = 0`) with every field "
        "tagged by provenance. This receipt is about the instrument's reach, never about "
        "the BSD conjecture; the ledger status is unchanged.")
    add("")
    add("Provenance tags used in every table header: `rec` = independently recomputed in "
        "this run (PARI/GP 2.19.1 from the Cremona elldata minimal model, or Arb "
        "python-flint 0.9.0); `cat` = cataloged (LMFDB, retrieved as recorded under "
        "Inputs). Fields LMFDB does not store are written `absent`, never guessed.")
    add("")

    # ---- inputs
    add("## Inputs")
    add("")
    add("| input | value |")
    add("|---|---|")
    add(f"| git commit | {_git_head()} |")
    add(f"| PARI/GP | {_gp_version()} (realprecision {GP_REALPREC}, parisize 512000000) |")
    add(f"| Arb working precision | {PREC} bits |")
    add("| python-flint | 0.9.0 |")
    add(f"| python | {sys.version.split()[0]} |")
    add("| digest algorithm | sha256 |")
    files = ", ".join(f"{name} ({digest[:16]}...)" for name, digest in data["elldata_files"])
    add(f"| elldata source path | `{ELLDATA_DIR}` |")
    add(f"| elldata files read (conductor-ranged, in order) | {files} |")
    add("| full elldata digests | " + "; ".join(f"{n} = {d}" for n, d in
                                                 data["elldata_files"]) + " |")
    add(f"| LMFDB source | {LMFDB_SOURCE['site']} {LMFDB_SOURCE['api']} — "
        f"{LMFDB_SOURCE['collections']} |")
    add(f"| LMFDB queries | {LMFDB_SOURCE['queries']} |")
    add(f"| LMFDB retrieved | {LMFDB_SOURCE['retrieved']} |")
    add(f"| LMFDB snapshot sha256 (canonical json) | {hashlib.sha256(snap_canon.encode()).hexdigest()} |")
    add(f"| tool sha256 (`tooling/ext_sha_bench.py`) | {_sha256_file(Path(__file__))} |")
    add(f"| decimal tolerance (rec vs cat) | relative <= {DECIMAL_TOL} "
        "(LMFDB RealLiterals are 97-bit, ~29 decimal digits) |")
    add("| ball checks | rigorous Arb enclosure overlap, no tolerance |")
    add(f"| `evidence/bsd_elldata_crosscheck.json` sha256 | {_sha256_file(HERE.parent / 'evidence' / 'bsd_elldata_crosscheck.json')} |")
    add(f"| `specs/BSD_PHASE1_SPEC_2026-12-26.md` sha256 | {_sha256_file(HERE.parent / 'specs' / 'BSD_PHASE1_SPEC_2026-12-26.md')} |")
    add("")

    # ---- selection
    s2 = [r for r in scan if r["s"] > 0]
    s2_labels = ", ".join(r["name"] for r in s2)
    unpinned = [r["name"] for r in scan if r["r1"] < r["r2"]]
    rank0_s2 = sum(1 for r in s2 if r["r1"] == r["r2"] == 0 and r["rootno"] == 1)
    add("## Selection — conductor-bounded scan, not the box survey")
    add("")
    add(f"Effort-0 PARI `ellrank` over every Cremona model with N <= 700 "
        f"(`{ELLDATA_DIR}/ell0.gz`, N in [11, 999]): **{len(scan)} models**, of which "
        f"**{len(s2)} carry s > 0** (all s = 2) and **{len(unpinned)} have r1 < r2** "
        f"(rank not pinned at effort 0: {', '.join(unpinned) if unpinned else 'none'}). "
        f"{rank0_s2} of the s = 2 curves are rank 0 with root number +1 in this run. "
        f"The s = 2 labels: {s2_labels}.")
    add("")
    add(f"Three of them are bench targets (571a1, 102b5, 114c3); the other seven "
        f"targets extend the Tamagawa axis. This scan is conductor-bounded over the "
        f"Cremona database — it is not the R = 10/14/20 short-model box survey, and "
        f"the four cycle-1 R = 20 curves (N = 65428, 66848, 88024, 274784) lie outside "
        f"N <= 700 and are not touched.")
    add("")

    # ---- the ten curves
    add("## The ten curves")
    add("")
    add("| curve | N (cat/rec) | role |")
    add("|---|---:|---|")
    for r in rows:
        role = dict(TARGETS)[r["name"]]
        add(f"| {r['name']} | {r['cat']['curvedata']['conductor']} / {r['N']} | {role} |")
    add("")

    # ---- global invariants
    add("## Global invariants — cataloged vs recomputed")
    add("")
    add("| curve | N cat | N rec | u rec | \\|D\\| cat | \\|D\\| rec | rank cat | r1 = r2 rec | an cat | an rec |")
    add("|---|---:|---:|---:|---:|---:|---:|---|---:|---:|")
    for r in rows:
        c = r["cat"]["curvedata"]
        add(f"| {r['name']} | {c['conductor']} | {r['N']} | {r['u']} | {c['absD']} | "
            f"{abs(r['disc'])} | {c['rank']} | {r['r1']} = {r['r2']} | "
            f"{c['analytic_rank']} | {r['anrank']} |")
    add("")
    add("| curve | tors cat | tors rec | root no rec | parity check | reg cat | reg rec |")
    add("|---|---|---|---:|---|---|---|")
    for r in rows:
        c = r["cat"]["curvedata"]
        parity = "ok" if r["rootno"] == (1 if c["analytic_rank"] % 2 == 0 else -1) else "MISMATCH"
        reg_cat = str(c["regulator"])
        add(f"| {r['name']} | {c['torsion']} ({c['torsion_structure'] or '[]'}) | "
            f"{r['tors']} ({r['ts'] or []}) | {r['rootno']} | {parity} | {reg_cat} | "
            f"{_fmt(r['reg'])} |")
    add("")

    # ---- local data
    add("## Local data per bad prime")
    add("")
    add("| curve | p | f cat | f rec | kod cat | kod rec | v cat | v rec | c cat | c rec | red cat | W cat |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        for lc in r["cat"]["localdata"]:
            p = lc["prime"]
            lr = r["loc"].get(p, {})
            vr = _v_p(r["disc"], p)
            ok_f = lr.get("f") == lc["conductor_valuation"]
            ok_k = lr.get("kod") == lc["kodaira_symbol"]
            ok_v = vr == lc["discriminant_valuation"]
            ok_c = lr.get("c") == lc["tamagawa_number"]
            flag = "" if (ok_f and ok_k and ok_v and ok_c) else " **MISMATCH**"
            add(f"| {r['name']} | {p} | {lc['conductor_valuation']} | {lr.get('f')} | "
                f"{lc['kodaira_symbol']} ({_kod_name(lc['kodaira_symbol'])}) | "
                f"{lr.get('kod')} ({_kod_name(lr.get('kod', 0))}) | "
                f"{lc['discriminant_valuation']} | {vr} | {lc['tamagawa_number']} | "
                f"{lr.get('c')} | {lc['reduction_type']} | {lc['root_number']} |{flag}")
    add("")
    add("Kodaira codes use the shared PARI/LMFDB integer encoding (2/3/4 = II/III/IV, "
        "4 + nu = I_nu, negatives = stars). `red` (reduction type: 1 split, -1 "
        "non-split, 0 additive) and `W` (local root number) are cataloged-only context "
        "from `ec_localdata`: `elllocalred` does not return them, so they are not "
        "compared.")
    add("")

    # ---- Tamagawa split
    add("## Tamagawa split — the prod c_p vs c_2 axis")
    add("")
    add("| curve | 2 \\| N | c_2 rec | odd primes (p : c_p rec) | prod c rec | prod c cat | prod c = c_2? |")
    add("|---|---|---:|---|---:|---:|---|")
    for r in rows:
        even = r["N"] % 2 == 0
        c2 = r["loc"].get(2, {}).get("c")
        odd = " ".join(f"{p}:{lr['c']}" for p, lr in sorted(r["loc"].items()) if p != 2)
        odd = odd or "(none)"
        if even:
            split = "yes" if r["tam"] == c2 else "**no**"
            c2_str = str(c2)
        else:
            split = "n/a (odd conductor)"
            c2_str = "n/a"
        add(f"| {r['name']} | {'yes' if even else 'no'} | {c2_str} | {odd} | {r['tam']} | "
            f"{r['cat']['mwbsd']['tamagawa_product']} | {split} |")
    add("")
    add("Every `prod c = c_2` **no** row or odd-conductor row is a re-split of the "
        "cycle-1 collapse: the product carries odd-prime factors (102b5, 36a3) or has "
        "no p = 2 factor at all (11a1, 15a1, 27a1, 27a3, 49a1). 114c3 keeps "
        "prod c = c_2 = 5 while an odd non-I_1 reduction (I3 at 3) is present, so the "
        "equality there does not rest on all odd primes being I1.")
    add("")

    # ---- Sha[2] axis
    add("## Nontrivial Sha[2] — the s axis")
    add("")
    add("| curve | r1 = r2 rec | s rec | s cat | #Sha cat | note |")
    add("|---|---|---:|---|---:|---|")
    for r in rows:
        note = ("unconditional 2-descent witness (s = 2)" if r["s"] == 2
                else "s = 0 (cycle-1 comfort zone)")
        add(f"| {r['name']} | {r['r1']} = {r['r2']} | {r['s']} | absent | "
            f"{r['cat']['curvedata']['sha']} | {note} |")
    add("")
    add("`s` is PARI `ellrank`'s unconditional output rank Sha[2]/2Sha[4] (machine-"
        "bounded, same provenance note as cycle 1); LMFDB stores no counterpart field "
        "in the queried collections, so the `s cat` column is `absent` rather than "
        "guessed. `#Sha cat` is the cataloged order — a BSD-side quantity on the LMFDB "
        "side, shown here only as the catalog's own value.")
    add("")

    # ---- periods and L
    add("## Periods and L-values — cross-tool and cross-catalog")
    add("")
    add("| curve | Omega rec (Arb) | Omega rec (PARI ellbsd) | overlap | Omega cat (LMFDB) | rel check | ref overlap |")
    add("|---|---|---|---|---|---|---|")
    for r in rows:
        ok2, rel2 = _rel_ok(r["omega"], _parse(r["cat"]["mwbsd"]["real_period"]))
        ov = "ok" if _overlap(r["omega"], r["omega_pari"]) else "MISMATCH"
        ref = ("ok" if r["ref_ok"] else ("MISMATCH" if r["ref_ok"] is False else "skipped"))
        add(f"| {r['name']} | {_fmt(r['omega'])} | {_fmt(r['omega_pari'])} | {ov} | "
            f"{r['cat']['mwbsd']['real_period']} | {rel2:.2e} <= {DECIMAL_TOL}: "
            f"{'ok' if ok2 else 'OUTSIDE'} | {ref} |")
    add("")
    add("| curve | L^(r)/r! rec (PARI) | special_value cat (LMFDB) | rel check |")
    add("|---|---|---|---|")
    for r in rows:
        ok4, rel4 = _rel_ok(r["l_over_fact"], _parse(r["cat"]["mwbsd"]["special_value"]))
        add(f"| {r['name']} | {_fmt(r['l_over_fact'])} | "
            f"{r['cat']['mwbsd']['special_value']} | {rel4:.2e} <= {DECIMAL_TOL}: "
            f"{'ok' if ok4 else 'OUTSIDE'} |")
    add("")
    add("`ref overlap` compares this tool's tight-bound Arb period against "
        "`bsd_leading_coefficient.real_period` (rigorous enclosure overlap) on every "
        "curve whose reference grid scan stays under the "
        f"{REF_GRID_CAP}-point cap; 102b5 and 114c3 have short models with "
        "|B| ~ 1.8e6 and ~1.0e7, where the reference bound M + 1 would mean "
        "~1.4e7 and ~8.0e7 grid points per pass, so those two are skipped by cap and "
        "rely on the PARI ellbsd and LMFDB comparisons instead.")
    add("")

    # ---- quotient
    add("## BSD-side quotient vs cataloged sha")
    add("")
    add("Recomputed column: `#Sha_pred = L^(r)(E,1)/r! * t^2 / (Omega * Reg * prod c)` "
        "with the Arb period, the PARI L-value, the ellheight regulator and the "
        "recomputed Tamagawa product — the BSD formula evaluated on this side. "
        "Cataloged column: LMFDB `ec_curvedata.sha`. Both columns are BSD-side "
        "quantities; their agreement is measured agreement between two implementations "
        "of the same formula, both sources named, and is not evidence for the formula.")
    add("")
    add("| curve | t rec | prod c rec | Reg rec | #Sha_pred rec | sha cat | rel check |")
    add("|---|---:|---:|---|---|---:|---|")
    for r in rows:
        ok1, rel1 = _rel_ok(r["quot"], arb(r["cat"]["curvedata"]["sha"]))
        add(f"| {r['name']} | {r['tors']} | {r['tam']} | {_fmt(r['reg'])} | "
            f"{_fmt(r['quot'])} | {r['cat']['curvedata']['sha']} | {rel1:.2e} <= "
            f"{DECIMAL_TOL}: {'ok' if ok1 else 'OUTSIDE'} |")
    add("")

    # ---- box status
    add(f"## Box status (R = {BOX_RADIUS})")
    add("")
    add("| curve | short A rec | short B rec | integral | in R = 10 box |")
    add("|---|---|---|---|---|")
    for r in rows:
        a, b, st = _short_box_status(r["A"], r["B"])
        add(f"| {r['name']} | {a} | {b} | "
            f"{'yes' if r['A'].denominator == 1 and r['B'].denominator == 1 else 'no'} | "
            f"{st} |")
    add("")
    add("The short model is (A, B) = (-c4/48, -c6/864) of the minimal model. The "
        "R = 10 box is the integral short-model survey family of cycle 0/1; none of "
        "these ten curves is in it (nine have non-integral short models, 36a3 has "
        "|B| = 27).")
    add("")

    # ---- label provenance
    add("## Label provenance — the plan's #Sha = 4 claim")
    add("")
    add("`specs/BSD_PHASE1_SPEC_2026-12-26.md` (M3 line) records the plan claim "
        "`571b1 (Sha=4)`. Cataloged sources, both named: LMFDB `ec_curvedata` gives "
        "Cremona `571b1` (= LMFDB `571.a1`, rank 2) `sha = 1` and Cremona `571a1` "
        "(= LMFDB `571.b1`, rank 0) `sha = 4`; `evidence/bsd_elldata_crosscheck.json` "
        "records that the local Cremona elldata record for `571b1` stores no Sha order "
        "at all (name, minimal model and free-part basis only). The value 4 is "
        "cataloged for `571a1`, not for `571b1`. Recorded as a label-provenance "
        "discrepancy between the plan text and the LMFDB catalog; no ledger change and "
        "no adjudication beyond quoting both sources.")
    add("")

    # ---- checks
    add("## Checks")
    add("")
    add("| id | check | result | detail |")
    add("|---|---|---|---|")
    for c in checks:
        add(f"| {c['id']} | {c['desc']} | {'ok' if c['ok'] else 'FAILED'} | {c['detail']} |")
    add("")

    # ---- reproduce
    add("## Reproduce")
    add("")
    add("```bash")
    add("python3.14 research/cqrf/problems/millennium/tooling/ext_sha_bench.py          # compute + write")
    add("python3.14 research/cqrf/problems/millennium/tooling/ext_sha_bench.py --check   # never writes")
    add("```")
    add("")
    add("Inputs to rerun: `gp` (PARI/GP) on PATH, python-flint, the local Cremona "
        f"`elldata` at `{ELLDATA_DIR}`, and network access only if the embedded LMFDB "
        "snapshot is ever refreshed (the run itself is offline).")
    add("")

    # ---- does not establish
    add("## Does not establish")
    add("")
    add("- No proof of BSD and no computation of any #Sha: the quotient column and the "
        "LMFDB `sha` column both evaluate the BSD formula; their measured agreement is "
        "consistency between two implementations of that formula, with both sources "
        "named. The ledger status is unchanged (BSD OPEN).")
    add("- `s = 2` bounds Sha[2] from PARI/GP 2.19.1's 2-descent (machine-bounded, "
        "identical provenance to the cycle-1 `ellrank` note). It says nothing about "
        "Sha[3] or odd primary parts, and PARI's `ellrank` is 2-descent only.")
    add("- Regulators rest on `ellsaturation(E, L, 100)`: an index divisible only by "
        "primes >= 100 remains possible in principle, which would rescale Reg and the "
        "quotient together.")
    add("- L-values, periods and regulators are numerical enclosures (GP "
        f"realprecision {GP_REALPREC}, Arb {PREC} bits), not exact arithmetic.")
    add("- The bench covers ten named curves plus an N <= 700 selection scan; no "
        "statement extends to curves outside that set.")
    add("- LMFDB is an external catalog: agreement here is measured agreement with "
        "cataloged values, both sources named; a disagreement would be recorded in the "
        "checks table, not adjudicated away.")
    add("")
    return "\n".join(out)


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="B1 external-frontier bench (nontrivial "
                                             "Sha[2], multi-prime Tamagawa splits)")
    ap.add_argument("--check", action="store_true",
                    help="re-render and compare against the stored evidence; never write")
    ap.add_argument("--force-guard-fail", action="store_true",
                    help="inject a forbidden phrase into the render to verify the "
                         "emission guard; never writes")
    args = ap.parse_args(argv)

    data = compute()
    checks = build_checks(data)
    text = render(data, checks)

    if args.force_guard_fail:
        bad_text = text + "\ninjected: independent confirmation\n"
        hits = forbidden_hits(bad_text)
        if hits:
            print(f"guard-refusal ok: {hits}")
            return 0
        print("guard-refusal FAILED: forbidden phrase not detected")
        return 1

    failed = [c for c in checks if not c["ok"]]
    for c in checks:
        print(f"{c['id']:3s} {'ok  ' if c['ok'] else 'FAIL'} {c['desc']} | {c['detail']}")
    if failed:
        print(f"\n{len(failed)} check(s) failed; evidence not written.")
        return 1

    hits = forbidden_hits(text)
    if hits:
        print(f"emission refused, forbidden phrases in render: {hits}")
        return 1

    if args.check:
        if not EVIDENCE.exists():
            print(f"evidence file missing: {EVIDENCE}")
            return 1
        stored = EVIDENCE.read_text()
        if stored == text:
            print(f"check MATCH ({len(checks)} checks ok): {EVIDENCE}")
            return 0
        print(f"check DIFFERS: stored {EVIDENCE} != re-rendered output")
        return 1

    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(text)
    print(f"wrote {EVIDENCE}")
    print(f"evidence sha256: {hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
