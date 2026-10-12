"""Idea scan: extract candidate models/concepts from every folder, including
the corpus. For Python we read the module docstring + class names; for the
corpus we read JSON concept layers and PDF text layers. Outputs
docs/_audit/idea_scan.json and docs/_audit/IDEA_CANDIDATES.md."""
from pathlib import Path
import ast
import json
import re
import subprocess
import tempfile
import collections

ROOT = Path(str(Path(__file__).resolve().parents[1])).resolve()
OUT = ROOT / "_audit"

FORMALISM = {
    "pde": r"\b(pde|poisson|laplace|diffusion equation|steady-state|finite difference|stokes|wave equation)\b",
    "entropy/info": r"\b(entropy|shannon|mutual information|kl divergence|information content|maximum entropy|kullback)\b",
    "topology": r"\b(topolog|homolog|cohomolog|betti|persistence|sheaf|manifold|simplicial|euler characteristic|topos)\b",
    "graph/network": r"\b(graph|network|topolog|subgraph|isomorph|adjacency|hypergraph|centrality|percolation)\b",
    "game/decision": r"\b(game theory|nash|prisoner|payoff|equilibrium|minimax|coalition|auction|mechanism design)\b",
    "probability": r"\b(bayes|bayesian|markov|stochastic|probabilit|monte carlo|distribution|gaussian)\b",
    "optimization": r"\b(optimis|optimiz|lagrangian|gradient|convex|linear program|duality|sinkhorn|optimal transport|assignment problem)\b",
    "spectral/linear": r"\b(eigen|spectral|power iteration|matrix|linear algebra|decomposition|svd|tensor|commutator|povm|quantum circuit)\b",
    "category/type": r"\b(category theory|functor|monad|homotopy|type theory|hott|natural transformation|deontic)\b",
    "dynamical/control": r"\b(ode|dynamical|control|feedback|lyapunov|oscillat|recurrence|liquid|time-constant|attractor)\b",
    "geometry/signal": r"\b(fractal|wavelet|fourier|geometry|metric|curvature|signal|filter|embedding|hyperbolic)\b",
    "statistics": r"\b(gini|wilson|regression|clustering|p-value|confidence interval|correlation|variance)\b",
}
FORMALISM_RE = {k: re.compile(v, re.I) for k, v in FORMALISM.items()}


def first_line(doc):
    if not doc:
        return ""
    for ln in doc.strip().splitlines():
        if ln.strip():
            return ln.strip()
    return ""


records = []

# walk the idea-bearing source (skip tool state, archives, caches)
SKIP = (".git", ".mimosa", "_archive", "_audit", ".claude", "venv", ".pytest_cache",
        ".claire", "output", "__pycache__")
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rp = p.resolve()
    if ROOT not in rp.parents or rp == ROOT:
        continue
    rel = rp.relative_to(ROOT).as_posix()
    if any(rel == s or rel.startswith(s + "/") for s in SKIP):
        continue
    if rp.suffix != ".py":
        continue
    try:
        src = rp.read_text(errors="replace")
    except OSError:
        continue
    try:
        tree = ast.parse(src)
    except SyntaxError:
        continue
    doc = ast.get_docstring(tree) or ""
    classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    fl = first_line(doc)
    blob = (fl + " " + doc[:600])
    forms = [k for k, rx in FORMALISM_RE.items() if rx.search(blob)]
    records.append({
        "path": rel,
        "area": rel.split("/")[0] if "/" in rel else "<root>",
        "title": fl,
        "classes": classes[:6],
        "formalism": forms,
    })

(OUT / "idea_scan.json").write_text(json.dumps(records))
print("python idea records:", len(records))

# --- science topic slugs ---
sci = [r for r in records if r["area"] == "science"]
print("science module ideas:", len(sci))
formcount = collections.Counter()
for r in sci:
    for f in r["formalism"]:
        formcount[f] += 1
print("science formalisms:", formcount.most_common())

# --- corpus inventory + JSON concept layers ---
corpus_files = []
for p in (ROOT / "corpus").rglob("*"):
    if p.is_file():
        corpus_files.append({"path": p.relative_to(ROOT).as_posix(),
                             "bytes": p.stat().st_size})
print("corpus files:", len(corpus_files))

# corpus JSON concept layers
concept_layers = {}
for rel in ("corpus/integrations/semantic_fields.json",
            "corpus/integrations/verse_clusters.json",
            "corpus/integrations/ner_entities.json",
            "corpus/unified_corpus_index.json",
            "corpus/semantic_field_summary.json"):
    fp = ROOT / rel
    if not fp.exists():
        continue
    try:
        obj = json.loads(fp.read_text())
    except Exception as e:
        concept_layers[rel] = {"error": str(e)[:100]}
        continue
    if isinstance(obj, dict):
        concept_layers[rel] = {"top_keys": list(obj.keys())[:20],
                               "meta": obj.get("metadata")}
print("concept layers read:", list(concept_layers))

# corpus PDF text-layer character counts
pdf_text = {}
for p in (ROOT / "corpus").rglob("*.pdf"):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")
    tmp.close()
    try:
        subprocess.run(["pdftotext", "-l", "2", str(p), tmp.name],
                       capture_output=True, timeout=60)
        n = len(Path(tmp.name).read_text(errors="ignore").strip())
    except Exception:
        n = -1
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    pdf_text[p.relative_to(ROOT).as_posix()] = n
scanned = [k for k, v in pdf_text.items() if v < 20]
print("corpus pdfs:", len(pdf_text), "without text layer:", len(scanned))

(OUT / "idea_corpus.json").write_text(json.dumps({
    "corpus_files": corpus_files,
    "concept_layers": concept_layers,
    "pdf_text_chars": pdf_text,
}))
print("wrote idea_scan.json + idea_corpus.json")
