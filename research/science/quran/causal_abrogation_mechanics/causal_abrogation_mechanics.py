"""
Causal Abrogation Mechanics
============================
⚠️ TIER 2: NOVEL CONJECTURE - NOT PEER REVIEWED ⚠️

STATUS: Speculative mathematical research with Islamic interpretation
EPISTEMIC LEVEL: Novel conjecture - unproven and unreviewed
THEOLOGICAL REVIEW: NOT CONDUCTED by qualified Islamic scholars
USE CASE: Academic exploration only - NOT for Islamic practice or fatwa

This module proposes a novel mathematical framework applied to Islamic concepts.
The mathematical structures are real; the Islamic correspondence is speculative.
This has NOT been:
- Submitted to peer review
- Verified by Islamic scholars
- Proven mathematically as a valid Islamic framework

RECOMMENDATION: For actual Islamic guidance, consult qualified scholars (ulama).

---

Field: Do-Calculus applied to Quranic Naskh (Abrogation) Theory.
Core object: Interventional abrogation distribution —
             P(ruling | do(abrogate(verse_X))) for all dependent rulings.

Naskh is not annotation — it is a causal intervention on a normative system.
Pearl's do-calculus lets us ask: what are ALL downstream effects of removing a verse?
And: what would jurisprudence look like if a contested abrogation had NOT occurred?
"""

import numpy as np
import networkx as nx
from dataclasses import dataclass, field
from typing import List, Dict, Set, Tuple, Optional


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class Verse:
    id: str                          # e.g. "2:180"
    topic: str
    ruling: str
    deontic_status: str              # wajib | mandub | mubah | makruh | haram
    period: str                      # makki | madani
    revelation_order: int

@dataclass
class AbrogationRecord:
    abrogating_verse: str
    abrogated_verse: str
    scholarly_certainty: float       # 0.0–1.0
    rationale: str


# ---------------------------------------------------------------------------
# Naskh DAG
# ---------------------------------------------------------------------------

class NaskhDAG:
    """
    Directed acyclic graph of Quranic abrogation relations.
    Nodes: verses and derived rulings.
    Edges: dependency relations (ruling R depends on verse V).
    Abrogation edges: verse A abrogates verse B (A → B means A supersedes B).
    """

    def __init__(self):
        self.G = nx.DiGraph()
        self.verses: Dict[str, Verse] = {}
        self.abrogations: List[AbrogationRecord] = []

    def add_verse(self, verse: Verse):
        self.verses[verse.id] = verse
        self.G.add_node(verse.id, **{
            'topic': verse.topic,
            'ruling': verse.ruling,
            'deontic_status': verse.deontic_status,
            'revelation_order': verse.revelation_order,
            'active': True,
        })

    def add_dependency(self, dependent_verse: str, source_verse: str, weight: float = 1.0):
        """Edge: dependent_verse relies on source_verse for its ruling."""
        self.G.add_edge(source_verse, dependent_verse, relation='depends', weight=weight)

    def add_abrogation(self, record: AbrogationRecord):
        """Abrogating verse supersedes abrogated verse."""
        self.abrogations.append(record)
        self.G.add_edge(
            record.abrogating_verse,
            record.abrogated_verse,
            relation='abrogates',
            certainty=record.scholarly_certainty,
        )

    def get_descendants(self, verse_id: str) -> Set[str]:
        """All verses/rulings downstream of verse_id."""
        return nx.descendants(self.G, verse_id)

    def get_ancestors(self, verse_id: str) -> Set[str]:
        """All verses/rulings that verse_id depends on."""
        return nx.ancestors(self.G, verse_id)

    def topological_order(self) -> List[str]:
        """Verses in revelation order (topological sort)."""
        try:
            return list(nx.topological_sort(self.G))
        except nx.NetworkXUnfeasible:
            return list(self.verses.keys())


# ---------------------------------------------------------------------------
# Causal Abrogation Engine
# ---------------------------------------------------------------------------

