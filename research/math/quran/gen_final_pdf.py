#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render the v4 (tool-not-truth) index PDF from the JSON-LD."""
from __future__ import annotations
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
SRC = _OUT / "BAQARAH_002_1_10_FORMALIZED.jsonld"
TEX = _OUT / "BAQARAH_2_1-10_FINAL_PDF.tex"

_ESC = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}", "<": r"\textless{}", ">": r"\textgreater{}"}


def esc(s) -> str:
    return "".join(_ESC.get(c, c) for c in str(s))


def main() -> None:
    d = json.loads(SRC.read_text(encoding="utf-8"))
    g = d["@graph"]; h = d["epistemological_hierarchy"]; rev = d["scholarly_review"]; xl = d["cross_layer"]

    o = []
    o.append(r"\documentclass[10pt,a4paper]{article}")
    o.append(r"\usepackage{fontspec}")
    o.append(r"\newfontfamily\arabicfont[Script=Arabic,Path=/System/Library/Fonts/Supplemental/]{Damascus.ttc}")
    o.append(r"\usepackage{amsmath,amssymb}\usepackage{booktabs}")
    o.append(r"\usepackage[margin=17mm]{geometry}\usepackage{hyperref}")
    o.append(r"\hypersetup{pdftitle={Computational Indexing System for Quranic Studies},pdfauthor={QuranFrontier}}")
    o.append(r"\setlength{\parindent}{0pt}\setlength{\parskip}{0.25em}\sloppy")
    o.append(r"\newcommand{\ar}[1]{{\arabicfont #1}}\newcommand{\F}[1]{\mathrm{#1}}")
    o.append(r"\begin{document}")
    o.append(r"{\large\bfseries " + esc(d["title"]) + r"}\par\vspace{0.15em}")
    o.append(r"{\small al-Baqarah 2:1--2:10 --- aresearch tool, not tafs\=ir}\par"
             .replace("aresearch", "a research tool,"))
    o.append(r"\vspace{0.3em}")
    o.append(r"\noindent\rule{\textwidth}{0.8pt}\par\vspace{0.25em}")
    o.append(r"\noindent\textbf{Disclaimer.} " + esc(d["disclaimer"]))
    o.append(r"\par\vspace{0.25em}\noindent\rule{\textwidth}{0.8pt}\par\vspace{0.5em}")

    o.append(r"\section*{0\quad Epistemological hierarchy}")
    o.append(r"\textbf{Primary sources:} " + esc(", ".join(h["primary_sources"])) + r".\quad "
             r"\textbf{Secondary:} " + esc(", ".join(h["secondary_sources"])) + r".\quad "
             r"\textbf{Tertiary tools:} " + esc(", ".join(h["tertiary_tools"])) + r".")
    o.append(r"\noindent\emph{" + esc(h["note"]) + r"}")

    o.append(r"\section*{1\quad The mathematical model}")
    o.append(r"{\small")
    o.append(r"\textbf{Alphabet \& Abjad functional.} $\Sigma_{28}=\{c_0,\dots,c_{27}\}$; "
             r"value vector $A=(v(c_j))_{j=0}^{27}=(1,2,400,\dots,10)$ (al-Ḥisāb).\\")
    o.append(r"\textbf{Sign \& Parikh.} $\nu(a_i)\in\Sigma_{28}^{*}$; "
             r"$\pi(w)=\sum_k e_{w_k}\in\mathbb{N}^{28}$; $\mathbf{v}_i=\pi(\nu(a_i))$.\\")
    o.append(r"\textbf{Structural functional.} $w_i=|\tau(a_i)|$, $\ell_i=\mathbf{1}\!\cdot\!\mathbf{v}_i$, "
             r"$\alpha_i=A\!\cdot\!\mathbf{v}_i$; so $S(a_i)=(w_i,\ell_i,\alpha_i)$.\\")
    o.append(r"\textbf{Measure.} $\mu=\sum_{i=1}^{286} w_i\,\delta_{a_i}$, "
             r"$W=\mu(\mathcal{A})=\sum_i w_i$ (block 2:1--2:10: $W=92$).\\")
    o.append(r"\textbf{Embedding operator.} $\varphi:\Sigma_{28}^{*}\to\mathbb{R}^{384}$, "
             r"$\hat\varphi(x)=\varphi(x)/\lVert\varphi(x)\rVert_2$; group centroid "
             r"$c_g=\tfrac{1}{|g|}\sum_{a\in g}\hat\varphi(a)$; similarity "
             r"$\cos(\hat\varphi(a),c_g)$ (surface and root-level).\\")
    o.append(r"\textbf{Ontology partition.} $H=\mathcal{M}\sqcup\mathcal{K}\sqcup\mathcal{N}$, "
             r"with $\mu^{\min}_{\mathcal{M}}=\min(\mu_{\text{Ghayb}},\mu_{\text{Revelation}},"
             r"\mu_{\text{Ākhirah}})$ \emph{(aṣl)} and $\mu^{\text{complete}}_{\mathcal{M}}="
             r"\min(\mu^{\min}_{\mathcal{M}},\mu_{\text{Ṣalāh}},\mu_{\text{Rizq}})$ \emph{(kamāl)}.\\")
    o.append(r"\textbf{Residual.} $\Omega(a_i)=\langle\,\Omega_{\text{tafwīḍ}},\Omega_{\text{i\d{j}\=az}},"
             r"\Omega_{\text{ta'th\=ir}},\Omega_{\text{barakah}}\,\rangle$ \emph{(categorical levels; "
             r"the ghayb is not quantifiable)}.")
    o.append(r"}")
    o.append(r"\noindent\textbf{Executable logic (SMT-LIB2):}\par")
    o.append(r"{\footnotesize\ttfamily\begin{tabbing}")
    o.append(r"\hspace{1em}\=(set-logic AUFLIA)\kill")
    for ln in ("(declare-sort V 0)", "(declare-fun M (V) Bool)", "(declare-fun K (V) Bool)",
               "(declare-fun N (V) Bool)",
               "2:6  (assert (forall ((x V)) (=> (K x) (=> (or (Warned x) (not (Warned x))) (not (Believes x))))))"):
        o.append(r"\hspace{1em}\>" + esc(ln) + r"\\")
    o.append(r"\end{tabbing}}")

    o.append(r"\section*{2\quad Per-verse index}")
    for n in g:
        p = n["primary_sources"]; cs = n["classical_scholarship"]; ct = n["computational_tools"]; ir = n["interpretive_readings"]
        s = ct["structural_matrix"]; e = ct["vector_embedding"]; surf = e.get("surface", {}); rt = e.get("root_level", {})
        m = ct["morphology"]; ex = cs["tafsir"]; ab = cs["asbab_al_nuzul"]; rc = cs["qiraat"]
        nk = cs["naskh"]; a = ir["speech_act"]; bal = ir["balagha"]; om = ir["theological_residual"]
        fcount = m.get("semantic_field_count") or len(m.get("semantic_fields", []) or [])
        o.append(r"\noindent\textbf{%s}\quad\ar{%s}\par" % (n["@id"].replace("verse:", ""), p["quran_text"]))
        o.append(r"{\footnotesize")
        o.append(r"\textbf{Primary} hadith refs $=%s$.\par" % p.get("hadith_references"))
        cr = p.get("canonical_readings", [])
        diff = [c["reader"] for c in cr if c.get("differs")]
        o.append(r"\textbf{Classical} tafs\=ir (Ibn Kath\=ir) $\tau=%s$; asb\=ab specific$=%s$; "
                 r"qir\=a'\=at: %d readings, %d differ$\,[%s]$; naskh: %s; category: \emph{%s}.\par"
                 % (ex.get("tafsir_chars"), esc(str(ab.get("has_specific_sabab"))),
                    len(cr), len(diff), esc(", ".join(diff) or "all agree (Hafs)"),
                    esc(nk["status"]), esc(cs["ontological_category"]["primary"])))
        sq = cs.get("study_quran", {})
        if sq.get("translation") or sq.get("commentary"):
            o.append(r"\textbf{Study Quran} \emph{(modern compilation; Nasr et al.\ 2015 --- "
                     r"Perennialist/Traditionalist)}: \emph{``%s''}"
                     % esc(sq.get("translation", "")))
            if sq.get("commentary"):
                o.append(r" --- %s\par" % esc(sq["commentary"][:200]))
            else:
                o.append(r"\par")
        o.append(r"\textbf{Model}$_{\text{tool}}$ $S=(w,\ell,\alpha)=(%d,%d,%d)$; roots $r=%s$, "
                 r"fields $=%s$; $E$ surface $\cos=(%s,%s,%s)\to\F{%s}$, root $\cos=(%s,%s,%s)\to\F{%s}$ "
                 r"\emph{(index/retrieval aid, not interpretation)}.\par"
                 % (s["word_count"], s["letter_count"], s["abjad_sum"], m.get("root_count"), fcount,
                    surf.get("cosine_to_M"), surf.get("cosine_to_K"), surf.get("cosine_to_N"), surf.get("nearest_group"),
                    rt.get("cosine_to_M"), rt.get("cosine_to_K"), rt.get("cosine_to_N"), rt.get("nearest_group")))
        o.append(r"\textbf{Interpretive} $\Lambda=\langle$%s, %s$\rangle$ \emph{(a verse may act several ways)}; "
                 r"bal\=agha: %s, %s (bay\=an %s\,|\,bad\=i' %s) \emph{(indicative, co-occurring)}; "
                 r"$\Omega$: %s [tafw\=i\d{d}=%s, i\d{j}\=az=%s, ta'th\=ir=%s, barakah=%s] \emph{(categorical, not scalar)}.\par"
                 % (esc(a["force"]), esc(a["subtype"]), esc(bal["ilm_al_maani"]["kalam_type"]),
                    esc(bal["ilm_al_maani"]["grade"]),
                    esc("; ".join(bal["ilm_al_bayan"]["devices"]) or "--"),
                    esc("; ".join(bal["ilm_al_badi"]["devices"]) or "--"), esc(om["note"]),
                    esc(om["vector"]["tafwid"]), esc(om["vector"]["ijaz"]),
                    esc(om["vector"]["tathir"]), esc(om["vector"]["barakah"])))
        o.append(r"}\par\vspace{0.45em}")

    o.append(r"\section*{3\quad Scholarly review (Ansari, ansari.chat)}")
    o.append(r"\begin{itemize}\footnotesize")
    for k in ("ontology", "abjad", "embeddings", "residual_omega"):
        o.append(r"\item \textbf{%s:} %s" % (esc(k), esc(rev[k])))
    o.append(r"\end{itemize}")
    o.append(r"\noindent Tools agree with the classical category on \textbf{%s} (surface) / \textbf{%s} "
             r"(root-level) --- a property of the tool, not evidence about the text."
             % (esc(xl["surface_agreement"]), esc(xl["root_level_agreement"])))

    o.append(r"\section*{4\quad Appropriate use}")
    o.append(r"\noindent\textbf{Fit for:} concordance, thematic cross-referencing, translation alignment, "
             r"statistical word-usage study.\quad\textbf{Not fit for:} deriving rulings or theology, "
             r"resolving scholarly disagreement, quantifying divine attributes.")
    o.append(r"\end{document}")
    TEX.write_text("\n".join(o) + "\n", encoding="utf-8")
    print("wrote", TEX)


if __name__ == "__main__":
    main()
