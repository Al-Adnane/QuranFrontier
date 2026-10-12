
import sys
import os
import json

# Add parent of huggingface_space to path to import agent
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from tools.entrypoints.quranfrontier_agent import generate, classify, tools, FIQH_RULINGS, SURAH_MAP, HADITH_COLLECTIONS, VERSE_DB, HADITH_DB

def get_agent_answer(question: str) -> str:
    """Get grounded answer from QuranFrontier agent."""
    c = classify(question)
    answer = generate(question)
    return answer

def list_agent_tools() -> list:
    """Return available agent tools."""
    return [t['name'] for t in tools.list_tools()]

def agent_chat(question: str) -> tuple:
    """Full agent response with sources."""
    if not question:
        return "Ask a question about Fiqh, Quran, or Hadith.", {}
    
    c = classify(question)
    answer = generate(question)
    
    # Gather sources
    sources = {
        "track": c["track"],
        "category": c["category"],
        "madhab": c.get("madhab"),
        "question_type": c["qtype"],
        "quran_refs": [v[0] for v in VERSE_DB.get(c["category"], [])],
        "hadith_sources": [h[0] for h in HADITH_DB.get(c["category"], [])],
        "fiqh_rulings": list(FIQH_RULINGS.get(c["category"], {}).keys()) if c["category"] in FIQH_RULINGS else [],
    }
    
    return answer, sources
