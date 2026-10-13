"""NOMOS — Unified Application Server.

Mount all working NOMOS products:
  GET  /health                    — Health check
  POST /api/v1/ethics/analyze     — EthicsCore
  POST /api/v1/normative/query    — NormativeEngine
  POST /api/v1/healthcare/consult — HealthcareConsultant
  POST /api/v1/legal/analyze      — LegalConsultant
  POST /api/v1/finance/screen     — FinanceScreener
  POST /api/v1/text/profile       — TextProfiler
"""

from __future__ import annotations

import os
import sys
import dataclasses
from typing import Any, Dict, List, Optional

# Wire to project root so nomos.* imports work
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

try:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel
except ImportError as e:
    raise ImportError(
        "FastAPI and pydantic are required. "
        "Install with: pip install fastapi pydantic"
    ) from e

# ── Product imports (all wrapped in try/except) ────────────────────────────

_products_available: List[str] = []

try:
    from core.nomos.applications.ethics_core import EthicsCore
    _ethics_core = EthicsCore()
    _products_available.append("ethics")
except Exception:
    _ethics_core = None

try:
    from core.nomos.applications.normative_engine import NormativeEngine
    _normative_engine = NormativeEngine()
    _products_available.append("normative")
except Exception:
    _normative_engine = None

try:
    from core.nomos.applications.healthcare import HealthcareConsultant
    _healthcare = HealthcareConsultant()
    _products_available.append("healthcare")
except Exception:
    _healthcare = None

try:
    from core.nomos.applications.legal import LegalConsultant
    _legal = LegalConsultant()
    _products_available.append("legal")
except Exception:
    _legal = None

try:
    from core.nomos.applications.finance import FinanceScreener
    _finance = FinanceScreener()
    _products_available.append("finance")
except Exception:
    _finance = None

try:
    from core.nomos.applications.text_profiler import TextProfiler
    _text_profiler = TextProfiler()
    _products_available.append("text_profiler")
except Exception:
    _text_profiler = None


# ── FastAPI App ────────────────────────────────────────────────────────────

app = FastAPI(
    title="NOMOS — Unified Application Server",
    description=(
        "Islamic-grounded normative reasoning across ethics, healthcare, "
        "legal, finance, and Quranic text analysis."
    ),
    version="1.0.0",
)


# ── Health Check ──────────────────────────────────────────────────────────

@app.get("/health")
def health():
    """Health check — returns status and available products."""
    return {
        "status": "ok",
        "products": ["ethics", "normative", "healthcare", "legal", "finance", "text_profiler"],
        "available": _products_available,
        "version": "1.0.0",
    }


# ── Pydantic Request/Response Models ─────────────────────────────────────

class EthicsRequest(BaseModel):
    subject: str
    description: Optional[str] = ""
    beneficiaries: Optional[List[str]] = None
    harmed_parties: Optional[List[str]] = None
    intensity: Optional[float] = 0.5
    certainty: Optional[float] = 0.5
    reversible: Optional[bool] = True
    maxim: Optional[str] = ""
    situation: Optional[str] = ""


class NormativeRequest(BaseModel):
    action: str
    jurisdiction: Optional[str] = "general"
    context: Optional[Dict[str, Any]] = None


class HealthcareRequest(BaseModel):
    condition: str
    treatment: str
    patient_context: Optional[Dict[str, Any]] = None


class LegalRequest(BaseModel):
    action: str
    jurisdiction: Optional[str] = "general"
    context: Optional[Dict[str, Any]] = None


class FinanceRequest(BaseModel):
    instrument: str
    context: Optional[Dict[str, Any]] = None


class TextRequest(BaseModel):
    text: str
    context: Optional[str] = None


# ── Endpoints ─────────────────────────────────────────────────────────────

@app.post("/api/v1/ethics/analyze")
def ethics_analyze(request: EthicsRequest):
    """Run multi-tradition ethical analysis."""
    if _ethics_core is None:
        raise HTTPException(status_code=503, detail="EthicsCore not available")
    try:
        action = {
            "subject": request.subject,
            "description": request.description or request.subject,
        }
        if request.beneficiaries is not None:
            action["beneficiaries"] = request.beneficiaries
        if request.harmed_parties is not None:
            action["harmed_parties"] = request.harmed_parties
        if request.intensity is not None:
            action["intensity"] = request.intensity
        if request.certainty is not None:
            action["certainty"] = request.certainty
        if request.reversible is not None:
            action["reversible"] = request.reversible
        if request.maxim:
            action["maxim"] = request.maxim

        report = _ethics_core.analyze(action, situation=request.situation or "")

        # Serialize per_tradition
        per_tradition_dict = {}
        for trad_name, trad_analysis in report.per_tradition.items():
            per_tradition_dict[trad_name] = {
                "tradition": trad_analysis.tradition,
                "score": trad_analysis.score,
                "approves": trad_analysis.approves,
                "reasoning": trad_analysis.reasoning,
            }

        return {
            "situation": report.situation,
            "per_tradition": per_tradition_dict,
            "consensus": report.consensus,
            "approving_traditions": report.approving_traditions,
            "rejecting_traditions": report.rejecting_traditions,
            "moral_uncertainty": report.moral_uncertainty,
            "recommendation": report.recommendation,
            "minority_view": report.minority_view,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/v1/normative/query")
def normative_query(request: NormativeRequest):
    """Query the deontic status of an action under a jurisdiction."""
    if _normative_engine is None:
        raise HTTPException(status_code=503, detail="NormativeEngine not available")
    try:
        result = _normative_engine.query(
            action=request.action,
            jurisdiction=request.jurisdiction or "general",
            context=request.context,
        )
        return {
            "action": result.action,
            "jurisdiction": result.jurisdiction,
            "status": result.status,
            "triggered_norms": result.triggered_norms,
            "conditions": result.conditions,
            "explanation": result.explanation,
            "confidence": result.confidence,
            "conflicts": result.conflicts,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/v1/healthcare/consult")
def healthcare_consult(request: HealthcareRequest):
    """Run an Islamic-grounded medical ethics consultation."""
    if _healthcare is None:
        raise HTTPException(status_code=503, detail="HealthcareConsultant not available")
    try:
        report = _healthcare.consult(
            condition=request.condition,
            treatment=request.treatment,
            patient_context=request.patient_context or {},
        )
        return report.to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/v1/legal/analyze")
def legal_analyze(request: LegalRequest):
    """Analyze the legal status of an action across jurisdictions."""
    if _legal is None:
        raise HTTPException(status_code=503, detail="LegalConsultant not available")
    try:
        report = _legal.analyze(
            action=request.action,
            jurisdiction=request.jurisdiction or "general",
            context=request.context,
        )
        return report.to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/v1/finance/screen")
def finance_screen(request: FinanceRequest):
    """Screen a financial instrument against Islamic finance principles."""
    if _finance is None:
        raise HTTPException(status_code=503, detail="FinanceScreener not available")
    try:
        report = _finance.screen(
            instrument=request.instrument,
            context=request.context or {},
        )
        return report.to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/v1/text/profile")
def text_profile(request: TextRequest):
    """Profile Quranic text across emotional, complexity, and thematic dimensions."""
    if _text_profiler is None:
        raise HTTPException(status_code=503, detail="TextProfiler not available")
    try:
        report = _text_profiler.profile(
            text=request.text,
            context=request.context,
        )
        return report.to_dict()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# ── Entrypoint ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        import uvicorn
        uvicorn.run(app, host="0.0.0.0", port=8000)
    except ImportError:
        print("uvicorn not installed. Run: pip install uvicorn")
        print("Then: uvicorn nomos.applications.main:app --reload")
