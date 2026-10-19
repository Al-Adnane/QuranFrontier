"""Render the al-Baqarah index PDF from the CQRF dataset.

Single source of truth: this reads ``cqrf/data/surah_002_1_286_cqrf.json`` (and the
Level-2 span store), so the document inherits the tri-state qirāʾāt, the neutral Ω,
the per-claim dalālah, the sourced revelation place, the located citations and the
model ledger — instead of a second, drifting copy of the model living in a JSON-LD.

    python3 -m cqrf.tools.render_pdf 2 1 10

Writes ``research/science/ops/artifacts/output/CQRF_BAQARAH_2_1-10.pdf`` (LaTeX intermediate kept alongside).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

_ROOT = Path(__file__).resolve().parents[2]
_OUT = _ROOT / "output"
DATA = _ROOT / "cqrf" / "data"

from research.cqrf.core.model import DISCIPLINES, SCOPE_NOTICE   # noqa: E402
from research.cqrf.tools.build_corpus import _EDITIONS           # noqa: E402

_ESC = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}", "<": r"\textless{}", ">": r"\textgreater{}"}


def esc(s: Any) -> str:
    return "".join(_ESC.get(c, c) for c in str(s))


def ar(s: Any) -> str:
    return r"\ar{" + str(s) + "}"


def _u(s: Any, n: int = 34) -> str:
    """A short monospace URL for a citation."""
    return r"\url{" + str(s) + "}" if s else "---"


def preamble() -> List[str]:
    return [
        r"\documentclass[10pt,a4paper]{article}",
        r"\usepackage{fontspec}",
        r"\newfontfamily\arabicfont[Script=Arabic,Path=/System/Library/Fonts/Supplemental/]{Damascus.ttc}",
        r"\usepackage{amsmath,amssymb}\usepackage{booktabs}\usepackage{longtable}",
        r"\usepackage[margin=15mm]{geometry}\usepackage[hidelinks]{hyperref}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{0.22em}\sloppy",
        r"\newcommand{\ar}[1]{{\arabicfont #1}}",
        r"\newcommand{\F}[1]{\mathrm{#1}}",
        r"\newcommand{\code}[1]{{\footnotesize\ttfamily #1}}",
        r"\begin{document}",
    ]


def header(doc: Dict) -> List[str]:
    m = doc["manifest"]
    return [
        r"{\large\bfseries Computational Qur'anic Research Framework (CQRF)}\par\vspace{0.1em}",
        r"{\small al-Baqarah 2:1--2:10 --- a computational research index}\par\vspace{0.2em}",
        r"{\footnotesize generated from \code{surah\_002\_1\_286\_cqrf.json}, "
        r"dataset \code{" + esc(m["datasetSha256"][:24]) + r"} (records are hash-pinned)}\par",
        r"\vspace{0.25em}\noindent\rule{\textwidth}{0.8pt}\par\vspace{0.2em}",
        r"\noindent\textbf{Disclaimer.} Auxiliary research index. NOT tafs\=ir, NOT a religious "
        r"authority, and it does NOT formalize Qur'anic meaning or divine intent.\par",
        r"\vspace{0.2em}\noindent\textbf{Scope.} " + esc(SCOPE_NOTICE) + r"\par",
        r"\vspace{0.2em}\noindent\rule{\textwidth}{0.8pt}\par\vspace{0.4em}",
    ]


def model_section(doc: Dict) -> List[str]:
    mod = doc["manifest"]["model"]
    o = [r"\section*{0\quad The model}", r"{\small",
         r"\textbf{Maps.} $\nu:\text{Text}\to\Sigma_{28}^{*}$;\quad "
         r"$\pi(w)=\sum_k e_{w_k}\in\mathbb{N}^{28}$ (Parikh, a monoid homomorphism);\quad "
         r"$\mathbf{v}=\pi(\nu(a))$;\\",
         r"$\ell=\mathbf{1}\!\cdot\!\mathbf{v}$;\quad $\alpha=A\!\cdot\!\mathbf{v}$;\quad "
         r"$S_{\text{letter}}=(\ell,\alpha)=L\mathbf{v}$, $L=[\mathbf{1};A]:\mathbb{Q}^{28}\to\mathbb{Q}^{2}$.\\",
         r"\textbf{Two monoids, kept apart.} $W_{\text{word}}=|\tau(a)|$ counts \emph{words}; it is "
         r"\emph{not} a functional of $\mathbf{v}$ and is reported separately, never inside $S_{\text{letter}}$.\\",
         r"\textbf{Identity.} " + esc(mod["identityNotice"]) + r"}", ]
    r = mod["rank"]
    o += [r"{\small\textbf{Structure.} $\operatorname{rank}L=" + str(r["rank"]) +
          r"$, $\dim\ker L=" + str(r["kernel_dim"]) + r"$ (witness $A(" + esc(r["witness"]["A_min_letter"]) +
          r")=" + str(r["witness"]["A_min"]) + r"$, $A(" + esc(r["witness"]["A_max_letter"]) +
          r")=" + str(r["witness"]["A_max"]) + r"$). So $S_{\text{letter}}$ fixes at most a "
          r"2-dimensional slice of the 28-dimensional letter distribution --- it is \emph{not} "
          r"injective and \emph{not} a fingerprint. $\alpha$ moves by up to $\pm" +
          str(mod["alphaSensitivity"]["alpha_max_per_letter"]) + r"$ per letter while $\ell$ moves "
          r"by $\pm1$.}\par\vspace{0.2em}"]
    o += [r"{\small\textbf{Ledger.} every shipped quantity is tagged: " +
          ", ".join(r"\code{" + esc(k) + r"}=" + esc(v) for k, v in mod["ledger"].items()) + r".\par}",
          r"\vspace{0.2em}{\small\textbf{Claims} (each has a passing test):}\par",
          r"{\footnotesize\begin{longtable}{@{}p{0.5cm}p{14.6cm}@{}}\toprule",
          r"\textbf{ID} & \textbf{statement} \\ \midrule"]
    for c in mod["claims"]:
        o.append(r"\code{" + esc(c["id"]) + r"} & " + esc(c["statement"]) + r" \\")
    o += [r"\bottomrule\end{longtable}}", r"\vspace{0.3em}"]
    return o


def sources_section(doc: Dict, spans: Dict) -> List[str]:
    lc = doc["manifest"].get("level2Coverage") or {}
    o = [r"\section*{1\quad Level-2 sources (verbatim, located)}",
         r"{\small Retrieved commentary is stored and cited; CQRF never generates or "
         r"paraphrases tafs\=ir. Each span carries a locator, a citation URL and a content "
         r"SHA-256. \emph{Grouped-commentary works return one passage for a run of verses}, "
         r"so the distinct-span count is the honest measure of retrieved commentary.}\par\vspace{0.2em}",
         r"{\footnotesize\begin{longtable}{@{}p{3.6cm}p{4.0cm}p{2.6cm}rrr@{}}\toprule",
         r"\textbf{work} & \textbf{author} & \textbf{discipline} & \textbf{verses} & "
         r"\textbf{distinct} & \textbf{shared} \\ \midrule"]
    for ed, by_verse in sorted(spans.items()):
        sch, work, _t, disc = _EDITIONS.get(ed, (ed, ed, "", None))
        cov = (lc.get("perEdition") or {}).get(ed, {})
        o.append(f"{esc(work)} & {esc(sch)} & \\code{{{esc(disc or ed)}}} & "
                 f"{len(by_verse)} & {cov.get('distinct', '--')} & {cov.get('passageShared', 0)} \\\\")
    if lc:
        o.append(r"\midrule\multicolumn{3}{@{}l}{\emph{total}} & 286 & " +
                 str(lc["distinctSpans"]) + r" & " +
                 str(lc["citations"] - lc["distinctSpans"]) + r" \\")
    o += [r"\bottomrule\end{longtable}}", r"\vspace{0.3em}"]
    return o


def coverage_section(doc: Dict) -> List[str]:
    cov = doc["manifest"]["disciplineCoverage"]
    o = [r"\section*{2\quad ʿUlūm al-Qurʾān coverage (measured)}",
         r"{\small Twenty disciplines, three tiers. A discipline is \emph{covered} only where a "
         r"citation is tagged with it; \emph{partial} means a proxy exists but the discipline does "
         r"not; \emph{absent} is declared. This is not an exhaustive treatment and cannot be "
         r"(18:109, 31:27).}\par\vspace{0.2em}",
         r"{\footnotesize\begin{longtable}{@{}p{4.4cm}p{1.8cm}p{1.3cm}rp{6.9cm}@{}}\toprule",
         r"\textbf{discipline} & \textbf{tier} & \textbf{status} & \textbf{v.} & \textbf{how} \\ \midrule"]
    for d in DISCIPLINES:
        v = cov["disciplines"][d["id"]]
        o.append(f"{esc(v['name'])} & {esc(v['tier'])} & \\code{{{esc(v['status'])}}} & "
                 f"{v['verses']} & {esc(v['how'])} \\\\")
    o += [r"\bottomrule\end{longtable}}", r"\vspace{0.3em}"]
    return o


def contrast_section(doc: Dict) -> List[str]:
    ns = doc["manifest"].get("nullSummary") or {}
    rs = doc["manifest"].get("receptionSummary") or {}
    f, p = ns.get("frequencyNull") or {}, ns.get("permutationNull") or {}
    o = [r"\section*{3\quad Contrast: null baselines and reception}",
         r"{\small A structural number means nothing without a baseline, and a baseline "
         r"that returns a constant is a tautology. Both below are reported with the check "
         r"that they discriminate.}\par\vspace{0.2em}",
         r"{\footnotesize\begin{longtable}{@{}p{4.6cm}p{10.2cm}@{}}\toprule",
         r"\textbf{baseline} & \textbf{result} \\ \midrule",
         r"frequency null (letter mix, for $\ell,\alpha$) & "
         r"percentile median " + str(f.get("percentileMedian")) + r", p25 " +
         str(f.get("percentileP25")) + r", p75 " + str(f.get("percentileP75")) +
         r"; below p05 " + str(f.get("fractionBelowP05")) + r"; calibrated " +
         r"\code{" + str(f.get("calibrated")) + r"} \\",
         r"permutation null (order, for bigram entropy) & percentile "
         r"\emph{saturated} (natural text is more ordered than its shuffle); z-score "
         r"median " + str(p.get("zScoreMedian")) + r" varies — use z \\",
         r"reception: status & \\code{" + esc(next(iter(rs.get("statusCounts") or {"-": 0}))) +
         r"} for all " + str(rs.get("verses")) + r" verses — \\emph{constant}, reported as such \\",
         r"reception: per-discipline & discriminates: " + esc(str(rs.get("discriminates"))) +
         r" — " + esc(", ".join(f"{k}={v}" for k, v in (rs.get("discriminatingDisciplines") or {}).items())) +
         r" \\",
         r"\bottomrule\end{longtable}}",
         r"{\footnotesize\emph{Reception records which works are present and which "
         r"disciplines are silent. It does not adjudicate scholarly disagreement "
         r"(ikhtil\=af), which is a judgement over meaning, not a string comparison.}}\par",
         r"\vspace{0.3em}"]
    return o


def verse_section(doc: Dict, a: int, b: int) -> List[str]:
    recs = [r for r in doc["records"] if a <= int(r["verseKey"].split(":")[1]) <= b]
    o = [r"\section*{4\quad Per-verse index}", r"\vspace{0.2em}"]
    for r in recs:
        l1, l2, l3, l4 = (r["level1_textualFoundation"], r["level2_classicalScholarship"],
                          r["level3_methodology"], r["level4_auxiliaryMetrics"])
        lf, pk = l4["letterFunctionals"], l4["parikh"]
        o += [r"\noindent\textbf{" + esc(r["verseKey"].replace(":", "/")) + r"}\quad " +
              ar(l1["textUthmani"].strip()) + r"\par",
              r"{\footnotesize\itshape " + esc(l1.get("translation", "")) + r"}\par",
              r"{\footnotesize"]
        o.append(r"\textbf{L1} qir\=a'ah: " + esc(l1["primaryQiraah"]) + r"; revelation: " +
                 esc(l1["revelationType"]) + r"; qirāʾāt (20 riwāyāt): " +
                 r"\code{differs}=" + str(l1["qiraatSummary"]["differs"]) +
                 r", \code{agrees}=" + str(l1["qiraatSummary"]["agrees"]) +
                 r", \code{unverified}=" + str(l1["qiraatSummary"]["unverified"]) +
                 r" \emph{(unverified $\ne$ agrees)}.\\")
        o.append(r"\textbf{L2} citations (" + str(len(l2["classicalTafsir"])) + r", all located):\\")
        for c in l2["classicalTafsir"]:
            o.append(r"\hspace*{1em}\code{" + esc(c["editionId"]) + r"} " + esc(c["scholarName"]) +
                     r" --- " + esc(c["workTitle"]) + r", loc \code{" + esc(c["locator"]) + r"}" +
                     (r"" if c.get("verseSpecific") else
                      r" \emph{(grouped passage; source attributes it to " +
                      esc(str(c.get("attributedTo"))) + r")}") +
                     r", " + str(c["contentChars"]) + r" chars, sha \code{" +
                     esc(str(c["contentSha256"])[:10]) + r"}, naskh " + esc(c["naskhStatus"]) + r"\\")
        for ab in (l2.get("asbabCitations") or []):
            o.append(r"\hspace*{1em}\code{asb\=ab} " + esc(ab["sourceWork"]) + r", loc " +
                     esc(ab["locator"]) + r", " + str(ab["chars"]) + r" chars \emph{(verbatim)}\\" )
        if not l2["classicalTafsir"] and not l2.get("asbabCitations"):
            o.append(r"\hspace*{1em}none retrieved for this verse\\")
        rec = l2.get("reception") or {}
        if rec:
            o.append(r"\textbf{reception} " + esc(rec.get("status", "")) + r"; works "
                     + str(len(rec.get("worksPresent") or [])) + r"; asb\=ab "
                     + esc((rec.get("perDiscipline") or {}).get("asbab", "-")) + r"; ghar\=ib "
                     + esc((rec.get("perDiscipline") or {}).get("gharib", "-")) + r"\\")
        rc = l3.get("rhetoricalCitations") or []
        o.append(r"\textbf{L3} rhetoric: " + (r"cited from " + esc(rc[0]["scholarName"]) +
                 r" (\code{" + esc(rc[0]["editionId"]) + r"})" if rc else "none") +
                 r"; $\Omega$ positions: " +
                 (r"\code{" + r"},\code{".join(esc(p) for p in l3["residualOmega"]["positionsRecorded"]) + r"}"
                  if l3["residualOmega"]["positionsRecorded"] else "---") +
                 r", normative stance \code{" + esc(l3["residualOmega"]["normativeStance"]) + r"}"
                 r"; dalālah claims: " + str(len(l3["dalalahClaims"])) + r" (empty by design)\\")
        emb = l4.get("vectorEmbedding") or {}
        o.append(r"\textbf{L4} $S_{\text{letter}}=(\ell,\alpha)=(" + str(lf["ell"]) + r"," +
                 str(lf["alpha"]) + r")$; parikh digest \code{" + esc(pk["digest"][:12]) + r"}; " +
                 "letters " + str(l4["letterCount_sigma28"]) + r", words " + str(l4["wordCount"]) +
                 r"; roots " + (", ".join(r"\ar{" + x + "}" for x in l4["morphologicalRoots"][:8]) or "---") +
                 (r" (\emph{undefined: " + esc(emb.get("reason", "")) + r"})" if not emb.get("defined")
                  else r"; embedding $\to$ " + esc(emb["surface"]["nearest_group"]) + r" "
                  r"(cos $M$=" + str(emb["surface"]["cosine_to_M"]) + r", $K$=" +
                  str(emb["surface"]["cosine_to_K"]) + r", $N$=" + str(emb["surface"]["cosine_to_N"]) + r")") +
                 r"; nulls: $\alpha$ pct " + str((l4.get("nullBaselines") or {}).get("frequency", {}).get("percentile"))
                 + r" (z " + str((l4.get("nullBaselines") or {}).get("frequency", {}).get("zScore")) + r"), bigram z "
                 + str((l4.get("nullBaselines") or {}).get("permutation", {}).get("zScore")) + r"\\")
        o += [r"}", r"\vspace{0.25em}\noindent\rule{\textwidth}{0.3pt}\par\vspace{0.2em}"]
    return o


def footer() -> List[str]:
    return [
        r"\vspace{0.4em}\noindent\rule{\textwidth}{0.6pt}\par\vspace{0.2em}",
        r"{\footnotesize CQRF \code{1.1.0} $\cdot$ auxiliary indexing only $\cdot$ Abjad is "
        r"historical scribal notation, no theological authority $\cdot$ $S$ never includes "
        r"meaning, \emph{ḥukm}, or spiritual scores $\cdot$ every interpretive field is a "
        r"citation requiring classical verification.}\par",
        r"{\footnotesize Qur'an 18:109 --- \emph{If the ocean were ink for the Words of my Lord, "
        r"it would run out before the Words of my Lord were finished.}}\par",
        r"\end{document}",
    ]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("surah", type=int, nargs="?", default=2)
    ap.add_argument("start", type=int, nargs="?", default=1)
    ap.add_argument("end", type=int, nargs="?", default=10)
    ns = ap.parse_args()

    src = DATA / f"surah_{ns.surah:03d}_1_286_cqrf.json"
    if not src.exists():
        src = DATA / f"surah_{ns.surah:03d}_1_{ns.end}_cqrf.json"
    doc = json.loads(src.read_text(encoding="utf-8"))
    spans = {}
    sp_file = _OUT / f"tafsir_spans_{ns.surah:03d}.json"
    if sp_file.exists():
        spans = json.loads(sp_file.read_text(encoding="utf-8")).get("spans") or {}

    tex: List[str] = []
    tex += preamble()
    tex += header(doc)
    tex += model_section(doc)
    if spans:
        tex += sources_section(doc, spans)
    tex += coverage_section(doc)
    tex += contrast_section(doc)
    tex += verse_section(doc, ns.start, ns.end)
    tex += footer()

    stem = f"CQRF_v5_BAQARAH_{ns.surah:03d}_{ns.start}-{ns.end}"
    tex_path = _OUT / f"{stem}.tex"
    tex_path.write_text("\n".join(tex), encoding="utf-8")
    print(f"wrote {tex_path.relative_to(_ROOT)} ({len(tex)} lines)")

    try:
        subprocess.run(["tectonic", str(tex_path)], cwd=_OUT, check=True,
                       capture_output=True, timeout=600)
        pdf = _OUT / f"{stem}.pdf"
        print(f"compiled -> {pdf.relative_to(_ROOT)}  ({pdf.stat().st_size:,} bytes)")
    except FileNotFoundError:
        print("tectonic not found; LaTeX written but not compiled", file=sys.stderr)
    except subprocess.CalledProcessError as e:
        print("tectonic failed:\n" + e.stderr.decode()[-2500:], file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
