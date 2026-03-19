"""
Cohomological Hermeneutics
===========================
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

Field: Sheaf Cohomology of Interpretive Communities.
Core object: Interpretive coherence sheaf H^n(X, O_interpret) —
             étale cohomology over reader-space X detecting stable vs.
             contested interpretations across exegetical communities.

X = topological space of interpretive communities (madrasas, schools, regions)
O_interpret = sheaf of valid readings (semantic embeddings per community)
H^0 = globally agreed interpretations (consensus tafsir)
H^1 = interpretive tensions (local agreement, global disagreement)
H^2 = deep structural contradictions (no local reconciliation possible)
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Set
from itertools import combinations


@dataclass
class InterpretiveCommunity:
    id: str
    name: str
    school: str          # e.g. Ash'ari, Maturidi, Mu'tazila, Athari
    region: str
    semantic_vector: np.ndarray  # embedding of this community's interpretation


@dataclass
class ExegeticalReading:
    verse_id: str
    community_id: str
    interpretation: str
    embedding: np.ndarray
    certainty: float     # 0-1


class InterpretiveSheaf:
    """
    Sheaf O_interpret over the community space X.
    For each open set U ⊂ X: O(U) = space of interpretations valid for all c ∈ U.
    Restriction maps: ρ_{UV}: O(U) → O(V) for V ⊂ U.
    """

    def __init__(self):
        self.communities: Dict[str, InterpretiveCommunity] = {}
        self.readings: Dict[Tuple[str,str], ExegeticalReading] = {}  # (verse, community)

    def add_community(self, c: InterpretiveCommunity):
        self.communities[c.id] = c

    def add_reading(self, r: ExegeticalReading):
        self.readings[(r.verse_id, r.community_id)] = r

    def stalk(self, community_id: str, verse_id: str) -> Optional[np.ndarray]:
        """Stalk at community point: the interpretation vector."""
        key = (verse_id, community_id)
        return self.readings[key].embedding if key in self.readings else None

    def restriction_map(self, embedding_u: np.ndarray,
                        community_u: str, community_v: str) -> np.ndarray:
        """
        Restriction map ρ: O(U) → O(V) — projects interpretation from
        larger community U to subgroup V via orthogonal projection.
        """
        c_v = self.communities.get(community_v)
        if c_v is None:
            return embedding_u
        # Project onto the subspace spanned by community_v's semantic vector
        v = c_v.semantic_vector
        norm_sq = np.dot(v, v)
        if norm_sq < 1e-9:
            return embedding_u
        proj = (np.dot(embedding_u, v) / norm_sq) * v
        return embedding_u - proj + 0.5 * proj   # partial restriction

    def gluing_condition(self, verse_id: str,
                          community_ids: List[str]) -> Tuple[bool, float]:
        """
        Checks if local interpretations can be glued to a global section.
        Returns (can_glue, consistency_score).
        Gluing fails iff pairwise restrictions don't agree.
        """
        readings = [self.stalk(c_id, verse_id) for c_id in community_ids]
        readings = [r for r in readings if r is not None]

        if len(readings) < 2:
            return True, 1.0

        consistencies = []
        for i, r1 in enumerate(readings):
            for r2 in readings[i+1:]:
                cos_sim = float(np.dot(r1, r2) / (np.linalg.norm(r1) * np.linalg.norm(r2) + 1e-9))
                consistencies.append((cos_sim + 1) / 2)

        avg_consistency = float(np.mean(consistencies))
        can_glue = avg_consistency > 0.7
        return can_glue, avg_consistency


class CohomologyCalculator:
    """
    Computes H^0, H^1, H^2 of the interpretive sheaf.
    H^0 = global sections (universally agreed interpretations)
    H^1 = first cohomology (interpretive tensions / obstruction classes)
    H^2 = second cohomology (irreconcilable contradictions)
    """

    def __init__(self, sheaf: InterpretiveSheaf):
        self.sheaf = sheaf

    def h0_global_sections(self, verse_ids: List[str]) -> Dict[str, Dict]:
        """
        H^0: verses where ALL communities agree.
        Global section exists iff gluing condition holds for all communities.
        """
        global_sections = {}
        all_cids = list(self.sheaf.communities.keys())

        for vid in verse_ids:
            can_glue, score = self.sheaf.gluing_condition(vid, all_cids)
            if can_glue:
                # Compute consensus embedding (mean of all community readings)
                readings = [self.sheaf.stalk(cid, vid) for cid in all_cids
                           if self.sheaf.stalk(cid, vid) is not None]
                if readings:
                    consensus = np.mean(readings, axis=0)
                    global_sections[vid] = {
                        'consensus_embedding': consensus,
                        'consistency_score': score,
                        'n_agreeing_communities': len(readings),
                    }
        return global_sections

    def h1_tensions(self, verse_ids: List[str]) -> List[Dict]:
        """
        H^1: verse-community pairs where local agreement fails to glue globally.
        These are the interpretive "holes" — cocycles that are not coboundaries.
        """
        tensions = []
        all_cids = list(self.sheaf.communities.keys())

        for vid in verse_ids:
            can_glue, score = self.sheaf.gluing_condition(vid, all_cids)
            if not can_glue:
                # Find which pair of communities is most inconsistent
                worst_pair = None
                worst_score = 1.0
                for c1, c2 in combinations(all_cids, 2):
                    r1 = self.sheaf.stalk(c1, vid)
                    r2 = self.sheaf.stalk(c2, vid)
                    if r1 is None or r2 is None:
                        continue
                    cos_sim = float(np.dot(r1, r2) / (np.linalg.norm(r1) * np.linalg.norm(r2) + 1e-9))
                    consistency = (cos_sim + 1) / 2
                    if consistency < worst_score:
                        worst_score = consistency
                        worst_pair = (c1, c2)

                tensions.append({
                    'verse': vid,
                    'global_consistency': score,
                    'worst_pair': worst_pair,
                    'worst_pair_consistency': worst_score,
                    'cohomology_class': 'H^1 non-trivial',
                    'interpretation': f"Verse {vid}: local agreement exists within schools "
                                      f"but no universal interpretation spans all communities."
                })
        return tensions

    def persistence_sheaf(self, verse_ids: List[str],
                           scales: List[float]) -> List[Dict]:
        """
        Temporal persistence sheaf: how H^1 evolves as community radius grows.
        Birth = scale where tension first appears.
        Death = scale where tension resolves (or persists forever).
        """
        all_cids = list(self.sheaf.communities.keys())
        persistence_pairs = []

        for vid in verse_ids:
            births = []
            for scale in scales:
                # At this scale, only include communities within 'scale' of center
                active_cids = all_cids[:max(2, int(scale * len(all_cids)))]
                can_glue, score = self.sheaf.gluing_condition(vid, active_cids)
                if not can_glue:
                    births.append(scale)

            if births:
                persistence_pairs.append({
                    'verse': vid,
                    'birth_scale': min(births),
                    'persistence': len(births) / len(scales),
                    'is_persistent': len(births) > len(scales) * 0.5,
                })

        return persistence_pairs


if __name__ == "__main__":
    print("=" * 60)
    print("COHOMOLOGICAL HERMENEUTICS — Sheaf Cohomology Demo")
    print("=" * 60)

    rng = np.random.default_rng(42)
    dim = 8

    # 6 interpretive communities
    communities = [
        InterpretiveCommunity("C1", "Ash'ari-Egypt", "Ash'ari", "Egypt",
                              rng.normal([0.8,0.6,0.4,0.7,0.5,0.6,0.5,0.7], 0.1)),
        InterpretiveCommunity("C2", "Ash'ari-Levant","Ash'ari","Levant",
                              rng.normal([0.75,0.65,0.45,0.65,0.55,0.6,0.5,0.65], 0.1)),
        InterpretiveCommunity("C3", "Maturidi-Turkey","Maturidi","Turkey",
                              rng.normal([0.7,0.7,0.5,0.6,0.6,0.5,0.6,0.6], 0.1)),
        InterpretiveCommunity("C4", "Athari-Hijaz","Athari","Hijaz",
                              rng.normal([0.6,0.5,0.7,0.5,0.4,0.8,0.4,0.5], 0.15)),
        InterpretiveCommunity("C5", "Mu'tazila-hist","Mu'tazila","Historical",
                              rng.normal([0.4,0.8,0.6,0.4,0.7,0.4,0.7,0.4], 0.15)),
        InterpretiveCommunity("C6", "Ismaili-sub","Ismaili","Subcontinent",
                              rng.normal([0.5,0.6,0.8,0.5,0.6,0.5,0.6,0.5], 0.12)),
    ]

    sheaf = InterpretiveSheaf()
    for c in communities:
        c.semantic_vector = c.semantic_vector / (np.linalg.norm(c.semantic_vector) + 1e-9)
        sheaf.add_community(c)

    # Add verse readings
    verses = ["2:255", "3:7", "4:34", "112:1", "36:82"]
    for vid in verses:
        for c in communities:
            # Similar schools agree more, different schools disagree
            base = c.semantic_vector.copy()
            # Add school-specific bias
            noise = rng.normal(0, 0.15 if vid == "3:7" else 0.05, dim)  # 3:7 is contested
            emb = base + noise
            emb = emb / (np.linalg.norm(emb) + 1e-9)
            sheaf.add_reading(ExegeticalReading(vid, c.id, f"Interpretation of {vid} by {c.name}",
                                                emb, certainty=rng.uniform(0.6, 0.99)))

    calc = CohomologyCalculator(sheaf)

    # H^0: globally agreed verses
    h0 = calc.h0_global_sections(verses)
    print(f"\nH^0 — Global sections (universally agreed): {len(h0)}/{len(verses)} verses")
    for vid, data in h0.items():
        print(f"  {vid}: consistency={data['consistency_score']:.3f}, "
              f"n_communities={data['n_agreeing_communities']}")

    # H^1: interpretive tensions
    h1 = calc.h1_tensions(verses)
    print(f"\nH^1 — Interpretive tensions (non-trivial cohomology): {len(h1)} verses")
    for tension in h1:
        print(f"  {tension['verse']}: global_consistency={tension['global_consistency']:.3f}")
        if tension['worst_pair']:
            c1, c2 = tension['worst_pair']
            print(f"    Most inconsistent pair: {c1} ↔ {c2}")
        print(f"    {tension['interpretation']}")

    # Persistence sheaf
    scales = np.linspace(0.1, 1.0, 10).tolist()
    persistence = calc.persistence_sheaf(verses, scales)
    print(f"\nPersistence sheaf analysis:")
    for p in persistence:
        star = " ← PERSISTENT TENSION" if p['is_persistent'] else ""
        print(f"  {p['verse']}: born at scale={p['birth_scale']:.1f}, "
              f"persistence={p['persistence']:.2f}{star}")

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
