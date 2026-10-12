"""
Arabic Morphological Graph NLP — FastAPI server
POST /analyze  →  MorphologicalGraphResult JSON
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from .engine import ArabicMorphologicalEngine

app = FastAPI(
    title="Arabic Morphological Graph NLP",
    description="Root-based semantic graph analysis for Arabic text — no training data required",
    version="1.0.0",
)

engine = ArabicMorphologicalEngine()


class WordIn(BaseModel):
    word: str
    meaning: Optional[str] = None


class AnalyzeRequest(BaseModel):
    words: List[WordIn]
    cross_root_threshold: float = 0.60


@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    if not req.words:
        raise HTTPException(400, "words list cannot be empty")
    eng = ArabicMorphologicalEngine(cross_root_threshold=req.cross_root_threshold)
    result = eng.analyze([w.model_dump() for w in req.words])
    return result.to_dict()


@app.get("/health")
def health():
    return {"status": "ok", "product": "arabic-morphological-nlp"}
