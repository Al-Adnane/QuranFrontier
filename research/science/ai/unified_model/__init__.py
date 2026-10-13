"""unified_model — one mathematical model for the whole QuranFrontier repo.

The repository grew as many independent subsystems (fiqh, verification,
auditing engines, 166 ``research/science/`` models, comparative-tradition logics,
nomos solvers, hadith maths).  Each carries its own mathematics.  This
package defines a single formal object — a **layered operator algebra over a
weighted measure space** — into which every subsystem's mathematics is
embedded as a typed *primitive* and a typed *domain operator*.

Six layers, outermost first:

1. :mod:`unified_model.core` — the base triple ``(F, mu, P)``: the file set
   as a measure space, giving every later quantity a single normalisation.
2. :mod:`unified_model.primitives` — the recurring mathematical primitives
   (products of weights, exact rationals, fault tolerance, inequality,
   entropy, graph invariants, synchrony, homology).  Every primitive is a
   pure function ``input -> output`` with a ``verify()`` proof of its laws.
3. :mod:`unified_model.domains` — each subsystem mapped to the primitives it
   is an instance of, i.e. the operator algebra.
4. :mod:`unified_model.model` — :class:`UnifiedMathModel`, which evaluates a
   request across all applicable domains and fuses the results into one
   scalar with an audit trail.

All mathematics here is implementation-neutral and, where a claim is not
proven, it is labelled.  This mirrors the epistemic discipline of the rest of
the repository (see ``README.md`` and ``research/science/__init__.py``).
"""

from __future__ import annotations

from research.science.ai.unified_model.core import (
    FileMeasure,
    RepositoryModel,
    Layer,
)
from research.science.ai.unified_model.primitives import (
    PRIMITIVE_REGISTRY,
    Primitive,
    confidence_product,
    dependable_fraction,
    exact_share,
    gini,
    shannon_entropy,
    cosine_similarity,
    euler_characteristic,
    kuramoto_order_parameter,
    weighted_chain_hash,
)
from research.science.ai.unified_model.domains import (
    DOMAIN_REGISTRY,
    Domain,
    DomainResult,
)
from research.science.ai.unified_model.model import (
    UnifiedMathModel,
    UnifiedResult,
)

__all__ = [
    # core
    "FileMeasure",
    "RepositoryModel",
    "Layer",
    # primitives
    "Primitive",
    "PRIMITIVE_REGISTRY",
    "confidence_product",
    "dependable_fraction",
    "exact_share",
    "gini",
    "shannon_entropy",
    "cosine_similarity",
    "euler_characteristic",
    "kuramoto_order_parameter",
    "weighted_chain_hash",
    # domains
    "Domain",
    "DomainResult",
    "DOMAIN_REGISTRY",
    # model
    "UnifiedMathModel",
    "UnifiedResult",
]

__version__ = "1.0.0"