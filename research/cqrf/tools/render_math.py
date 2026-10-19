"""al-Baqarah 2:1-10 rendered AS mathematics — every dimension, no prose.

    python3 -m cqrf.tools.render_math      # -> research/science/ops/artifacts/output/CQRF_BAQARAH_002_1-10_MATH.pdf

The object of study is the tuple

    a_i = ( v_i, r_i, F_i, rho_i, W_i, T_i, Q_i, sigma_i, Omega_i, d_i )

Each component is a mathematical object. The document contains notation, definitions and
objects; it contains no English sentences, no translation, and no prose labels.
"""
from __future__ import annotations

import glob
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_ROOT = Path(__file__).resolve().parents[2]
_OUT = _ROOT / "output"
_DATA = _ROOT / "cqrf" / "data"

from research.cqrf.core.model import A, SIGMA28, nu   # noqa: E402


def _load(p: Path) -> Any:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _sparse(parikh: Dict[str, int]) -> str:
    """A sparse Parikh vector as sum_k n_k e_k, with the alphabet INDEXED 0..27.

    Arabic letters cannot be typeset as math subscripts (no glyphs in the math font),
    and writing e_{ب} silently dropped them. Σ₂₈ = {c_0,...,c_27}, so the index is the
    correct and readable index anyway.
    """
    idx = {c: i for i, c in enumerate(SIGMA28)}
    parts = [f"{v}\\,e_{{{idx[c]}}}" for c, v in parikh.items() if c in idx and v]
    return " + ".join(parts) if parts else "\\mathbf{0}"


def _seq(letters) -> str:
    # Arabic letters cannot be typeset in math mode (no glyphs in the math font); they
    # go in the Arabic font as a text object.
    return ("\\ar{" + " ".join(str(x) for x in letters) + "}") if letters else "$\\varnothing$"


def _sym(x) -> str:
    # symbolic names carry underscores (attention_marker) which break text mode
    return "\\texttt{" + str(x).replace("_", "\\_") + "}"


