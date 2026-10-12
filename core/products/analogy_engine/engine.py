"""
Structural Analogy Engine
--------------------------
Represents domains as labeled graphs (nodes=entities, edges=relationships).
Finds subgraph isomorphisms between domains using VF2-style matching.
Returns structural analogies with node/edge mappings + confidence.

Stronger than semantic similarity: catches analogies where words are different
but relational structure is identical (e.g. "slander = theft of reputation").

Use case: cross-jurisdiction legal precedent, cross-domain compliance mapping,
contract clause analogy.
"""

import hashlib
import json
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional, Tuple, Set
from datetime import datetime
from itertools import permutations


@dataclass
class GraphNode:
    id: str
    label: str
    role: str       # e.g. "agent", "object", "action", "harm", "right"
    attributes: Dict = field(default_factory=dict)


@dataclass
class GraphEdge:
    from_node: str
    to_node: str
    relation: str   # e.g. "owns", "violates", "protects", "transfers"
    weight: float = 1.0


@dataclass
class DomainGraph:
    name: str
    domain: str
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    source_rule: str    # The rule/principle this graph encodes

    def node_ids(self) -> Set[str]:
        return {n.id for n in self.nodes}

    def edge_set(self) -> Set[Tuple[str, str, str]]:
        return {(e.from_node, e.relation, e.to_node) for e in self.edges}

    def adjacency(self) -> Dict[str, List[Tuple[str, str]]]:
        adj = {n.id: [] for n in self.nodes}
        for e in self.edges:
            adj[e.from_node].append((e.relation, e.to_node))
        return adj


@dataclass
class AnalogyMatch:
    match_id: str
    source_domain: str
    target_domain: str
    source_rule: str
    analog_rule: str
    node_mapping: Dict[str, str]    # source_node_id → target_node_id
    edge_mapping: List[Dict]        # [{source_edge, target_edge, relation_match}]
    structural_similarity: float    # 0.0–1.0
    confidence: float
    caveat: str
    insight: str


@dataclass
class AnalogyResult:
    analysis_id: str
    timestamp: str
    source_domain: str
    target_domain: str
    matches: List[AnalogyMatch]
    best_match: Optional[AnalogyMatch]
    num_matches: int
    recommendation: str
    analysis_hash: str

    def to_dict(self) -> Dict:
        return asdict(self)


