"""Layer 1 — the base measure space over the repository.

Every number produced anywhere in QuranFrontier is a weight attached to some
subset of the repository's artefacts (files, verses, hadith, nodes, steps).
To make those numbers comparable they must share one base object.  That
object is a probability measure on the file set, defined purely from
inventory data (bytes, lines, hashes) that the repository already exposes in
``Exhaustive_Inventory.json`` and ``Semantic_Ledger.json``.

DEFINITION 1.1 (File set).  Let ``F`` be the set of files in the repository
and for ``f in F`` let ``b(f)`` be its size in bytes, ``l(f)`` its line
count, and ``h(f)`` its SHA-256 hash.

DEFINITION 1.2 (File measure).  ``mu(S) = sum_{f in S} b(f)`` for any subset
``S`` of ``F``.  ``(F, 2^F, mu)`` is a measure space with total mass
``B = mu(F)``.

DEFINITION 1.3 (Normalised measure).  ``P(f) = b(f) / B`` is a probability
measure on ``F``.  This is the reference against which per-domain
predictions are normalised.

LEMMA 1.1 (Pushforward).  If ``g: F -> X`` assigns each file a real feature,
then the pushforward measure ``g_* P`` on ``X`` has expectation
``E[g] = sum_f P(f) g(f)``.  This is the only aggregation rule used later.

The module is deliberately I/O-light: it can build the model from an
explicit ``files`` mapping (for tests) or read the shipped inventory files
when they are present.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, Optional


@dataclass(frozen=True)
class Layer:
    """A named stage of the pipeline; layers compose left-to-right.

    A layer is a pure map ``Dict -> Dict``.  The value of composing layers is
    that a request is always processed in the same, inspectable order.
    """

    name: str
    description: str


@dataclass
class FileMeasure:
    """Measure-space layer for a set of files.

    Attributes:
        bytes_by_file: ``f -> b(f)``; must be non-negative.
        total_bytes: ``B = sum b(f)``.
        count: ``|F|``.
    """

    bytes_by_file: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name, b in self.bytes_by_file.items():
            if b < 0:
                raise ValueError(f"file {name!r} has negative size {b}")

    @property
    def total_bytes(self) -> int:
        return int(sum(self.bytes_by_file.values()))

    @property
    def count(self) -> int:
        return len(self.bytes_by_file)

    def mu(self, subset: Iterable[str]) -> int:
        """Measure of a subset: ``sum_{f in subset} b(f)`` (missing -> 0)."""
        return int(sum(self.bytes_by_file.get(f, 0) for f in subset))

    def probability(self, name: str) -> float:
        """Normalised measure ``P(f) = b(f) / B`` in ``[0, 1]``."""
        total = self.total_bytes
        if total == 0:
            return 0.0
        return self.bytes_by_file.get(name, 0) / total

    def pushforward(self, feature) -> float:
        """Expectation ``E[g] = sum_f P(f) g(f)`` of a real feature."""
        total = self.total_bytes
        if total == 0:
            return 0.0
        return sum(self.probability(f) * float(feature(f, b))
                   for f, b in self.bytes_by_file.items())

    def verify(self) -> bool:
        """LEMMA 1.2: ``sum_f P(f) = 1`` when ``B > 0``, else trivially 0."""
        if self.total_bytes == 0:
            return all(self.probability(f) == 0.0
                       for f in self.bytes_by_file)
        return abs(sum(self.probability(f) for f in self.bytes_by_file) - 1.0) < 1e-9


class RepositoryModel:
    """Whole-repository base model: files grouped into layers and directories.

    This is the root of the unified model.  Construct it from an explicit
    ``files`` mapping (``path -> bytes``) for reproducibility, or from the
    shipped inventory JSON via :meth:`from_inventory`.
    """

    LAYERS = [
        Layer("corpus", "primary texts (Quran, hadith, comparative)"),
        Layer("core", "qf_core rules/practices/verification"),
        Layer("engines", "products/* audit and reasoning engines"),
        Layer("science", "166 domain models, each with compute()/verify()"),
        Layer("traditions", "comparative formal-logic networks"),
        Layer("reasoning", "nomos solvers and multi-agent debate"),
        Layer("app", "servers, CLIs, products, deployment"),
    ]

    def __init__(self, files: Optional[Dict[str, int]] = None,
                 root: Optional[str] = None) -> None:
        self.root = Path(root) if root else Path(__file__).resolve().parent.parent
        self.files: Dict[str, int] = dict(files or {})
        self.measure = FileMeasure(self.files)
        self.layers: Dict[str, int] = {layer.name: 0 for layer in self.LAYERS}
        self._classify()

    # ── construction ──────────────────────────────────────────────────────

    @classmethod
    def from_inventory(cls, root: Optional[str] = None) -> "RepositoryModel":
        """Build from ``Exhaustive_Inventory.json`` if present.

        Falls back to an empty model when the inventory is unavailable, so the
        unified model is never a hard dependency on generated data.
        """
        base = Path(root) if root else Path(__file__).resolve().parent.parent
        inventory = base / "reports" / "Exhaustive_Inventory.json"
        files: Dict[str, int] = {}
        if inventory.exists():
            import json
            try:
                data = json.loads(inventory.read_text(encoding="utf-8"))
                for entry in data.get("files", []):
                    path = entry.get("path")
                    size = entry.get("bytes")
                    if path is not None and size is not None:
                        files[str(path)] = int(size)
            except (ValueError, OSError):
                files = {}
        return cls(files, root=str(base))

    # ── classification ────────────────────────────────────────────────────

    def _classify(self) -> None:
        """Assign each file's bytes to a layer by its top-level directory."""
        rules = {
            "corpus": ("corpus", "quran", "hadith", "infra/consolidated_data"),
            "core": ("islamic/qf_core",),
            "engines": ("products",),
            "science": ("research/science",),
            "traditions": ("islamic/traditions",),
            "reasoning": ("nomos", "research/bulma_engine", "infra/integrity",
                          "infra/verification", "infra/embeddings", "infra/etl",
                          "infra/database", "research/uccl"),
        }
        for path, size in self.files.items():
            parts = path.replace("\\", "/").split("/")
            top = parts[0]
            top2 = "/".join(parts[:2])
            placed = False
            for layer, prefixes in rules.items():
                if top in prefixes or top2 in prefixes:
                    self.layers[layer] += size
                    placed = True
                    break
            if not placed:
                self.layers["app"] += size

    # ── querying ──────────────────────────────────────────────────────────

    def layer_measure(self, layer: str) -> int:
        """Bytes assigned to a named layer (0 if unknown)."""
        return int(self.layers.get(layer, 0))

    def layer_probability(self, layer: str) -> float:
        """Share of total bytes in a layer, in ``[0, 1]``."""
        total = self.measure.total_bytes
        if total == 0:
            return 0.0
        return self.layer_measure(layer) / total

    def counts(self) -> Dict[str, int]:
        """Inventory summary: ``n_files`` and ``total_bytes``."""
        return {"n_files": self.measure.count, "total_bytes": self.measure.total_bytes}

    def verify(self) -> bool:
        """LEMMA 1.3: layer measures partition ``B``."""
        if self.measure.total_bytes == 0:
            return True
        return abs(sum(self.layers.values()) - self.measure.total_bytes) < 1e-9