"""build — walk the repository and model its mathematical *content*.

Aggregates :class:`MathContent` over every Python file and produces a
subject-matter model: the frameworks used, the disciplines they belong to, the
equations recovered, the structures declared, and the invariants computed.

Output is ``Math_Content_Map.json`` plus a content document organised by
branch of mathematics rather than by folder.

Usage:
    python3 -m math_content.build --workers 4   # extract -> JSON + document
    python3 -m math_content.build --doc-only    # re-render document only
"""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Tuple

from research.science.math_content.extract import extract_math_content

_ROOT = Path(__file__).resolve().parent.parent
MAP = _ROOT / "reports" / "Math_Content_Map.json"
OUT_PDF = _ROOT / "reports" / "Mathematical_Content_Document.pdf"
OUT_MD = _ROOT / "reports" / "Mathematical_Content_Document.md"

# Narrative for each discipline: what it means and why it appears here.
DISCIPLINE_NOTES = {
    "algebra": (
        "Group, ring and module structure; linear operators; eigen-decomposition. "
        "Appears wherever a quantity is transformed by a map whose structure "
        "matters rather than merely its numerical output."
    ),
    "topology": (
        "Simplicial complexes, chain complexes, homology, cohomology, sheaves, "
        "topos theory. Used to model structure that survives continuous "
        "deformation, and to compute invariants (Betti numbers, Euler "
        "characteristic) of discrete objects."
    ),
    "analysis": (
        "Dynamical systems, differential equations, Markov processes, stochastic "
        "processes. Models evolution in time: growth, decay, oscillation, "
        "diffusion."
    ),
    "probability": (
        "Probability spaces, Bayesian inference, decision processes, "
        "information-theoretic quantities. Used for reasoning under "
        "uncertainty and for credibility scoring of transmitted sources."
    ),
    "optimization": (
        "Constrained optimisation, Pareto dominance, dynamic programming, "
        "mechanism design. Models the allocation of resources under rules."
    ),
    "geometry": (
        "Metric and Riemannian structure, symmetry, duality, Hilbert-space "
        "methods. Models shape and correspondence."
    ),
    "information": (
        "Entropy, mutual information, information bottleneck, complexity. "
        "Quantifies how much a representation retains or discards."
    ),
    "numerics": (
        "Discretisation, iterative solvers, condition and convergence "
        "analysis. Concerns how a continuous or exact computation is "
        "approximated in practice."
    ),
    "control": (
        "Feedback, stability (Lyapunov), state-space methods. Models "
        "regulation of a system toward a target."
    ),
    "logic": (
        "Propositional and modal logic, multi-valued logics, proof "
        "verification. Models entailment and the structure of argument."
    ),
    "game_theory": (
        "Strategies, payoffs, equilibrium, mechanism design. Models "
        "interaction between agents with conflicting or aligned objectives."
    ),
    "network_science": (
        "Graph structure, centrality, percolation, flow networks. Models "
        "relational structure and propagation through it."
    ),
    "combinatorics": (
        "Partitions, permutations, incidence designs. Models finite "
        "arrangements and exact divisions."
    ),
    "social": (
        "Utility, welfare, fairness, preference aggregation. Models value "
        "judgements as explicit quantities."
    ),
    "linguistics": (
        "Morphological analysis, semantic fields, corpus statistics, "
        "discriminant analysis. Models language computationally."
    ),
    "(unclassified)": (
        "Files whose documentation does not name a recognisable mathematical "
        "structure, but which do contain arithmetic. Their mathematics is "
        "computational rather than formal."
    ),
}


def _clean_eq(eq: str, limit: int = 110) -> str:
    """Tidy a recovered equation for display."""
    s = " ".join(eq.split())
    return s[:limit] + ("..." if len(s) > limit else "")

def _one(path_rel: str) -> Dict[str, Any]:
    """Extract the mathematics of one file; {} if it carries none."""
    p = _ROOT / path_rel
    try:
        src = p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {}
    mc = extract_math_content(path_rel, src)
    if mc.is_empty():
        return {}
    return {
        "path": path_rel,
        "framework": mc.framework,
        "model_id": mc.model_id,
        "domain": mc.domain,
        "tier": mc.tier,
        "disciplines": mc.disciplines,
        "structures": mc.structures,
        "equations": [list(e) for e in mc.equations],
        "objects": mc.objects,
        "invariants": mc.invariants,
        "n_math_fns": mc.n_math_fns,
    }


def _py_files() -> List[str]:
    """Every Python file under the repository root."""
    files: List[str] = []
    for dirpath, dirnames, filenames in os.walk(_ROOT):
        dirnames[:] = [d for d in dirnames
                       if d not in ("__pycache__", "node_modules", ".git")]
        for fn in filenames:
            if fn.endswith(".py"):
                files.append(os.path.relpath(os.path.join(dirpath, fn),
                                             _ROOT))
    files.sort()
    return files


