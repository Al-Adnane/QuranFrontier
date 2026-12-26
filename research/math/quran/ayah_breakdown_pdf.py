#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render the per-ayah breakdown of a surah to a LaTeX document (then PDF).

Reads the per-ayah records from :mod:`research.math.quran.ayah_breakdown`
and writes ``research/science/ops/artifacts/output/SURAH_<n>_AYAH_BREAKDOWN.tex``: a landscape long table of
every numeric layer per ayah, plus a portrait table of the asbab period/theme,
plus the meanings.

Text is sanitised to ASCII Latin so the document compiles with the bundled
Latin Modern fonts (no Unicode/Arabic font dependency).
"""

from __future__ import annotations

import sys
import unicodedata
from pathlib import Path
from typing import List

from ._paths import ROOT as _ROOT
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math.quran.ayah_breakdown import (  # noqa: E402
    AyahRecord,
    build_surah_ayahs,
    summarise,
)

_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"

_PUNCT = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u02bf": "'", "\u02be": "'", "\u02bb": "'", "\u02bc": "'",
    "\u2013": "-", "\u2014": "-", "\u2026": "...",
}


def tex_safe(s: str) -> str:
    """ASCII-fold and LaTeX-escape a string."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = "".join(_PUNCT.get(c, c) for c in s)
    s = "".join(c if ord(c) < 128 else "" for c in s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"),
                 ("$", r"\$"), ("#", r"\#"), ("_", r"\_"),
                 ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
                 ("^", r"\textasciicircum{}")):
        s = s.replace(a, b)
    return s


