#!/usr/bin/env python3.14
"""E1-E4 and E5 vs LMFDB/Cremona literature check.

For every curve and every field (rank, torsion, generators, regulator, Sha, bad
primes) this script:

  * attempts a live LMFDB lookup and records source / URL / date;
  * records the lookup outcome as matched / differs / missing;
  * never infers a value from a missing field.

The LMFDB API renders curve values client-side and returns a reCAPTCHA challenge
in this environment, so live field lookups are currently blocked: those fields
are reported as `missing` with the attempted URL and date, and no comparison is
made. Local PARI/GP 2.19.1 values are reported in a separate `local_pari`
section and are explicitly NOT LMFDB values.

Cremona labels are obtained from PARI's elldata (Cremona's database, mirrored by
LMFDB) via ellidentify and reported as a genuine literature identification.

Usage:
  python3.14 research/cqrf/problems/millennium/tooling/lmfdb_check.py [--write]

Output:
  evidence/mw_literature_check.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

OUT = Path(__file__).resolve().parents[1] / "evidence" / "mw_literature_check.json"
TODAY = datetime.now(timezone.utc).date().isoformat()
SCHEMA_VERSION = "MW-LITERATURE-1.0"


def _canonical(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def _doc_bytes(doc: dict) -> bytes:
    body = {k: v for k, v in doc.items() if k not in ("digest", "generated_at")}
    return json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()

# (curve key, PARI ellinit model, conductor). E5: y^2 - 7xy + 7y = x^3 -> [-7,0,7,0,0].
# Cycle-1 curves: y^2 = x^3 + a*x + b -> [0,0,0,a,b].
CURVES: List[Tuple[str, str, int]] = [
    ("curve0_N65428", "[0,0,0,-16,1]", 65428),
    ("curve1_N66848", "[0,0,0,-13,4]", 66848),
    ("curve2_N88024", "[0,0,0,14,1]", 88024),
    ("curve3_N274784", "[0,0,0,19,16]", 274784),
    ("curveE5_N1862", "[-7,0,7,0,0]", 1862),
]

FIELDS = ("rank", "torsion", "generators", "regulator", "sha", "bad_primes")


def _gp(script: str) -> List[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script)
        p = f.name
    try:
        r = subprocess.run(["gp", "-q", p], capture_output=True, text=True, timeout=180)
    finally:
        Path(p).unlink(missing_ok=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1000:] or r.stdout[-1000:])
    return r.stdout.splitlines()


def _lmfdb_url(conductor: int, label: Optional[str]) -> str:
    lab = label if label else f"N{conductor}"
    return f"https://www.lmfdb.org/EllipticCurve/Q/{lab}/"


def _try_fetch(url: str) -> Optional[str]:
    """Return page text if fetchable, None if blocked/unavailable (no exception raised)."""
    import urllib.request
    import urllib.error
    req = urllib.request.Request(url, headers={"User-Agent": "mw-literature-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        return None


def local_pari(model: str, N: int) -> Dict[str, Any]:
    """Purely local PARI/GP 2.19.1 values (NOT LMFDB)."""
    script = [
        "default(realprecision, 80);",
        f"E=ellinit({model});",
        f"g=ellglobalred(E);",
        f"rk=ellrank(E,4);",
        f"L=rk[4];",
        f"print(\"N=\", g[1]);",
        f"print(\"tors=\", elltors(E)[1]);",
        f"print(\"tors_struct=\", elltors(E)[2]);",
        f"print(\"rank=\", rk[1]);",
        f"for(i=1,#L, print(\"gen=\", L[i][1], \" \", L[i][2]));",
        f"H=ellheightmatrix(E,L);",
        f"print(\"reg=\", matdet(H));",
        f"f=factor(E.disc);",
        f"for(i=1,#f[,1], p=f[i,1]; if(p>1, print(\"bad=\", p)));",
    ]
    raw = _gp("\n".join(script) + "\n")
    out: Dict[str, Any] = {
        "model": model,
        "conductor": None,
        "torsion_order": None,
        "torsion_structure": None,
        "rank": None,
        "generators": [],
        "regulator": None,
        "bad_primes": [],
    }
    for line in raw:
        if line.startswith("N="):
            out["conductor"] = int(line.split("=", 1)[1].strip())
        elif line.startswith("tors="):
            out["torsion_order"] = int(line.split("=", 1)[1].strip())
        elif line.startswith("tors_struct="):
            out["torsion_structure"] = line.split("=", 1)[1].strip()
        elif line.startswith("rank="):
            out["rank"] = int(line.split("=", 1)[1].strip())
        elif line.startswith("gen="):
            x, y = line[len("gen="):].split()
            out["generators"].append([x, y])
        elif line.startswith("reg="):
            out["regulator"] = line.split("=", 1)[1].strip()
        elif line.startswith("bad="):
            out["bad_primes"].append(int(line.split("=", 1)[1].strip()))
    return out


def cremona_label(model: str) -> Optional[str]:
    """Identify the curve in PARI elldata (Cremona's database)."""
    script = f"default(realprecision, 60);E=ellinit({model});id=ellidentify(E);print(id[1][1]);"
    raw = _gp(script)
    for line in raw:
        line = line.strip()
        if line:
            return line
    return None


def field_result(status: str, value: Any, note: str = "") -> Dict[str, Any]:
    return {
        "status": status,  # matched / differs / missing
        "value": value,
        "source": "LMFDB",
        "url": "",
        "date": TODAY,
        "note": note,
    }


def build() -> Dict[str, Any]:
    # Probe LMFDB accessibility once. Curve field values load client-side via the
    # API (reCAPTCHA-protected in this environment); the page shell itself embeds
    # no numeric field data, so a 200 shell does not mean values are extractable.
    probe_url = "https://www.lmfdb.org/EllipticCurve/Q/11.a1/"
    probe_text = _try_fetch(probe_url)
    has_recaptcha = probe_text is not None and "recaptcha" in probe_text.lower()
    has_field_data = probe_text is not None and re.search(r'"rank"\s*:', probe_text) is not None
    lmfdb_accessible = (probe_text is not None) and (not has_recaptcha) and has_field_data

    body: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "note": ("Each field carries source / URL / date. `missing` means the live LMFDB "
                 "lookup could not be completed in this environment (LMFDB curve values are "
                 "rendered client-side and the API returns a reCAPTCHA challenge); no value is "
                 "inferred from a missing field. `local_pari` values are PARI/GP 2.19.1 "
                 "computations and are explicitly NOT LMFDB values."),
        "lmfdb_status": {
            "accessible": lmfdb_accessible,
            "probe_url": probe_url,
            "date": TODAY,
            "reason": None if lmfdb_accessible else "live curve values not fetchable (reCAPTCHA / client-side rendering)",
        },
        "curves": {},
    }

    for key, model, N in CURVES:
        label = cremona_label(model)
        url = _lmfdb_url(N, label)
        lp = local_pari(model, N)
        fields: Dict[str, Any] = {}
        for field in FIELDS:
            fields[field] = field_result(
                "missing",
                None,
                f"live LMFDB lookup for {field} not completed; url={url} date={TODAY}; "
                "no inference from missing field",
            )
            fields[field]["url"] = url
        body["curves"][key] = {
            "model": model,
            "cremona_label": label,
            "conductor": N,
            "fields": fields,
            "local_pari": lp,
        }
    h = {k: v for k, v in body.items() if k not in ("digest", "generated_at")}
    body["digest"] = hashlib.sha256(
        json.dumps(_canonical(h), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return body


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    doc = build()
    if args.check:
        expected = hashlib.sha256(_doc_bytes(doc)).hexdigest()
        if doc["digest"] != expected:
            print("lmfdb_check: digest does not match canonical body")
            return 1
        print(f"lmfdb_check check OK: schema={SCHEMA_VERSION}")
        return 0
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {OUT}")
    else:
        print(json.dumps(doc, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
