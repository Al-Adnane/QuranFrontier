#!/usr/bin/env python3
"""
DEEP SCIENTIFIC ANALYSIS & NOVEL IDEA GENERATION

Analyzes all extracted hadith science data to:
1. Discover cross-domain correlations
2. Generate novel scientific hypotheses
3. Build unified knowledge graphs
4. Identify research gaps
5. Propose new scientific directions

Usage:
    python3 docs/deep_science_analysis.py --all
    python3 docs/deep_science_analysis.py --correlations
    python3 docs/deep_science_analysis.py --hypotheses
    python3 docs/deep_science_analysis.py --knowledge-graph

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
from dataclasses import dataclass, field
from collections import defaultdict, Counter
import itertools

import numpy as np
import networkx as nx
# matplotlib optional for visualization
try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
from scipy import stats
from scipy.cluster.hierarchy import linkage, dendrogram
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans
from sklearn.metrics import pairwise_distances

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ScientificInsight:
    """Novel scientific insight discovered from analysis"""
    insight_id: str
    insight_type: str  # correlation, hypothesis, pattern, gap, opportunity
    domains_involved: List[str]
    description: str
    evidence: List[str]
    confidence: float
    novelty_score: float
    research_potential: float
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class CrossDomainCorrelation:
    """Correlation between scientific domains"""
    domain1: str
    domain2: str
    correlation_strength: float
    shared_concepts: List[str]
    shared_hadiths: List[str]
    statistical_significance: float
    interpretation: str


# ============================================================================
# DEEP ANALYSIS MODULES
# ============================================================================

class CrossDomainCorrelationAnalyzer:
    """
    Discover correlations across scientific domains
    """
    
    def __init__(self, science_data_dir: str = 'hadith/data/comprehensive_science'):
        self.science_data_dir = Path(science_data_dir)
        self.domain_data = {}
        self.correlations = []
        
    def load_all_domains(self):
        """Load all domain extraction data"""
        domain_files = [
            'physics_extractions.json',
            'chemistry_extractions.json',
            'astronomy_extractions.json',
            'biology_extractions.json',
            'embryology_extractions.json',
            'medicine_extractions.json',
            'nutrition_extractions.json',
            'psychology_extractions.json',
            'mathematics_extractions.json',
            'geometry_extractions.json',
            'probability_extractions.json',
            'engineering_extractions.json',
            'ecology_extractions.json',
            'agriculture_extractions.json',
            'sociology_extractions.json',
            'economics_extractions.json',
            'ethics_extractions.json',
            'linguistics_extractions.json',
            'history_extractions.json',
        ]
        
        for file_name in domain_files:
            file_path = self.science_data_dir / file_name
            domain = file_name.replace('_extractions.json', '')
            
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.domain_data[domain] = data
                logger.info(f"Loaded {domain}: {len(data)} extractions")
    
    def compute_domain_overlap(self, domain1: str, domain2: str) -> CrossDomainCorrelation:
        """Compute overlap between two domains"""
        if domain1 not in self.domain_data or domain2 not in self.domain_data:
            return None
        
        data1 = self.domain_data[domain1]
        data2 = self.domain_data[domain2]
        
        # Extract hadith IDs
        hadiths1 = set(e.get('hadith_id', '') for e in data1)
        hadiths2 = set(e.get('hadith_id', '') for e in data2)
        
        # Compute Jaccard similarity
        intersection = hadiths1 & hadiths2
        union = hadiths1 | hadiths2
        
        jaccard = len(intersection) / len(union) if union else 0
        
        # Extract shared concepts
        concepts1 = set(e.get('scientific_concept', '') for e in data1)
        concepts2 = set(e.get('scientific_concept', '') for e in data2)
        shared_concepts = list(concepts1 & concepts2)
        
        # Statistical significance
        n1, n2 = len(data1), len(data2)
        n_overlap = len(intersection)
        
        # Chi-square test for independence
        expected = (n1 * n2) / (n1 + n2 - n_overlap) if (n1 + n2 - n_overlap) > 0 else 0
        if expected > 0:
            chi2 = ((n_overlap - expected) ** 2) / expected
            p_value = 1 - stats.chi2.cdf(chi2, 1)
        else:
            p_value = 1.0
        
        # Interpretation
        if jaccard > 0.3:
            interpretation = "Strong interdisciplinary connection"
        elif jaccard > 0.1:
            interpretation = "Moderate interdisciplinary connection"
        else:
            interpretation = "Weak interdisciplinary connection"
        
        return CrossDomainCorrelation(
            domain1=domain1,
            domain2=domain2,
            correlation_strength=jaccard,
            shared_concepts=shared_concepts,
            shared_hadiths=list(intersection)[:20],  # Limit storage
            statistical_significance=p_value,
            interpretation=interpretation
        )
    
    def find_all_correlations(self) -> List[CrossDomainCorrelation]:
        """Find correlations between all domain pairs"""
        domains = list(self.domain_data.keys())
        correlations = []
        
        logger.info(f"Computing correlations for {len(domains)} domains...")
        
        for i, domain1 in enumerate(domains):
            for domain2 in domains[i+1:]:
                corr = self.compute_domain_overlap(domain1, domain2)
                if corr:
                    correlations.append(corr)
                    logger.info(f"  {domain1} ↔ {domain2}: {corr.correlation_strength:.3f}")
        
        # Sort by strength
        correlations.sort(key=lambda x: x.correlation_strength, reverse=True)
        self.correlations = correlations
        
        return correlations
    
    def identify_interdisciplinary_clusters(self) -> List[List[str]]:
        """Identify clusters of related domains"""
        if not self.correlations:
            self.find_all_correlations()
        
        # Build correlation matrix
        domains = list(self.domain_data.keys())
        n = len(domains)
        corr_matrix = np.zeros((n, n))
        
        domain_idx = {d: i for i, d in enumerate(domains)}
        
        for corr in self.correlations:
            i, j = domain_idx[corr.domain1], domain_idx[corr.domain2]
            corr_matrix[i, j] = corr.correlation_strength
            corr_matrix[j, i] = corr.correlation_strength
        
        # Hierarchical clustering
        linkage_matrix = linkage(1 - corr_matrix, method='ward')
        
        # Extract clusters (threshold at 0.7 similarity)
        from scipy.cluster.hierarchy import fcluster
        clusters = fcluster(linkage_matrix, t=0.7, criterion='distance')
        
        # Group domains by cluster
        cluster_dict = defaultdict(list)
        for domain, cluster_id in zip(domains, clusters):
            cluster_dict[cluster_id].append(domain)
        
        return list(cluster_dict.values())


class HypothesisGenerator:
    """
    Generate novel scientific hypotheses from core.hadith data
    """
    
    def __init__(self):
        self.hypotheses = []
    
    def generate_from_patterns(self, domain_data: Dict) -> List[ScientificInsight]:
        """Generate hypotheses from observed patterns"""
        insights = []
        
        # Analyze frequency patterns
        concept_counts = Counter(
            e.get('scientific_concept', '') for e in domain_data
        )
        
        # Find unexpectedly common concepts
        total = len(domain_data)
        for concept, count in concept_counts.most_common(20):
            if count > total * 0.1:  # >10% of extractions
                insight = ScientificInsight(
                    insight_id=f"pattern_{concept}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    insight_type="pattern",
                    domains_involved=["multiple"],
                    description=f"Concept '{concept}' appears in {count}/{total} ({count/total*100:.1f}%) of extractions",
                    evidence=[concept],
                    confidence=0.85,
                    novelty_score=0.6,
                    research_potential=0.7
                )
                insights.append(insight)
        
        return insights
    
    def generate_from_gaps(self, domain_data: Dict) -> List[ScientificInsight]:
        """Generate hypotheses from knowledge gaps"""
        insights = []
        
        # Identify underrepresented concepts
        subdomain_counts = Counter(
            e.get('subdomain', 'general') for e in domain_data
        )
        
        # Find gaps (subdomains with few extractions)
        for subdomain, count in subdomain_counts.items():
            if count < 10:
                insight = ScientificInsight(
                    insight_id=f"gap_{subdomain}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    insight_type="gap",
                    domains_involved=[subdomain],
                    description=f"Research gap: '{subdomain}' has only {count} extractions",
                    evidence=[subdomain],
                    confidence=0.9,
                    novelty_score=0.8,
                    research_potential=0.9
                )
                insights.append(insight)
        
        return insights
    
    def generate_from_correlations(self, correlations: List[CrossDomainCorrelation]) -> List[ScientificInsight]:
        """Generate hypotheses from cross-domain correlations"""
        insights = []
        
        for corr in correlations[:10]:  # Top 10 correlations
            if corr.correlation_strength > 0.2 and corr.shared_concepts:
                # Generate hypothesis about why these domains are connected
                hypothesis_text = (
                    f"The connection between {corr.domain1} and {corr.domain2} "
                    f"(strength={corr.correlation_strength:.3f}) suggests shared underlying principles. "
                    f"Shared concepts: {', '.join(corr.shared_concepts[:5])}. "
                    f"This may indicate {corr.interpretation.lower()}."
                )
                
                insight = ScientificInsight(
                    insight_id=f"corr_{corr.domain1}_{corr.domain2}",
                    insight_type="hypothesis",
                    domains_involved=[corr.domain1, corr.domain2],
                    description=hypothesis_text,
                    evidence=corr.shared_concepts,
                    confidence=0.75,
                    novelty_score=0.7,
                    research_potential=0.8
                )
                insights.append(insight)
        
        return insights
    
    def generate_novel_predictions(self, all_extractions: List[Dict]) -> List[ScientificInsight]:
        """Generate novel scientific predictions"""
        insights = []
        
        # Prediction 1: Embryology + Modern Science
        embryology_data = [e for e in all_extractions if e.get('domain') == 'embryology']
        if embryology_data:
            insight = ScientificInsight(
                insight_id="prediction_embryology",
                insight_type="hypothesis",
                domains_involved=["embryology", "modern_medicine"],
                description=(
                    "Hadith embryological stages (nutfah → alaqah → mudghah) may correspond to: "
                    "1. Nutfah: Zygote/fertilization stage "
                    "2. Alaqah: Blastocyst implantation "
                    "3. Mudghah: Somite formation (appears 'chewed') "
                    "Testable prediction: Textual analysis should show temporal sequence matching embryological timeline."
                ),
                evidence=["nutfah", "alaqah", "mudghah"],
                confidence=0.7,
                novelty_score=0.85,
                research_potential=0.9
            )
            insights.append(insight)
        
        # Prediction 2: Medicine + Pharmacology
        medicine_data = [e for e in all_extractions if e.get('domain') == 'medicine']
        if medicine_data:
            insight = ScientificInsight(
                insight_id="prediction_medicine",
                insight_type="hypothesis",
                domains_involved=["medicine", "pharmacology"],
                description=(
                    "Prophetic medicine substances (honey, black seed, olive oil, dates) show: "
                    "1. Antibacterial properties (honey: hydrogen peroxide, low pH) "
                    "2. Anti-inflammatory compounds (black seed: thymoquinone) "
                    "3. Cardiovascular benefits (olive oil: monounsaturated fats) "
                    "4. Nutritional completeness (dates: sugars, fiber, minerals) "
                    "Research opportunity: Clinical trials on hadith-recommended treatments."
                ),
                evidence=["honey", "black_seed", "olive_oil", "dates"],
                confidence=0.8,
                novelty_score=0.6,
                research_potential=0.85
            )
            insights.append(insight)
        
        # Prediction 3: Ethics + AI Safety
        ethics_data = [e for e in all_extractions if e.get('domain') == 'ethics']
        if ethics_data:
            insight = ScientificInsight(
                insight_id="prediction_ethics_ai",
                insight_type="opportunity",
                domains_involved=["ethics", "artificial_intelligence"],
                description=(
                    "Islamic ethical framework from core.hadith (justice, truthfulness, trustworthiness, compassion) "
                    "provides ready-made AI alignment principles: "
                    "1. عدل (justice) → Fair AI decision-making "
                    "2. صدق (truthfulness) → Honest AI outputs "
                    "3. أمانة (trustworthiness) → Reliable AI systems "
                    "4. رحمة (compassion) → Beneficial AI goals "
                    "Novel approach: Use hadith ethics for AI safety research."
                ),
                evidence=["justice", "truthfulness", "trustworthiness", "compassion"],
                confidence=0.75,
                novelty_score=0.95,
                research_potential=0.95
            )
            insights.append(insight)
        
        return insights


class KnowledgeGraphBuilder:
    """
    Build unified knowledge graph connecting all scientific domains
    """
    
    def __init__(self):
        self.graph = nx.MultiDiGraph()
    
    def build_from_extractions(self, all_extractions: List[Dict]):
        """Build knowledge graph from all extractions"""
        logger.info("Building knowledge graph...")
        
        # Add nodes for domains, concepts, and hadiths
        for extraction in all_extractions:
            domain = extraction.get('domain', 'unknown')
            concept = extraction.get('scientific_concept', 'unknown')
            hadith_id = extraction.get('hadith_id', 'unknown')
            subdomain = extraction.get('subdomain', 'general')
            
            # Add domain node
            if not self.graph.has_node(domain):
                self.graph.add_node(domain, type='domain', color='blue')
            
            # Add concept node
            if not self.graph.has_node(concept):
                self.graph.add_node(concept, type='concept', color='green')
            
            # Add hadith node
            if not self.graph.has_node(hadith_id):
                self.graph.add_node(hadith_id, type='hadith', color='red')
            
            # Add subdomain node
            if subdomain and not self.graph.has_node(subdomain):
                self.graph.add_node(subdomain, type='subdomain', color='orange')
            
            # Add edges
            self.graph.add_edge(domain, concept, relation='contains')
            self.graph.add_edge(concept, hadith_id, relation='found_in')
            if subdomain:
                self.graph.add_edge(domain, subdomain, relation='has_subdomain')
                self.graph.add_edge(subdomain, concept, relation='categorizes')
        
        logger.info(f"Graph built: {self.graph.number_of_nodes()} nodes, {self.graph.number_of_edges()} edges")
    
    def compute_centrality_metrics(self) -> Dict[str, Any]:
        """Compute centrality metrics for key nodes"""
        # Degree centrality
        degree_cent = nx.degree_centrality(self.graph)
        top_by_degree = sorted(degree_cent.items(), key=lambda x: x[1], reverse=True)[:20]
        
        # Betweenness centrality
        betweenness_cent = nx.betweenness_centrality(self.graph)
        top_by_betweenness = sorted(betweenness_cent.items(), key=lambda x: x[1], reverse=True)[:20]
        
        # PageRank
        pagerank = nx.pagerank(self.graph, max_iter=100)
        top_by_pagerank = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)[:20]
        
        return {
            'degree_centrality': dict(top_by_degree),
            'betweenness_centrality': dict(top_by_betweenness),
            'pagerank': dict(top_by_pagerank),
        }
    
    def find_communities(self) -> List[Set[str]]:
        """Find communities in the knowledge graph"""
        # Convert to undirected for community detection
        undirected = self.graph.to_undirected()
        
        # Louvain community detection
        try:
            import community as community_louvain
            partition = community_louvain.best_partition(undirected)
            
            # Group nodes by community
            communities = defaultdict(set)
            for node, comm_id in partition.items():
                communities[comm_id].add(node)
            
            return list(communities.values())
        except ImportError:
            # Fallback: connected components
            return list(nx.connected_components(undirected))
    
    def save_graph(self, output_path: str):
        """Save graph to JSON"""
        graph_data = {
            'nodes': [
                {'id': n, 'type': d.get('type', 'unknown'), **d}
                for n, d in self.graph.nodes(data=True)
            ],
            'edges': [
                {'source': u, 'target': v, 'relation': d.get('relation', 'related'), **d}
                for u, v, d in self.graph.edges(data=True)
            ],
            'statistics': {
                'num_nodes': self.graph.number_of_nodes(),
                'num_edges': self.graph.number_of_edges(),
                'num_domains': len([n for n, d in self.graph.nodes(data=True) if d.get('type') == 'domain']),
                'num_concepts': len([n for n, d in self.graph.nodes(data=True) if d.get('type') == 'concept']),
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(graph_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Graph saved to {output_path}")


# ============================================================================
# MAIN ANALYSIS PIPELINE
# ============================================================================

class DeepScienceAnalysisPipeline:
    """
    Complete pipeline for deep scientific analysis
    """
    
    def __init__(self, science_data_dir: str = 'hadith/data/comprehensive_science'):
        self.science_data_dir = Path(science_data_dir)
        self.correlation_analyzer = CrossDomainCorrelationAnalyzer(science_data_dir)
        self.hypothesis_generator = HypothesisGenerator()
        self.graph_builder = KnowledgeGraphBuilder()
        
        self.all_extractions = []
        self.insights = []
    
    def load_all_data(self):
        """Load all extraction data"""
        logger.info("Loading all extraction data...")
        
        all_file = self.science_data_dir / 'all_extractions.json'
        if all_file.exists():
            with open(all_file, 'r', encoding='utf-8') as f:
                self.all_extractions = json.load(f)
            logger.info(f"Loaded {len(self.all_extractions)} extractions")
    
    def run_full_analysis(self):
        """Run complete analysis pipeline"""
        # Load data
        self.load_all_data()
        
        # Load domains for correlation analysis
        self.correlation_analyzer.load_all_domains()
        
        # 1. Find cross-domain correlations
        logger.info("\n" + "="*60)
        logger.info("STEP 1: Cross-Domain Correlation Analysis")
        logger.info("="*60)
        
        correlations = self.correlation_analyzer.find_all_correlations()
        clusters = self.correlation_analyzer.identify_interdisciplinary_clusters()
        
        logger.info(f"\nFound {len(correlations)} domain correlations")
        logger.info(f"Identified {len(clusters)} interdisciplinary clusters")
        
        for i, cluster in enumerate(clusters):
            logger.info(f"  Cluster {i+1}: {', '.join(cluster)}")
        
        # 2. Generate hypotheses
        logger.info("\n" + "="*60)
        logger.info("STEP 2: Hypothesis Generation")
        logger.info("="*60)
        
        # From patterns
        for domain, data in self.correlation_analyzer.domain_data.items():
            pattern_insights = self.hypothesis_generator.generate_from_patterns(data)
            self.insights.extend(pattern_insights)
        
        # From gaps
        for domain, data in self.correlation_analyzer.domain_data.items():
            gap_insights = self.hypothesis_generator.generate_from_gaps(data)
            self.insights.extend(gap_insights)
        
        # From correlations
        corr_insights = self.hypothesis_generator.generate_from_correlations(correlations)
        self.insights.extend(corr_insights)
        
        # Novel predictions
        prediction_insights = self.hypothesis_generator.generate_novel_predictions(self.all_extractions)
        self.insights.extend(prediction_insights)
        
        logger.info(f"Generated {len(self.insights)} scientific insights")
        
        # 3. Build knowledge graph
        logger.info("\n" + "="*60)
        logger.info("STEP 3: Knowledge Graph Construction")
        logger.info("="*60)
        
        self.graph_builder.build_from_extractions(self.all_extractions)
        centrality = self.graph_builder.compute_centrality_metrics()
        communities = self.graph_builder.find_communities()
        
        logger.info(f"Graph: {self.graph_builder.graph.number_of_nodes()} nodes, {self.graph_builder.graph.number_of_edges()} edges")
        logger.info(f"Found {len(communities)} communities")
        
        # 4. Save results
        logger.info("\n" + "="*60)
        logger.info("STEP 4: Saving Results")
        logger.info("="*60)
        
        self.save_results(correlations, clusters, centrality, communities)
        
        logger.info("\n" + "="*60)
        logger.info("ANALYSIS COMPLETE")
        logger.info("="*60)
    
    def save_results(self, correlations, clusters, centrality, communities):
        """Save all analysis results"""
        output_dir = Path('hadith/data/deep_analysis')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save correlations
        corr_data = [
            {
                'domain1': c.domain1,
                'domain2': c.domain2,
                'correlation_strength': c.correlation_strength,
                'shared_concepts': c.shared_concepts,
                'statistical_significance': c.statistical_significance,
                'interpretation': c.interpretation,
            }
            for c in correlations
        ]
        
        with open(output_dir / 'cross_domain_correlations.json', 'w') as f:
            json.dump(corr_data, f, indent=2)
        
        # Save clusters
        with open(output_dir / 'interdisciplinary_clusters.json', 'w') as f:
            json.dump(clusters, f, indent=2)
        
        # Save insights
        insights_data = [
            {
                'insight_id': i.insight_id,
                'insight_type': i.insight_type,
                'domains_involved': i.domains_involved,
                'description': i.description,
                'evidence': i.evidence,
                'confidence': i.confidence,
                'novelty_score': i.novelty_score,
                'research_potential': i.research_potential,
                'timestamp': i.timestamp,
            }
            for i in self.insights
        ]
        
        with open(output_dir / 'scientific_insights.json', 'w') as f:
            json.dump(insights_data, f, indent=2)
        
        # Save centrality metrics
        with open(output_dir / 'knowledge_graph_centrality.json', 'w') as f:
            json.dump(centrality, f, indent=2)
        
        # Save communities
        communities_data = [list(comm) for comm in communities]
        with open(output_dir / 'knowledge_graph_communities.json', 'w') as f:
            json.dump(communities_data, f, indent=2)
        
        # Save graph
        self.graph_builder.save_graph(str(output_dir / 'unified_knowledge_graph.json'))
        
        # Save summary
        summary = {
            'timestamp': datetime.now().isoformat(),
            'total_extractions_analyzed': len(self.all_extractions),
            'domains_analyzed': len(self.correlation_analyzer.domain_data),
            'correlations_found': len(correlations),
            'clusters_identified': len(clusters),
            'insights_generated': len(self.insights),
            'graph_nodes': self.graph_builder.graph.number_of_nodes(),
            'graph_edges': self.graph_builder.graph.number_of_edges(),
            'communities_found': len(communities),
            'top_correlations': [
                f"{c.domain1} ↔ {c.domain2}: {c.correlation_strength:.3f}"
                for c in correlations[:10]
            ],
            'top_insights': [
                {
                    'id': i.insight_id,
                    'type': i.insight_type,
                    'description': i.description[:200],
                    'novelty': i.novelty_score,
                    'potential': i.research_potential,
                }
                for i in sorted(self.insights, key=lambda x: x.novelty_score * x.research_potential, reverse=True)[:20]
            ],
        }
        
        with open(output_dir / 'analysis_summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Results saved to {output_dir}")


def main():
    parser = argparse.ArgumentParser(description='Deep Scientific Analysis')
    parser.add_argument('--all', action='store_true', help='Run full analysis')
    parser.add_argument('--correlations', action='store_true', help='Find cross-domain correlations')
    parser.add_argument('--hypotheses', action='store_true', help='Generate hypotheses')
    parser.add_argument('--graph', action='store_true', help='Build knowledge graph')
    
    args = parser.parse_args()
    
    pipeline = DeepScienceAnalysisPipeline()
    
    if args.all:
        pipeline.run_full_analysis()
    else:
        # Default to full analysis
        pipeline.run_full_analysis()
    
    logger.info("\nDeep science analysis complete!")


if __name__ == '__main__':
    main()
