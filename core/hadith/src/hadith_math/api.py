"""
Hadith Mathematics API

RESTful API for querying mathematical hadith data:
- Hadith search and retrieval
- Isnad graph queries
- Authentication analysis
- Thematic exploration
- Quran cross-references

Author: QuranFrontier Team
Date: March 16, 2026
"""

from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any, Tuple
import json
from pathlib import Path
import logging
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Hadith Mathematics API",
    description="Mathematical and algorithmic analysis of Hadith collections",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global data storage (would be loaded from database in production)
hadith_data: Dict[str, Any] = {}
narrator_graph_data: Dict[str, Any] = {}
theme_index: Dict[str, List[str]] = {}
quran_cross_ref: Dict[str, List[str]] = {}


# ============== Pydantic Models ==============

class GradeEnum(str, Enum):
    SAHIH = "Sahih"
    HASAN = "Hasan"
    DAEIF = "Da'if"
    MAWDU = "Mawdu'"


class HadithResponse(BaseModel):
    id: str
    collection: str
    book_number: int
    hadith_number: int
    arabic: str
    english: str
    grade: str
    authenticity_prob: float
    isnad: List[Dict[str, Any]]
    isnad_strength: float
    themes: List[Tuple[str, float]]
    ruling_vector: List[float]
    quran_references: List[Tuple[int, int]]


class HadithSearchResponse(BaseModel):
    total: int
    results: List[HadithResponse]
    page: int
    page_size: int


class NarratorResponse(BaseModel):
    name: str
    generation: int
    reliability_score: float
    hadith_count: int
    centrality_metrics: Dict[str, float]


