#!/usr/bin/env python3
"""Rijal Narrator Credibility Network (QSM-125)
Islamic Source: Classical hadith sciences: al-jarh wa al-ta'dil; Ibn Hajar's grading system
Math Framework: PageRank on directed trust graphs, Bayesian credibility scores, network centrality
"""
from typing import Any, Dict, List, Optional
import math


class RijalNarratorCredibilityNetwork:
    """Rijal al-Hadith (narrator evaluation science) as credibility-weighted network.

    The science of 'ilm al-rijal is one of the most sophisticated systems of
    biographical criticism ever developed — scholars evaluated thousands of hadith
    transmitters using graded reliability scales. This module models the transmission
    chain as a directed credibility graph and computes chain authenticity using
    network analysis methods analogous to PageRank.

    Ibn Hajar al-Asqalani's grading hierarchy (Taqrib al-Tahdhib):
    - thiqah (ثقة): completely trustworthy — 1.0
    - thiqah thiqah: exceptionally trustworthy — 1.0
    - sadduq (صدوق): generally truthful — 0.75
    - la ba's bih (لا بأس به): no objection — 0.5
    - da'if (ضعيف): weak — 0.25
    - matruk (متروك): abandoned — 0.1
    - mawdu' (موضوع): fabricated — 0.0
    """

    model_id = "QSM-125"
    islamic_source = (
        "Classical hadith sciences: 'ilm al-jarh wa al-ta'dil (criticism and praise); "
        "Ibn Hajar al-Asqalani: Taqrib al-Tahdhib (narrator grading system); "
        "Al-Dhahabi: Mizan al-I'tidal (balance of moderation in narrator evaluation); "
        "Yahya ibn Ma'in, Ahmad ibn Hanbal: founding figures of rijal criticism"
    )
    SCHOLARLY_TIER = "TIER_3_APPLIED"

    # Ibn Hajar's grade-to-credibility mapping
    GRADE_MAP: Dict[str, float] = {
        "thiqah thiqah": 1.0,
        "thiqah": 1.0,
        "saduq": 0.75,
        "sadduq": 0.75,
        "la bas bih": 0.5,
        "la ba's bih": 0.5,
        "maqbul": 0.5,
        "da'if": 0.25,
        "daif": 0.25,
        "matruk": 0.1,
        "munkar": 0.1,
        "mawdu": 0.0,
        "mawdu'": 0.0,
        "unknown": 0.3,
    }

    # Hadith grade thresholds
    HADITH_GRADES = [
        (0.85, "Sahih (authentic)"),
        (0.70, "Hasan (good)"),
        (0.50, "Hasan li-ghayrihi (good through corroboration)"),
        (0.30, "Da'if (weak)"),
        (0.10, "Da'if jiddan (very weak)"),
        (0.0, "Mawdu' (fabricated)"),
    ]

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Rijal Narrator Credibility Network"
        self.framework = "PageRank / Directed Credibility Graph / Bayesian Chain Scoring"
        self._damping = config.get("damping", 0.85) if config else 0.85
        self._pagerank_iterations = config.get("iterations", 50) if config else 50

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Directed credibility graph: G = (V, E) where V = narrators, E = transmission links",
            "Credibility score: c(v) = grade_map[grade(v)] ∈ [0, 1]",
            "PageRank: π = α·A·π + (1-α)·e/n (iterative power method)",
            "A[i,j] = c(i) if i transmits to j, normalized by out-degree",
            "Chain credibility: C_chain = min(c_i) (weakest link theorem)",
            "Bayesian chain: C_bayes = ∏_{i=1}^{n} c_i^{1/n} (geometric mean)",
            "Network centrality: degree_centrality = degree(v) / (n-1)",
            "Hadith grade: f(C_chain) → {Sahih, Hasan, Da'if, Mawdu'}",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "PageRank: π_i(t+1) = α Σ_j [A_ji · π_j(t)] + (1-α)/n",
            "Adjacency weight: A[j→i] = c(j) / out_degree(j) if j transmits to i",
            "Chain credibility (weakest link): C = min_{v ∈ chain} c(v)",
            "Chain credibility (geometric): C_geo = (∏ c_i)^{1/n}",
            "Combined score: C_final = 0.5·C_weakest + 0.5·C_geo",
            "Centrality: centrality(v) = (in_degree + out_degree) / 2(n-1)",
            "Hadith grade: grade = max {g : threshold(g) ≤ C_final}",
            "Convergence: ||π(t+1) - π(t)||_1 < 1e-6",
        ]

    def _get_credibility(self, grade: str) -> float:
        """Map Ibn Hajar grade string to [0,1] credibility score."""
        grade_lower = grade.lower().strip()
        # Try exact match first
        if grade_lower in self.GRADE_MAP:
            return self.GRADE_MAP[grade_lower]
        # Try partial match
        for key, val in self.GRADE_MAP.items():
            if key in grade_lower or grade_lower in key:
                return val
        return self.GRADE_MAP["unknown"]

    def _build_adjacency(self, narrators: List[Dict]) -> Dict[str, Dict[str, float]]:
        """Build weighted adjacency matrix from narrator list."""
        # adj[from_id][to_id] = weight
        adj: Dict[str, Dict[str, float]] = {n["id"]: {} for n in narrators}
        cred: Dict[str, float] = {}

        for n in narrators:
            nid = n["id"]
            grade = n.get("grade", "unknown")
            cred[nid] = self._get_credibility(grade)
            transmits_to = n.get("transmits_to", [])
            if transmits_to:
                weight = cred[nid] / len(transmits_to)
                for target in transmits_to:
                    adj[nid][target] = weight

        return adj, cred

    def _pagerank(self, narrators: List[Dict], adj: Dict, cred: Dict) -> Dict[str, float]:
        """Compute PageRank scores for narrator network."""
        n = len(narrators)
        if n == 0:
            return {}

        ids = [narrator["id"] for narrator in narrators]
        # Initialize uniform
        pr = {nid: 1.0 / n for nid in ids}

        alpha = self._damping

        for _ in range(self._pagerank_iterations):
            new_pr = {}
            for nid in ids:
                # Sum contributions from all narrators who transmit to nid
                incoming_sum = 0.0
                for src_id in ids:
                    if nid in adj.get(src_id, {}):
                        incoming_sum += adj[src_id][nid] * pr[src_id]
                new_pr[nid] = alpha * incoming_sum + (1 - alpha) / n

            # Normalize
            total = sum(new_pr.values())
            if total > 0:
                pr = {k: v / total for k, v in new_pr.items()}
            else:
                pr = new_pr

        return pr

    def compute(self, inputs: Dict) -> Dict:
        """Evaluate hadith chain credibility using rijal network analysis.

        Args:
            inputs: {
                'narrators': list of {'id': str, 'grade': str, 'transmits_to': list},
                'chain': list of str (narrator ids forming the isnad chain)
            }

        Returns:
            chain_credibility, weakest_link, network_centrality, hadith_grade_estimate
        """
        narrators = inputs.get("narrators", [])
        chain = inputs.get("chain", [])

        if not narrators:
            return {
                "chain_credibility": 0.0,
                "weakest_link": None,
                "network_centrality": {},
                "hadith_grade_estimate": "Cannot grade — no narrators provided",
                "chain_credibility_geometric": 0.0,
                "pagerank_scores": {},
            }

        # Build adjacency and credibility maps
        adj, cred = self._build_adjacency(narrators)

        # PageRank scores
        pagerank_scores = self._pagerank(narrators, adj, cred)

        # Network centrality (normalized degree centrality)
        n = len(narrators)
        narrator_index = {narrator["id"]: narrator for narrator in narrators}
        centrality = {}
        for narrator in narrators:
            nid = narrator["id"]
            out_degree = len(narrator.get("transmits_to", []))
            in_degree = sum(
                1 for other in narrators
                if nid in other.get("transmits_to", [])
            )
            if n > 1:
                centrality[nid] = round((in_degree + out_degree) / (2 * (n - 1)), 4)
            else:
                centrality[nid] = 1.0

        # Chain credibility analysis
        if chain:
            # Only consider chain members that exist in narrators list
            chain_creds = []
            chain_details = []
            for cid in chain:
                c = cred.get(cid)
                if c is None:
                    # Unknown narrator in chain
                    c = self.GRADE_MAP["unknown"]
                chain_creds.append(c)
                # Find grade
                narrator_data = narrator_index.get(cid, {})
                chain_details.append({
                    "id": cid,
                    "grade": narrator_data.get("grade", "unknown"),
                    "credibility": round(c, 4),
                    "pagerank": round(pagerank_scores.get(cid, 0.0), 4),
                })

            # Weakest link
            if chain_creds:
                weakest_score = min(chain_creds)
                weakest_link_id = chain[chain_creds.index(weakest_score)]
                weakest_link = {
                    "narrator_id": weakest_link_id,
                    "credibility": weakest_score,
                    "grade": narrator_index.get(weakest_link_id, {}).get("grade", "unknown"),
                }
            else:
                weakest_score = 0.0
                weakest_link = None

            # Chain credibility: geometric mean
            if chain_creds and all(c > 0 for c in chain_creds):
                log_sum = sum(math.log(c) for c in chain_creds)
                geo_mean = math.exp(log_sum / len(chain_creds))
            else:
                geo_mean = 0.0

            # Combined credibility
            chain_credibility = 0.5 * weakest_score + 0.5 * geo_mean

        else:
            # No chain specified — use overall network average credibility
            if cred:
                chain_creds = list(cred.values())
                weakest_score = min(chain_creds)
                chain_credibility = sum(chain_creds) / len(chain_creds)
                geo_mean = math.exp(sum(math.log(max(1e-6, c)) for c in chain_creds) / len(chain_creds))
                weakest_link = {
                    "narrator_id": min(cred, key=cred.get),
                    "credibility": weakest_score,
                }
                chain_details = []
            else:
                chain_credibility = 0.0
                geo_mean = 0.0
                weakest_link = None
                chain_details = []

        # Hadith grade estimate
        hadith_grade = "Mawdu' (fabricated)"
        for threshold, grade_name in self.HADITH_GRADES:
            if chain_credibility >= threshold:
                hadith_grade = grade_name
                break

        return {
            "chain_credibility": round(chain_credibility, 4),
            "chain_credibility_geometric": round(geo_mean if chain else 0.0, 4),
            "weakest_link": weakest_link,
            "network_centrality": centrality,
            "hadith_grade_estimate": hadith_grade,
            "pagerank_scores": {k: round(v, 4) for k, v in pagerank_scores.items()},
            "chain_details": chain_details if chain else [],
            "total_narrators": len(narrators),
            "chain_length": len(chain),
        }

    def verify(self) -> Dict:
        """Verify rijal network model."""
        checks = []

        # Check 1: model_id
        checks.append({
            "check": "model_id_format",
            "passed": self.model_id == "QSM-125",
            "detail": f"model_id={self.model_id}",
        })

        # Check 2: Grade map contains standard grades
        checks.append({
            "check": "grade_map_complete",
            "passed": all(g in self.GRADE_MAP for g in ["thiqah", "sadduq", "da'if", "mawdu'"]),
            "detail": "Standard Ibn Hajar grades mapped",
        })

        # Check 3: thiqah chain yields Sahih grade
        thiqah_chain = self.compute({
            "narrators": [
                {"id": "A", "grade": "thiqah", "transmits_to": ["B"]},
                {"id": "B", "grade": "thiqah", "transmits_to": ["C"]},
                {"id": "C", "grade": "thiqah", "transmits_to": []},
            ],
            "chain": ["A", "B", "C"],
        })
        checks.append({
            "check": "all_thiqah_chain_is_sahih",
            "passed": "Sahih" in thiqah_chain["hadith_grade_estimate"],
            "detail": f"All-thiqah chain: {thiqah_chain['hadith_grade_estimate']}",
        })

        # Check 4: da'if narrator weakens chain
        mixed_chain = self.compute({
            "narrators": [
                {"id": "A", "grade": "thiqah", "transmits_to": ["B"]},
                {"id": "B", "grade": "da'if", "transmits_to": ["C"]},
                {"id": "C", "grade": "thiqah", "transmits_to": []},
            ],
            "chain": ["A", "B", "C"],
        })
        checks.append({
            "check": "daif_weakens_chain",
            "passed": mixed_chain["chain_credibility"] < thiqah_chain["chain_credibility"],
            "detail": (
                f"Mixed chain={mixed_chain['chain_credibility']}, "
                f"all-thiqah={thiqah_chain['chain_credibility']}"
            ),
        })

        # Check 5: Required output keys
        required = {"chain_credibility", "weakest_link", "network_centrality", "hadith_grade_estimate"}
        checks.append({
            "check": "required_output_keys",
            "passed": required.issubset(thiqah_chain.keys()),
            "detail": f"Keys present: {list(thiqah_chain.keys())}",
        })

        # Check 6: PageRank scores sum to ~1
        pr_sum = sum(thiqah_chain["pagerank_scores"].values())
        checks.append({
            "check": "pagerank_scores_normalized",
            "passed": abs(pr_sum - 1.0) < 0.01,
            "detail": f"PageRank sum = {pr_sum:.4f}",
        })

        all_passed = all(c["passed"] for c in checks)
        return {
            "valid": all_passed,
            "checks": checks,
            "model_id": self.model_id,
            "framework": self.framework,
        }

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
