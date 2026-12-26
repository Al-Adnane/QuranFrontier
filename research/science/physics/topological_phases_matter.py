"""
Topological Phases of Matter and Topological Invariants
========================================================
Field: K-theory and homotopy classification of gapped quantum Hamiltonians.
Core object: Band Hamiltonian H(k) on Brillouin zone T^d where:
  k ∈ BZ = T^d (d-torus, d=1,2,3 for dimension)
  Energy bands: H(k)|u_n(k)⟩ = E_n(k)|u_n(k)⟩
  Gap condition: min_k (E_{n+1}(k) - E_n(k)) > 0

Topological invariants:
  Berry phase: γ = i ∮ dk ⟨u_n(k)|∂_k|u_n(k)⟩  [1D, ∈ {0,π} mod 2π]
  Chern number: C = (1/2π) ∫∫ Ω(k) dk_x dk_y  [2D, C ∈ Z]
    Ω(k) = ∂_kx A_ky - ∂_ky A_kx  (Berry curvature)
    A_k = i⟨u_n(k)|∂_k|u_n(k)⟩   (Berry connection)

  Z₂ index (Kane-Mele 2005): ν = (1/2π) [∮ dk A_k - ∫∫ dk Ω(k)] mod 2

Su-Schrieffer-Heeger (SSH) model (1979):
  H(k) = (t + t' cos k) σ_x + t' sin k σ_y  [1D topological insulator]
  Topological phase: t' > t → winding number w=1 → edge states
  Trivial phase: t' < t → winding number w=0 → no edge states

  Winding number: w = (1/2πi) ∮ d/dk [log det h(k)] dk  where h(k) = off-diagonal block

Bulk-boundary correspondence:
  C = number of chiral edge modes (Chern insulator)
  w = number of zero-energy edge states (SSH)
  ν mod 2 = presence of Kramers-degenerate edge states (Z₂ TI)

10-fold way (Altland-Zirnbauer classification):
  Class A (GUE): Z Chern number (quantum Hall)
  Class AI (GOE): Z Berry phase (spinless time-reversal)
  Class AIII: Z winding number (SSH)
  Class AII (GSE): Z₂ Kane-Mele (topological insulator)
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray
from scipy import linalg
from typing import Callable, Dict, List, Optional, Tuple
import warnings

# Pauli matrices
SIGMA_X = np.array([[0, 1], [1, 0]], dtype=complex)
SIGMA_Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
SIGMA_Z = np.array([[1, 0], [0, -1]], dtype=complex)
SIGMA_0 = np.eye(2, dtype=complex)


# ---------------------------------------------------------------------------
# Utility: extract occupied-band eigenvector(s)
# ---------------------------------------------------------------------------

def _occupied_states(
    H: NDArray[np.complex128],
    n_occ: int = 1,
) -> NDArray[np.complex128]:
    """
    Return the n_occ lowest-energy eigenvectors of H.

    Parameters
    ----------
    H : ndarray, shape (d, d)
        Hermitian Hamiltonian at one k-point.
    n_occ : int
        Number of occupied bands.

    Returns
    -------
    U : ndarray, shape (d, n_occ)
        Columns are occupied eigenvectors.
    """
    vals, vecs = np.linalg.eigh(H)
    # eigh returns eigenvalues in ascending order
    return vecs[:, :n_occ]


# ---------------------------------------------------------------------------
# SSH Model
# ---------------------------------------------------------------------------

class SSHModel:
    """
    Su-Schrieffer-Heeger (SSH) model of a 1D topological insulator.

    Bulk Hamiltonian in k-space:
      H(k) = (t + t' cos k) σ_x + t' sin k σ_y

    with t (intra-cell) and t' (inter-cell) hopping amplitudes.

    Phase diagram:
      |t'| > |t|  →  winding number w = 1  (topological)
      |t'| < |t|  →  winding number w = 0  (trivial)
      |t'| = |t|  →  gap closes at k = π   (phase boundary)

    Parameters
    ----------
    t : float
        Intra-cell hopping amplitude.
    t_prime : float
        Inter-cell hopping amplitude.
    N : int
        Number of unit cells in the finite open chain.
    """

    def __init__(self, t: float = 1.0, t_prime: float = 0.5, N: int = 50):
        self.t = t
        self.t_prime = t_prime
        self.N = N

    # ------------------------------------------------------------------
    def hamiltonian_bulk(self, k: float) -> NDArray[np.complex128]:
        """
        2×2 bulk Hamiltonian at wavevector k ∈ [-π, π].

        H(k) = d_x(k) σ_x + d_y(k) σ_y
          d_x(k) = t + t' cos k
          d_y(k) = t' sin k

        Parameters
        ----------
        k : float
            Crystal momentum (radians).

        Returns
        -------
        H_k : ndarray, shape (2, 2), dtype complex128
        """
        d_x = self.t + self.t_prime * np.cos(k)
        d_y = self.t_prime * np.sin(k)
        return d_x * SIGMA_X + d_y * SIGMA_Y

    # ------------------------------------------------------------------
    def band_structure(self, n_k: int = 200) -> Tuple[NDArray, NDArray]:
        """
        Compute bulk band structure E±(k).

        Returns
        -------
        k_vals : ndarray, shape (n_k,)
        energies : ndarray, shape (n_k, 2)
            Lower and upper band energies.
        """
        k_vals = np.linspace(-np.pi, np.pi, n_k, endpoint=False)
        energies = np.empty((n_k, 2))
        for i, k in enumerate(k_vals):
            H_k = self.hamiltonian_bulk(k)
            energies[i] = np.sort(np.linalg.eigvalsh(H_k))
        return k_vals, energies

    # ------------------------------------------------------------------
    def winding_number(self, n_k: int = 1000) -> int:
        """
        Compute the integer winding number of the SSH model.

        The SSH Hamiltonian has chiral symmetry and can be written as:
          H(k) = h(k) σ+ + h*(k) σ-
        with h(k) = d_x(k) + i d_y(k) = t + t' e^{-ik}

        The winding number counts the number of times h(k) winds around
        the origin as k sweeps over the BZ:
          w = (1/2π) ∮ d [arg h(k)] dk

        Computed numerically via the accumulated phase argument.

        Parameters
        ----------
        n_k : int
            Number of k-points for numerical integration.

        Returns
        -------
        w : int
            Winding number (0 or ±1 for SSH).
        """
        k_vals = np.linspace(0, 2 * np.pi, n_k, endpoint=False)
        # h(k) = t + t' e^{-ik}  (off-diagonal element d_x + i d_y)
        h_k = self.t + self.t_prime * np.exp(-1j * k_vals)

        # Compute total phase winding via discrete angle differences
        phases = np.angle(h_k)
        dphases = np.diff(np.unwrap(phases))
        # Close the loop
        total_winding = np.sum(dphases) / (2 * np.pi)
        return int(np.round(total_winding))

    # ------------------------------------------------------------------
    def berry_phase(self, n_k: int = 1000) -> float:
        """
        Compute the Zak (Berry) phase of the lower band.

        γ = i ∮ ⟨u(k)|∂_k|u(k)⟩ dk

        Numerically via the discrete product of overlaps:
          γ = -Im ln Π_i ⟨u(kᵢ)|u(kᵢ₊₁)⟩

        Returns
        -------
        gamma : float
            Berry phase in radians (0 or π for SSH).
        """
        k_vals = np.linspace(0, 2 * np.pi, n_k, endpoint=False)
        overlap_product = 1.0 + 0.0j
        u_prev = _occupied_states(self.hamiltonian_bulk(k_vals[0]), n_occ=1)
        u_first = u_prev.copy()
        for k in k_vals[1:]:
            u_curr = _occupied_states(self.hamiltonian_bulk(k), n_occ=1)
            # Fix gauge: maximize overlap with previous
            overlap = (u_prev.conj().T @ u_curr)[0, 0]
            overlap_product *= overlap
            u_prev = u_curr
        # Close the loop: overlap with first state
        overlap_product *= (u_prev.conj().T @ u_first)[0, 0]
        gamma = -np.imag(np.log(overlap_product))
        return float(gamma)

    # ------------------------------------------------------------------
    def spectrum_finite_chain(self) -> NDArray[np.float64]:
        """
        Eigenvalues of the SSH model on a finite open chain of N unit cells.

        The real-space Hamiltonian is a 2N × 2N tridiagonal block matrix:

          H = Σ_n [t (a†_n b_n + h.c.) + t' (a†_{n+1} b_n + h.c.)]

        where a, b are the two sublattice sites per unit cell.
        Open boundary conditions expose zero-energy edge states when w=1.

        Returns
        -------
        eigenvalues : ndarray, shape (2N,)
            Sorted eigenvalues. Zero-energy modes (|E| < 1e-10) signal edge states.
        """
        N = self.N
        dim = 2 * N
        H = np.zeros((dim, dim), dtype=complex)

        for n in range(N):
            # Intra-cell hopping: t (a†_n b_n + h.c.)
            a_n = 2 * n      # sublattice A, cell n
            b_n = 2 * n + 1  # sublattice B, cell n
            H[a_n, b_n] = self.t
            H[b_n, a_n] = self.t

            # Inter-cell hopping: t' (a†_{n+1} b_n + h.c.)  [n < N-1]
            if n < N - 1:
                a_n1 = 2 * (n + 1)
                H[a_n1, b_n] = self.t_prime
                H[b_n, a_n1] = self.t_prime

        return np.sort(np.linalg.eigvalsh(H).real)

    # ------------------------------------------------------------------
    def phase_diagram(
        self, n_t: int = 60, t_prime_range: Tuple[float, float] = (-2.0, 2.0)
    ) -> Tuple[NDArray, NDArray, NDArray]:
        """
        Compute winding number w(t, t') across parameter space.

        t is held fixed at self.t; t' varies over t_prime_range.

        Parameters
        ----------
        n_t : int
            Number of t' values.
        t_prime_range : tuple
            (t'_min, t'_max).

        Returns
        -------
        t_prime_vals : ndarray, shape (n_t,)
        winding_numbers : ndarray of int, shape (n_t,)
        gap : ndarray, shape (n_t,)
            Minimum band gap at each t'.
        """
        t_primes = np.linspace(t_prime_range[0], t_prime_range[1], n_t)
        windings = np.empty(n_t, dtype=int)
        gaps = np.empty(n_t)

        for i, tp in enumerate(t_primes):
            model_tmp = SSHModel(t=self.t, t_prime=tp, N=self.N)
            windings[i] = model_tmp.winding_number()
            # Gap = 2 |t - |t'|| (exact for SSH)
            gaps[i] = 2.0 * abs(abs(tp) - abs(self.t))

        return t_primes, windings, gaps


# ---------------------------------------------------------------------------
# 2D Chern Insulator (Qi-Wu-Zhang model)
# ---------------------------------------------------------------------------

class ChernInsulator2D:
    """
    2D Chern insulator — Qi-Wu-Zhang (QWZ) lattice model.

    H(kx, ky) = sin(kx) σ_x + sin(ky) σ_y + (m + cos(kx) + cos(ky)) σ_z

    Phase diagram vs mass parameter m:
      m < -2  →  C = 0  (trivial)
      -2 < m < 0  →  C = 1  (topological, one chiral edge mode)
       0 < m < 2  →  C = -1  (topological, one anti-chiral edge mode)
       m > 2  →  C = 0  (trivial)

    The gap closes at m = 0, ±2.

    Parameters
    ----------
    m : float
        Mass parameter (controls topological phase).
    """

    def __init__(self, m: float = -1.0):
        self.m = m

    # ------------------------------------------------------------------
    def hamiltonian(self, kx: float, ky: float) -> NDArray[np.complex128]:
        """
        2×2 QWZ Hamiltonian at (kx, ky).

        H(kx,ky) = sin(kx) σ_x + sin(ky) σ_y + (m + cos(kx) + cos(ky)) σ_z

        Parameters
        ----------
        kx, ky : float
            Crystal momenta (radians).

        Returns
        -------
        H : ndarray, shape (2, 2), dtype complex128
        """
        d_x = np.sin(kx)
        d_y = np.sin(ky)
        d_z = self.m + np.cos(kx) + np.cos(ky)
        return d_x * SIGMA_X + d_y * SIGMA_Y + d_z * SIGMA_Z

    # ------------------------------------------------------------------
    def band_gap(self, n_k: int = 50) -> float:
        """
        Minimum band gap over the Brillouin zone.

        Returns
        -------
        gap : float
            min_{kx,ky} (E_+(kx,ky) - E_-(kx,ky))
        """
        k_vals = np.linspace(-np.pi, np.pi, n_k, endpoint=False)
        min_gap = np.inf
        for kx in k_vals:
            for ky in k_vals:
                ev = np.linalg.eigvalsh(self.hamiltonian(kx, ky))
                gap = ev[1] - ev[0]
                if gap < min_gap:
                    min_gap = gap
        return float(min_gap)

    # ------------------------------------------------------------------
    def berry_curvature(
        self, kx: float, ky: float, dk: float = 1e-4
    ) -> float:
        """
        Berry curvature Ω(kx, ky) of the lower band via numerical differentiation.

        Ω(k) = ∂_kx A_ky - ∂_ky A_kx
             = -2 Im Σ_{n≠occ} ⟨u_occ|∂_kx H|u_n⟩⟨u_n|∂_ky H|u_occ⟩ / (E_n - E_occ)²

        We use the Fukui-Hatsugai-Suzuki lattice gauge-field method with
        infinitesimal plaquette:
          Ω ≈ (1/dk²) Im ln [U_x(k) U_y(k+dk_x) U_x(k+dk_y)† U_y(k)†]
        where U_μ(k) = ⟨u(k)|u(k+dk_μ)⟩.

        Parameters
        ----------
        kx, ky : float
        dk : float
            Finite-difference step.

        Returns
        -------
        Omega : float
            Berry curvature (in units 1/area in k-space).
        """
        def u(kx_, ky_):
            return _occupied_states(self.hamiltonian(kx_, ky_), n_occ=1)

        u00 = u(kx, ky)
        u10 = u(kx + dk, ky)
        u01 = u(kx, ky + dk)
        u11 = u(kx + dk, ky + dk)

        # Link variables (complex overlaps)
        U_x = (u00.conj().T @ u10)[0, 0]          # link in x at (kx,ky)
        U_y_x = (u10.conj().T @ u11)[0, 0]        # link in y at (kx+dk,ky)
        U_x_y_dag = (u11.conj().T @ u01)[0, 0]    # link in -x at (kx+dk,ky+dk)
        U_y_dag = (u01.conj().T @ u00)[0, 0]      # link in -y at (kx,ky+dk)

        # Plaquette product
        F = U_x * U_y_x * U_x_y_dag * U_y_dag
        Omega = np.imag(np.log(F + 1e-300)) / (dk**2)
        return float(Omega)

    # ------------------------------------------------------------------
    def chern_number(self, n_k: int = 50) -> int:
        """
        Compute the Chern number C by integrating Berry curvature over the BZ.

        C = (1/2π) ∫∫_{BZ} Ω(kx,ky) dkx dky

        Uses the Fukui-Hatsugai-Suzuki (2005) lattice method, which is
        numerically exact and avoids gauge ambiguities.

        Parameters
        ----------
        n_k : int
            Grid density per dimension (total n_k² plaquettes).

        Returns
        -------
        C : int
            Chern number (rounded integer).
        """
        k_vals = np.linspace(-np.pi, np.pi, n_k, endpoint=False)
        dk = k_vals[1] - k_vals[0]

        def u(kx, ky):
            return _occupied_states(self.hamiltonian(kx, ky), n_occ=1)

        # Precompute eigenvectors on grid
        U_grid = np.empty((n_k, n_k), dtype=object)
        for i, kx in enumerate(k_vals):
            for j, ky in enumerate(k_vals):
                U_grid[i, j] = u(kx, ky)

        total_F = 0.0j
        for i in range(n_k):
            for j in range(n_k):
                u00 = U_grid[i, j]
                u10 = U_grid[(i + 1) % n_k, j]
                u01 = U_grid[i, (j + 1) % n_k]
                u11 = U_grid[(i + 1) % n_k, (j + 1) % n_k]

                Ux = (u00.conj().T @ u10)[0, 0]
                Uy = (u10.conj().T @ u11)[0, 0]
                Ux_dag = (u11.conj().T @ u01)[0, 0]
                Uy_dag = (u01.conj().T @ u00)[0, 0]

                F_ij = Ux * Uy * Ux_dag * Uy_dag
                total_F += np.log(F_ij + 1e-300)

        chern = float(np.imag(total_F)) / (2 * np.pi)
        return int(np.round(chern))

    # ------------------------------------------------------------------
    def berry_curvature_map(
        self, n_k: int = 40
    ) -> Tuple[NDArray, NDArray, NDArray]:
        """
        Compute Berry curvature Ω(kx, ky) on a k-space grid.

        Parameters
        ----------
        n_k : int
            Grid density.

        Returns
        -------
        kx_grid : ndarray, shape (n_k, n_k)
        ky_grid : ndarray, shape (n_k, n_k)
        Omega    : ndarray, shape (n_k, n_k)
        """
        k_vals = np.linspace(-np.pi, np.pi, n_k, endpoint=False)
        dk = k_vals[1] - k_vals[0]
        KX, KY = np.meshgrid(k_vals, k_vals, indexing="ij")
        Omega = np.zeros((n_k, n_k))
        for i in range(n_k):
            for j in range(n_k):
                Omega[i, j] = self.berry_curvature(k_vals[i], k_vals[j], dk=dk * 0.1)
        return KX, KY, Omega

    # ------------------------------------------------------------------
    def edge_spectrum(self, N: int = 30, n_ky: int = 80) -> Tuple[NDArray, NDArray]:
        """
        Edge (ribbon) spectrum: eigenvalues E(ky) for a strip geometry.

        The system is periodic in y and finite (open BC) in x,
        with N unit cells in x.  Chiral edge states appear as
        in-gap modes crossing E=0 if C ≠ 0.

        Parameters
        ----------
        N : int
            Number of unit cells in x (strip width).
        n_ky : int
            Number of ky points.

        Returns
        -------
        ky_vals : ndarray, shape (n_ky,)
        eigenvalues : ndarray, shape (n_ky, 2N)
            All band eigenvalues for each ky.
        """
        ky_vals = np.linspace(-np.pi, np.pi, n_ky, endpoint=False)
        eigs = np.empty((n_ky, 2 * N))

        for i_ky, ky in enumerate(ky_vals):
            # Build 2N×2N strip Hamiltonian (tight-binding in x, Bloch in y)
            H_strip = np.zeros((2 * N, 2 * N), dtype=complex)
            for ix in range(N):
                # On-site block (kx=0 contribution from periodic y)
                # H(kx, ky) at the single x-site level uses a tight-binding
                # decomposition: H = Σ_{ix} h_0(ky) + Σ_{<ix,ix+1>} h_hop
                # For QWZ:
                #   h_0(ky) = sin(ky) σ_y + (m + cos(ky)) σ_z
                #   h_hop   = (1/2i) σ_x + (1/2) σ_z  (x-hopping)
                m_eff = self.m + np.cos(ky)
                h0 = np.sin(ky) * SIGMA_Y + m_eff * SIGMA_Z
                sl = slice(2 * ix, 2 * ix + 2)
                H_strip[sl, sl] += h0

                if ix < N - 1:
                    # Hopping in +x: (1/2) σ_z - (i/2) σ_x
                    h_hop = 0.5 * SIGMA_Z - 0.5j * SIGMA_X
                    sl_next = slice(2 * (ix + 1), 2 * (ix + 1) + 2)
                    H_strip[sl, sl_next] += h_hop
                    H_strip[sl_next, sl] += h_hop.conj().T

            eigs[i_ky] = np.sort(np.linalg.eigvalsh(H_strip).real)

        return ky_vals, eigs


# ---------------------------------------------------------------------------
# Topological Classifier
# ---------------------------------------------------------------------------

class TopologicalClassifier:
    """
    Classify 1D and 2D Hamiltonians by their topological invariants.

    Supports:
      - 1D: SSH winding number (Class AIII)
      - 2D: Chern number (Class A)
    """

    # ------------------------------------------------------------------
    @staticmethod
    def classify_1d(
        H_k_func: Callable[[float], NDArray[np.complex128]],
        n_k: int = 500,
        n_occ: int = 1,
    ) -> Dict[str, object]:
        """
        Classify a 1D Hamiltonian by its winding number.

        The winding number is computed via the discrete Berry phase product
        over the Brillouin zone k ∈ [0, 2π).

        Parameters
        ----------
        H_k_func : callable
            H_k_func(k) → 2×2 (or 2n×2n) Hamiltonian matrix.
        n_k : int
            Number of k-points.
        n_occ : int
            Number of occupied bands.

        Returns
        -------
        result : dict with keys
            'winding_number' – integer w
            'berry_phase'    – Zak phase in radians
            'gap'            – minimum band gap
        """
        k_vals = np.linspace(0, 2 * np.pi, n_k, endpoint=False)

        # Compute Berry phase via overlap product
        overlap_product = 1.0 + 0.0j
        u_prev = _occupied_states(H_k_func(k_vals[0]), n_occ)
        u_first = u_prev.copy()

        ev_all = []
        for k in k_vals:
            H_k = H_k_func(k)
            ev = np.linalg.eigvalsh(H_k)
            ev_all.append(np.sort(ev))
            u_curr = _occupied_states(H_k, n_occ)
            # Parallel transport (gauge-smooth connection)
            overlap = u_prev.conj().T @ u_curr
            # For multi-band case use det
            if n_occ == 1:
                overlap_product *= overlap[0, 0]
            else:
                overlap_product *= np.linalg.det(overlap)
            u_prev = u_curr

        # Close the loop
        if n_occ == 1:
            overlap_product *= (u_prev.conj().T @ u_first)[0, 0]
        else:
            overlap_product *= np.linalg.det(u_prev.conj().T @ u_first)

        berry_phase = -float(np.imag(np.log(overlap_product)))
        winding = int(np.round(berry_phase / np.pi))

        ev_arr = np.array(ev_all)
        dim = ev_arr.shape[1]
        gap = float(np.min(ev_arr[:, n_occ] - ev_arr[:, n_occ - 1])) if dim > n_occ else 0.0

        return {
            "winding_number": winding,
            "berry_phase": berry_phase,
            "gap": gap,
        }

    # ------------------------------------------------------------------
    @staticmethod
    def classify_2d(
        H_kxky_func: Callable[[float, float], NDArray[np.complex128]],
        n_k: int = 30,
        n_occ: int = 1,
    ) -> Dict[str, object]:
        """
        Classify a 2D Hamiltonian by its Chern number.

        Uses the Fukui-Hatsugai-Suzuki lattice method.

        Parameters
        ----------
        H_kxky_func : callable
            H_kxky_func(kx, ky) → Hamiltonian matrix.
        n_k : int
            Grid density per dimension.
        n_occ : int
            Number of occupied bands.

        Returns
        -------
        result : dict with keys
            'chern_number' – integer C
            'gap'          – minimum band gap
        """
        k_vals = np.linspace(-np.pi, np.pi, n_k, endpoint=False)

        def u(kx, ky):
            return _occupied_states(H_kxky_func(kx, ky), n_occ)

        # Precompute
        U_grid = [[u(kx, ky) for ky in k_vals] for kx in k_vals]

        total_F = 0.0j
        min_gap = np.inf
        for i in range(n_k):
            for j in range(n_k):
                u00 = U_grid[i][j]
                u10 = U_grid[(i + 1) % n_k][j]
                u01 = U_grid[i][(j + 1) % n_k]
                u11 = U_grid[(i + 1) % n_k][(j + 1) % n_k]

                def link(ua, ub):
                    ov = ua.conj().T @ ub
                    if n_occ == 1:
                        return ov[0, 0]
                    return np.linalg.det(ov)

                F_ij = link(u00, u10) * link(u10, u11) * link(u11, u01) * link(u01, u00)
                total_F += np.log(F_ij + 1e-300)

                # Track gap
                ev = np.sort(np.linalg.eigvalsh(H_kxky_func(k_vals[i], k_vals[j])))
                if len(ev) > n_occ:
                    g = ev[n_occ] - ev[n_occ - 1]
                    if g < min_gap:
                        min_gap = g

        chern = float(np.imag(total_F)) / (2 * np.pi)

        return {
            "chern_number": int(np.round(chern)),
            "chern_raw": float(chern),
            "gap": float(min_gap),
        }

    # ------------------------------------------------------------------
    @staticmethod
    def is_topological(invariant: int) -> bool:
        """
        Return True if the topological invariant signals a non-trivial phase.

        For winding numbers and Chern numbers: non-trivial iff |invariant| ≥ 1.

        Parameters
        ----------
        invariant : int
            Winding number or Chern number.
        """
        return abs(invariant) >= 1

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


# ---------------------------------------------------------------------------
# Altland-Zirnbauer 10-fold way classification table
# ---------------------------------------------------------------------------

AZ_TABLE: Dict[str, Dict] = {
    "Class A":    {"TRS": 0,  "PHS": 0,  "CS": 0, "d=1": "0", "d=2": "Z",   "example": "Integer QHE"},
    "Class AI":   {"TRS": +1, "PHS": 0,  "CS": 0, "d=1": "Z", "d=2": "0",   "example": "Spinless TRS"},
    "Class AII":  {"TRS": -1, "PHS": 0,  "CS": 0, "d=1": "0", "d=2": "Z2",  "example": "Z2 TI (Kane-Mele)"},
    "Class AIII": {"TRS": 0,  "PHS": 0,  "CS": 1, "d=1": "Z", "d=2": "0",   "example": "SSH model"},
    "Class D":    {"TRS": 0,  "PHS": +1, "CS": 0, "d=1": "Z2","d=2": "Z",   "example": "p-wave SC"},
    "Class BDI":  {"TRS": +1, "PHS": +1, "CS": 1, "d=1": "Z", "d=2": "0",   "example": "Polyacetylene"},
}


def print_az_table() -> None:
    """Print the Altland-Zirnbauer symmetry classification table."""
    print("\nAltland-Zirnbauer 10-fold Way (selected classes):")
    print(f"  {'Class':<12} {'TRS':>5} {'PHS':>5} {'CS':>5} {'d=1':>6} {'d=2':>6}  Example")
    print("  " + "-" * 65)
    for cls, info in AZ_TABLE.items():
        print(
            f"  {cls:<12} {info['TRS']:>5} {info['PHS']:>5} {info['CS']:>5} "
            f"{info['d=1']:>6} {info['d=2']:>6}  {info['example']}"
        )


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def run_demo() -> None:
    """
    Demonstrate topological phase calculations.

    1. SSH model in trivial and topological phases.
    2. Edge states and winding number.
    3. Chern insulator (QWZ) — Chern number and Berry curvature.
    4. Topological classification summary.
    """
    print("=" * 65)
    print("Topological Phases of Matter — Demo")
    print("=" * 65)

    # ------------------------------------------------------------------
    # 1. SSH model — trivial phase
    # ------------------------------------------------------------------
    print("\n[1] SSH Model — Trivial Phase (t=1.0, t'=0.5, |t'| < |t|)")
    ssh_trivial = SSHModel(t=1.0, t_prime=0.5, N=50)

    w_trivial = ssh_trivial.winding_number()
    bp_trivial = ssh_trivial.berry_phase()
    ev_trivial = ssh_trivial.spectrum_finite_chain()
    n_zero_trivial = np.sum(np.abs(ev_trivial) < 1e-8)

    print(f"    Winding number         : {w_trivial}")
    print(f"    Berry (Zak) phase      : {bp_trivial:.6f} rad  (0 = trivial)")
    print(f"    Zero-energy edge modes : {n_zero_trivial}  (expected: 0)")
    print(f"    Bulk gap (analytical)  : {2*abs(ssh_trivial.t - ssh_trivial.t_prime):.4f}")
    print(f"    5 smallest |eigenvalues|: {np.sort(np.abs(ev_trivial))[:5]}")

    # ------------------------------------------------------------------
    # 2. SSH model — topological phase
    # ------------------------------------------------------------------
    print("\n[2] SSH Model — Topological Phase (t=0.5, t'=1.0, |t'| > |t|)")
    ssh_topo = SSHModel(t=0.5, t_prime=1.0, N=50)

    w_topo = ssh_topo.winding_number()
    bp_topo = ssh_topo.berry_phase()
    ev_topo = ssh_topo.spectrum_finite_chain()
    n_zero_topo = np.sum(np.abs(ev_topo) < 1e-8)

    print(f"    Winding number         : {w_topo}")
    print(f"    Berry (Zak) phase      : {bp_topo:.6f} rad  (π ≈ 3.1416 = topological)")
    print(f"    Zero-energy edge modes : {n_zero_topo}  (expected: 2 — one per boundary)")
    print(f"    Bulk gap (analytical)  : {2*abs(ssh_topo.t - ssh_topo.t_prime):.4f}")
    print(f"    5 smallest |eigenvalues|: {np.sort(np.abs(ev_topo))[:5]}")

    # ------------------------------------------------------------------
    # 3. SSH phase diagram
    # ------------------------------------------------------------------
    print("\n[3] SSH Phase Diagram (winding number vs t')")
    t_primes, windings, gaps = ssh_topo.phase_diagram(n_t=20, t_prime_range=(-1.5, 1.5))
    print(f"    {'t_prime':>10}  {'winding':>10}  {'gap':>10}")
    for tp, w, g in zip(t_primes[::4], windings[::4], gaps[::4]):
        print(f"    {tp:>10.4f}  {w:>10}  {g:>10.4f}")

    # ------------------------------------------------------------------
    # 4. Chern insulator — topological (m=-1, C=1)
    # ------------------------------------------------------------------
    print("\n[4] QWZ Chern Insulator — Topological Phase (m=-1.0)")
    qi = ChernInsulator2D(m=-1.0)
    C_topo = qi.chern_number(n_k=30)
    print(f"    Chern number C = {C_topo}  (expected: 1)")
    print(f"    Band gap ≈ {qi.band_gap(n_k=20):.4f}")

    # Berry curvature at high-symmetry points
    print("    Berry curvature Ω at high-symmetry points:")
    for (kx, ky, label) in [(0, 0, "Γ"), (np.pi, 0, "X"), (np.pi, np.pi, "M")]:
        omega = qi.berry_curvature(kx, ky)
        print(f"      Ω({label}) = {omega:.4f}")

    # ------------------------------------------------------------------
    # 5. Chern insulator — trivial (m=-3, C=0)
    # ------------------------------------------------------------------
    print("\n[5] QWZ Chern Insulator — Trivial Phase (m=-3.0)")
    qi_triv = ChernInsulator2D(m=-3.0)
    C_triv = qi_triv.chern_number(n_k=30)
    print(f"    Chern number C = {C_triv}  (expected: 0)")

    # ------------------------------------------------------------------
    # 6. Edge spectrum of Chern insulator
    # ------------------------------------------------------------------
    print("\n[6] QWZ Edge Spectrum (strip N=20, m=-1.0)")
    qi_edge = ChernInsulator2D(m=-1.0)
    ky_vals, eig_strip = qi_edge.edge_spectrum(N=20, n_ky=40)
    # Count in-gap crossings (states with |E| < gap/2)
    gap_estimate = qi_edge.band_gap(n_k=20) / 2.0
    n_edge = np.sum(np.abs(eig_strip) < gap_estimate)
    print(f"    Strip gap threshold    : {gap_estimate:.4f}")
    print(f"    In-gap states detected : {n_edge}")
    print(f"    (Chiral edge modes expected: one per edge → {abs(C_topo)} chiral pair)")
    # Print a few eigenvalues near E=0 at ky=0
    ky_mid = np.argmin(np.abs(ky_vals))
    mid_eigs = np.sort(np.abs(eig_strip[ky_mid]))[:6]
    print(f"    6 smallest |E| at ky=0: {mid_eigs}")

    # ------------------------------------------------------------------
    # 7. TopologicalClassifier
    # ------------------------------------------------------------------
    print("\n[7] TopologicalClassifier")
    clf = TopologicalClassifier()

    result_trivial = clf.classify_1d(ssh_trivial.hamiltonian_bulk)
    result_topo    = clf.classify_1d(ssh_topo.hamiltonian_bulk)
    result_chern   = clf.classify_2d(qi.hamiltonian, n_k=25)
    result_triv2d  = clf.classify_2d(qi_triv.hamiltonian, n_k=25)

    print(f"    SSH trivial : w = {result_trivial['winding_number']:+d}, "
          f"gap = {result_trivial['gap']:.4f}, "
          f"topological = {clf.is_topological(result_trivial['winding_number'])}")
    print(f"    SSH topo    : w = {result_topo['winding_number']:+d}, "
          f"gap = {result_topo['gap']:.4f}, "
          f"topological = {clf.is_topological(result_topo['winding_number'])}")
    print(f"    QWZ C=1     : C = {result_chern['chern_number']:+d}, "
          f"gap = {result_chern['gap']:.4f}, "
          f"topological = {clf.is_topological(result_chern['chern_number'])}")
    print(f"    QWZ C=0     : C = {result_triv2d['chern_number']:+d}, "
          f"gap = {result_triv2d['gap']:.4f}, "
          f"topological = {clf.is_topological(result_triv2d['chern_number'])}")

    # ------------------------------------------------------------------
    # 8. AZ classification table
    # ------------------------------------------------------------------
    print_az_table()

    print("\nDemo complete.")


if __name__ == "__main__":
    run_demo()

