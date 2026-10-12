"""
Competing Interpretation Scanner — FastAPI server
POST /scan  →  InterpretationScanResult JSON
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from .engine import InterpretationScannerEngine

app = FastAPI(
    title="Competing Interpretation Scanner",
    description="Multi-reading analysis: contract clauses, regulations, policies — with disagreement scoring",
    version="1.0.0",
)

engine = InterpretationScannerEngine()


class InterpretationIn(BaseModel):
    reading: str
    confidence: float = Field(ge=0.0, le=1.0)
    supporting_conditions: List[str] = []
    supporting_sources: List[str] = []
    contradicting_sources: List[str] = []


class ScanRequest(BaseModel):
    input_text: str
    interpretations: List[InterpretationIn]
    domain: str = "general"
    parameters: Optional[List[str]] = None


@app.post("/scan")
def scan(req: ScanRequest):
    if not req.input_text.strip():
        raise HTTPException(400, "input_text cannot be empty")
    if not req.interpretations:
        raise HTTPException(400, "At least one interpretation required")
    result = engine.scan(
        input_text=req.input_text,
        interpretations=[i.model_dump() for i in req.interpretations],
        domain=req.domain,
        parameters=req.parameters,
    )
    return result.to_dict()


@app.get("/health")
def health():
    return {"status": "ok", "product": "interpretation-scanner"}
