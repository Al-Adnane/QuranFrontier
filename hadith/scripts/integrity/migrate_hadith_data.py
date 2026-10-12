#!/usr/bin/env python3
"""
Migration: Clean existing hadith data

Removes self-loops and cycles from:
- isnad_chains.json
- narrator_graph.json

Preserves backups and emits audit log.
"""

import json
import networkx as nx
from pathlib import Path
from datetime import datetime
import sys
import os

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from hadith_math.integrity.narrator_tokenizer import NarratorTokenValidator
from hadith_math.integrity.graph_validator import GraphValidator

HADITH_DIR = Path(str(Path(__file__).resolve().parents[3]) + '/hadith')
ISNAD_FILE = HADITH_DIR / "data/model_ready_data/isnad_chains.json"
GRAPH_FILE = HADITH_DIR / "data/mathematical_models/narrator_graph.json"
AUDIT_DIR = HADITH_DIR / "data/verification_reports"
AUDIT_FILE = AUDIT_DIR / "migration_audit.json"


def ensure_audit_dir():
    """Create audit directory if it doesn't exist."""
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)


def migrate_isnad_chains():
    """Clean isnad_chains.json."""
    print("Migrating isnad_chains.json...")

    if not ISNAD_FILE.exists():
        print(f"  WARNING: {ISNAD_FILE} not found, skipping")
        return 0

    with open(ISNAD_FILE) as f:
        data = json.load(f)

    # Handle both formats: {"chains": [...]} and [...]
    if isinstance(data, dict) and "chains" in data:
        chains = data["chains"]
        was_dict = True
    else:
        chains = data if isinstance(data, list) else []
        was_dict = False

    # Backup
    backup_path = ISNAD_FILE.with_suffix('.json.bak')
    with open(backup_path, 'w') as f:
        json.dump(data, f)
    print(f"  Backup: {backup_path}")

    removed_count = 0
    for chain in chains:
        # Step 1: Clean narrator tokens
        original_narrators = chain.get("narrators", [])
        clean_narrators, removed = NarratorTokenValidator.validate_and_clean(
            original_narrators
        )

        if len(removed) > 0:
            chain["narrators"] = clean_narrators
            removed_count += len(removed)

        # Step 2: Remove self-loop edges
        original_edges = chain.get("edges", [])
        clean_edges = [
            e for e in original_edges
            if e.get("source") != e.get("target")
        ]

        if len(clean_edges) < len(original_edges):
            chain["edges"] = clean_edges

    # Write cleaned data in same format as input
    output = {"chains": chains} if was_dict else chains
    with open(ISNAD_FILE, 'w') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"  Cleaned: Removed {removed_count} bad narrator tokens")
    return removed_count


def migrate_narrator_graph():
    """Clean narrator_graph.json."""
    print("Migrating narrator_graph.json...")

    if not GRAPH_FILE.exists():
        print(f"  WARNING: {GRAPH_FILE} not found, skipping")
        return 0, 0

    with open(GRAPH_FILE) as f:
        data = json.load(f)

    # Load as NetworkX graph
    G = nx.node_link_graph(data, directed=True)

    # Backup
    backup_path = GRAPH_FILE.with_suffix('.json.bak')
    with open(backup_path, 'w') as f:
        json.dump(data, f)
    print(f"  Backup: {backup_path}")

    # Remove self-loops
    self_loops = list(nx.selfloop_edges(G))
    G.remove_edges_from(self_loops)
    print(f"  Removed {len(self_loops)} self-loops")

    # Remove cycles
    cycles_removed = 0
    max_iterations = 100
    iteration = 0
    while not nx.is_directed_acyclic_graph(G) and iteration < max_iterations:
        cycles = list(nx.simple_cycles(G))
        if not cycles:
            break
        cycle = cycles[0]
        GraphValidator.remove_cycle(G, cycle)
        cycles_removed += 1
        iteration += 1

    print(f"  Removed {cycles_removed} cycle-causing edges")

    # Serialize back
    cleaned_data = nx.node_link_data(G, edges='edges')
    with open(GRAPH_FILE, 'w') as f:
        json.dump(cleaned_data, f, indent=2, ensure_ascii=False)

    return len(self_loops), cycles_removed


def main():
    print("=" * 60)
    print("HADITH DATA MIGRATION")
    print("=" * 60)

    ensure_audit_dir()

    isnad_removed = migrate_isnad_chains()
    self_loops, cycles = migrate_narrator_graph()

    # Write audit log
    audit = {
        "timestamp": datetime.now().isoformat(),
        "isnad_chains": {
            "tokens_removed": isnad_removed,
            "file": str(ISNAD_FILE),
            "backup": str(ISNAD_FILE.with_suffix('.json.bak'))
        },
        "narrator_graph": {
            "self_loops_removed": self_loops,
            "cycles_removed": cycles,
            "file": str(GRAPH_FILE),
            "backup": str(GRAPH_FILE.with_suffix('.json.bak'))
        }
    }

    with open(AUDIT_FILE, 'w') as f:
        json.dump(audit, f, indent=2)

    print(f"\nAudit log: {AUDIT_FILE}")
    print("✓ Migration complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
