"""Low-dimensional spectral probes for Yang-Mills and Navier-Stokes (numpy/scipy).

Scope: computes eigenvalues of small lattice Hamiltonians and linearized
Navier-Stokes operators.  Does NOT construct continuum limits or prove
mass gaps / smoothness.  Results are finite-dimensional approximations only.
"""
from __future__ import annotations

from typing import Tuple

import numpy as np
from scipy import linalg as sla


def spectral_yang_mills_2d(n: int) -> Tuple[np.ndarray, np.ndarray]:
    """Return eigenvalues and eigenvectors of a small 2D Yang-Mills lattice
    Hamiltonian (pure gauge, zero coupling for simplicity).

    Parameters
    ----------
    n : int
        Lattice size (n x n sites).  Must be at least 2.

    Returns
    -------
    eigenvalues : np.ndarray
        Array of eigenvalues (real), sorted ascending.
    eigenvectors : np.ndarray
        Corresponding eigenvectors as columns.
    """
    if n < 2:
        raise ValueError("n must be at least 2")
    dim = n * n
    h = np.zeros((dim, dim), dtype=float)
    # nearest-neighbor coupling on an n x n periodic lattice
    for i in range(dim):
        x, y = i % n, i // n
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            j = ((x + dx) % n) + ((y + dy) % n) * n
            h[i, j] = -0.5
        h[i, i] += 2.0
    evals, evecs = np.linalg.eigh(h)
    return evals, evecs


def spectral_navier_stokes_linearized(n: int, viscosity: float = 1.0) -> np.ndarray:
    """Return eigenvalues of the linearized 1D Navier-Stokes operator
    on a periodic grid (Fourier-Galerkin truncation).

    Parameters
    ----------
    n : int
        Number of Fourier modes (grid size).  Must be at least 2.
    viscosity : float
        Kinematic viscosity (must be > 0).

    Returns
    -------
    eigenvalues : np.ndarray
        Array of eigenvalues (may be complex for convection-dominated cases).
    """
    if n < 2:
        raise ValueError("n must be at least 2")
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    # diagonal operator: lambda_k = -viscosity * k^2
    k = np.fft.fftfreq(2 * n, d=1.0 / (2 * n)) * 2 * np.pi
    eigenvalues = -viscosity * (k ** 2)
    return eigenvalues[:n]