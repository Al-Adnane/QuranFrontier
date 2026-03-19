#!/usr/bin/env python3
"""Mizan Cosmic Balance Homology Module (QSM-087).

Models the Quranic concept of Mizan (cosmic balance/scale) as homological
balance between cycles and boundaries in a simplicial complex. Quran 55:7-9
states "wa al-sama'a rafa'aha wa wada'a al-mizan, alla tatghaw fi al-mizan,
wa aqimu al-wazna bil-qist" — He raised the sky and set the balance, so that
you do not transgress the balance. This module uses homology theory to compute
Betti numbers, Euler characteristic, and a balance score that measures how
close a complex is to homological equilibrium.
"""
from typing import Any, Dict, List, Optional, Set, Tuple, FrozenSet
import math
import collections


class MizanCosmicBalanceHomology:
    """Homological model of cosmic balance (Mizan) via simplicial homology.

    Computes topological invariants of a simplicial complex — Betti numbers
    beta_0, beta_1, beta_2, the Euler characteristic chi, and a balance score
    that measures how close the complex is to perfect homological equilibrium
    (chi = 0, balanced cycles and boundaries). The boundary operator satisfies
    the fundamental identity partial^2 = 0.
    """

    model_id = "QSM-087"
    islamic_source = (
        "Quran 55:7-9 (wa al-sama'a rafa'aha wa wada'a al-mizan, "
        "alla tatghaw fi al-mizan — He raised the sky and set the balance, "
        "do not transgress it); "
        "Quran 55:7 (wa al-mizan — and the balance); "
        "Ibn Arabi, Fusus al-Hikam (cosmic equilibrium in creation)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}

    # ------------------------------------------------------------------
    # Introspective helpers
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Simplicial complex K = {sigma} closed under faces",
            "Chain groups C_n(K; Z_2) — n-chains over Z_2",
            "Boundary operator partial_n: C_n -> C_{n-1}  (partial^2 = 0)",
            "Homology groups H_n = ker(partial_n) / im(partial_{n+1})",
            "Betti numbers beta_n = rank(H_n)",
            "Euler characteristic chi = sum (-1)^n beta_n = V - E + F - ...",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "chi = sum_{n>=0} (-1)^n |C_n|  (alternating simplex count)",
            "chi = sum_{n>=0} (-1)^n beta_n  (Euler-Poincare formula)",
            "partial^2 = 0  (boundary of boundary is empty)",
            "beta_n = dim(ker partial_n) - dim(im partial_{n+1})",
            "Balance score: B = exp(-|chi|)",
        ]

    # ------------------------------------------------------------------
    # Simplicial complex helpers
    # ------------------------------------------------------------------

    def _validate_and_close(self, simplices: List[List[int]]) -> List[FrozenSet[int]]:
        """Validate simplices and close under face maps."""
        complex_set: Set[FrozenSet[int]] = set()
        for s in simplices:
            if not s:
                continue
            fs = frozenset(int(v) for v in s)
            complex_set.add(fs)
            self._add_faces(fs, complex_set)
        return sorted(complex_set, key=lambda x: (len(x), sorted(x)))

    def _add_faces(self, simplex: FrozenSet[int], complex_set: Set[FrozenSet[int]]) -> None:
        """Recursively add all faces of a simplex."""
        if len(simplex) <= 1:
            return
        for v in simplex:
            face = simplex - {v}
            if face not in complex_set:
                complex_set.add(face)
                self._add_faces(face, complex_set)

    def _simplices_by_dim(self, simplices: List[FrozenSet[int]]) -> Dict[int, List[FrozenSet[int]]]:
        """Group simplices by dimension."""
        by_dim: Dict[int, List[FrozenSet[int]]] = collections.defaultdict(list)
        for s in simplices:
            dim = len(s) - 1
            by_dim[dim].append(s)
        return by_dim

    # ------------------------------------------------------------------
    # Z2 boundary operator and homology via RREF
    # ------------------------------------------------------------------

    def _boundary_matrix_z2(self,
                             n_simplices: List[FrozenSet[int]],
                             nm1_simplices: List[FrozenSet[int]]) -> List[List[int]]:
        """Build boundary matrix partial_n over Z_2."""
        n_rows = len(nm1_simplices)
        n_cols = len(n_simplices)
        matrix = [[0] * n_cols for _ in range(n_rows)]
        nm1_idx = {s: i for i, s in enumerate(nm1_simplices)}
        for j, sigma in enumerate(n_simplices):
            for v in sigma:
                face = frozenset(sigma - {v})
                if face in nm1_idx:
                    matrix[nm1_idx[face]][j] ^= 1
        return matrix

    def _rank_z2(self, matrix: List[List[int]]) -> int:
        """Compute rank of a Z_2 matrix via Gaussian elimination."""
        if not matrix or not matrix[0]:
            return 0
        m = [row[:] for row in matrix]
        n_rows = len(m)
        n_cols = len(m[0])
        rank = 0
        current_row = 0
        for col in range(n_cols):
            if current_row >= n_rows:
                break
            pivot = -1
            for r in range(current_row, n_rows):
                if m[r][col] == 1:
                    pivot = r
                    break
            if pivot == -1:
                continue
            m[current_row], m[pivot] = m[pivot], m[current_row]
            for r in range(n_rows):
                if r != current_row and m[r][col] == 1:
                    m[r] = [(m[r][c] ^ m[current_row][c]) for c in range(n_cols)]
            rank += 1
            current_row += 1
        return rank

    def _homology_betti(self, by_dim: Dict[int, List[FrozenSet[int]]], max_dim: int) -> List[int]:
        """Compute Betti numbers beta_0 ... beta_{max_dim} via rank-nullity."""
        betti = []
        for n in range(max_dim + 1):
            n_simplices = by_dim.get(n, [])
            nm1_simplices = by_dim.get(n - 1, [])
            np1_simplices = by_dim.get(n + 1, [])
            cn = len(n_simplices)
            if cn == 0:
                betti.append(0)
                continue
            if nm1_simplices and n_simplices:
                bd_n = self._boundary_matrix_z2(n_simplices, nm1_simplices)
                rank_dn = self._rank_z2(bd_n)
            else:
                rank_dn = 0
            if np1_simplices and n_simplices:
                bd_np1 = self._boundary_matrix_z2(np1_simplices, n_simplices)
                rank_dnp1 = self._rank_z2(bd_np1)
            else:
                rank_dnp1 = 0
            ker_n = cn - rank_dn
            beta_n = max(0, ker_n - rank_dnp1)
            betti.append(beta_n)
        return betti

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """Compute homological balance of a simplicial complex.

        Parameters
        ----------
        inputs : dict
            'simplices' : list of lists of ints
                Each inner list is the vertex set of a simplex.
                e.g. [[0,1,2], [0,1], [1,2], [0,2], [0], [1], [2]]

        Returns
        -------
        dict
            'betti_numbers'        : list of int [beta_0, beta_1, beta_2, ...]
            'euler_characteristic' : int  — chi = sum (-1)^n |C_n|
            'balance_score'        : float in (0, 1] — exp(-|chi|), 1 = balanced
            'homology_groups'      : list of str — human-readable homology labels
        """
        raw_simplices = inputs.get("simplices", [])
        if not raw_simplices:
            # Default: triangle boundary (circle)
            raw_simplices = [[0, 1], [1, 2], [0, 2], [0], [1], [2]]

        complex_simplices = self._validate_and_close(raw_simplices)
        by_dim = self._simplices_by_dim(complex_simplices)

        if not by_dim:
            return {
                "betti_numbers": [0],
                "euler_characteristic": 0,
                "balance_score": 1.0,
                "homology_groups": ["H_0 = 0"],
            }

        max_dim = max(by_dim.keys())

        # Euler characteristic from simplex counts
        euler_characteristic = sum(
            ((-1) ** d) * len(by_dim[d])
            for d in by_dim
        )

        betti = self._homology_betti(by_dim, max_dim)

        # Balance score: chi = 0 means balanced => score = 1
        balance_score = math.exp(-abs(euler_characteristic))

        # Human-readable homology group names
        homology_groups = []
        for n, b in enumerate(betti):
            if b == 0:
                homology_groups.append(f"H_{n} = 0")
            elif b == 1:
                homology_groups.append(f"H_{n} = Z")
            else:
                homology_groups.append(f"H_{n} = Z^{b}")

        return {
            "betti_numbers": betti,
            "euler_characteristic": euler_characteristic,
            "balance_score": balance_score,
            "homology_groups": homology_groups,
        }

    def verify(self) -> Dict:
        """Verify internal consistency of the model."""
        checks = []

        # Circle (triangle boundary): beta_0=1, beta_1=1, chi=0
        circle = {"simplices": [[0, 1], [1, 2], [0, 2], [0], [1], [2]]}
        r = self.compute(circle)
        checks.append(r["betti_numbers"][0] == 1)
        checks.append(r["betti_numbers"][1] == 1)
        checks.append(r["euler_characteristic"] == 0)

        # Single point: beta_0=1, chi=1
        r_pt = self.compute({"simplices": [[0]]})
        checks.append(r_pt["betti_numbers"][0] == 1)
        checks.append(r_pt["euler_characteristic"] == 1)

        # Filled triangle (disk): beta_0=1, beta_1=0, chi=1
        r_disk = self.compute({"simplices": [[0, 1, 2]]})
        checks.append(r_disk["betti_numbers"][0] == 1)
        checks.append(r_disk["euler_characteristic"] == 1)

        # balance_score in (0,1]
        checks.append(0.0 < r["balance_score"] <= 1.0)

        # homology_groups is a list of strings
        checks.append(isinstance(r["homology_groups"], list))
        checks.append(all(isinstance(g, str) for g in r["homology_groups"]))

        return {
            "valid": all(checks),
            "checks": [
                "circle_beta0_is_1",
                "circle_beta1_is_1",
                "circle_euler_is_0",
                "point_beta0_is_1",
                "point_euler_is_1",
                "disk_beta0_is_1",
                "disk_euler_is_1",
                "balance_score_in_0_1",
                "homology_groups_is_list",
                "homology_groups_are_strings",
            ],
            "passed": sum(checks),
            "total": len(checks),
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
