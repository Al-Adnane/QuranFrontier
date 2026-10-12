"""
Structural Analogy Engine — FastAPI server
POST /analogize  →  AnalogyResult JSON
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from .engine import StructuralAnalogyEngine, DomainGraph, GraphNode, GraphEdge

app = FastAPI(
    title="Structural Analogy Engine",
    description="Graph isomorphism-based cross-domain analogy — structural matching, not semantic similarity",
    version="1.0.0",
)

engine = StructuralAnalogyEngine()


class NodeIn(BaseModel):
    id: str
    label: str
    role: str
    attributes: Dict = {}


class EdgeIn(BaseModel):
    from_node: str
    to_node: str
    relation: str
    weight: float = 1.0


class DomainGraphIn(BaseModel):
    name: str
    domain: str
    nodes: List[NodeIn]
    edges: List[EdgeIn]
    source_rule: str


class AnalogyRequest(BaseModel):
    source: DomainGraphIn
    target: DomainGraphIn
    min_similarity: float = Field(default=0.50, ge=0.0, le=1.0)


def _to_domain_graph(g: DomainGraphIn) -> DomainGraph:
    return DomainGraph(
        name=g.name,
        domain=g.domain,
        nodes=[GraphNode(**n.model_dump()) for n in g.nodes],
        edges=[GraphEdge(**e.model_dump()) for e in g.edges],
        source_rule=g.source_rule,
    )


@app.post("/analogize")
def analogize(req: AnalogyRequest):
    if not req.source.nodes or not req.target.nodes:
        raise HTTPException(400, "Both source and target graphs must have nodes")
    source = _to_domain_graph(req.source)
    target = _to_domain_graph(req.target)
    result = engine.find_analogies(source, target, req.min_similarity)
    return result.to_dict()


@app.get("/health")
def health():
    return {"status": "ok", "product": "structural-analogy-engine"}