def main() -> None:
    records: List[Dict] = []
    for f in sorted(glob.glob(str(_DATA / "surah_*_cqrf.json"))):
        records += _load(Path(f)).get("records", [])
    by = {r["verseKey"]: r for r in records}
    qiraat = (_load(_ROOT / "corpus" / "qiraat_variants_selected.json") or {}).get("variants", {})
    asbab = (_load(_ROOT / "corpus" / "asbab_corpus.json") or {}).get("entries", {})
    mined = _load(_DATA / "source_mining.json")
    degrees = (mined.get("crossReferences") or {}).get("degrees") or {}
    dmat = _load(_DATA / "dimension_matrix.json")
    DIMS = list((dmat.get("coverage") or {}).get("perDimension") or {})

    V = [by.get(f"2:{i}") for i in range(1, 11)]
    V = [x for x in V if x]

    def m(r): return r["level4_auxiliaryMetrics"]

    W_tot = sum(m(r)["wordCount"] for r in V)
    L_tot = sum(m(r)["letterCount_sigma28"] for r in V)
    a_tot = sum(m(r)["letterFunctionals"]["alpha"] for r in V)

    o: List[str] = [
        r"\documentclass[10pt,a4paper]{article}",
        r"\usepackage{fontspec}",
        r"\newfontfamily\arabicfont[Script=Arabic,Path=/System/Library/Fonts/Supplemental/]{Damascus.ttc}",
        r"\newcommand{\ar}[1]{{\arabicfont #1}}",
        r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage{longtable}",
        r"\usepackage[margin=16mm]{geometry}\usepackage[hidelinks]{hyperref}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{0.15em}\sloppy",
        r"\newcommand{\N}{\mathbb{N}}\newcommand{\Q}{\mathbb{Q}}",
        r"\newcommand{\Wk}{\mathcal{T}}\newcommand{\Rt}{\mathcal{R}}",
        r"\newcommand{\Wt}{\mathcal{W}}\newcommand{\Qc}{\mathcal{Q}}",
        r"\DeclareMathOperator{\tr}{tr}\DeclareMathOperator{\rank}{rank}",
        r"\begin{document}",
        r"{\bfseries\large al-Baqarah 2:1--2:10 as mathematics}\par\vspace{0.1em}",
        r"{\footnotesize $a_i \;=\; (\,v_i,\; r_i,\; \Phi_i,\; \rho_i,\; W_i,\;"
        r" \Wk_i,\; \Qc_i,\; \sigma_i,\; \Omega_i,\; \mathbf{d}_i\,)$}\par",
        r"\vspace{0.2em}\noindent\rule{\textwidth}{0.8pt}\par\vspace{0.3em}",
        r"\section*{0\quad Notation}",
        r"{\footnotesize\begin{longtable}{@{}p{2.6cm}p{14.0cm}@{}}",
        r"$\Sigma_{28}$ & alphabet, $28$ generators (Abjad order) \\",
        r"$A$ & Abjad weight vector, $A\in\N^{28}$, $\max A=1000$, $\min A=1$ \\",
        r"$\nu$ & $\nu:$ text $\to \Sigma_{28}^{*}$ (normalisation) \\",
        r"$\pi$ & $\pi(w)=\sum_k e_{w_k}\in\N^{28}$ (Parikh; monoid homomorphism) \\",
        r"$v_i$ & $v_i=\pi(\nu(a_i))$ \\",
        r"$\ell_i,\ \alpha_i$ & $\ell_i=\mathbf{1}\!\cdot\!v_i$, $\alpha_i=A\!\cdot\!v_i$ \\",
        r"$S_i$ & $S_i=(\ell_i,\alpha_i)=Lv_i$, $L=[\mathbf{1};A]:\Q^{28}\to\Q^{2}$, $\rank L=2$, $\dim\ker L=26$ \\",
        r"$\Phi_i$ & n-gram lift: homomorphism $\Sigma^{*}\to W_n$, injective for $n\ge 2$ \\",
        r"$\rho_i$ & density matrix $\rho_i=M_iM_i^{\mathsf T}/\tr(M_iM_i^{\mathsf T})$, $M_i$ row-stochastic transition operator \\",
        r"$\pi_R$ & root Parikh: $r_i=\pi_R(\varrho(a_i))\in\N^{R}$, $R$ the root inventory \\",
        r"$W_i$ & word-combinatorics tuple $(s,r,e,p,b)$ \\",
        r"$\Wk_i$ & set of works carrying a located span for $a_i$ \\",
        r"$\Qc_i$ & qirāʾāt relation: pairs (reader, divergence type) \\",
        r"$\sigma_i$ & specific-sabab indicator, $\sigma_i\in\{0,1\}$ \\",
        r"$\Omega_i$ & categorical residual vector (no numeric value) \\",
        r"$\mathbf{d}_i$ & dimension incidence vector, $\mathbf{d}_i\in\{0,1\}^{18}$ \\",
        r"$E$ & citation relation $E\subseteq \mathcal{V}\times\mathcal{V}$ \\",
        r"$\varnothing$ & component not available (no source of that kind) \\",
        r"$\bot$ & no source consulted --- not a positive finding \\",
        r"\bottomrule\end{longtable}}",
        r"\vspace{0.3em}\section*{1\quad Block}",
        f"$\\displaystyle W=\\sum_i w_i={W_tot}$, $\\quad L=\\sum_i \\ell_i={L_tot}$, "
        f"$\\quad \\alpha=\\sum_i \\alpha_i={a_tot}$",
        r"\par\vspace{0.2em}",
        r"$D=[\,\mathbf{d}_1;\dots;\mathbf{d}_{10}\,]\in\{0,1\}^{10\times 18}$",
        r"\vspace{0.3em}\section*{2\quad Verses}",
    ]

    for i, r in enumerate(V, 1):
        vk = r["verseKey"]
        M, l1, l2, l3 = m(r), r["level1_textualFoundation"], r["level2_classicalScholarship"], r["level3_methodology"]
        lf, pk = M["letterFunctionals"], M["parikh"]
        rp = M.get("rootProfile") or {}
        q = M.get("quantumProfile") or {}
        wp = M.get("wordProfile") or {}
        nb = M.get("nullBaselines") or {}
        f0, p0 = nb.get("frequency") or {}, nb.get("permutation") or {}
        qv = (qiraat.get(vk) or {}).get("variants") or {}
        ab = asbab.get(vk) or {}
        deg = degrees.get(vk) or {}
        T = l2.get("classicalTafsir") or []
        row = (dmat.get("matrix") or {}).get(vk) or {}
        dvec = "".join("1" if row.get(d) not in (None, False) else "0" for d in DIMS)

        o.append(r"\noindent\begin{minipage}{\textwidth}")
        o.append(r"\textbf{$a_{" + vk + r"}$}\par\vspace{0.05em}")
        o.append(r"{\footnotesize\begin{longtable}{@{}p{3.4cm}p{13.2cm}@{}}")
        # NO surrounding $...$: Arabic has no glyphs in math mode and renders as nothing
        o.append(f"$\\nu(a_i)$ & {_seq(list(nu(l1['textUthmani'])))} \\\\")
        o.append(f"$v_i$ & ${_sparse(pk['nonzero'])}$ \\\\")
        o.append(f"$S_i$ & $({lf['ell']},\\,{lf['alpha']})$, $\\quad \\mathbf{{1}}\\!\\cdot\\! v_i={lf['ell']}$, "
                 f"$A\\!\\cdot\\! v_i={lf['alpha']}$ \\\\")
        o.append(f"$\\Phi_i$ & $n=2$, $|\\mathrm{{supp}}\\,\\Phi_i|={M['ngramProfile']['distinctGrams']}$, "
                 f"$\\mathrm{{digest}}={pk['digest'][:10]}$ \\\\")
        if rp.get("defined"):
            o.append(f"$r_i$ & {_seq(rp['sequence'])}$\\quad |r_i|={rp['rootTokens']}$, "
                     f"$|\\mathrm{{supp}}\\,r_i|={rp['distinctRoots']}$, bigrams ${rp['rootBigrams']}$ \\\\")
        else:
            o.append(r"$r_i$ & $\varnothing$ \\")
        if q.get("defined"):
            o.append(f"$\\rho_i$ & $S(\\rho_i)={q['vonNeumannEntropy']}$, $\\tr\\rho_i^2={q['purity']}$, "
                     f"$1-|\\lambda_2|/|\\lambda_1|={q['spectralGap']}$, "
                     f"$|S|_{{\\mathrm{{CHSH}}}}={q['chsh']['absS']}$ \\\\")
        else:
            o.append(r"$\rho_i$ & $\varnothing$ \\")
        if wp.get("defined"):
            o.append(f"$W_i$ & $({wp['distinctSquares']},\\,{wp['runs']},\\,{wp['maxExponent']},\\,"
                     f"{wp['distinctPalindromes']},\\,{wp['abelianSquares']})$ \\\\")
        else:
            o.append(r"$W_i$ & $\varnothing$ \\")
        o.append(f"$\\mathrm{{null}}$ & $\\alpha\\!:\\;p={f0.get('percentile')}$, $z={f0.get('zScore')}$; "
                 f"$\\quad$ bigram $z={p0.get('zScore')}$ \\\\".replace("None", "\\varnothing"))
        o.append(f"$\\Wk_i$ & $|\\Wk_i|={len(T)}$, $\\quad"
                 + "\\;".join(f"\\tau_{{{j}}}" for j in range(1, len(T) + 1)) + r"$ \\")
        if qv:
            # reader names carry underscores (ibn_kathir) which are subscripts in math
            # mode; an extra closing brace here previously broke the compile
            rd = ",\\;".join(sorted(qv)).replace("_", "\\_")
            ty = "/".join(sorted({d.get("type", "") for d in qv.values()})).replace("_", "\\_")
            o.append(f"$\\Qc_i$ & $\\{{{rd}\\}}\\times\\{{{ty}\\}}$ \\\\")
        else:
            o.append(r"$\Qc_i$ & $\bot$ \\")
        o.append(f"$\\sigma_i$ & ${1 if ab.get('has_specific_sabab') else 0}$ \\\\")
        o.append(f"$E_i$ & $\\deg^{{\\mathrm{{out}}}}={deg.get('out', 0)}$, "
                 f"$\\deg^{{\\mathrm{{in}}}}={deg.get('in', 0)}$ \\\\")
        o.append(f"$\\Omega_i$ & $\\langle$ " +
                 ", ".join(_sym(x) for x in ((l3.get("residualOmega") or {}).get("positionsRecorded") or [])) +
                 r" $\rangle$ \\" if (l3.get("residualOmega") or {}).get("positionsRecorded")
                 else r"$\Omega_i$ & $\varnothing$ \\")
        o.append(f"$\\mathbf{{d}}_i$ & $({','.join(dvec)})$ \\\\")
        o.append(r"\bottomrule\end{longtable}}\end{minipage}\vspace{0.3em}")

    o += [
        # no prose footer: the notation table defines the symbols, and this document is
        # mathematics. The prose caveats live in MODEL.md, not here.
        r"\end{document}",
    ]

    tex = _OUT / "CQRF_BAQARAH_002_1-10_MATH.tex"
    tex.write_text("\n".join(o), encoding="utf-8")
    print(f"wrote {tex.relative_to(_ROOT)} ({len(o)} lines)")
    try:
        subprocess.run(["tectonic", str(tex)], cwd=_OUT, check=True, capture_output=True,
                       timeout=600)
        pdf = _OUT / "CQRF_BAQARAH_002_1-10_MATH.pdf"
        print(f"compiled -> {pdf.relative_to(_ROOT)} ({pdf.stat().st_size:,} bytes)")
    except FileNotFoundError:
        print("tectonic not found", file=sys.stderr)
    except subprocess.CalledProcessError as e:
        print("tectonic failed:\n" + e.stderr.decode()[-1500:], file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
