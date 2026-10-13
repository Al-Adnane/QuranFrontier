"""
Product generator.
Reads catalog.py → generates product_engine.py + server.py + __init__.py for each product.
Run: python3 -m products.generator
"""

from pathlib import Path
from .catalog import PRODUCTS

BASE = Path(__file__).parent


def make_engine(p: dict) -> str:
    engine = p["engine"]
    title = repr(p["title"])
    description = repr(p["description"])
    domain = repr(p["domain"])
    logic = repr(p["logic"])

    meta = (
        f"ENGINE_META = {{\n"
        f"    'title': {title},\n"
        f"    'description': {description},\n"
        f"    'domain': {domain},\n"
        f"    'logic': {logic},\n"
        f"}}\n"
    )

    if engine == "claim_provenance":
        return (
            "from core.products.claim_provenance.engine import ClaimProvenanceEngine, Source\n"
            "from typing import List, Dict\n\n"
            + meta +
            "\nengine = ClaimProvenanceEngine()\n\n"
            "def run(claim: str, sources: List[Dict]) -> Dict:\n"
            "    src_objs = [\n"
            "        Source(\n"
            "            id=s.get('id', f'src_{i}'),\n"
            "            text=s.get('text', ''),\n"
            "            authority=float(s.get('authority', 0.75)),\n"
            "            recency_score=float(s.get('recency_score', 1.0)),\n"
            f"            domain={domain},\n"
            "            url=s.get('url'),\n"
            "            verified=bool(s.get('verified', False)),\n"
            "        )\n"
            "        for i, s in enumerate(sources)\n"
            "    ]\n"
            "    return engine.score(claim, src_objs).to_dict()\n"
        )

    if engine == "reasoning_audit":
        return (
            "from core.products.reasoning_audit.engine import ReasoningAuditEngine\n"
            "from typing import List, Dict\n\n"
            + meta +
            "\nengine = ReasoningAuditEngine()\n\n"
            "def run(question: str, answer: str, steps: List[Dict]) -> Dict:\n"
            "    return engine.audit(question, answer, steps).to_dict()\n"
        )

    if engine == "interpretation_scanner":
        return (
            "from core.products.interpretation_scanner.engine import InterpretationScannerEngine\n"
            "from typing import List, Dict, Optional\n\n"
            + meta +
            "\nengine = InterpretationScannerEngine()\n\n"
            "def run(input_text: str, interpretations: List[Dict],\n"
            "        parameters: Optional[List[str]] = None) -> Dict:\n"
            "    return engine.scan(\n"
            "        input_text=input_text,\n"
            "        interpretations=interpretations,\n"
            f"        domain={domain},\n"
            "        parameters=parameters,\n"
            "    ).to_dict()\n"
        )

    if engine == "arabic_nlp":
        return (
            "from core.products.arabic_nlp.engine import ArabicMorphologicalEngine\n"
            "from typing import List, Dict\n\n"
            + meta +
            "\ndef run(words: List[Dict], cross_root_threshold: float = 0.60) -> Dict:\n"
            "    eng = ArabicMorphologicalEngine(cross_root_threshold=cross_root_threshold)\n"
            "    return eng.analyze(words).to_dict()\n"
        )

    if engine == "analogy_engine":
        return (
            "from core.products.analogy_engine.engine import (\n"
            "    StructuralAnalogyEngine, DomainGraph, GraphNode, GraphEdge,\n"
            ")\n"
            "from typing import Dict\n\n"
            + meta +
            "\nengine = StructuralAnalogyEngine()\n\n"
            "def _build(g: Dict) -> DomainGraph:\n"
            "    return DomainGraph(\n"
            "        name=g.get('name', 'graph'),\n"
            f"        domain=g.get('domain', {domain}),\n"
            "        nodes=[GraphNode(**n) for n in g.get('nodes', [])],\n"
            "        edges=[GraphEdge(**e) for e in g.get('edges', [])],\n"
            "        source_rule=g.get('source_rule', ''),\n"
            "    )\n\n"
            "def run(source_graph: Dict, target_graph: Dict,\n"
            "        min_similarity: float = 0.50) -> Dict:\n"
            "    return engine.find_analogies(\n"
            "        _build(source_graph), _build(target_graph),\n"
            "        min_similarity=min_similarity,\n"
            "    ).to_dict()\n"
        )

    raise ValueError(f"Unknown engine: {engine}")


def make_server(p: dict) -> str:
    title = p["title"]
    description = p["description"]
    endpoint = repr(p["endpoint"])
    slug = repr(p["slug"])
    return (
        f'"""\n{title} — FastAPI server\n{description}\n"""\n\n'
        "from fastapi import FastAPI, HTTPException\n"
        "from pydantic import BaseModel\n"
        "from typing import Any, Dict\n"
        "from .product_engine import run, ENGINE_META\n\n"
        "app = FastAPI(\n"
        "    title=ENGINE_META['title'],\n"
        "    description=ENGINE_META['description'],\n"
        "    version='1.0.0',\n"
        ")\n\n"
        "class GenericRequest(BaseModel):\n"
        "    payload: Dict[str, Any]\n\n"
        f"@app.post({endpoint})\n"
        "def handle(req: GenericRequest):\n"
        "    try:\n"
        "        return run(**req.payload)\n"
        "    except TypeError as e:\n"
        "        raise HTTPException(400, f'Invalid payload: {e}')\n"
        "    except Exception as e:\n"
        "        raise HTTPException(500, str(e))\n\n"
        "@app.get('/health')\n"
        "def health():\n"
        f"    return {{'status': 'ok', 'product': {slug}, 'domain': ENGINE_META['domain']}}\n"
    )


def generate_all():
    generated = []
    for p in PRODUCTS:
        slug = p["slug"]
        product_dir = BASE / slug
        product_dir.mkdir(exist_ok=True)
        (product_dir / "__init__.py").write_text("")
        (product_dir / "product_engine.py").write_text(make_engine(p))
        (product_dir / "server.py").write_text(make_server(p))
        generated.append(slug)
    return generated


if __name__ == "__main__":
    print("Generating 99 products...")
    slugs = generate_all()
    print(f"Generated {len(slugs)} products:")
    for i, s in enumerate(slugs, 1):
        print(f"  {i:3d}. {s}")
