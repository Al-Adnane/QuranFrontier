#!/usr/bin/env python3
"""
QuranFrontier REST API — Production-ready wrapper around the MCP server.

Serves both the corpus-access tools and the fiqh-engine tools via REST/OpenAPI.

Run: uvicorn api_server:app --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from tools.entrypoints.quran_mcp_server import (
    tool_get_verse,
    tool_search_semantic,
    tool_search_root,
    tool_get_cross_layer_analysis,
    tool_get_narrator_verses,
    tool_get_entity_verses,
    tool_get_root_semantic_field,
    tool_compare_qiraat_traditions,
    tool_corpus_stats,
)

try:
    from research.science.faraid_integer_partition import FaraidIntegerPartition
    from research.science.gharar_uncertainty_contract import GhararUncertaintyContract
    from research.science.salam_forward_contract import SalamForwardContract
    from research.science.mudaraba_profit_sharing import MudarabaProfitSharing
    from research.science.kaffara_expiation_scaling import KaffaraExpiationScaling
    from research.science.rahn_collateral_pledge import RahnCollateralPledge
    from research.science.nadhr_vow_commitment import NadhrVowCommitment
except ImportError:
    # These science modules do not exist in the repo (verified 2026-10-12):
    # endpoints below return 501 via _need(). Real fiqh engines live in
    # islamic/qf_core/fiqh/ (different API) — see README.
    FaraidIntegerPartition = GhararUncertaintyContract = None
    SalamForwardContract = MudarabaProfitSharing = None
    KaffaraExpiationScaling = RahnCollateralPledge = None
    NadhrVowCommitment = None


def _need(name: str, cls):
    """Return the engine class or raise 501 (honest dead-endpoint signal)."""
    if cls is None:
        raise HTTPException(status_code=501,
                            detail=f"{name} engine is not implemented in this repo")
    return cls

# ─────────────────────────────────────────────────────────────────
# FastAPI app setup
# ─────────────────────────────────────────────────────────────────

app = FastAPI(
    title="QuranFrontier API",
    description="Corpus access + fiqh engines over REST",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────────────
# Pydantic models
# ─────────────────────────────────────────────────────────────────

class VerseRequest(BaseModel):
    verse_key: str = Field(..., example="2:255", description="Verse reference (surah:ayah)")

class SearchRequest(BaseModel):
    query: str = Field(..., description="Search term")
    top_k: int = Field(5, ge=1, le=50, description="Number of results")

class RootRequest(BaseModel):
    root: str = Field(..., example="ر ح م", description="Arabic root (space-separated letters)")

class GhararRequest(BaseModel):
    total_attributes: int = Field(6, ge=1)
    unspecified_attributes: int = Field(1, ge=0)
    outcome_mean: float = Field(100.0, gt=0)
    outcome_std: float = Field(10.0, ge=0)
    weight_specification: float = Field(0.5, ge=0, le=1)

class FaraidRequest(BaseModel):
    heirs: Dict[str, Any] = Field(..., description="Heir types and counts")
    estate_value: float = Field(..., gt=0, description="Total estate value")

class MudarabaRequest(BaseModel):
    capital: float = Field(1000.0, gt=0)
    mudarib_share: float = Field(0.4, gt=0, lt=1)
    scenarios: List[Dict[str, Any]] = Field(
        default_factory=lambda: [
            {"probability": 0.5, "profit": 300.0},
            {"probability": 0.3, "profit": 50.0},
            {"probability": 0.2, "profit": -200.0},
        ],
        description="List of {probability, profit} outcomes"
    )
    outside_wage: float = Field(80.0, ge=0)

# ─────────────────────────────────────────────────────────────────
# Corpus access endpoints
# ─────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    """Health check."""
    return {"status": "ok", "service": "quran-frontier-api"}

@app.post("/corpus/verse")
async def get_verse(req: VerseRequest):
    """Fetch a verse by reference (surah:ayah)."""
    try:
        return tool_get_verse(req.verse_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/corpus/search/semantic")
async def search_semantic(req: SearchRequest):
    """Search for verses by semantic similarity."""
    try:
        return tool_search_semantic(req.query, req.top_k)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/corpus/search/root")
async def search_root(req: RootRequest):
    """Search for verses containing a given Arabic root."""
    try:
        return tool_search_root(req.root)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/corpus/analysis")
async def cross_layer_analysis(req: VerseRequest):
    """Get multi-layer analysis of a verse (text, tafsir, asbab, audio, etc)."""
    try:
        return tool_get_cross_layer_analysis(req.verse_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/corpus/narrator")
async def get_narrator_verses(narrator: str = Query(..., description="Hadith narrator name")):
    """Find all verses a narrator has transmitted."""
    try:
        return tool_get_narrator_verses(narrator)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/corpus/entity")
async def get_entity_verses(entity_arabic: str = Query(..., description="Entity name in Arabic")):
    """Find verses mentioning a named entity."""
    try:
        return tool_get_entity_verses(entity_arabic)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/corpus/semantic-field")
async def get_root_semantic_field(req: RootRequest):
    """Get the semantic field for a root."""
    try:
        return tool_get_root_semantic_field(req.root)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/corpus/qiraat")
async def compare_qiraat(req: VerseRequest):
    """Compare qira'at (reading traditions) for a verse."""
    try:
        return tool_compare_qiraat_traditions(req.verse_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/corpus/stats")
async def corpus_stats():
    """Get corpus metadata and statistics."""
    try:
        return tool_corpus_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ─────────────────────────────────────────────────────────────────
# Fiqh engine endpoints
# ─────────────────────────────────────────────────────────────────

@app.post("/fiqh/gharar-score")
async def gharar_score(req: GhararRequest):
    """Analyze gharar (contractual ambiguity) and return validity grade."""
    try:
        model = _need('GhararUncertaintyContract', GhararUncertaintyContract)()
        return model.compute({
            "total_attributes": req.total_attributes,
            "unspecified_attributes": req.unspecified_attributes,
            "outcome_mean": req.outcome_mean,
            "outcome_std": req.outcome_std,
            "weight_specification": req.weight_specification,
        })
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/fiqh/salam-validity")
async def salam_validity(req: Dict[str, Any]):
    """Check salam (forward sale) validity against the 6-specification gate."""
    try:
        model = _need('SalamForwardContract', SalamForwardContract)()
        return model.compute(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/fiqh/mudaraba-split")
async def mudaraba_split(req: MudarabaRequest):
    """Calculate mudaraba (PLS) profit shares and check incentive compatibility."""
    try:
        model = _need('MudarabaProfitSharing', MudarabaProfitSharing)()
        return model.compute({
            "capital": req.capital,
            "mudarib_share": req.mudarib_share,
            "scenarios": req.scenarios,
            "outside_wage": req.outside_wage,
        })
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/fiqh/kaffara-chain")
async def kaffara_chain(req: Dict[str, Any]):
    """Resolve kaffara (expiation) obligation: feed/clothe/free vs fast."""
    try:
        model = _need('KaffaraExpiationScaling', KaffaraExpiationScaling)()
        return model.compute(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/fiqh/rahn-secured")
async def rahn_secured(req: Dict[str, Any]):
    """Analyze rahn (collateral pledge): LTV, possession, no-exploitation check."""
    try:
        model = _need('RahnCollateralPledge', RahnCollateralPledge)()
        return model.compute(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/fiqh/nadhr-effective")
async def nadhr_effective(req: Dict[str, Any]):
    """Check nadhr (vow) effectiveness under present bias + kaffara penalty."""
    try:
        model = _need('NadhrVowCommitment', NadhrVowCommitment)()
        return model.compute(req)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/fiqh/faraid-shares")
async def faraid_shares(req: FaraidRequest):
    """Calculate inheritance shares (faraid) by Islamic law."""
    try:
        model = _need('FaraidIntegerPartition', FaraidIntegerPartition)()
        # Adapt the request format for the model
        return model.compute({
            "heirs": req.heirs,
            "estate_value": req.estate_value,
        })
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ─────────────────────────────────────────────────────────────────
# Root endpoint
# ─────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    """API root — lists all available endpoints."""
    return {
        "service": "QuranFrontier API",
        "version": "0.1.0",
        "docs": "/docs",
        "endpoints": {
            "corpus": [
                "POST /corpus/verse — fetch verse by key",
                "POST /corpus/search/semantic — semantic search",
                "POST /corpus/search/root — root search",
                "POST /corpus/analysis — multi-layer analysis",
                "POST /corpus/narrator — narrator verses",
                "POST /corpus/entity — entity verses",
                "POST /corpus/semantic-field — root semantic field",
                "POST /corpus/qiraat — reading traditions",
                "GET /corpus/stats — corpus metadata",
            ],
            "fiqh": [
                "POST /fiqh/gharar-score — contract ambiguity",
                "POST /fiqh/salam-validity — forward sale",
                "POST /fiqh/mudaraba-split — profit sharing",
                "POST /fiqh/kaffara-chain — expiation",
                "POST /fiqh/rahn-secured — collateral",
                "POST /fiqh/nadhr-effective — vow commitment",
                "POST /fiqh/faraid-shares — inheritance",
            ],
        },
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
