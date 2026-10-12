#!/usr/bin/env python3
"""
Knowledge Graph Query Example

Query the Neo4j knowledge graph for verse relationships.

Usage:
    python kg_query_example.py --theme mercy
    python kg_query_example.py --verse 1:1
"""

import argparse
from neo4j import GraphDatabase


def connect_to_neo4j(uri="bolt://localhost:7687", user="neo4j", password="password"):
    """Connect to Neo4j database."""
    driver = GraphDatabase.driver(uri, auth=(user, password))
    return driver


def find_verses_by_theme(driver, theme, limit=10):
    """Find verses tagged with a theme."""
    query = """
    MATCH (v:Verse)-[:TAGGED_WITH]->(t:Theme)
    WHERE t.name = $theme
    RETURN v.verse_id as verse_id, v.text_ar as arabic, v.translation_en as english
    LIMIT $limit
    """
    with driver.session() as session:
        result = session.run(query, theme=theme, limit=limit)
        return [record.data() for record in result]


def find_related_verses(driver, verse_id, limit=10):
    """Find verses related to a specific verse."""
    query = """
    MATCH (v1:Verse {verse_id: $verse_id})-[r]-(v2:Verse)
    RETURN v2.verse_id as related_verse, type(r) as relationship, v2.text_ar as arabic
    LIMIT $limit
    """
    with driver.session() as session:
        result = session.run(query, verse_id=verse_id, limit=limit)
        return [record.data() for record in result]


def main():
    parser = argparse.ArgumentParser(description='Knowledge Graph Query Example')
    parser.add_argument('--theme', type=str, help='Theme to search for')
    parser.add_argument('--verse', type=str, help='Verse ID to find related verses')
    parser.add_argument('--limit', type=int, default=10, help='Maximum results')
    args = parser.parse_args()
    
    print("Connecting to Neo4j...")
    driver = connect_to_neo4j()
    
    try:
        if args.theme:
            print(f"\nFinding verses about '{args.theme}'...\n")
            results = find_verses_by_theme(driver, args.theme, args.limit)
            for result in results:
                print(f"{result['verse_id']}: {result['arabic'][:50]}...")
        
        if args.verse:
            print(f"\nFinding verses related to {args.verse}...\n")
            results = find_related_verses(driver, args.verse, args.limit)
            for result in results:
                print(f"{result['related_verse']} ({result['relationship']}): {result['arabic'][:50]}...")
    
    finally:
        driver.close()


if __name__ == '__main__':
    main()