def render(records: List[AyahRecord], surah: int, name_en: str) -> str:
    s = summarise(records)
    L: List[str] = []
    L.append(r"\documentclass[9pt,a4paper]{article}")
    L.append(r"\usepackage[T1]{fontenc}\usepackage{lmodern}")
    L.append(r"\usepackage{longtable}\usepackage{array}\usepackage{booktabs}")
    L.append(r"\usepackage[landscape,margin=14mm]{geometry}")
    L.append(r"\usepackage{hyperref}")
    L.append(r"\hypersetup{pdftitle={Surah %d %s - per-ayah breakdown},pdfauthor={QuranFrontier}}"
             % (surah, tex_safe(name_en)))
    L.append(r"\setlength{\LTcapwidth}{\textwidth}")
    L.append(r"\setlength{\tabcolsep}{3pt}")
    L.append(r"\renewcommand{\arraystretch}{1.05}")
    L.append(r"\begin{document}")
    L.append(r"\section*{Surah %d (%s) --- per-ayah mathematical breakdown}" % (surah, tex_safe(name_en)))
    L.append(
        r"\noindent\footnotesize Each row is one ayah. "
        r"\textbf{W}=words, \textbf{L}=letters (28-letter alphabet), "
        r"\textbf{Abj}=Abjad value of the normalized Arabic text, "
        r"\textbf{Rt}=distinct roots, \textbf{Fd}=distinct semantic fields, "
        r"\textbf{Cl}=verse cluster, \textbf{Qr}=documented qiraat variant readings, "
        r"\textbf{Tf}=tafsir entries (synthetic --- see note). "
        r"Surah totals: %d ayahs, %s words, %s letters, abjad %s."
        % (s["ayahs"], f"{s['words']:,}", f"{s['letters']:,}", f"{s['abjad']:,}")
    )
    L.append(r"\vspace{0.4em}")
    L.append("")
    L.append(r"\begin{longtable}{@{}r r r r r r r r r p{\dimexpr\textwidth-66mm\relax}@{}}")
    L.append(r"\toprule")
    L.append(r"\textbf{\#} & \textbf{W} & \textbf{L} & \textbf{Abj} & \textbf{Rt} & "
             r"\textbf{Fd} & \textbf{Cl} & \textbf{Qr} & \textbf{Tf} & \textbf{Meaning} \\")
    L.append(r"\midrule")
    L.append(r"\endfirsthead")
    L.append(r"\toprule")
    L.append(r"\textbf{\#} & \textbf{W} & \textbf{L} & \textbf{Abj} & \textbf{Rt} & "
             r"\textbf{Fd} & \textbf{Cl} & \textbf{Qr} & \textbf{Tf} & \textbf{Meaning} \\")
    L.append(r"\midrule")
    L.append(r"\endhead")
    L.append(r"\bottomrule")
    L.append(r"\endfoot")
    for r in records:
        cl = "" if r.cluster is None else str(r.cluster)
        L.append(
            f"{r.ayah} & {r.words} & {r.letters} & {r.abjad:,} & {r.roots} & "
            f"{'--' if r.fields is None else r.fields} & {cl} & {r.qiraat_variants} & {r.tafsir_entries} & "
            f"{tex_safe(r.meaning)} \\\\"
        )
    L.append(r"\bottomrule")
    L.append(r"\end{longtable}")

    L.append(r"\vspace{1em}")
    L.append(r"\section*{Asb\=ab al-nuz\=ul --- period and theme per ayah}")
    L.append(r"\begin{longtable}{@{}r l p{\dimexpr\textwidth-36mm\relax}@{}}")
    L.append(r"\toprule")
    L.append(r"\textbf{\#} & \textbf{Period} & \textbf{Theme} \\")
    L.append(r"\midrule")
    L.append(r"\endhead")
    L.append(r"\bottomrule")
    L.append(r"\endfoot")
    for r in records:
        flag = r"\textsuperscript{*}" if r.has_specific_sabab else ""
        period = tex_safe(r.asbab_period) + flag
        L.append(f"{r.ayah} & {period} & {tex_safe(r.asbab_theme)} \\\\")
    L.append(r"\bottomrule")
    L.append(r"\end{longtable}")
    L.append(r"\vspace{0.5em}")
    L.append(r"\noindent\footnotesize\textsuperscript{*}verse carries a "
             r"documented specific occasion of revelation (asbab).")
    L.append(r"\vspace{1em}")
    L.append(r"\section*{Notes on data provenance}")
    L.append(r"\begin{itemize}\footnotesize")
    L.append(r"\item \textbf{Words / letters / Abjad} are computed from "
             r"\texttt{corpus/normalized\_quran\_searchable.json}; Abjad sums the "
             r"classical al-Hisab values of the normalized letters (MODEL tier).")
    L.append(r"\item \textbf{Roots / semantic fields} come from "
             r"\texttt{corpus/word\_corpus.json} (the corpus's own annotations).")
    L.append(r"\item \textbf{Qiraat} counts documented variant readings per verse "
             r"from \texttt{corpus/qiraat\_variants\_selected.json} (Hafs baseline).")
    L.append(r"\item \textbf{Tafsir count is SYNTHETIC and must not be treated as "
             r"authentic tafsir.} The repository's \texttt{normalized\_tafsir.json} "
             r"contains 50{,}000 entries of which 49{,}997 are "
             r"\texttt{source==generated} placeholders (e.g. ``Commentary on 1:1''); "
             r"only 3 are real classical tafsir. The count is shown only for "
             r"completeness.")
    L.append(r"\item \textbf{Asbab} period/theme come from "
             r"\texttt{corpus/asbab\_corpus.json}, which classifies all 6{,}236 "
             r"verses by period and theme and flags the %d verses with a documented "
             r"specific occasion." % s["asbab_specific"])
    L.append(r"\end{itemize}")
    L.append(r"\end{document}")
    return "\n".join(L) + "\n"


def main(surah: int = 2) -> None:
    records = build_surah_ayahs(surah)
    # surah name from chapter metadata
    import json
    chapters = {c["number"]: c for c in json.loads(
        (_ROOT / "data" / "corpus" / "chapters.json").read_text(encoding="utf-8"))}
    name_en = chapters[surah].get("name_en", "")
    tex = render(records, surah, name_en)
    path = _OUT / f"SURAH_{surah:03d}_AYAH_BREAKDOWN.tex"
    path.write_text(tex, encoding="utf-8")
    print(f"wrote {path} ({len(records)} ayahs)")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
