"""Graph Integrity Validation

Ensures narrator graphs are DAGs with no self-loops.
Runs after graph construction, before serialization.
"""

import networkx as nx
from typing import Tuple, List
import logging

logger = logging.getLogger(__name__)


class GraphValidator:
    """Validate graph structure against Islamic isnad requirements."""

    @staticmethod
    def has_self_loops(graph: nx.DiGraph) -> List[Tuple[str, str]]:
        """Find all self-loop edges."""
        return list(nx.selfloop_edges(graph))

    @staticmethod
    def has_cycles(graph: nx.DiGraph) -> List[List[str]]:
        """Find all cycles."""
        try:
            cycles = list(nx.simple_cycles(graph))
            return cycles
        except:
            return []

    @staticmethod
    def is_valid_isnad_graph(graph: nx.DiGraph) -> Tuple[bool, List[str]]:
        """
        Check if graph is valid for Islamic isnad analysis.

        Requirements:
        1. Must be a Directed Acyclic Graph (DAG)
        2. Must have no self-loops

        Returns:
            (is_valid, list_of_violations)
        """
        violations = []

        # Check self-loops
        self_loops = GraphValidator.has_self_loops(graph)
        if self_loops:
            violations.append(f"Self-loops found: {self_loops}")

        # Check cycles
        cycles = GraphValidator.has_cycles(graph)
        if cycles:
            violations.append(f"Cycles found: {cycles}")

        # Check DAG property
        if not nx.is_directed_acyclic_graph(graph):
            violations.append("Graph is not a Directed Acyclic Graph (DAG)")

        return len(violations) == 0, violations

    @staticmethod
    def validate_or_raise(graph: nx.DiGraph) -> None:
        """Validate graph, raise exception if invalid."""
        is_valid, violations = GraphValidator.is_valid_isnad_graph(graph)
        if not is_valid:
            error_msg = "Graph integrity violation(s):\n" + "\n".join(violations)
            logger.error(error_msg)
            raise ValueError(error_msg)

    @staticmethod
    def remove_cycle(graph: nx.DiGraph, cycle: List[str]) -> None:
        """
        Remove the weakest edge from a cycle.
        Weakest = lowest weight (or if equal, lowest source reliability).
        """
        if len(cycle) < 2:
            return

        # Find all edges in cycle
        cycle_edges = []
        for i in range(len(cycle)):
            u = cycle[i]
            v = cycle[(i + 1) % len(cycle)]
            if graph.has_edge(u, v):
                weight = graph[u][v].get('weight', 1.0)
                cycle_edges.append((u, v, weight))

        if not cycle_edges:
            return

        # Remove edge with minimum weight
        min_edge = min(cycle_edges, key=lambda x: x[2])
        graph.remove_edge(min_edge[0], min_edge[1])
        logger.info(f"Removed cycle edge: {min_edge[0]} → {min_edge[1]}")
