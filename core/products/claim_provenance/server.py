"""
Claim Provenance API — FastAPI server
POST /provenance  →  ClaimProvenanceResult JSON
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from .engine import ClaimProvenanceEngine, Source

app = FastAPI(
    title="Claim Provenance API",
    description="Per-claim multi-path source attribution with confidence scoring",
    version="1.0.0",
)

engine = ClaimProvenanceEngine()


class SourceIn(BaseModel):
    id: str
    text: str
    authority: float = Field(ge=0.0, le=1.0)
    recency_score: float = Field(ge=0.0, le=1.0, default=1.0)
    domain: str
    url: Optional[str] = None
    verified: bool = False


class ProvenanceRequest(BaseModel):
    claim: str
    sources: List[SourceIn]
    interpretation_confidence: Optional[List[float]] = None


@app.post("/provenance")
def score_claim(req: ProvenanceRequest):
    if not req.claim.strip():
        raise HTTPException(400, "claim cannot be empty")
    sources = [Source(**s.model_dump()) for s in req.sources]
    result = engine.score(req.claim, sources, req.interpretation_confidence)
    return result.to_dict()


@app.get("/health")
def health():
    return {"status": "ok", "product": "claim-provenance"}