def build_map(workers: int = 1) -> Dict[str, Any]:
    """Extract content from every Python file and aggregate by discipline."""
    files = _py_files()
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_one, files, chunksize=16))
    else:
        results = [_one(f) for f in files]
    models = [r for r in results if r]

    by_disc: Dict[str, List[Dict]] = defaultdict(list)
    framework_count: Counter = Counter()
    invariant_count: Counter = Counter()
    object_count: Counter = Counter()
    structure_count: Counter = Counter()
    all_equations: List[Dict] = []

    for m in models:
        for d in m["disciplines"] or ["(unclassified)"]:
            by_disc[d].append(m)
        if m["framework"]:
            framework_count[m["framework"]] += 1
        for inv in m["invariants"]:
            invariant_count[inv] += 1
        for obj in m["objects"]:
            object_count[obj] += 1
        for st in m["structures"]:
            structure_count[st] += 1
        for lhs, rhs in m["equations"]:
            all_equations.append({"lhs": lhs, "rhs": rhs, "path": m["path"]})

    return {
        "n_python_files": len(files),
        "n_models": len(models),
        "n_equations": len(all_equations),
        "n_distinct_frameworks": len(framework_count),
        "frameworks": framework_count.most_common(),
        "invariants": invariant_count.most_common(),
        "objects": object_count.most_common(),
        "structures": structure_count.most_common(400),
        "by_discipline": {k: len(v) for k, v in by_disc.items()},
        "discipline_members": {k: v for k, v in by_disc.items()},
        "equations": all_equations,
        "models": models,
    }

def build_markdown(data: Dict[str, Any], per_disc_limit: int = 12,
                   eq_per_disc: int = 10) -> str:
    """Render the content document as Markdown, organised by discipline."""
    out: List[str] = []
    n_models = data["n_models"]
    n_eq = data["n_equations"]
    n_fw = data["n_distinct_frameworks"]

    out.append("# The Mathematical Content of QuranFrontier")
    out.append("")
    out.append("## A catalogue of the mathematics actually implemented")
    out.append("")
    out.append(
        f"This document catalogues the mathematics implemented in the "
        f"repository. It is organised by **branch of mathematics**, not by "
        f"folder: {n_models:,} files were found to carry mathematical content, "
        f"using {n_fw:,} distinct named frameworks and stating {n_eq:,} "
        f"equations. For each branch we give the frameworks used, the "
        f"mathematical structures declared, sample equations recovered from the "
        f"source, and the invariants the code computes. Equations are quoted "
        f"verbatim from the code; they are what the program states, not a "
        f"rewriting of it.")
    out.append("")
    out.append("## Contents")
    out.append("")
    for d in sorted(data["by_discipline"], key=lambda k: -data["by_discipline"][k]):
        out.append(f"- {d} — {data['by_discipline'][d]} files")
    out.append("")
    out.append("## Coverage at a glance")
    out.append("")
    out.append("| Branch | Files | Frameworks named |")
    out.append("|---|---|---|")
    for d in sorted(data["by_discipline"], key=lambda k: -data["by_discipline"][k]):
        members = data["discipline_members"].get(d, [])
        fw = len({m["framework"] for m in members if m.get("framework")})
        out.append(f"| {d} | {len(members)} | {fw} |")
    out.append("")

    # ── invariants ──
    out.append("## Invariants computed across the codebase")
    out.append("")
    out.append("These are the named quantities the code returns:")
    out.append("")
    out.append("| Invariant | Files computing it |")
    out.append("|---|---|")
    for name, cnt in data["invariants"]:
        out.append(f"| {name} | {cnt} |")
    out.append("")

    # ── per-discipline sections ──
    for disc in sorted(data["by_discipline"],
                       key=lambda k: -data["by_discipline"][k]):
        members = data["discipline_members"][disc]
        note = DISCIPLINE_NOTES.get(disc, "")
        out.append(f"## {disc}")
        out.append("")
        if note:
            out.append(note)
            out.append("")
        out.append(f"*{len(members)} files carry {disc} content.*")
        out.append("")

        # frameworks
        frameworks = [m for m in members if m.get("framework")]
        if frameworks:
            out.append("**Frameworks used**")
            out.append("")
            for m in frameworks[:per_disc_limit]:
                out.append(f"- **{m['framework']}** — `{m['path']}`")
            if len(frameworks) > per_disc_limit:
                out.append(f"- ... and {len(frameworks)-per_disc_limit} more")
            out.append("")

        # structures
        structures: List[str] = []
        seen = set()
        for m in members:
            for s in m.get("structures", []):
                if s not in seen:
                    seen.add(s)
                    structures.append(s)
        if structures:
            out.append("**Declared mathematical structures**")
            out.append("")
            for s in structures[:per_disc_limit]:
                out.append(f"- {s}")
            if len(structures) > per_disc_limit:
                out.append(f"- ... and {len(structures)-per_disc_limit} more")
            out.append("")

        # equations
        eqs: List[Tuple[str, str]] = []
        seen_e = set()
        for m in members:
            for lhs, rhs in m.get("equations", []):
                key = (lhs, rhs)
                if key not in seen_e:
                    seen_e.add(key)
                    eqs.append(key)
        if eqs:
            out.append("**Equations recovered from source**")
            out.append("")
            for lhs, rhs in eqs[:eq_per_disc]:
                out.append(f"- `{lhs.strip()} = {_clean_eq(rhs)}`")
            if len(eqs) > eq_per_disc:
                out.append(f"- ... and {len(eqs)-eq_per_disc} more")
            out.append("")

    return "\n".join(out)