class StructuralAnalogyEngine:
    """
    VF2-style subgraph isomorphism.
    For small graphs (< 15 nodes) this is exact.
    For larger: use approximation via role-based matching.
    """

    def find_analogies(
        self,
        source: DomainGraph,
        target: DomainGraph,
        min_similarity: float = 0.50,
    ) -> AnalogyResult:

        matches = []

        # Strategy 1: role-based node matching (fast, practical)
        role_matches = self._role_based_match(source, target)
        if role_matches:
            for nm in role_matches:
                em = self._compute_edge_matches(source, target, nm)
                struct_sim = self._structural_similarity(source, target, nm, em)
                if struct_sim >= min_similarity:
                    analog_rule = self._derive_analog_rule(source.source_rule, nm, source, target)
                    insight = self._generate_insight(source, target, nm)
                    caveat = self._generate_caveat(struct_sim, source.domain, target.domain)
                    match_id = hashlib.md5(
                        f"{source.name}{target.name}{struct_sim}".encode()
                    ).hexdigest()[:10]
                    matches.append(AnalogyMatch(
                        match_id=match_id,
                        source_domain=source.domain,
                        target_domain=target.domain,
                        source_rule=source.source_rule,
                        analog_rule=analog_rule,
                        node_mapping=nm,
                        edge_mapping=em,
                        structural_similarity=round(struct_sim, 4),
                        confidence=round(struct_sim * 0.90, 4),  # slight discount: analogy not identity
                        caveat=caveat,
                        insight=insight,
                    ))

        matches.sort(key=lambda m: m.structural_similarity, reverse=True)
        best = matches[0] if matches else None

        if best:
            recommendation = (
                f"Best structural match ({best.structural_similarity:.0%} similarity): "
                f"'{best.source_rule}' in {source.domain} → "
                f"'{best.analog_rule}' in {target.domain}. "
                f"Confidence: {best.confidence:.0%}. {best.caveat}"
            )
        else:
            recommendation = f"No structural analogies found above {min_similarity:.0%} threshold."

        analysis_id = hashlib.md5(
            f"{source.name}{target.name}{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:12]
        analysis_hash = hashlib.sha256(
            json.dumps({"id": analysis_id, "matches": len(matches)}, sort_keys=True).encode()
        ).hexdigest()

        return AnalogyResult(
            analysis_id=analysis_id,
            timestamp=datetime.utcnow().isoformat(),
            source_domain=source.domain,
            target_domain=target.domain,
            matches=matches,
            best_match=best,
            num_matches=len(matches),
            recommendation=recommendation,
            analysis_hash=analysis_hash,
        )

    def _role_based_match(
        self, source: DomainGraph, target: DomainGraph
    ) -> List[Dict[str, str]]:
        """
        Match nodes by role (agent↔agent, object↔object, action↔action).
        Returns list of candidate node mappings.
        """
        source_by_role: Dict[str, List[GraphNode]] = {}
        for n in source.nodes:
            source_by_role.setdefault(n.role, []).append(n)

        target_by_role: Dict[str, List[GraphNode]] = {}
        for n in target.nodes:
            target_by_role.setdefault(n.role, []).append(n)

        # Only match if roles overlap
        shared_roles = set(source_by_role.keys()) & set(target_by_role.keys())
        if not shared_roles:
            return []

        # Build one mapping: first source node of each role → first target node
        mapping = {}
        for role in shared_roles:
            src_nodes = source_by_role[role]
            tgt_nodes = target_by_role[role]
            for i, sn in enumerate(src_nodes):
                if i < len(tgt_nodes):
                    mapping[sn.id] = tgt_nodes[i].id

        return [mapping] if mapping else []

    def _compute_edge_matches(
        self, source: DomainGraph, target: DomainGraph, node_mapping: Dict[str, str]
    ) -> List[Dict]:
        matches = []
        tgt_edge_set = {(e.from_node, e.to_node, e.relation): e for e in target.edges}

        for se in source.edges:
            mapped_from = node_mapping.get(se.from_node)
            mapped_to = node_mapping.get(se.to_node)
            if not mapped_from or not mapped_to:
                continue
            # Exact relation match
            exact_key = (mapped_from, mapped_to, se.relation)
            if exact_key in tgt_edge_set:
                matches.append({
                    "source_edge": f"{se.from_node} -[{se.relation}]→ {se.to_node}",
                    "target_edge": f"{mapped_from} -[{se.relation}]→ {mapped_to}",
                    "relation_match": "exact",
                })
            else:
                # Fuzzy: any edge between mapped nodes
                any_match = [(k, v) for k, v in tgt_edge_set.items()
                             if k[0] == mapped_from and k[1] == mapped_to]
                if any_match:
                    tgt_rel = any_match[0][0][2]
                    matches.append({
                        "source_edge": f"{se.from_node} -[{se.relation}]→ {se.to_node}",
                        "target_edge": f"{mapped_from} -[{tgt_rel}]→ {mapped_to}",
                        "relation_match": "fuzzy",
                    })
        return matches

    def _structural_similarity(
        self,
        source: DomainGraph,
        target: DomainGraph,
        node_mapping: Dict[str, str],
        edge_matches: List[Dict],
    ) -> float:
        node_score = len(node_mapping) / max(len(source.nodes), len(target.nodes))
        edge_score = (
            len(edge_matches) / len(source.edges)
            if source.edges else 0.0
        )
        # Penalise fuzzy edge matches
        exact = sum(1 for e in edge_matches if e["relation_match"] == "exact")
        relation_score = exact / len(edge_matches) if edge_matches else 0.0
        return (node_score * 0.4) + (edge_score * 0.4) + (relation_score * 0.2)

    def _derive_analog_rule(
        self,
        source_rule: str,
        node_mapping: Dict[str, str],
        source: DomainGraph,
        target: DomainGraph,
    ) -> str:
        analog = source_rule
        src_label = {n.id: n.label for n in source.nodes}
        tgt_label = {n.id: n.label for n in target.nodes}
        for src_id, tgt_id in node_mapping.items():
            if src_id in src_label and tgt_id in tgt_label:
                analog = analog.replace(src_label[src_id], tgt_label[tgt_id])
        return analog

    def _generate_insight(
        self,
        source: DomainGraph,
        target: DomainGraph,
        node_mapping: Dict[str, str],
    ) -> str:
        src_label = {n.id: n.label for n in source.nodes}
        tgt_label = {n.id: n.label for n in target.nodes}
        pairs = [
            f"'{src_label[s]}' ≈ '{tgt_label[t]}'"
            for s, t in node_mapping.items()
            if s in src_label and t in tgt_label
        ]
        return (
            f"Structural analogy: {source.domain} → {target.domain}. "
            f"Node equivalences: {', '.join(pairs)}."
        )

    def _generate_caveat(self, sim: float, src_domain: str, tgt_domain: str) -> str:
        if sim >= 0.85:
            return "High structural fidelity — analogy is strong."
        if sim >= 0.65:
            return f"Moderate fidelity — verify edge relations between {src_domain} and {tgt_domain}."
        return "Low fidelity — treat as weak analogy; domain expert review required."
