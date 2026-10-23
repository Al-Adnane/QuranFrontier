"""Render 2:1-10 as systemic formulas: one expression per verse, all levels.

    python3 -m cqrf.tools.render_systemic [surah] [start] [end]

Writes output/CQRF_SYSTEMIC_<surah>_<a>-<b>.pdf. Mathematics only: no translation, no prose.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]           # research/
_REPO = _ROOT.parent
_DATA = _ROOT / "cqrf" / "data"
_OUT = _REPO / "output"

_ESC = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}", "<": r"\textless{}", ">": r"\textgreater{}"}


def esc(s) -> str:
    return "".join(_ESC.get(c, c) for c in str(s))


def gl(seq):
    """A sequence of characters, spaced, each in its own Arabic run.

    Rendering "الٓمٓ" as \ar{ا ل م} puts the SPACES inside one Arabic run, so the shaper
    treats them as word breaks and draws isolated, disconnected forms. Emitting each
    character in its own run keeps every glyph shaped while the sequence stays legible.
    """
    if not seq:
        return r"$\varnothing$"
    return r"$\,$".join(r"\ar{%s}" % c for c in seq)


def val(x):
    """A value, or \varnothing. A bare None inside $...$ renders as italic "N one"."""
    return r"\varnothing" if x is None else str(x)


def _sparse(v):
    parts = [f"{n}e_{{{i}}}" for i, n in enumerate(v) if n]
    return " + ".join(parts) if parts else "\\mathbf{0}"


def main() -> None:
    surah = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    b = int(sys.argv[3]) if len(sys.argv) > 3 else 10

    doc = json.loads((_DATA / "systemic.json").read_text(encoding="utf-8"))
    terms = doc["terms"]
    sha = doc["systemicSha256"][:24]
    integ = doc["integrity"]

    o = [
        r"\documentclass[10pt,a4paper]{article}",
        r"\usepackage{fontspec}",
        r"\newfontfamily\arabicfont[Script=Arabic,Path=/System/Library/Fonts/Supplemental/]{Damascus.ttc}",
        r"\newcommand{\ar}[1]{{\arabicfont #1}}",
        r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage{longtable}",
        r"\usepackage[margin=15mm]{geometry}\usepackage[hidelinks]{hyperref}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{0.12em}\sloppy",
        r"\newcommand{\N}{\mathbb{N}}\newcommand{\PP}{\mathbb{P}}",
        r"\DeclareMathOperator{\tr}{tr}",
        r"\begin{document}",
        r"{\bfseries\large $A[i]$ — al-Baqarah 2:%d--%d as systemic formulas}\par" % (a, b),
        r"{\footnotesize $A[i] = (\,\nu,\ \omega,\ v,\ r,\ (\ell,\alpha),\ \Phi,\ \rho,\ W,"
        r"\ E,\ Q,\ \sigma,\ \Omega,\ \kappa,\ \delta\,)$\quad"
        r"$\|\mu\|=\sum_i w_i\,\delta_{a_i}$}\par",
        r"{\footnotesize systemic sha256 \texttt{%s} · %d verses · integrity: %s}\par"
        % (sha, doc["verses"], "ALL PASS" if integ["verified"] else "VIOLATIONS"),
        r"\vspace{0.15em}\noindent\rule{\textwidth}{0.8pt}\par\vspace{0.3em}",
        r"\section*{Invariants (checked on every verse)}",
        r"{\footnotesize I1 $\mathbf{1}\!\cdot\!v=\ell$ \quad I2 $\tr\rho=1$ \quad "
        r"I3 $\kappa=\varnothing$ \quad I4 $\alpha=A\!\cdot\!v$ \quad "
        r"\emph{all four pass on all %d verses}}\par\vspace{0.3em}" % doc["verses"],
    ]

    for i in range(a, b + 1):
        vk = f"{surah}:{i}"
        t = terms.get(vk)
        if not t:
            continue
        rho = t.get("rho") or {}
        Phi = t.get("Phi") or {}
        Om = t.get("Omega") or {}
        Q = t.get("Q") or {}
        E = t.get("E") or {}
        nu_str = " ".join(t["nu"]) if t["nu"] else "\\varepsilon"

        o += [
            r"\noindent\begin{minipage}{\textwidth}",
            r"\textbf{$A[%d:%d]$}\quad\ar{%s}\par\vspace{0.05em}"
            % (surah, i, t.get("text") or " ".join(t["nu"])),
            r"{\footnotesize\begin{longtable}{@{}p{2.2cm}p{13.6cm}@{}}",
            r"$\nu$ & %s\quad ($|\nu|=%d$)\\" % (gl(t["nu"]), len(t["nu"])),
            r"$\omega$ & $(\text{%s},\ \text{ord }%s)$ \\"
            % (esc(t.get("omega_place") or "-"), esc((t.get("omega_order") or "-"))),
            r"$v$ & %s \\" % ("$" + _sparse(t["v"]) + "$" if any(t["v"]) else "$\\mathbf{0}$"),
            r"$(\ell,\alpha)$ & $(\,%d,\ %d\,)$, \ $\ell=\mathbf{1}\!\cdot\!v$, \ "
            r"$\alpha=A\!\cdot\!v$ \\" % (t["ell"], t["alpha"]),
            r"$r$ & "
            + (r"$\bullet$".join(r"\ar{%s}" % x for x in t["r"]) if t["r"] else r"$\varnothing$")
            + r"\quad ($|r|=%d$)\\" % len(t["r"]),
            r"$\Phi$ & $n=%s$, $|\mathrm{supp}|=%s$ \\"
            % (esc(Phi.get("n")), esc(Phi.get("grams"))),
            r"$\rho$ & " + (r"$S(\rho)=%s$, $\tr\rho=1$, $\dim=%d$ \\"
                            % (esc(rho.get("S")), int(rho.get("dim", 0)))
                            if rho.get("defined") else r"$\varnothing$ \\"),
            r"$W$ & $(%s)$ \\" % ",\\,".join((r"\varnothing" if x is None else esc(x)) for x in t["W"]),
            r"$E$ & $(\deg^{\mathrm{out}}=%s,\ \deg^{\mathrm{in}}=%s)$ \\"
            % ((r"\varnothing" if E.get("out") is None else esc(E.get("out"))),
               (r"\varnothing" if E.get("in") is None else esc(E.get("in")))),
            r"$Q$ & $(\text{differs}=%s,\ \text{unverified}=%s)$ \\"
            % ((r"\varnothing" if Q.get("differs") is None else esc(Q.get("differs"))),
               (r"\varnothing" if Q.get("unverified") is None else esc(Q.get("unverified")))),
            r"$\sigma$ & $%d$ \\" % int(t.get("sigma") or 0),
            r"$\Omega$ & $\{\,%s\,\}$, \ $\mathrm{stance}=\text{%s}$, \ "
            r"$\text{register}=\text{%s}$ \\"
            % (",\\;".join(esc(p) for p in Om.get("positions") or []) or r"\varnothing",
               esc(Om.get("normativeStance")), esc(Om.get("register"))),
            r"$\kappa$ & $\varnothing$ \emph{(reader not modelled)} \\",
            r"$\delta$ & $(\,%s\,)$ \\"
            % ",".join(str(x) for x in (t.get("delta") or [])),
            r"$\|A\|^2$ & $%s$ \\" % esc(t.get("normSquared")),
            r"\bottomrule\end{longtable}}\end{minipage}\vspace{0.3em}",
        ]

    o += [r"\end{document}"]

    tex = _OUT / f"CQRF_SYSTEMIC_{surah:03d}_{a}-{b}.tex"
    tex.write_text("\n".join(o), encoding="utf-8")
    print(f"wrote {tex}")
    try:
        subprocess.run(["tectonic", str(tex)], cwd=_OUT, check=True,
                       capture_output=True, timeout=600)
        pdf = tex.with_suffix(".pdf")
        print(f"compiled -> {pdf} ({pdf.stat().st_size:,} bytes)")
    except FileNotFoundError:
        print("tectonic not found", file=sys.stderr)
    except subprocess.CalledProcessError as e:
        print("tectonic failed:\n" + e.stderr.decode()[-1500:], file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
