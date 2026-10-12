"""
Reasoning Audit API — FastAPI server
POST /audit  →  ReasoningAuditResult JSON
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from .engine import ReasoningAuditEngine

app = FastAPI(
    title="Reasoning Audit API",
    description="Per-step LLM reasoning chain audit with EU AI Act Article 12 compliance output",
    version="1.0.0",
)

engine = ReasoningAuditEngine()


class StepIn(BaseModel):
    description: str
    result: str
    confidence: float = Field(ge=0.0, le=1.0)
    step_type: str = "inference"
    source_ref: Optional[str] = None


class AuditRequest(BaseModel):
    question: str
    llm_answer: str
    steps: List[StepIn]
    context: Optional[str] = None


@app.post("/audit")
def audit_reasoning(req: AuditRequest):
    if not req.steps:
        raise HTTPException(400, "At least one reasoning step required")
    result = engine.audit(
        question=req.question,
        llm_answer=req.llm_answer,
        steps=[s.model_dump() for s in req.steps],
        context=req.context,
    )
    return result.to_dict()


@app.get("/health")
def health():
    return {"status": "ok", "product": "reasoning-audit"}