class IsnadGraphResponse(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    statistics: Dict[str, Any]


class AuthenticationAnalysisResponse(BaseModel):
    hadith_id: str
    grade: str
    confidence: float
    chain_strength: float
    corroboration_count: int
    textual_consistency: float
    scholar_evaluations: List[Dict[str, Any]]


class ThemeResponse(BaseModel):
    theme: str
    hadith_count: int
    hadiths: List[str]


class QuranCrossRefResponse(BaseModel):
    surah: int
    ayah: int
    hadiths: List[HadithResponse]


class StatisticsResponse(BaseModel):
    total_hadiths: int
    total_narrators: int
    grade_distribution: Dict[str, int]
    collection_distribution: Dict[str, int]
    theme_count: int
    avg_authenticity: float


# ============== Data Loading ==============

def load_data(data_dir: str = "hadith/data/mathematical"):
    """Load mathematical hadith data from files"""
    global hadith_data, narrator_graph_data, theme_index, quran_cross_ref
    
    data_path = Path(data_dir)
    
    # Load hadiths
    hadith_file = data_path / "hadith_mathematical.json"
    if hadith_file.exists():
        with open(hadith_file, 'r', encoding='utf-8') as f:
            hadith_list = json.load(f)
            hadith_data = {h['id']: h for h in hadith_list}
        logger.info(f"Loaded {len(hadith_data)} hadiths")
    
    # Load narrator graph
    graph_file = data_path / "narrator_graph.json"
    if graph_file.exists():
        with open(graph_file, 'r', encoding='utf-8') as f:
            narrator_graph_data = json.load(f)
        logger.info("Loaded narrator graph")
    
    # Load theme index
    theme_file = data_path / "theme_index.json"
    if theme_file.exists():
        with open(theme_file, 'r', encoding='utf-8') as f:
            theme_index = json.load(f)
        logger.info(f"Loaded {len(theme_index)} themes")
    
    # Load cross-references
    crossref_file = data_path / "quran_cross_ref.json"
    if crossref_file.exists():
        with open(crossref_file, 'r', encoding='utf-8') as f:
            quran_cross_ref = json.load(f)
        logger.info(f"Loaded {len(quran_cross_ref)} cross-references")


# ============== API Endpoints ==============

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "Hadith Mathematics API",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/api/v1/hadith/{hadith_id}", response_model=HadithResponse)
async def get_hadith(
    hadith_id: str = Path(..., description="Hadith ID")
):
    """Get a specific hadith by ID"""
    if hadith_id not in hadith_data:
        raise HTTPException(status_code=404, detail="Hadith not found")
    
    hadith = hadith_data[hadith_id]
    
    return HadithResponse(
        id=hadith['id'],
        collection=hadith['collection'],
        book_number=hadith['book_number'],
        hadith_number=hadith['hadith_number'],
        arabic=hadith['matn']['arabic'],
        english=hadith['matn']['english'],
        grade=hadith['grade'],
        authenticity_prob=hadith['authenticity_prob'],
        isnad=hadith['isnad']['narrators'],
        isnad_strength=hadith['isnad']['strength_score'],
        themes=hadith['matn']['themes'],
        ruling_vector=hadith['matn']['ruling_vector'],
        quran_references=hadith.get('quran_references', [])
    )


@app.get("/api/v1/hadith/search", response_model=HadithSearchResponse)
async def search_hadith(
    q: Optional[str] = Query(None, description="Search query"),
    collection: Optional[str] = Query(None, description="Filter by collection"),
    grade: Optional[GradeEnum] = Query(None, description="Filter by grade"),
    theme: Optional[str] = Query(None, description="Filter by theme"),
    min_authenticity: Optional[float] = Query(None, ge=0, le=1, description="Minimum authenticity probability"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size")
):
    """Search hadiths with filters"""
    results = []
    
    for hadith_id, hadith in hadith_data.items():
        # Apply filters
        if collection and collection.lower() not in hadith['collection'].lower():
            continue
        
        if grade and hadith['grade'] != grade.value:
            continue
        
        if theme:
            hadith_themes = [t[0] for t in hadith['matn']['themes']]
            if theme not in hadith_themes:
                continue
        
        if min_authenticity and hadith['authenticity_prob'] < min_authenticity:
            continue
        
        if q:
            # Simple text search
            search_text = (
                hadith['matn']['arabic'] + " " +
                hadith['matn']['english']
            ).lower()
            if q.lower() not in search_text:
                continue
        
        results.append(hadith)
    
    # Pagination
    total = len(results)
    start = (page - 1) * page_size
    end = start + page_size
    paginated = results[start:end]
    
    # Convert to response format
    response_results = [
        HadithResponse(
            id=h['id'],
            collection=h['collection'],
            book_number=h['book_number'],
            hadith_number=h['hadith_number'],
            arabic=h['matn']['arabic'],
            english=h['matn']['english'],
            grade=h['grade'],
            authenticity_prob=h['authenticity_prob'],
            isnad=h['isnad']['narrators'],
            isnad_strength=h['isnad']['strength_score'],
            themes=h['matn']['themes'],
            ruling_vector=h['matn']['ruling_vector'],
            quran_references=h.get('quran_references', [])
        )
        for h in paginated
    ]
    
    return HadithSearchResponse(
        total=total,
        results=response_results,
        page=page,
        page_size=page_size
    )


@app.get("/api/v1/isnad/{hadith_id}/graph", response_model=IsnadGraphResponse)
async def get_isnad_graph(
    hadith_id: str = Path(..., description="Hadith ID")
):
    """Get isnad chain graph for a hadith"""
    if hadith_id not in hadith_data:
        raise HTTPException(status_code=404, detail="Hadith not found")
    
    hadith = hadith_data[hadith_id]
    isnad = hadith['isnad']
    
    # Build graph representation
    nodes = []
    for i, narrator in enumerate(isnad['narrators']):
        nodes.append({
            "id": narrator['name'],
            "generation": narrator.get('generation', i),
            "order": i
        })
    
    edges = []
    for i in range(len(isnad['narrators']) - 1):
        edges.append({
            "source": isnad['narrators'][i]['name'],
            "target": isnad['narrators'][i + 1]['name'],
            "weight": 1.0
        })
    
    statistics = {
        "length": len(isnad['narrators']),
        "strength": isnad['strength_score'],
        "temporal_valid": isnad.get('temporal_valid', True)
    }
    
    return IsnadGraphResponse(
        nodes=nodes,
        edges=edges,
        statistics=statistics
    )


@app.get("/api/v1/isnad/narrator/{narrator_name}/network")
async def get_narrator_network(
    narrator_name: str = Path(..., description="Narrator name")
):
    """Get narrator connection network"""
    # This would query the full narrator graph
    # Placeholder implementation
    
    connections = []
    for hadith_id, hadith in hadith_data.items():
        narrators = [n['name'] for n in hadith['isnad']['narrators']]
        if narrator_name in narrators:
            idx = narrators.index(narrator_name)
            if idx > 0:
                connections.append({
                    "type": "received_from",
                    "narrator": narrators[idx - 1]
                })
            if idx < len(narrators) - 1:
                connections.append({
                    "type": "transmitted_to",
                    "narrator": narrators[idx + 1]
                })
    
    return {
        "narrator": narrator_name,
        "connections": connections,
        "total_connections": len(connections)
    }


@app.post("/api/v1/authentication/analyze", response_model=AuthenticationAnalysisResponse)
async def analyze_authentication(hadith_id: str):
    """Analyze hadith authentication"""
    if hadith_id not in hadith_data:
        raise HTTPException(status_code=404, detail="Hadith not found")
    
    hadith = hadith_data[hadith_id]
    
    # Return authentication analysis
    return AuthenticationAnalysisResponse(
        hadith_id=hadith_id,
        grade=hadith['grade'],
        confidence=hadith['authenticity_prob'],
        chain_strength=hadith['isnad']['strength_score'],
        corroboration_count=1,  # Would compute from multiple chains
        textual_consistency=1.0,  # Would compute from textual analysis
        scholar_evaluations=[]  # Would load from scholar database
    )


@app.get("/api/v1/theme/{theme_name}/hadiths", response_model=List[HadithResponse])
async def get_hadiths_by_theme(
    theme_name: str = Path(..., description="Theme name")
):
    """Get all hadiths for a theme"""
    if theme_name not in theme_index:
        raise HTTPException(
            status_code=404,
            detail=f"Theme '{theme_name}' not found"
        )
    
    hadith_ids = theme_index[theme_name]
    results = []
    
    for hadith_id in hadith_ids[:100]:  # Limit to 100
        if hadith_id in hadith_data:
            hadith = hadith_data[hadith_id]
            results.append(HadithResponse(
                id=hadith['id'],
                collection=hadith['collection'],
                book_number=hadith['book_number'],
                hadith_number=hadith['hadith_number'],
                arabic=hadith['matn']['arabic'],
                english=hadith['matn']['english'],
                grade=hadith['grade'],
                authenticity_prob=hadith['authenticity_prob'],
                isnad=hadith['isnad']['narrators'],
                isnad_strength=hadith['isnad']['strength_score'],
                themes=hadith['matn']['themes'],
                ruling_vector=hadith['matn']['ruling_vector'],
                quran_references=hadith.get('quran_references', [])
            ))
    
    return results


@app.get("/api/v1/themes", response_model=List[ThemeResponse])
async def list_themes():
    """List all themes with counts"""
    themes = []
    for theme_name, hadith_ids in theme_index.items():
        themes.append(ThemeResponse(
            theme=theme_name,
            hadith_count=len(hadith_ids),
            hadiths=hadith_ids[:10]  # First 10 hadith IDs
        ))
    
    return sorted(themes, key=lambda x: x.hadith_count, reverse=True)


@app.get("/api/v1/quran/{surah}/{ayah}/hadith", response_model=List[HadithResponse])
async def get_hadith_for_quran_verse(
    surah: int = Path(..., ge=1, le=114, description="Surah number"),
    ayah: int = Path(..., ge=1, description="Ayah number")
):
    """Get hadiths that explain a Quranic verse"""
    key = f"{surah}:{ayah}"
    
    if key not in quran_cross_ref:
        return []  # No hadiths for this verse
    
    hadith_ids = quran_cross_ref[key]
    results = []
    
    for hadith_id in hadith_ids:
        if hadith_id in hadith_data:
            hadith = hadith_data[hadith_id]
            results.append(HadithResponse(
                id=hadith['id'],
                collection=hadith['collection'],
                book_number=hadith['book_number'],
                hadith_number=hadith['hadith_number'],
                arabic=hadith['matn']['arabic'],
                english=hadith['matn']['english'],
                grade=hadith['grade'],
                authenticity_prob=hadith['authenticity_prob'],
                isnad=hadith['isnad']['narrators'],
                isnad_strength=hadith['isnad']['strength_score'],
                themes=hadith['matn']['themes'],
                ruling_vector=hadith['matn']['ruling_vector'],
                quran_references=hadith.get('quran_references', [])
            ))
    
    return results


@app.get("/api/v1/statistics/corpus", response_model=StatisticsResponse)
async def get_corpus_statistics():
    """Get corpus-wide statistics"""
    # Compute statistics
    grade_dist = {}
    collection_dist = {}
    authenticity_scores = []
    
    for hadith in hadith_data.values():
        grade = hadith.get('grade', 'Unknown')
        grade_dist[grade] = grade_dist.get(grade, 0) + 1
        
        collection = hadith.get('collection', 'Unknown')
        collection_dist[collection] = collection_dist.get(collection, 0) + 1
        
        authenticity_scores.append(hadith.get('authenticity_prob', 0))
    
    avg_authenticity = (
        sum(authenticity_scores) / len(authenticity_scores)
        if authenticity_scores else 0
    )
    
    return StatisticsResponse(
        total_hadiths=len(hadith_data),
        total_narrators=len(narrator_graph_data.get('nodes', [])),
        grade_distribution=grade_dist,
        collection_distribution=collection_dist,
        theme_count=len(theme_index),
        avg_authenticity=avg_authenticity
    )


@app.get("/api/v1/mathematics/{hadith_id}/formalization")
async def get_mathematical_formalization(
    hadith_id: str = Path(..., description="Hadith ID")
):
    """Get mathematical formalization of a hadith"""
    if hadith_id not in hadith_data:
        raise HTTPException(status_code=404, detail="Hadith not found")
    
    hadith = hadith_data[hadith_id]
    
    formalization = {
        "hadith_id": hadith_id,
        "tuple_representation": {
            "I": {  # Isnad
                "narrators": len(hadith['isnad']['narrators']),
                "strength": hadith['isnad']['strength_score']
            },
            "M": {  # Matn
                "length_arabic": len(hadith['matn']['arabic']),
                "length_english": len(hadith['matn']['english'])
            },
            "G": hadith['grade'],  # Grade
            "S": hadith['collection'],  # Source
            "T": hadith['matn']['themes'],  # Themes
            "R": hadith.get('quran_references', [])  # References
        },
        "ruling_vector": {
            "values": hadith['matn']['ruling_vector'],
            "labels": ["Fard", "Mustahabb", "Mubah", "Makruh", "Haram"]
        },
        "authenticity_probability": hadith['authenticity_prob'],
        "graph_metrics": {
            "isnad_length": len(hadith['isnad']['narrators']),
            "temporal_valid": hadith['isnad'].get('temporal_valid', True)
        }
    }
    
    return formalization


# ============== Startup ==============

@app.on_event("startup")
async def startup_event():
    """Load data on startup"""
    load_data()


# ============== Main ==============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
