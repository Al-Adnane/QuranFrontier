#!/usr/bin/env python3
"""
UNIFIED KNOWLEDGE GRAPH CONSTRUCTION

Builds a comprehensive knowledge graph connecting all 19 scientific domains
from core.hadith literature.

Features:
- Multi-layer graph (domains, concepts, hadiths, subdomains)
- Centrality analysis (degree, betweenness, PageRank)
- Community detection
- Path finding between concepts
- Cross-domain bridge identification
- Knowledge gap detection

Usage:
    python3 docs/build_knowledge_graph.py --all
    python3 docs/build_knowledge_graph.py --centrality
    python3 docs/build_knowledge_graph.py --communities
    python3 docs/build_knowledge_graph.py --paths

Author: QuranFrontier AI Research
Date: March 16, 2026
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple, Set
from collections import defaultdict, Counter
from dataclasses import dataclass, field, asdict

import networkx as nx
import numpy as np

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class GraphNode:
    """Node in the knowledge graph"""
    id: str
    type: str  # domain, concept, hadith, subdomain
    label: str
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphEdge:
    """Edge in the knowledge graph"""
    source: str
    target: str
    relation: str
    weight: float = 1.0
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphStatistics:
    """Statistics about the knowledge graph"""
    num_nodes: int
    num_edges: int
    num_domains: int
    num_concepts: int
    num_hadiths: int
    num_subdomains: int
    density: float
    avg_degree: float
    diameter: Optional[int]
    num_components: int
    largest_component_size: int


# ============================================================================
# KNOWLEDGE GRAPH BUILDER
# ============================================================================

class HadithKnowledgeGraphBuilder:
    """
    Build unified knowledge graph from all hadith science extractions
    """
    
    def __init__(self):
        self.graph = nx.MultiDiGraph()
        self.statistics = None
        self.centrality_metrics = {}
        self.communities = []
        
    def load_all_extractions(self, data_dir: str = 'hadith/data/comprehensive_science') -> List[Dict]:
        """Load all extraction data"""
        all_file = Path(data_dir) / 'all_extractions.json'
        
        if not all_file.exists():
            logger.error(f"All extractions file not found: {all_file}")
            return []
        
        with open(all_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        logger.info(f"Loaded {len(data)} extractions")
        return data
    
    def build_graph(self, extractions: List[Dict]):
        """Build knowledge graph from extractions"""
        logger.info("Building knowledge graph...")
        
        # Track nodes and edges
        nodes_added = set()
        edges_added = defaultdict(int)
        
        for i, extraction in enumerate(extractions):
            # Extract fields
            domain = extraction.get('domain', 'unknown')
            concept = extraction.get('scientific_concept', 'unknown')
            hadith_id = extraction.get('hadith_id', f'hadith_{i}')
            subdomain = extraction.get('subdomain', 'general')
            keywords = extraction.get('keywords_found', [])
            confidence = extraction.get('confidence', 0.8)
            
            # Add domain node
            if domain not in nodes_added:
                self.graph.add_node(
                    domain,
                    type='domain',
                    label=domain,
                    color='blue',
                    size=300
                )
                nodes_added.add(domain)
            
            # Add concept node
            if concept not in nodes_added:
                self.graph.add_node(
                    concept,
                    type='concept',
                    label=concept,
                    color='green',
                    size=100
                )
                nodes_added.add(concept)
            
            # Add hadith node
            if hadith_id not in nodes_added:
                self.graph.add_node(
                    hadith_id,
                    type='hadith',
                    label=hadith_id,
                    color='red',
                    size=50
                )
                nodes_added.add(hadith_id)
            
            # Add subdomain node
            if subdomain and subdomain not in nodes_added:
                self.graph.add_node(
                    subdomain,
                    type='subdomain',
                    label=subdomain,
                    color='orange',
                    size=80
                )
                nodes_added.add(subdomain)
            
            # Add edges with weights
            # Domain → Concept
            edge_key = (domain, concept, 'contains')
            edges_added[edge_key] += 1
            
            # Concept → Hadith
            edge_key = (concept, hadith_id, 'found_in')
            edges_added[edge_key] += 1
            
            # Domain → Subdomain
            if subdomain:
                edge_key = (domain, subdomain, 'has_subdomain')
                edges_added[edge_key] += 1
                
                # Subdomain → Concept
                edge_key = (subdomain, concept, 'categorizes')
                edges_added[edge_key] += 1
            
            # Add keyword edges
            for keyword in keywords:
                if keyword and keyword not in nodes_added:
                    self.graph.add_node(
                        keyword,
                        type='keyword',
                        label=keyword,
                        color='purple',
                        size=60
                    )
                    nodes_added.add(keyword)
                
                edge_key = (concept, keyword, 'related_to')
                edges_added[edge_key] += 1
        
        # Now add all edges with aggregated weights
        for (source, target, relation), weight in edges_added.items():
            if self.graph.has_node(source) and self.graph.has_node(target):
                self.graph.add_edge(
                    source,
                    target,
                    relation=relation,
                    weight=weight,
                    label=relation
                )
        
        logger.info(f"Graph built: {self.graph.number_of_nodes()} nodes, {self.graph.number_of_edges()} edges")
        
        # Compute statistics
        self.compute_statistics()
    
    def compute_statistics(self):
        """Compute graph statistics"""
        num_nodes = self.graph.number_of_nodes()
        num_edges = self.graph.number_of_edges()
        
        # Count by type
        node_types = Counter(
            d.get('type', 'unknown')
            for n, d in self.graph.nodes(data=True)
        )
        
        # Density
        density = nx.density(self.graph)
        
        # Average degree
        degrees = [d for n, d in self.graph.degree()]
        avg_degree = np.mean(degrees) if degrees else 0
        
        # Components
        if self.graph.number_of_nodes() > 0:
            # Convert to undirected for component analysis
            undirected = self.graph.to_undirected()
            components = list(nx.connected_components(undirected))
            num_components = len(components)
            largest_component = max(len(c) for c in components) if components else 0
            
            # Diameter (of largest component)
            if largest_component > 1:
                largest_subgraph = undirected.subgraph(components[0])
                try:
                    diameter = nx.diameter(largest_subgraph)
                except:
                    diameter = None
            else:
                diameter = None
        else:
            num_components = 0
            largest_component = 0
            diameter = None
        
        self.statistics = GraphStatistics(
            num_nodes=num_nodes,
            num_edges=num_edges,
            num_domains=node_types.get('domain', 0),
            num_concepts=node_types.get('concept', 0),
            num_hadiths=node_types.get('hadith', 0),
            num_subdomains=node_types.get('subdomain', 0),
            density=density,
            avg_degree=avg_degree,
            diameter=diameter,
            num_components=num_components,
            largest_component_size=largest_component
        )
        
        logger.info(f"Statistics computed: {num_nodes} nodes, {num_edges} edges")
    
    def compute_centrality(self):
        """Compute centrality metrics for all nodes"""
        logger.info("Computing centrality metrics...")
        
        # Convert to undirected for some metrics
        undirected = self.graph.to_undirected()
        
        # Degree centrality
        degree_cent = nx.degree_centrality(undirected)
        top_degree = sorted(degree_cent.items(), key=lambda x: x[1], reverse=True)[:50]
        
        # Betweenness centrality
        betweenness_cent = nx.betweenness_centrality(undirected)
        top_betweenness = sorted(betweenness_cent.items(), key=lambda x: x[1], reverse=True)[:50]
        
        # Closeness centrality
        closeness_cent = nx.closeness_centrality(undirected)
        top_closeness = sorted(closeness_cent.items(), key=lambda x: x[1], reverse=True)[:50]
        
        # PageRank (on directed graph)
        try:
            pagerank = nx.pagerank(self.graph, max_iter=100)
            top_pagerank = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)[:50]
        except:
            pagerank = {}
            top_pagerank = []
        
        # Store metrics
        self.centrality_metrics = {
            'degree': dict(top_degree),
            'betweenness': dict(top_betweenness),
            'closeness': dict(top_closeness),
            'pagerank': dict(top_pagerank),
        }
        
        # Identify hub nodes (top 1% by degree)
        threshold = np.percentile(list(degree_cent.values()), 99)
        hubs = [node for node, cent in degree_cent.items() if cent >= threshold]
        
        # Identify bridge nodes (top 1% by betweenness)
        threshold = np.percentile(list(betweenness_cent.values()), 99)
        bridges = [node for node, cent in betweenness_cent.items() if cent >= threshold]
        
        logger.info(f"Centrality computed: {len(hubs)} hubs, {len(bridges)} bridges")
        
        return {
            'hubs': hubs,
            'bridges': bridges,
            'top_degree': top_degree[:20],
            'top_betweenness': top_betweenness[:20],
            'top_pagerank': top_pagerank[:20],
        }
    
    def detect_communities(self):
        """Detect communities in the graph"""
        logger.info("Detecting communities...")
        
        # Convert to undirected
        undirected = self.graph.to_undirected()
        
        # Try Louvain community detection
        try:
            import community as community_louvain
            partition = community_louvain.best_partition(undirected, random_state=42)
            
            # Group nodes by community
            communities = defaultdict(list)
            for node, comm_id in partition.items():
                communities[comm_id].append(node)
            
            self.communities = [
                {'id': comm_id, 'nodes': nodes, 'size': len(nodes)}
                for comm_id, nodes in communities.items()
            ]
            
            logger.info(f"Found {len(self.communities)} communities (Louvain)")
            
        except ImportError:
            # Fallback: connected components
            components = list(nx.connected_components(undirected))
            self.communities = [
                {'id': i, 'nodes': list(comp), 'size': len(comp)}
                for i, comp in enumerate(components)
            ]
            logger.info(f"Found {len(self.communities)} communities (connected components)")
        
        # Analyze community composition
        for community in self.communities[:10]:  # Top 10
            node_types = Counter(
                self.graph.nodes[n].get('type', 'unknown')
                for n in community['nodes']
            )
            community['composition'] = dict(node_types)
        
        return self.communities
    
    def find_shortest_paths(self, source: str, target: str) -> List[List[str]]:
        """Find shortest paths between two nodes"""
        if not self.graph.has_node(source) or not self.graph.has_node(target):
            return []
        
        # Convert to undirected for path finding
        undirected = self.graph.to_undirected()
        
        try:
            paths = list(nx.all_shortest_paths(undirected, source, target))
            return paths
        except nx.NetworkXNoPath:
            return []
    
    def identify_knowledge_gaps(self) -> List[Dict]:
        """Identify potential knowledge gaps in the graph"""
        gaps = []
        
        # Find isolated concepts (only connected to one domain)
        for node, data in self.graph.nodes(data=True):
            if data.get('type') == 'concept':
                neighbors = list(self.graph.neighbors(node))
                if len(neighbors) <= 2:
                    gaps.append({
                        'type': 'isolated_concept',
                        'node': node,
                        'connections': len(neighbors),
                        'description': f"Concept '{node}' has few connections"
                    })
        
        # Find domains with few concepts
        domain_concept_counts = defaultdict(int)
        for u, v, data in self.graph.edges(data=True):
            if data.get('relation') == 'contains':
                domain_concept_counts[u] += 1
        
        for domain, count in domain_concept_counts.items():
            if count < 50:
                gaps.append({
                    'type': 'sparse_domain',
                    'domain': domain,
                    'concept_count': count,
                    'description': f"Domain '{domain}' has few concepts"
                })
        
        # Find missing cross-domain links
        domains = [n for n, d in self.graph.nodes(data=True) if d.get('type') == 'domain']
        for i, d1 in enumerate(domains):
            for d2 in domains[i+1:]:
                # Check if they share concepts
                d1_concepts = set(self.graph.successors(d1))
                d2_concepts = set(self.graph.successors(d2))
                shared = d1_concepts & d2_concepts
                
                if len(shared) < 3:
                    gaps.append({
                        'type': 'weak_domain_link',
                        'domains': [d1, d2],
                        'shared_concepts': len(shared),
                        'description': f"Weak connection between {d1} and {d2}"
                    })
        
        logger.info(f"Identified {len(gaps)} potential knowledge gaps")
        return gaps
    
    def save_graph(self, output_path: str):
        """Save graph to JSON"""
        logger.info(f"Saving graph to {output_path}...")
        
        graph_data = {
            'metadata': {
                'created': datetime.now().isoformat(),
                'source': 'hadith_science_extractions',
                'version': '1.0'
            },
            'statistics': asdict(self.statistics) if self.statistics else {},
            'nodes': [
                {
                    'id': n,
                    **d
                }
                for n, d in self.graph.nodes(data=True)
            ],
            'edges': [
                {
                    'source': u,
                    'target': v,
                    **d
                }
                for u, v, d in self.graph.edges(data=True)
            ],
            'centrality': self.centrality_metrics,
            'communities': self.communities[:20],  # Top 20 communities
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(graph_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Graph saved: {len(graph_data['nodes'])} nodes, {len(graph_data['edges'])} edges")
    
    def generate_summary_report(self, output_path: str):
        """Generate summary report"""
        logger.info(f"Generating summary report to {output_path}...")
        
        # Get top concepts by centrality
        top_concepts = {
            'by_degree': [
                (n, self.graph.nodes[n].get('label', n), v)
                for n, v in self.centrality_metrics.get('degree', {}).items()
                if self.graph.nodes[n].get('type') == 'concept'
            ][:20],
            'by_betweenness': [
                (n, self.graph.nodes[n].get('label', n), v)
                for n, v in self.centrality_metrics.get('betweenness', {}).items()
                if self.graph.nodes[n].get('type') == 'concept'
            ][:20],
        }
        
        # Get domain statistics
        domain_stats = {}
        for node, data in self.graph.nodes(data=True):
            if data.get('type') == 'domain':
                successors = list(self.graph.successors(node))
                domain_stats[node] = {
                    'concepts': len(successors),
                    'label': data.get('label', node),
                }
        
        report = {
            'metadata': {
                'generated': datetime.now().isoformat(),
                'graph_file': output_path.replace('.json', '_graph.json'),
            },
            'statistics': asdict(self.statistics) if self.statistics else {},
            'domain_statistics': domain_stats,
            'top_concepts': top_concepts,
            'communities_summary': [
                {
                    'id': c['id'],
                    'size': c['size'],
                    'composition': c.get('composition', {}),
                }
                for c in self.communities[:10]
            ],
            'knowledge_gaps': self.identify_knowledge_gaps()[:20],
            'research_opportunities': self._generate_research_opportunities(),
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Summary report saved to {output_path}")
    
    def _generate_research_opportunities(self) -> List[Dict]:
        """Generate research opportunities from graph analysis"""
        opportunities = []
        
        # High betweenness concepts (potential research bridges)
        for node, score in list(self.centrality_metrics.get('betweenness', {}).items())[:10]:
            if self.graph.nodes[node].get('type') == 'concept':
                opportunities.append({
                    'type': 'bridge_concept',
                    'concept': node,
                    'betweenness': score,
                    'description': f"Study '{node}' as bridge between domains"
                })
        
        # Weak domain links (opportunity for interdisciplinary work)
        domains = [n for n, d in self.graph.nodes(data=True) if d.get('type') == 'domain']
        for d1 in domains[:5]:
            for d2 in domains[:5]:
                if d1 < d2:
                    d1_concepts = set(self.graph.successors(d1))
                    d2_concepts = set(self.graph.successors(d2))
                    shared = d1_concepts & d2_concepts
                    
                    if len(shared) < 5 and len(shared) > 0:
                        opportunities.append({
                            'type': 'interdisciplinary',
                            'domains': [d1, d2],
                            'shared_concepts': list(shared),
                            'description': f"Explore connections between {d1} and {d2}"
                        })
        
        return opportunities[:20]


# ============================================================================
# MAIN PIPELINE
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description='Build Hadith Knowledge Graph')
    parser.add_argument('--all', action='store_true', help='Run full pipeline')
    parser.add_argument('--centrality', action='store_true', help='Compute centrality only')
    parser.add_argument('--communities', action='store_true', help='Detect communities only')
    parser.add_argument('--output', type=str, default='hadith/data/knowledge_graph', help='Output directory')
    
    args = parser.parse_args()
    
    # Initialize builder
    builder = HadithKnowledgeGraphBuilder()
    
    # Load data
    extractions = builder.load_all_extractions()
    
    if not extractions:
        logger.error("No extractions loaded. Exiting.")
        return
    
    # Build graph
    builder.build_graph(extractions)
    
    # Compute centrality
    centrality_results = builder.compute_centrality()
    
    # Detect communities
    communities = builder.detect_communities()
    
    # Identify knowledge gaps
    gaps = builder.identify_knowledge_gaps()
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save graph
    graph_path = output_dir / 'unified_knowledge_graph.json'
    builder.save_graph(str(graph_path))
    
    # Save summary report
    report_path = output_dir / 'knowledge_graph_summary.json'
    builder.generate_summary_report(str(report_path))
    
    # Print summary
    logger.info("\n" + "="*60)
    logger.info("KNOWLEDGE GRAPH SUMMARY")
    logger.info("="*60)
    
    if builder.statistics:
        logger.info(f"Nodes: {builder.statistics.num_nodes}")
        logger.info(f"Edges: {builder.statistics.num_edges}")
        logger.info(f"Domains: {builder.statistics.num_domains}")
        logger.info(f"Concepts: {builder.statistics.num_concepts}")
        logger.info(f"Hadiths: {builder.statistics.num_hadiths}")
        logger.info(f"Density: {builder.statistics.density:.6f}")
        logger.info(f"Avg Degree: {builder.statistics.avg_degree:.2f}")
    
    logger.info(f"\nCommunities: {len(communities)}")
    logger.info(f"Knowledge Gaps: {len(gaps)}")
    logger.info(f"\nTop Hubs: {centrality_results['hubs'][:10]}")
    logger.info(f"Top Bridges: {centrality_results['bridges'][:10]}")
    
    logger.info("\n" + "="*60)
    logger.info("KNOWLEDGE GRAPH COMPLETE")
    logger.info("="*60)
    logger.info(f"Graph saved to: {graph_path}")
    logger.info(f"Report saved to: {report_path}")


if __name__ == '__main__':
    main()
