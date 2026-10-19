"""Render al-Baqarah 2:1-10 across EVERY dimension, in one document.

    python3 -m cqrf.tools.render_full        # -> research/science/ops/artifacts/output/CQRF_BAQARAH_002_1-10_ALL_DIMENSIONS.pdf

One block per verse, one row per dimension, with a value or an explicit ABSENT. The
document shows what is there and names what is not.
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

from research.cqrf.core import dimensions as dm   # noqa: E402

_ESC = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}", "<": r"\textless{}", ">": r"\textgreater{}"}


def esc(s: Any) -> str:
    return "".join(_ESC.get(c, c) for c in str(s))


def ar(s: Any) -> str:
    return r"\ar{" + str(s) + r"}"


def v1(x: Any, unit: str = "") -> str:
    """A value or a dash. A bare None inside $...$ renders as italic letters -- the
    permutation null's z is undefined for a 3-letter verse, and printed as "N one"."""
    return "---" if x is None else f"{x}{unit}"


def _load(p: Path) -> Any:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def per_verse_rows(vk: str, rec: Dict, meta: Dict, qiraat: Dict, asbab: Dict,
                   degrees: Dict, dimrow: Dict) -> List[tuple]:
    """(dimension, value) for one verse — every dimension, or ABSENT with a reason."""
    m = rec["level4_auxiliaryMetrics"]
    l1, l2, l3 = (rec["level1_textualFoundation"], rec["level2_classicalScholarship"],
                  rec["level3_methodology"])
    lf = m["letterFunctionals"]
    rp = m.get("rootProfile") or {}
    q = m.get("quantumProfile") or {}
    wp = m.get("wordProfile") or {}
    nb = m.get("nullBaselines") or {}
    recp = l2.get("reception") or {}
    qv = (qiraat.get(vk) or {}).get("variants") or {}
    ab = asbab.get(vk) or {}
    rc = (meta.get(vk) or {}).get("revelation_context") or {}
    deg = degrees.get(vk) or {}

    R: List[tuple] = []
    R.append(("text", ar(l1["textUthmani"].strip())))
    R.append(("translation (Saheeh Intl.)", esc(l1.get("translation", ""))[:150]))
    R.append(("revelation", f"{esc(rc.get('revelation_place'))} · order {rc.get('revelation_order')}"))
    R.append(("letters", f"$\\ell={lf['ell']}$, $\\alpha={lf['alpha']}$, "
                         f"$S_{{\\mathrm{{letter}}}}=({lf['ell']},{lf['alpha']})$"))
    R.append(("n-gram lift", f"$\\Phi_n$: {m['ngramProfile']['distinctGrams']} distinct bigrams"))
    R.append(("parikh", f"support {len(m['parikh']['nonzero'])} · digest {esc(m['parikh']['digest'][:12])}"))
    if rp.get("defined"):
        R.append(("roots ($\\pi_R$)", f"{rp['rootTokens']} tokens: " +
                  " · ".join(ar(x) for x in rp["sequence"]) +
                  f"  ({rp['rootBigrams']} root bigrams)"))
    else:
        R.append(("roots ($\\pi_R$)", "\\emph{absent — non-lexical opening}"))
    if q.get("defined"):
        R.append(("quantum ($\\rho$)", f"$S(\\rho)={q['vonNeumannEntropy']}$, purity {q['purity']}, "
                                       f"gap {q['spectralGap']}, CHSH $|S|={q['chsh']['absS']}$"))
    else:
        R.append(("quantum ($\\rho$)", "\\emph{absent — too short for a transition operator}"))
    if wp.get("defined"):
        R.append(("word combinatorics", f"squares {wp['distinctSquares']}, runs {wp['runs']}, "
                                        f"max exp {wp['maxExponent']}, palindromes "
                                        f"{wp['distinctPalindromes']}, abelian sq {wp['abelianSquares']}"))
    else:
        R.append(("word combinatorics", "\\emph{absent — too short}"))
    f0, p0 = nb.get("frequency") or {}, nb.get("permutation") or {}
    # values in TEXT mode: inside $...$ a dash renders as three minus signs and a None
    # as italic letters ("N one")
    R.append(("null contrast", f"$\\alpha$ pct {v1(f0.get('percentile'))} "
                               f"(z = {v1(f0.get('zScore'))}) · bigram z = {v1(p0.get('zScore'))}"))
    R.append(("reception", f"{esc(recp.get('status'))} · {len(recp.get('worksPresent') or [])} works · "
                           f"asb\\=ab {'yes' if recp.get('asbab') else 'no'}"))
    R.append(("citations (located)", f"{len(l2.get('classicalTafsir') or [])} works"))
    R.append(("citations out / in", f"{deg.get('out', 0)} / {deg.get('in', 0)}"))
    if qv:
        R.append(("qir\\=a'\\=at", f"{len(qv)} differing: {esc(', '.join(sorted(qv)))} "
                                   f"({esc('/'.join(sorted({d.get('type','') for d in qv.values()})))})"))
    else:
        R.append(("qir\\=a'\\=at", "\\emph{unverified — no source consulted for this verse}"))
    R.append(("theme", esc(ab.get("theme", "-"))))
    R.append(("specific sabab", "yes" if ab.get("has_specific_sabab") else "no"))
    R.append(("$\\Omega$ positions", esc(", ".join((l3.get("residualOmega") or {})
                                                   .get("positionsRecorded") or []) or "---")))
    return R


