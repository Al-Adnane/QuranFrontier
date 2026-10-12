"""
Isnad Graph Analysis Module

Advanced graph-theoretic analysis of narration chains:
- Network centrality measures
- Community detection
- Temporal analysis
- Path analysis
- Vulnerability assessment

Author: QuranFrontier Team
Date: March 16, 2026
"""

import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Optional, Set, Any
from dataclasses import dataclass
import logging
from collections import defaultdict, Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class NarratorMetrics:
    """Centrality and influence metrics for a narrator"""
    degree_centrality: float
    betweenness_centrality: float
    closeness_centrality: float
    pagerank: float
    hadith_count: int
    generation: int
    influence_score: float


@dataclass
class ChainAnalysis:
    """Analysis results for an isnad chain"""
    length: int
    strength: float
    temporal_valid: bool
    geographic_consistent: bool
    unique_narrators: int
    common_teachers: int
    vulnerability_score: float


class IsnadGraphAnalyzer:
    """
    Comprehensive graph analysis for isnad networks
    """
    
    def __init__(self, graph: nx.DiGraph):
        """
        Initialize analyzer
        
        Args:
            graph: Directed graph of narrator relationships
        """
        self.graph = graph
        self.metrics_cache: Dict[str, Any] = {}
    
    def compute_centrality_measures(self) -> Dict[str, NarratorMetrics]:
        """
        Compute centrality measures for all narrators
        
        Returns:
            Dictionary mapping narrator to metrics
        """
        logger.info("Computing centrality measures...")
        
        # Convert to undirected for some measures
        undirected = self.graph.to_undirected()
        
        # Degree centrality
        degree_cent = nx.degree_centrality(undirected)
        
        # Betweenness centrality
        betweenness = nx.betweenness_centrality(self.graph)
        
        # Closeness centrality
        closeness = nx.closeness_centrality(undirected)
        
        # PageRank (importance in transmission)
        pagerank = nx.pagerank(self.graph, max_iter=100)
        
        # Combine into metrics
        narrator_metrics = {}
        
        for node in self.graph.nodes():
            node_data = self.graph.nodes[node]
            
            # Compute influence score (weighted combination)
            influence = (
                0.3 * degree_cent.get(node, 0) +
                0.3 * betweenness.get(node, 0) +
                0.2 * closeness.get(node, 0) +
                0.2 * pagerank.get(node, 0)
            )
            
            metrics = NarratorMetrics(
                degree_centrality=degree_cent.get(node, 0),
                betweenness_centrality=betweenness.get(node, 0),
                closeness_centrality=closeness.get(node, 0),
                pagerank=pagerank.get(node, 0),
                hadith_count=node_data.get("hadith_count", 0),
                generation=node_data.get("generation", 0),
                influence_score=influence
            )
            
            narrator_metrics[node] = metrics
        
        self.metrics_cache["centrality"] = narrator_metrics
        
        logger.info(f"✓ Computed metrics for {len(narrator_metrics)} narrators")
        
        return narrator_metrics
    
    def identify_key_narrators(self, top_n: int = 20) -> List[Tuple[str, NarratorMetrics]]:
        """
        Identify most influential narrators
        
        Args:
            top_n: Number of top narrators to return
        
        Returns:
            List of (narrator, metrics) tuples
        """
        if "centrality" not in self.metrics_cache:
            self.compute_centrality_measures()
        
        metrics = self.metrics_cache["centrality"]
        
        # Sort by influence score
        sorted_narrators = sorted(
            metrics.items(),
            key=lambda x: x[1].influence_score,
            reverse=True
        )
        
        return sorted_narrators[:top_n]
    
    def detect_communities(self) -> List[Set[str]]:
        """
        Detect communities in narrator network
        
        Returns:
            List of communities (sets of narrator names)
        """
        logger.info("Detecting communities...")
        
        # Convert to undirected for community detection
        undirected = self.graph.to_undirected()
        
        # Use Louvain community detection
        try:
            communities = list(nx.community.louvain_communities(undirected))
        except:
            # Fallback to greedy modularity
            communities = list(nx.community.greedy_modularity_communities(undirected))
        
        logger.info(f"✓ Detected {len(communities)} communities")
        
        return communities
    
    def analyze_geographic_distribution(
        self,
        narrator_locations: Dict[str, List[str]]
    ) -> Dict[str, Set[str]]:
        """
        Analyze geographic distribution of narrators
        
        Args:
            narrator_locations: Mapping of narrator to locations
        
        Returns:
            Dictionary mapping location to narrators
        """
        location_narrators = defaultdict(set)
        
        for narrator, locations in narrator_locations.items():
            if narrator in self.graph:
                for location in locations:
                    location_narrators[location].add(narrator)
        
        return dict(location_narrators)
    
    def compute_generation_layers(self) -> Dict[int, Set[str]]:
        """
        Group narrators by generation
        
        Returns:
            Dictionary mapping generation number to narrators
        """
        generations = defaultdict(set)
        
        for node, data in self.graph.nodes(data=True):
            gen = data.get("generation", 0)
            generations[gen].add(node)
        
        return dict(generations)
    
    def find_bottlenecks(self) -> List[str]:
        """
        Find bottleneck narrators (critical for transmission)
        
        Returns:
            List of bottleneck narrator names
        """
        if "centrality" not in self.metrics_cache:
            self.compute_centrality_measures()
        
        metrics = self.metrics_cache["centrality"]
        
        # High betweenness = bottleneck
        bottlenecks = sorted(
            metrics.items(),
            key=lambda x: x[1].betweenness_centrality,
            reverse=True
        )
        
        # Return top 10%
        top_n = max(1, len(bottlenecks) // 10)
        
        return [name for name, _ in bottlenecks[:top_n]]
    
    def analyze_chain(
        self,
        chain_narrators: List[str],
        chain_edges: List[Tuple[str, str]]
    ) -> ChainAnalysis:
        """
        Analyze individual isnad chain
        
        Args:
            chain_narrators: List of narrators in chain
            chain_edges: List of (from, to) edges
        
        Returns:
            Chain analysis results
        """
        # Create subgraph for this chain
        subgraph = nx.DiGraph()
        subgraph.add_nodes_from(chain_narrators)
        subgraph.add_edges_from(chain_edges)
        
        # Chain length
        length = len(chain_narrators)
        
        # Temporal validity
        temporal_valid = self._check_temporal_validity(chain_narrators)
        
        # Geographic consistency
        geographic_consistent = self._check_geographic_consistency(chain_edges)
        
        # Unique narrators
        unique_narrators = len(set(chain_narrators))
        
        # Common teachers (nodes with multiple students in chain)
        in_degrees = dict(subgraph.in_degree())
        common_teachers = sum(1 for d in in_degrees.values() if d > 1)
        
        # Vulnerability (based on single points of failure)
        vulnerability = self._compute_chain_vulnerability(subgraph)
        
        # Strength (based on narrator reliability)
        strength = self._compute_chain_strength(chain_narrators)
        
        return ChainAnalysis(
            length=length,
            strength=strength,
            temporal_valid=temporal_valid,
            geographic_consistent=geographic_consistent,
            unique_narrators=unique_narrators,
            common_teachers=common_teachers,
            vulnerability_score=vulnerability
        )
    
    def _check_temporal_validity(self, chain_narrators: List[str]) -> bool:
        """Check if chain is temporally consistent"""
        # Get generation data
        generations = []
        for narrator in chain_narrators:
            if narrator in self.graph:
                gen = self.graph.nodes[narrator].get("generation", 0)
                generations.append(gen)
        
        if not generations:
            return True
        
        # Check if generations are in order
        return generations == sorted(generations)
    
    def _check_geographic_consistency(self, chain_edges: List[Tuple[str, str]]) -> bool:
        """Check if chain is geographically feasible"""
        # Placeholder - would check if narrators could have met
        return True
    
    def _compute_chain_vulnerability(self, subgraph: nx.DiGraph) -> float:
        """Compute vulnerability score for chain"""
        if len(subgraph) < 3:
            return 0.0
        
        # Based on articulation points
        articulation_points = list(nx.articulation_points(subgraph.to_undirected()))
        
        vulnerability = len(articulation_points) / len(subgraph)
        
        return min(1.0, vulnerability)
    
    def _compute_chain_strength(self, chain_narrators: List[str]) -> float:
        """Compute overall chain strength"""
        if not chain_narrators:
            return 0.0
        
        # Get narrator reliabilities
        reliabilities = []
        for narrator in chain_narrators:
            if narrator in self.graph:
                data = self.graph.nodes[narrator]
                reliability = data.get("reliability_score", 0.5)
                reliabilities.append(reliability)
        
        if not reliabilities:
            return 0.5
        
        # Geometric mean
        log_sum = np.sum(np.log(np.array(reliabilities) + 1e-10))
        strength = np.exp(log_sum / len(reliabilities))
        
        return strength
    
    def find_shortest_paths(
        self,
        source: str,
        target: str,
        max_paths: int = 10
    ) -> List[List[str]]:
        """
        Find shortest narration paths between two narrators
        
        Args:
            source: Source narrator
            target: Target narrator
            max_paths: Maximum number of paths to return
        
        Returns:
            List of paths (each path is list of narrators)
        """
        try:
            paths = list(nx.all_shortest_paths(self.graph, source, target))
            return paths[:max_paths]
        except nx.NetworkXNoPath:
            return []
    
    def compute_transmission_depth(self) -> Dict[str, int]:
        """
        Compute transmission depth from Prophet (ﷺ)
        
        Returns:
            Dictionary mapping narrator to depth
        """
        # Assume "Prophet" or similar is the root
        root_nodes = [n for n in self.graph.nodes() 
                     if "Prophet" in n or "Muhammad" in n]
        
        if not root_nodes:
            logger.warning("No root node (Prophet) found in graph")
            return {}
        
        root = root_nodes[0]
        
        # Compute shortest path lengths from root
        depths = nx.single_source_shortest_path_length(self.graph, root)
        
        return dict(depths)
    
    def visualize_hierarchy(self, max_depth: int = 5) -> Dict[int, List[str]]:
        """
        Create hierarchical visualization data
        
        Args:
            max_depth: Maximum depth to include
        
        Returns:
            Dictionary mapping depth to narrators
        """
        depths = self.compute_transmission_depth()
        
        hierarchy = defaultdict(list)
        
        for narrator, depth in depths.items():
            if depth <= max_depth:
                hierarchy[depth].append(narrator)
        
        return dict(hierarchy)
    
    def export_graph_statistics(self) -> Dict[str, Any]:
        """
        Export comprehensive graph statistics
        
        Returns:
            Dictionary of statistics
        """
        stats = {
            "nodes": self.graph.number_of_nodes(),
            "edges": self.graph.number_of_edges(),
            "density": nx.density(self.graph),
            "is_dag": nx.is_directed_acyclic_graph(self.graph),
            "avg_in_degree": np.mean([d for _, d in self.graph.in_degree()]),
            "avg_out_degree": np.mean([d for _, d in self.graph.out_degree()]),
            "connected_components": nx.number_weakly_connected_components(self.graph),
            "avg_clustering": nx.average_clustering(self.graph.to_undirected())
        }
        
        # Add centrality statistics
        if "centrality" in self.metrics_cache:
            metrics = self.metrics_cache["centrality"]
            stats["centrality_stats"] = {
                "avg_influence": np.mean([m.influence_score for m in metrics.values()]),
                "max_influence": max(m.influence_score for m in metrics.values()),
                "avg_degree": np.mean([m.degree_centrality for m in metrics.values()])
            }
        
        return stats


class TemporalAnalyzer:
    """
    Temporal analysis of isnad networks
    """
    
    def __init__(self, graph: nx.DiGraph):
        self.graph = graph
    
    def analyze_transmission_timeline(self) -> Dict[int, Dict[str, int]]:
        """
        Analyze transmission activity by century
        
        Returns:
            Dictionary mapping century to transmission statistics
        """
        timeline = defaultdict(lambda: {"narrators": 0, "transmissions": 0})
        
        for node, data in self.graph.nodes(data=True):
            death_year = data.get("death_year", None)
            if death_year:
                century = (death_year - 1) // 100 + 1
                timeline[century]["narrators"] += 1
        
        for u, v in self.graph.edges():
            if u in self.graph and v in self.graph:
                u_death = self.graph.nodes[u].get("death_year", 0)
                v_death = self.graph.nodes[v].get("death_year", 0)
                
                if u_death and v_death:
                    century = min(u_death, v_death) // 100 + 1
                    timeline[century]["transmissions"] += 1
        
        return dict(timeline)
    
    def detect_anachronisms(self) -> List[Tuple[str, str, str]]:
        """
        Detect temporal anachronisms in chains
        
        Returns:
            List of (narrator1, narrator2, issue) tuples
        """
        anachronisms = []
        
        for u, v in self.graph.edges():
            u_death = self.graph.nodes[u].get("death_year", None)
            v_birth = self.graph.nodes[v].get("birth_year", None)
            
            if u_death and v_birth:
                if u_death < v_birth + 15:  # Minimum transmission age
                    anachronisms.append((u, v, "death_before_transmission_age"))
        
        return anachronisms


def create_graph_report(analyzer: IsnadGraphAnalyzer) -> Dict[str, Any]:
    """
    Create comprehensive analysis report
    
    Args:
        analyzer: Graph analyzer instance
    
    Returns:
        Report dictionary
    """
    report = {
        "graph_statistics": analyzer.export_graph_statistics(),
        "key_narrators": [
            {"name": name, "influence": metrics.influence_score}
            for name, metrics in analyzer.identify_key_narrators(10)
        ],
        "bottlenecks": analyzer.find_bottlenecks()[:10],
        "transmission_depth": analyzer.compute_transmission_depth(),
        "hierarchy": analyzer.visualize_hierarchy(5)
    }
    
    return report


def main():
    """Example usage"""
    # Create sample graph
    G = nx.DiGraph()
    
    # Add sample narrators
    narrators = [
        ("Prophet Muhammad", {"generation": 0, "death_year": 11}),
        ("Abu Bakr", {"generation": 1, "death_year": 13}),
        ("Umar", {"generation": 1, "death_year": 23}),
        ("Aisha", {"generation": 1, "death_year": 58}),
        ("Alqamah", {"generation": 2, "death_year": 62}),
        ("Az-Zuhri", {"generation": 3, "death_year": 124}),
        ("Malik", {"generation": 4, "death_year": 179}),
        ("Al-Bukhari", {"generation": 5, "death_year": 256}),
        ("Muslim", {"generation": 5, "death_year": 261})
    ]
    
    for name, data in narrators:
        G.add_node(name, **data)
    
    # Add transmission edges
    edges = [
        ("Prophet Muhammad", "Abu Bakr"),
        ("Prophet Muhammad", "Umar"),
        ("Prophet Muhammad", "Aisha"),
        ("Abu Bakr", "Alqamah"),
        ("Aisha", "Alqamah"),
        ("Alqamah", "Az-Zuhri"),
        ("Az-Zuhri", "Malik"),
        ("Malik", "Al-Bukhari"),
        ("Malik", "Muslim")
    ]
    
    for u, v in edges:
        G.add_edge(u, v)
    
    # Analyze
    analyzer = IsnadGraphAnalyzer(G)
    
    # Get key narrators
    key_narrators = analyzer.identify_key_narrators(5)
    print("\nTop 5 Key Narrators:")
    for name, metrics in key_narrators:
        print(f"  {name}: influence={metrics.influence_score:.3f}")
    
    # Get statistics
    stats = analyzer.export_graph_statistics()
    print(f"\nGraph Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
