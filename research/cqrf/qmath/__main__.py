"""Build and check everything. Exit 0 only if every declared result is reproduced by Z3 and
Lean. Any missing prover, missing source or mismatch stops the run."""
from __future__ import annotations

import sys

from . import layers, lean, render
from .errors import QMathError
from .kernel import Prover
from .model import available, idle, load, results, signature
from .store import HERE


def main() -> int:
    try:
        sig = signature()
        p = Prover(sig)
        suras = []
        for n in available():
            s = load(n, sig)
            res = results(s, p)
            for t, c, r in res:
                if r.verdict.value != c["expect"]:
                    raise QMathError(f"{n}:{t['id']} under {c}: expected {c['expect']}, got {r.verdict.value}")
            suras.append((s, res))
            print(f"sura {n}: {len(s.claims)} claims, {len(res)} results, idle {idle(s, res)}, "
                  f"barred {len(s.barred)}, unverified {len(s.unverified)}")
        from . import audit
        for n in audit.machine_written():
            a = audit.audit(n, sig, p)
            if a["problems"]:
                raise QMathError("; ".join(a["problems"]))
        bad = {k: v for k, v in audit.source_consistency(sig, p).items() if v is not True}
        if bad:
            raise QMathError(f"sources whose claims cannot be shown to hold together: {bad}")
        src, names = lean.source(suras, sig)
        lean.OUT.write_text(src, encoding="utf-8")
        lean.verify(lean.OUT, names)
        print(f"lean: {len(names)} theorems accepted")
        out = HERE / "output"
        out.mkdir(exist_ok=True)
        (out / "SYMBOLS.txt").write_text(render.symbols_only(suras, sig, p), encoding="utf-8")
        (out / "SYMBOL_TABLE.md").write_text(render.table(suras, sig), encoding="utf-8")
        print(f"layers digest {layers.DIGEST[:12]}")
        return 0
    except QMathError as e:
        print(f"FAILED: {type(e).__name__}: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
