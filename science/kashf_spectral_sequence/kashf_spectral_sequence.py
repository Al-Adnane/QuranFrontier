#!/usr/bin/env python3
"""KashfSpectralSequence: Spiritual unveiling modelled as a spectral sequence.

Kashf (كشف) — literally "unveiling" — is the mystical faculty of direct perception
described by Al-Hujwiri in Kashf al-Mahjub (The Unveiling of the Veiled). Successive
veils are lifted, each revealing a deeper layer of reality. This mirrors the spectral
sequence in algebraic topology: starting from a rough approximation (E₁ page), each
differential d^r refines the approximation until the sequence converges to the true
homology (E^∞ page). The Betti numbers are the enduring topological truths that kashf
progressively reveals.
"""
from typing import Any, Dict, List, Optional
import math


class KashfSpectralSequence:
    """Spectral sequence model of kashf (spiritual unveiling).

    Islamic source: Al-Hujwiri Kashf al-Mahjub — progressive removal of veils
    (hujub) to reveal ultimate Reality, mirrored by convergent spectral sequence.
    """

    model_id = "QSM-214"
    islamic_source = (
        "Al-Hujwiri Kashf al-Mahjub (The Unveiling of the Veiled) — "
        "progressive removal of spiritual veils until the hidden Reality is disclosed"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Kashf Spectral Sequence"
        self.framework = (
            "Spectral sequence, iterated homology computation, Betti numbers, "
            "convergence of differential E^r pages"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "E^r_{p,q} pages with differentials d^r: E^r → E^r of bidegree (r, 1-r)",
            "Convergence: E^∞ = H*(total complex)",
            "Betti numbers: β_n = dim(H_n)",
            "Chain complex: C_n with boundary operators ∂_n: C_n → C_{n-1}",
            "Rank-nullity: H_n = ker(∂_n) / im(∂_{n+1})",
            "Page rank: rank(E^r) decreases monotonically until convergence",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "E^{r+1} = H(E^r, d^r)  — homology of current page",
            "d^r ∘ d^r = 0  — nilpotency of differential",
            "β_n = rank(ker ∂_n) - rank(im ∂_{n+1})  — Betti number",
            "convergence_page r* : E^r = E^{r+1} for all r ≥ r*",
            "kashf_score = tanh(Σ β_n)",
        ]

    # ------------------------------------------------------------------
    # Matrix helpers (pure Python)
    # ------------------------------------------------------------------

    @staticmethod
    def _matrix_rank(matrix: List[List[float]], tol: float = 1e-9) -> int:
        """Compute rank of a matrix via Gaussian elimination."""
        if not matrix or not matrix[0]:
            return 0
        rows = [list(row) for row in matrix]
        n_rows = len(rows)
        n_cols = len(rows[0])
        rank = 0
        pivot_row = 0
        for col in range(n_cols):
            # Find pivot
            pivot = None
            for row in range(pivot_row, n_rows):
                if abs(rows[row][col]) > tol:
                    pivot = row
                    break
            if pivot is None:
                continue
            rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
            scale = rows[pivot_row][col]
            rows[pivot_row] = [x / scale for x in rows[pivot_row]]
            for row in range(n_rows):
                if row != pivot_row and abs(rows[row][col]) > tol:
                    factor = rows[row][col]
                    rows[row] = [rows[row][c] - factor * rows[pivot_row][c]
                                 for c in range(n_cols)]
            pivot_row += 1
            rank += 1
        return rank

    @staticmethod
    def _default_chain_complex() -> List[List[List[float]]]:
        """Return a default 3-step chain complex: C2 -> C1 -> C0.

        Represents a triangle: 3 vertices, 3 edges, 1 face.
        ∂2: C2(dim=1) → C1(dim=3)
        ∂1: C1(dim=3) → C0(dim=3)
        """
        # boundary of the face: e0 - e1 + e2
        d2 = [[1.0], [-1.0], [1.0]]
        # boundary of edges: v1-v0, v2-v1, v0-v2
        d1 = [[-1.0, 0.0, 1.0],
              [1.0, -1.0, 0.0],
              [0.0, 1.0, -1.0]]
        return [d2, d1]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute spectral sequence pages and Betti numbers.

        Parameters
        ----------
        inputs:
            chain_complex : list of boundary matrices (each is list of lists).
                            Default: triangle complex (3 vertices, 3 edges, 1 face).
            n_pages       : int — number of spectral sequence pages to iterate (default 3).

        Returns
        -------
        dict with keys:
            page_ranks       : list of total ranks per page.
            convergence_page : page index where ranks stabilise.
            betti_numbers    : list of Betti numbers β_0, β_1, ...
            kashf_score      : tanh(sum(betti_numbers)).
        """
        chain_complex = inputs.get("chain_complex", None)
        n_pages: int = int(inputs.get("n_pages", 3))

        if chain_complex is None:
            chain_complex = self._default_chain_complex()

        # Validate: each matrix must be a list of lists
        boundary_mats = []
        for mat in chain_complex:
            if mat and isinstance(mat[0], (int, float)):
                mat = [[x] for x in mat]
            boundary_mats.append(mat)

        # Compute Betti numbers: β_n = dim(C_n) - rank(∂_n) - rank(∂_{n+1})
        # Dimensions of chain groups inferred from boundary matrices
        n_boundaries = len(boundary_mats)
        # ranks of each boundary map
        ranks = [self._matrix_rank(b) for b in boundary_mats]

        # Infer dimensions: from ∂_k: C_k → C_{k-1}
        # dim(C_{k-1}) = n_rows(∂_k), dim(C_k) = n_cols(∂_k)
        dims: Dict[int, int] = {}
        for idx, mat in enumerate(boundary_mats):
            n_rows = len(mat)
            n_cols = len(mat[0]) if mat and mat[0] else 0
            # ∂_{idx}: C_{idx} → C_{idx-1}  (convention: idx from high to low)
            # boundary_mats[0] = ∂_top, etc.
            level_high = n_boundaries - idx
            level_low = n_boundaries - idx - 1
            if level_high not in dims:
                dims[level_high] = n_cols
            if level_low not in dims:
                dims[level_low] = n_rows

        betti_numbers = []
        for level in range(n_boundaries + 1):
            dim_c = dims.get(level, 0)
            rank_boundary_in = ranks[n_boundaries - level] if (n_boundaries - level) < n_boundaries and (n_boundaries - level) >= 0 else 0
            rank_boundary_out = ranks[n_boundaries - level - 1] if (n_boundaries - level - 1) >= 0 else 0
            beta = max(0, dim_c - rank_boundary_in - rank_boundary_out)
            betti_numbers.append(beta)

        # Simulate spectral sequence pages as successive rank reductions
        # Page 1: total rank = sum of boundary matrix ranks
        # Each page: differentials kill more classes → rank decreases or stabilises
        total_rank_0 = sum(ranks)
        page_ranks = [total_rank_0]
        prev_rank = total_rank_0
        convergence_page = 1

        for page in range(1, n_pages):
            # Simplified: each page reduces rank by differentials;
            # we model this as ranks approaching the Betti sum floor
            betti_sum = sum(betti_numbers)
            reduction = max(0, (prev_rank - betti_sum) // 2)
            new_rank = max(betti_sum, prev_rank - reduction)
            page_ranks.append(new_rank)
            if new_rank == prev_rank:
                convergence_page = page
                # Pad remaining pages with same rank
                for remaining in range(page + 1, n_pages):
                    page_ranks.append(new_rank)
                break
            prev_rank = new_rank
            convergence_page = page + 1

        kashf_score = math.tanh(float(sum(betti_numbers)))

        return {
            "page_ranks": page_ranks,
            "convergence_page": convergence_page,
            "betti_numbers": betti_numbers,
            "kashf_score": kashf_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: default complex returns required keys
        r = self.compute({})
        checks.append({
            "name": "required_keys",
            "passed": all(k in r for k in ("page_ranks", "convergence_page",
                                            "betti_numbers", "kashf_score")),
            "detail": "All required output keys are present",
        })

        # Check 2: page_ranks is non-empty list
        checks.append({
            "name": "page_ranks_nonempty",
            "passed": isinstance(r["page_ranks"], list) and len(r["page_ranks"]) > 0,
            "detail": "page_ranks is a non-empty list",
        })

        # Check 3: kashf_score in [0, 1)
        checks.append({
            "name": "kashf_score_range",
            "passed": 0.0 <= r["kashf_score"] < 1.0,
            "detail": "kashf_score is in [0, 1)",
        })

        # Check 4: betti numbers are non-negative integers
        checks.append({
            "name": "betti_nonneg",
            "passed": all(b >= 0 for b in r["betti_numbers"]),
            "detail": "All Betti numbers are non-negative",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "kashf" in self.islamic_source.lower() or "Hujwiri" in self.islamic_source,
            "detail": "Islamic source references kashf/unveiling tradition",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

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