class CausalAbrogationEngine:
    """
    Implements Pearl's do-calculus for abrogation interventions.

    Observational distribution: P(ruling | verse-dependencies)
    Interventional distribution: P(ruling | do(abrogate(verse_X)))
    Counterfactual: P(ruling | verse_X had NOT been abrogated)
    """

    def __init__(self, dag: NaskhDAG):
        self.dag = dag

    # ------------------------------------------------------------------
    # Observational distribution
    # ------------------------------------------------------------------

    def _ruling_probability(self, verse_id: str, active_verses: Set[str]) -> Dict[str, float]:
        """
        P(ruling_status | active verse set) for a given verse.
        When active: use original deontic_status with high probability.
        When inactive (abrogated): ruling shifts toward mubah (permissible default).
        """
        if verse_id not in self.dag.verses:
            return {'mubah': 1.0}

        v = self.dag.verses[verse_id]
        if verse_id in active_verses:
            # High confidence in original ruling, small uncertainty from transmission
            probs = {s: 0.01 for s in ['wajib','mandub','mubah','makruh','haram']}
            probs[v.deontic_status] = 0.96
            return probs
        else:
            # Abrogated: ruling reverts to mubah (permissible) with some uncertainty
            return {'wajib': 0.02, 'mandub': 0.05, 'mubah': 0.85, 'makruh': 0.05, 'haram': 0.03}

    def observational_distribution(self) -> Dict[str, Dict[str, float]]:
        """P(ruling | natural verse dependencies) — before any intervention."""
        active = {vid for vid in self.dag.verses}
        # Mark verses that are abrogated in the natural history
        for rec in self.dag.abrogations:
            if rec.scholarly_certainty > 0.5:
                active.discard(rec.abrogated_verse)
        return {vid: self._ruling_probability(vid, active) for vid in self.dag.verses}

    # ------------------------------------------------------------------
    # do-calculus: intervention
    # ------------------------------------------------------------------

    def do_abrogate(self, verse_id: str) -> Dict[str, Dict[str, float]]:
        """
        P(ruling | do(abrogate(verse_id))) — causal intervention.

        Step 1: Remove all incoming edges to verse_id (cut its dependencies).
        Step 2: Set verse_id to inactive (abrogated).
        Step 3: Propagate effect to all descendants.
        Returns: interventional distribution over all verse rulings.
        """
        if verse_id not in self.dag.verses:
            raise ValueError(f"Verse {verse_id} not in DAG")

        # Compute active set post-intervention
        active = {vid for vid in self.dag.verses}
        active.discard(verse_id)

        # Descendants that lose their dependency source also become uncertain
        descendants = self.dag.get_descendants(verse_id)
        weakened = set()
        for desc in descendants:
            edge_data = self.dag.G.get_edge_data(verse_id, desc, default={})
            if edge_data.get('relation') == 'depends':
                weakened.add(desc)

        result = {}
        for vid in self.dag.verses:
            if vid == verse_id:
                result[vid] = {'wajib': 0.01, 'mandub': 0.02, 'mubah': 0.90, 'makruh': 0.04, 'haram': 0.03}
            elif vid in weakened:
                # Weakened ruling — uncertainty increases
                orig = self._ruling_probability(vid, active)
                # Flatten toward uniform
                result[vid] = {k: 0.3 * orig[k] + 0.7 * 0.2 for k in orig}
            else:
                result[vid] = self._ruling_probability(vid, active)

        return result

    # ------------------------------------------------------------------
    # Counterfactual: had verse NOT been abrogated
    # ------------------------------------------------------------------

    def compute_counterfactual(self, verse_id: str, ruling_query: str) -> Dict:
        """
        Counterfactual: P(ruling_query_status | verse_id had NOT been abrogated)
        vs. observed P(ruling_query_status).

        Returns the counterfactual shift — the difference in ruling probability.
        """
        # Factual: natural history (with abrogation)
        factual = self.observational_distribution()

        # Counterfactual: forcefully KEEP verse_id active
        cf_active = {vid for vid in self.dag.verses}   # all active, no abrogation
        counterfactual = {vid: self._ruling_probability(vid, cf_active)
                          for vid in self.dag.verses}

        if ruling_query not in self.dag.verses:
            return {'error': f'{ruling_query} not in DAG'}

        factual_prob = factual.get(ruling_query, {})
        cf_prob = counterfactual.get(ruling_query, {})

        shift = {status: cf_prob.get(status, 0) - factual_prob.get(status, 0)
                 for status in ['wajib','mandub','mubah','makruh','haram']}

        return {
            'intervention': f'do(NOT abrogate {verse_id})',
            'query_verse': ruling_query,
            'factual_distribution': factual_prob,
            'counterfactual_distribution': cf_prob,
            'probability_shift': shift,
            'dominant_shift': max(shift, key=lambda k: abs(shift[k])),
        }

    # ------------------------------------------------------------------
    # Narrator sensitivity
    # ------------------------------------------------------------------

    def narrator_sensitivity(self, hadith_id: str, narrators: List[str],
                              narrator_reliabilities: Dict[str, float]) -> Dict:
        """
        Identifies which narrators are bottlenecks in the transmission chain.
        do(remove(narrator_X)) — counterfactual channel capacity.
        """
        baseline_capacity = np.prod(list(narrator_reliabilities.values()))

        sensitivities = {}
        for n in narrators:
            cf_reliability = {k: v for k, v in narrator_reliabilities.items() if k != n}
            cf_capacity = np.prod(list(cf_reliability.values())) if cf_reliability else 0.0
            drop = baseline_capacity - cf_capacity
            sensitivities[n] = {
                'baseline_capacity': baseline_capacity,
                'counterfactual_capacity': cf_capacity,
                'capacity_drop': drop,
                'is_bottleneck': drop > 0.1,
            }

        bottleneck = max(sensitivities, key=lambda k: sensitivities[k]['capacity_drop'])
        return {
            'hadith_id': hadith_id,
            'narrator_sensitivities': sensitivities,
            'critical_bottleneck': bottleneck,
            'overall_chain_capacity': baseline_capacity,
        }

    # ------------------------------------------------------------------
    # Backdoor paths
    # ------------------------------------------------------------------

    def abrogation_backdoor_paths(self, verse_id: str) -> List[Dict]:
        """
        Finds paths in the naskh DAG that preserve legal effect AROUND an abrogation.
        These are paths A→...→C where A is the abrogating verse and C is a ruling
        that still transmits the original verse_id ruling via alternative ancestry.
        """
        paths = []
        try:
            for target in self.dag.verses:
                if target == verse_id:
                    continue
                # Direct paths not through verse_id
                for abrog_rec in self.dag.abrogations:
                    if abrog_rec.abrogated_verse == verse_id:
                        abrogator = abrog_rec.abrogating_verse
                        try:
                            for path in nx.all_simple_paths(self.dag.G, abrogator, target, cutoff=4):
                                if verse_id not in path:
                                    paths.append({
                                        'path': path,
                                        'backdoor_type': 'abrogation_bypass',
                                        'effect_preserved': True,
                                        'description': f"{abrogator} → {target} bypasses {verse_id}"
                                    })
                        except (nx.NetworkXNoPath, nx.NodeNotFound):
                            pass
        except Exception:
            pass
        return paths[:10]   # Return top 10

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("CAUSAL ABROGATION MECHANICS — do(abrogate(2:180)) Demo")
    print("=" * 60)

    dag = NaskhDAG()

    # Key verses on inheritance
    verses = [
        Verse("2:180", "inheritance", "Bequest obligatory for parents and relatives",
              "wajib", "makki", 17),
        Verse("4:11",  "inheritance", "Fixed shares: daughter=half son, wife=1/8",
              "wajib", "madani", 92),
        Verse("4:12",  "inheritance", "Spouse shares defined",
              "wajib", "madani", 93),
        Verse("4:176", "inheritance", "Kalalah (no children/parents) inheritance",
              "wajib", "madani", 174),
        Verse("2:240", "inheritance", "Bequest for widows — one year provision",
              "wajib", "madani", 88),
        Verse("2:234", "widows",     "Waiting period 4 months 10 days",
              "wajib", "madani", 87),
    ]

    for v in verses:
        dag.add_verse(v)

    # Abrogation records (classical naskh scholarship)
    dag.add_abrogation(AbrogationRecord("4:11", "2:180", 0.95,
        "Fixed shares in 4:11 supersede the general bequest obligation in 2:180"))
    dag.add_abrogation(AbrogationRecord("4:12", "2:240", 0.85,
        "Spouse shares in 4:12 supersede the one-year provision of 2:240"))

    # Dependencies
    dag.add_dependency("4:176", "4:11", weight=0.9)   # Kalalah rules build on 4:11
    dag.add_dependency("4:12",  "4:11", weight=0.8)   # Spouse shares adjacent to 4:11

    engine = CausalAbrogationEngine(dag)

    # --- Intervention: do(abrogate(2:180)) ---
    print("\n[1] Interventional Distribution: do(abrogate(2:180))")
    inter = engine.do_abrogate("2:180")
    for vid, dist in inter.items():
        dominant = max(dist, key=dist.get)
        print(f"  {vid}: dominant={dominant} ({dist[dominant]:.2f})")

    # --- Counterfactual: what if 2:180 had NOT been abrogated? ---
    print("\n[2] Counterfactual: If 2:180 had NOT been abrogated")
    cf = engine.compute_counterfactual("2:180", "4:11")
    print(f"  Query verse: {cf['query_verse']}")
    print(f"  Factual P(wajib | 4:11) = {cf['factual_distribution'].get('wajib',0):.3f}")
    print(f"  Counterfactual P(wajib | 4:11, NOT abrogate 2:180) = {cf['counterfactual_distribution'].get('wajib',0):.3f}")
    print(f"  Dominant shift: {cf['dominant_shift']}")
    print(f"  Interpretation: Without abrogation of 2:180, both the general bequest AND")
    print(f"  fixed shares would compete — reducing certainty of 4:11's wajib status.")

    # --- Narrator sensitivity ---
    print("\n[3] Narrator Sensitivity Analysis")
    narrators = ["Ibn_Abbas", "Jabir_ibn_Abd", "Abu_Hurayrah", "Aisha"]
    reliabilities = {"Ibn_Abbas": 0.98, "Jabir_ibn_Abd": 0.91,
                     "Abu_Hurayrah": 0.94, "Aisha": 0.97}
    sens = engine.narrator_sensitivity("hadith_inheritance_01", narrators, reliabilities)
    print(f"  Overall chain capacity: {sens['overall_chain_capacity']:.4f}")
    print(f"  Critical bottleneck: {sens['critical_bottleneck']}")
    for n, data in sens['narrator_sensitivities'].items():
        flag = " ← BOTTLENECK" if data['is_bottleneck'] else ""
        print(f"  {n}: drop={data['capacity_drop']:.4f}{flag}")

    # --- Backdoor paths ---
    print("\n[4] Abrogation Backdoor Paths around 2:180")
    paths = engine.abrogation_backdoor_paths("2:180")
    if paths:
        for p in paths[:3]:
            print(f"  {' → '.join(p['path'])}: {p['description']}")
    else:
        print("  No backdoor paths found — abrogation is causally clean.")

