#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Word Modules API Server - REST API for accessing Quranic word data.

Provides endpoints:
- GET /api/v1/words/{word} - Get word module data
- GET /api/v1/words/search?q={query} - Search words
- GET /api/v1/words/{word}/similar - Get similar words
- GET /api/v1/words/{word}/verses - Get verse occurrences
- GET /api/v1/graph/cooccurrence - Get co-occurrence graph
- GET /api/v1/stats - Get statistics
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Try to import word modules
try:
    from word_modules.modules import get_word, search_words, get_all_words, get_word_count
    MODULES_AVAILABLE = True
except ImportError:
    MODULES_AVAILABLE = False
    print("Warning: Word modules not yet generated. Run pipeline first.")

app = FastAPI(
    title="Quranic Word Modules API",
    description="REST API for accessing individual Quranic word data",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data paths
DATA_DIR = Path(__file__).parent.parent / "output" / "data"
GRAPHS_DIR = Path(__file__).parent.parent / "output" / "graphs"


# Pydantic models
class WordInfo(BaseModel):
    word: str
    normalized: str
    transliteration: str
    root: Optional[str]
    pattern: Optional[str]
    pos: str
    occurrence_count: int


class WordDetail(BaseModel):
    word: str
    data: Dict[str, Any]


class SearchResult(BaseModel):
    query: str
    results: List[str]
    count: int


class Stats(BaseModel):
    total_words: int
    total_occurrences: int
    unique_roots: int
    api_version: str


@app.get("/")
async def root():
    """API root."""
    return {
        "name": "Quranic Word Modules API",
        "version": "1.0.0",
        "endpoints": [
            "/api/v1/words/{word}",
            "/api/v1/words/search",
            "/api/v1/stats"
        ]
    }


@app.get("/api/v1/words/{word}", response_model=WordDetail)
async def get_word_data(word: str):
    """
    Get complete data for a specific word.
    
    Args:
        word: Arabic word
        
    Returns:
        Word data including occurrences, contexts, embeddings
    """
    if not MODULES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Word modules not yet generated")
    
    module = get_word(word)
    if not module:
        raise HTTPException(status_code=404, detail=f"Word '{word}' not found")
    
    return WordDetail(word=word, data=module.WORD_DATA)


@app.get("/api/v1/words/{word}/info", response_model=WordInfo)
async def get_word_info(word: str):
    """Get basic info for a word."""
    if not MODULES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Word modules not yet generated")
    
    module = get_word(word)
    if not module:
        raise HTTPException(status_code=404, detail=f"Word '{word}' not found")
    
    return WordInfo(
        word=module.WORD,
        normalized=module.NORMALIZED,
        transliteration=module.TRANSLITERATION,
        root=module.ROOT,
        pattern=module.PATTERN,
        pos=module.POS,
        occurrence_count=module.OCCURRENCE_COUNT
    )


@app.get("/api/v1/words/{word}/verses")
async def get_word_verses(word: str):
    """Get verse occurrences for a word."""
    if not MODULES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Word modules not yet generated")
    
    module = get_word(word)
    if not module:
        raise HTTPException(status_code=404, detail=f"Word '{word}' not found")
    
    return {
        "word": word,
        "verses": module.get_verses(),
        "count": module.get_occurrence_count()
    }


@app.get("/api/v1/words/{word}/similar")
async def get_similar_words(word: str, threshold: float = 0.8):
    """
    Get semantically similar words.
    
    Args:
        word: Arabic word
        threshold: Minimum similarity score (0.0-1.0)
    """
    if not MODULES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Word modules not yet generated")
    
    module = get_word(word)
    if not module:
        raise HTTPException(status_code=404, detail=f"Word '{word}' not found")
    
    similar = module.get_similar_words(threshold)
    
    return {
        "word": word,
        "threshold": threshold,
        "similar_words": similar,
        "count": len(similar)
    }


@app.get("/api/v1/words/search", response_model=SearchResult)
async def search_words_endpoint(
    q: str = Query(..., description="Search query"),
    root: Optional[str] = Query(None, description="Filter by root"),
    pos: Optional[str] = Query(None, description="Filter by POS")
):
    """
    Search words by query.
    
    Args:
        q: Search query
        root: Optional root filter
        pos: Optional POS filter
    """
    if not MODULES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Word modules not yet generated")
    
    # Search implementation
    all_words = get_all_words()
    results = []
    
    for word, info in all_words.items():
        # Check if query matches
        if q in word or q in info.get("transliteration", ""):
            # Apply filters
            if root and info.get("root") != root:
                continue
            if pos and info.get("pos") != pos:
                continue
            results.append(word)
    
    return SearchResult(query=q, results=results, count=len(results))


@app.get("/api/v1/words/by-root/{root}")
async def get_words_by_root(root: str):
    """Get all words sharing a common root."""
    if not MODULES_AVAILABLE:
        raise HTTPException(status_code=503, detail="Word modules not yet generated")
    
    words = search_words(root=root)
    
    return {
        "root": root,
        "words": words,
        "count": len(words)
    }


@app.get("/api/v1/stats", response_model=Stats)
async def get_stats():
    """Get corpus statistics."""
    if not MODULES_AVAILABLE:
        return Stats(
            total_words=0,
            total_occurrences=0,
            unique_roots=0,
            api_version="1.0.0"
        )
    
    all_words = get_all_words()
    
    # Count unique roots
    roots = set()
    total_occurrences = 0
    
    for word, info in all_words.items():
        if info.get("root"):
            roots.add(info["root"])
        total_occurrences += info.get("occurrences", 0)
    
    return Stats(
        total_words=len(all_words),
        total_occurrences=total_occurrences,
        unique_roots=len(roots),
        api_version="1.0.0"
    )


@app.get("/api/v1/graph/cooccurrence")
async def get_cooccurrence_graph():
    """Get word co-occurrence graph."""
    graph_file = GRAPHS_DIR / "cooccurrence_graph.json"
    
    if not graph_file.exists():
        raise HTTPException(status_code=404, detail="Graph not yet generated")
    
    with open(graph_file, 'r', encoding='utf-8') as f:
        graph = json.load(f)
    
    return graph


@app.get("/api/v1/graph/roots")
async def get_root_graph():
    """Get root-based word graph."""
    graph_file = GRAPHS_DIR / "root_graph.json"
    
    if not graph_file.exists():
        raise HTTPException(status_code=404, detail="Graph not yet generated")
    
    with open(graph_file, 'r', encoding='utf-8') as f:
        graph = json.load(f)
    
    return graph


def main():
    """Run API server."""
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
