"""Family adapters — one per classical text family.

Each adapter knows how to turn a *source row* (as read from a digitised
edition) into one or more :class:`~data.quran.corpus_extraction.classical.schema.FamilyRecord`
objects, and how to check that family-specific invariants hold.

The adapters do not read Arabic and they do not judge. They move rows from a
source file into the citation-grade schema, attaching the row's own
citation as they go. Anything that would require interpreting the text —
deciding which face is right, deciding whether an abrogation really occurred —
belongs to the source, not to this code.
"""

from .base import FamilyAdapter, AdapterError
from .naskh import NaskhAdapter
from .wujuh import WujuhAdapter
from .amthal import AmthalAdapter
from .qisas import QisasAdapter
from .fawasil import FawasilAdapter

#: Registry of family name -> adapter class.
ADAPTERS = {
    "naskh": NaskhAdapter,
    "wujuh": WujuhAdapter,
    "amthal": AmthalAdapter,
    "qisas": QisasAdapter,
    "fawasil": FawasilAdapter,
}

__all__ = [
    "ADAPTERS",
    "AdapterError",
    "FamilyAdapter",
    "NaskhAdapter",
    "WujuhAdapter",
    "AmthalAdapter",
    "QisasAdapter",
    "FawasilAdapter",
]
