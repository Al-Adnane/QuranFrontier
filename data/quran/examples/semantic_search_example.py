#!/usr/bin/env python3
"""
Semantic Search Example

Find Quranic verses by semantic meaning using AraBERT embeddings.

Usage:
    python semantic_search_example.py mercy
    python semantic_search_example.py justice --top-k 20
"""

import json
import argparse
import numpy as np
from scipy.spatial.distance import cosine


def load_embeddings():
    """Load verse and concept embeddings."""
    with open('../embeddings/arabert_embeddings.json', 'r') as f:
        verse_emb = json.load(f)
    
    with open('../embeddings/concept_embeddings.json', 'r') as f:
        concept_emb = json.load(f)
    
    return verse_emb['data'], concept_emb['data']


def search_by_concept(verse_embeddings, concept_embeddings, concept_name, top_k=10, threshold=0.75):
    """
    Find verses semantically similar to a concept.
    
    Args:
        verse_embeddings: Dict of verse_id -> embedding
        concept_embeddings: Dict of concept_name -> embedding
        concept_name: Name of the concept to search for
        top_k: Number of top results to return
        threshold: Minimum similarity threshold
    
    Returns:
        List of (verse_id, similarity_score) tuples
    """
    if concept_name not in concept_embeddings:
        available = list(concept_embeddings.keys())
        raise ValueError(f"Concept '{concept_name}' not found. Available: {available[:10]}...")
    
    concept_emb = np.array(concept_embeddings[concept_name])
    
    similarities = []
    for verse_id, verse_emb in verse_embeddings.items():
        similarity = 1 - cosine(concept_emb, verse_emb)
        if similarity >= threshold:
            similarities.append((verse_id, similarity))
    
    # Sort by similarity (descending)
    similarities.sort(key=lambda x: x[1], reverse=True)
    
    return similarities[:top_k]


def main():
    parser = argparse.ArgumentParser(description='Semantic Search for Quranic Verses')
    parser.add_argument('concept', type=str, help='Concept to search for (e.g., mercy, justice)')
    parser.add_argument('--top-k', type=int, default=10, help='Number of top results')
    parser.add_argument('--threshold', type=float, default=0.75, help='Similarity threshold')
    args = parser.parse_args()
    
    print(f"Loading embeddings...")
    verse_emb, concept_emb = load_embeddings()
    print(f"Loaded {len(verse_emb)} verse embeddings")
    print(f"Loaded {len(concept_emb)} concept embeddings")
    
    print(f"\nSearching for verses about '{args.concept}'...\n")
    results = search_by_concept(verse_emb, concept_emb, args.concept, args.top_k, args.threshold)
    
    print(f"Top {len(results)} verses about '{args.concept}':\n")
    for verse_id, similarity in results:
        print(f"{verse_id}: {similarity:.3f}")


if __name__ == '__main__':
    main()