def render_pdf(md_text: str, path: Path) -> bool:
    """Render a simple, clean PDF from the structured content."""
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
        from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                        Spacer, PageBreak)
    except ImportError:
        return False

    st = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=st["Title"], fontSize=18, leading=23,
                           spaceAfter=8)
    sub = ParagraphStyle("s", parent=st["Normal"], fontSize=12, leading=16,
                         alignment=TA_CENTER, textColor="#444", spaceAfter=12)
    h1 = ParagraphStyle("h1", parent=st["Heading1"], fontSize=14, leading=18,
                        spaceBefore=13, spaceAfter=6, textColor="#111")
    h2 = ParagraphStyle("h2", parent=st["Heading2"], fontSize=11, leading=15,
                        spaceBefore=9, spaceAfter=4, textColor="#222")
    body = ParagraphStyle("b", parent=st["BodyText"], fontSize=9.3, leading=13,
                          alignment=TA_LEFT, spaceAfter=5)
    code = ParagraphStyle("c", parent=st["Code"], fontSize=8.2, leading=11.6,
                          leftIndent=12, spaceAfter=3, textColor="#1a3a5c")
    ital = ParagraphStyle("i", parent=st["BodyText"], fontSize=9,
                          textColor="#555", leftIndent=6, spaceAfter=5)

    doc = SimpleDocTemplate(
        str(path), pagesize=LETTER,
        leftMargin=0.9 * inch, rightMargin=0.9 * inch,
        topMargin=0.8 * inch, bottomMargin=0.8 * inch,
        title="The Mathematical Content of QuranFrontier")

    def esc(s: str) -> str:
        return (s.replace("&", "&amp;").replace("<", "&lt;")
                 .replace(">", "&gt;"))

    story = []
    for raw in md_text.split("\n"):
        line = raw.rstrip()
        if not line:
            story.append(Spacer(1, 4))
            continue
        if line.startswith("# "):
            story.append(Paragraph(esc(line[2:]), title))
        elif line.startswith("## "):
            story.append(Paragraph(esc(line[3:]), h1))
        elif line.startswith("**") and line.endswith("**"):
            story.append(Paragraph(esc(line.strip("*")), h2))
        elif line.startswith("- `") and line.endswith("`"):
            story.append(Paragraph(esc(line[2:]), code))
        elif line.startswith("- "):
            story.append(Paragraph("&bull; " + esc(line[2:]), body))
        elif line.startswith("*") and line.endswith("*") and not line.startswith("**"):
            story.append(Paragraph("<i>" + esc(line.strip("*")) + "</i>", ital))
        else:
            story.append(Paragraph(esc(line), body))

    doc.build(story)
    return True


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Extract and document the mathematical content.")
    ap.add_argument("--map", default=str(MAP))
    ap.add_argument("--pdf-out", default=str(OUT_PDF))
    ap.add_argument("--md-out", default=str(OUT_MD))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--per-disc", type=int, default=12)
    ap.add_argument("--eq-per-disc", type=int, default=10)
    ap.add_argument("--doc-only", action="store_true",
                    help="re-render the document from an existing map")
    ap.add_argument("--md-only", action="store_true")
    args = ap.parse_args()

    mp = Path(args.map)
    if args.doc_only:
        if not mp.exists():
            print(f"ERROR: map not found at {mp}", flush=True)
            return 1
        data = json.loads(mp.read_text(encoding="utf-8"))
    else:
        data = build_map(args.workers)
        mp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {mp}: models={data['n_models']} "
              f"frameworks={data['n_distinct_frameworks']} "
              f"equations={data['n_equations']}")

    md = build_markdown(data, args.per_disc, args.eq_per_disc)
    Path(args.md_out).write_text(md, encoding="utf-8")
    print(f"wrote {args.md_out} ({len(md):,} chars)")

    if not args.md_only:
        if render_pdf(md, Path(args.pdf_out)):
            print(f"wrote {args.pdf_out}")
        else:
            print("reportlab not available; PDF skipped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