def main() -> None:
    records = []
    for f in sorted(glob.glob(str(_DATA / "surah_*_cqrf.json"))):
        records += _load(Path(f)).get("records", [])
    by = {r["verseKey"]: r for r in records}
    meta = {v["verse_key"]: v for v in _load(_ROOT / "corpus" / "verses_raw.json")}
    qiraat = (_load(_ROOT / "corpus" / "qiraat_variants_selected.json") or {}).get("variants", {})
    asbab = (_load(_ROOT / "corpus" / "asbab_corpus.json") or {}).get("entries", {})
    mined = _load(_DATA / "source_mining.json")
    degrees = (mined.get("crossReferences") or {}).get("degrees") or {}
    dmat = (_load(_DATA / "dimension_matrix.json") or {}).get("matrix") or {}
    cov = (_load(_DATA / "dimension_matrix.json") or {}).get("coverage") or {}

    ds_sha = _load(_DATA / "surah_002_1_286_cqrf.json").get("manifest", {}).get("datasetSha256", "")

    o: List[str] = [
        r"\documentclass[10pt,a4paper]{article}",
        r"\usepackage{fontspec}",
        r"\newfontfamily\arabicfont[Script=Arabic,Path=/System/Library/Fonts/Supplemental/]{Damascus.ttc}",
        r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage{longtable}\usepackage{array}",
        r"\usepackage[margin=14mm]{geometry}\usepackage[hidelinks]{hyperref}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{0.2em}\sloppy",
        r"\newcommand{\ar}[1]{{\arabicfont #1}}",
        r"\begin{document}",
        r"{\large\bfseries al-Baqarah 2:1--2:10 --- every dimension}\par\vspace{0.1em}",
        r"{\small mathematical, morphological, transmission and structural renderings of ten verses}\par",
        r"{\footnotesize dataset \texttt{" + esc(ds_sha[:32]) + r"} · 18 dimensions declared, "
        + str(cov.get("dimensionsWithData", "?")) + r" carrying data, "
        + str(cov.get("dimensionsAbsent", "?")) + r" named absent}\par",
        r"\vspace{0.25em}\noindent\rule{\textwidth}{0.8pt}\par\vspace{0.3em}",
        r"\section*{The 18 dimensions, with measured coverage}",
        r"{\footnotesize\begin{longtable}{@{}p{4.4cm}p{2.0cm}rr@{}}\toprule",
        r"\textbf{dimension} & \textbf{kind} & \textbf{verses} & \textbf{share} \\ \midrule",
    ]
    for d, v in (cov.get("perDimension") or {}).items():
        if v["kind"] == "absent":
            o.append(f"\\texttt{{{esc(d)}}} & \\emph{{absent}} & --- & \\emph{{{esc(v['reason'][:44])}}} \\\\")
        else:
            o.append(f"\\texttt{{{esc(d)}}} & {esc(v['kind'])} & {v['covered']:,} & "
                     f"{v['share']*100:.1f}\\% \\\\")
    o += [r"\bottomrule\end{longtable}}",
          r"\vspace{0.2em}{\footnotesize\emph{An absent dimension is named with its reason, "
          r"never zero-filled: a zero would read as ``measured, and nothing there''.}}",
          r"\vspace{0.4em}\section*{2:1--2:10, verse by verse, dimension by dimension}"]

    for i in range(1, 11):
        vk = f"2:{i}"
        rec = by.get(vk)
        if not rec:
            continue
        o += [r"\vspace{0.3em}\noindent\textbf{" + esc(vk.replace(":", "/")) + r"}\quad"
              + ar(rec["level1_textualFoundation"]["textUthmani"].strip()) + r"\par\vspace{0.1em}",
              r"{\footnotesize\begin{longtable}{@{}p{3.6cm}p{12.4cm}@{}}\toprule"]
        for dim, val in per_verse_rows(vk, rec, meta, qiraat, asbab, degrees, dmat.get(vk) or {}):
            # `dim` carries intentional LaTeX ($\pi_R$, $\rho$, $\Omega$) — never escaped,
            # never wrapped in \texttt, which would suppress math mode
            o.append(f"{dim} & {val} \\\\")
        o += [r"\bottomrule\end{longtable}}"]
    o += [
        r"\vspace{0.4em}\noindent\rule{\textwidth}{0.6pt}\par\vspace{0.2em}",
        r"{\footnotesize Each dimension is a relation on verses and therefore has an "
        r"incidence representation; the corpus is a multiplex. Coverage is measured. "
        r"$S_{\mathrm{letter}}$ never includes meaning; the words of this document are "
        r"mathematics and retrieved citation, nothing else. \"Quantum\" names a branch of "
        r"linear algebra: no verse is a quantum system.}\par",
        r"{\footnotesize Qur'an 18:109 --- \emph{If the ocean were ink for the Words of my "
        r"Lord, it would run out before the Words of my Lord were finished.}}\par",
        r"\end{document}",
    ]

    tex = _OUT / "CQRF_BAQARAH_002_1-10_ALL_DIMENSIONS.tex"
    tex.write_text("\n".join(o), encoding="utf-8")
    print(f"wrote {tex.relative_to(_ROOT)} ({len(o)} lines)")
    try:
        subprocess.run(["tectonic", str(tex)], cwd=_OUT, check=True, capture_output=True,
                       timeout=600)
        pdf = _OUT / "CQRF_BAQARAH_002_1-10_ALL_DIMENSIONS.pdf"
        print(f"compiled -> {pdf.relative_to(_ROOT)} ({pdf.stat().st_size:,} bytes)")
    except FileNotFoundError:
        print("tectonic not found; LaTeX written but not compiled", file=sys.stderr)
    except subprocess.CalledProcessError as e:
        print("tectonic failed:\n" + e.stderr.decode()[-2000:], file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
