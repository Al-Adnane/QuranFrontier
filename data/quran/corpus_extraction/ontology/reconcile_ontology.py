"""
Ontology Reconciliation Script
Reconciles concept counts across 3 systems:
  - embeddings/concept_embeddings.json: 113 concepts (theological/semantic)
  - knowledge-graph/verse_concept_mappings_enhanced.json: 400 concepts (canonical KG count)
  - corpus_extraction/ontology/domain_mappings.json: 1,002 concepts (domain statistics)

Canonical source of truth: verse_to_concepts.json (400 KG concepts, using scientific IDs)
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Set


class OntologyReconciler:
    """Reconciles concept ontologies across multiple source systems."""

    REQUIRED_CONCEPT_FIELDS = ("concept_id", "name", "domain", "tier")

    def __init__(self, worktree_root: str, main_repo_path: Optional[str] = None):
        self.root = Path(worktree_root)

        # Resolve source paths relative to worktree root, with fallback to main repo
        # Default: derive repo root from this file's location (parents[3] = repo root)
        if main_repo_path is not None:
            self._main_repo = Path(main_repo_path)
        else:
            self._main_repo = Path(__file__).resolve().parents[3]

        # Primary paths (in worktree)
        self.path_domain_mappings = (
            self.root
            / "data/quran/corpus_extraction/ontology/domain_mappings.json"
        )
        self.path_scientific_concepts = (
            self.root
            / "data/quran/corpus_extraction/ontology/scientific_concepts.json"
        )
        self.path_verse_to_concepts = (
            self.root
            / "data/quran/corpus_extraction/ontology/verse_to_concepts.json"
        )

        # Embeddings/KG live in main repo (not copied to worktree)
        self.path_embeddings = (
            self._main_repo / "quran/embeddings/concept_embeddings.json"
        )
        self.path_kg_mappings = (
            self._main_repo
            / "quran/knowledge-graph/verse_concept_mappings_enhanced.json"
        )

        self.output_path = (
            self.root
            / "data/quran/corpus_extraction/ontology/master_ontology.json"
        )

        self._sources: Dict[str, Any] = {}

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def load_all_sources(self) -> Dict[str, Any]:
        """Load embeddings, KG mappings, domain mappings, and scientific concepts."""
        sources: Dict[str, Any] = {}

        # 1. Embeddings (113 semantic/theological concepts)
        try:
            raw = json.loads(self.path_embeddings.read_text())
            sources["embeddings"] = raw
        except json.JSONDecodeError:
            print(f"[WARN] Invalid JSON in {self.path_embeddings}", file=sys.stderr)
            sources["embeddings"] = {"data": {}}
        except (FileNotFoundError, OSError) as exc:
            print(f"[WARN] Could not load embeddings: {exc}", file=sys.stderr)
            sources["embeddings"] = {"data": {}}
        except Exception:
            raise

        # 2. KG verse-concept mappings (canonical 400-concept count)
        try:
            raw = json.loads(self.path_kg_mappings.read_text())
            sources["kg_mappings"] = raw
        except json.JSONDecodeError:
            print(f"[WARN] Invalid JSON in {self.path_kg_mappings}", file=sys.stderr)
            sources["kg_mappings"] = {"metadata": {}, "mappings": []}
        except (FileNotFoundError, OSError) as exc:
            print(f"[WARN] Could not load KG mappings: {exc}", file=sys.stderr)
            sources["kg_mappings"] = {"metadata": {}, "mappings": []}
        except Exception:
            raise

        # 3. Domain mappings statistics (1,002 concept stats across 5 domains)
        try:
            raw = json.loads(self.path_domain_mappings.read_text())
            sources["domain_mappings"] = raw
        except json.JSONDecodeError:
            print(f"[WARN] Invalid JSON in {self.path_domain_mappings}", file=sys.stderr)
            sources["domain_mappings"] = {"domains": {}}
        except (FileNotFoundError, OSError) as exc:
            print(f"[WARN] Could not load domain mappings: {exc}", file=sys.stderr)
            sources["domain_mappings"] = {"domains": {}}
        except Exception:
            raise

        # 4. Scientific concepts (per-concept detail, 416 entries)
        try:
            raw = json.loads(self.path_scientific_concepts.read_text())
            sources["scientific_concepts"] = raw
        except json.JSONDecodeError:
            print(f"[WARN] Invalid JSON in {self.path_scientific_concepts}", file=sys.stderr)
            sources["scientific_concepts"] = {"concepts": []}
        except (FileNotFoundError, OSError) as exc:
            print(
                f"[WARN] Could not load scientific concepts: {exc}", file=sys.stderr
            )
            sources["scientific_concepts"] = {"concepts": []}
        except Exception:
            raise

        # 5. Verse-to-concepts mapping (maps 400 canonical KG concepts to verses)
        try:
            raw = json.loads(self.path_verse_to_concepts.read_text())
            sources["verse_to_concepts"] = raw
        except json.JSONDecodeError:
            print(f"[WARN] Invalid JSON in {self.path_verse_to_concepts}", file=sys.stderr)
            sources["verse_to_concepts"] = {"verse_concept_mappings": []}
        except (FileNotFoundError, OSError) as exc:
            print(
                f"[WARN] Could not load verse_to_concepts: {exc}", file=sys.stderr
            )
            sources["verse_to_concepts"] = {"verse_concept_mappings": []}
        except Exception:
            raise

        self._sources = sources
        return sources

    # ------------------------------------------------------------------
    # ID extraction
    # ------------------------------------------------------------------

    def extract_concept_ids(self, source: str, data: Any) -> Set[str]:
        """
        Extract a set of concept IDs from each source's format.

        source names:
          "embeddings"           -> data["data"] keys (human-readable names)
          "kg_mappings"          -> concept_ids list inside each mapping entry
          "domain_mappings"      -> synthetic IDs derived from domain stats
          "scientific_concepts"  -> data["concepts"][*]["id"]
          "verse_to_concepts"    -> data["verse_concept_mappings"][*]["concepts"][*]["concept_id"]
        """
        ids: Set[str] = set()

        if source == "embeddings":
            # data["data"] is a dict keyed by concept name
            embed_data = data.get("data", {}) if isinstance(data, dict) else {}
            for name in embed_data:
                ids.add(f"embed_{name.replace(' ', '_').lower()}")

        elif source == "kg_mappings":
            # Concept IDs are synthetic (concept_0 .. concept_N) stored in
            # each mapping's "concept_ids" list.
            mappings = data.get("mappings", []) if isinstance(data, dict) else []
            for m in mappings:
                for cid in m.get("concept_ids", []):
                    ids.add(str(cid))

        elif source == "domain_mappings":
            # No per-concept IDs — derive synthetic domain-level IDs
            domains = data.get("domains", {}) if isinstance(data, dict) else {}
            for domain_name, domain_data in domains.items():
                count = domain_data.get("concept_count", 0) if isinstance(domain_data, dict) else 0
                for i in range(1, count + 1):
                    ids.add(f"{domain_name}_{i:03d}")

        elif source == "scientific_concepts":
            concepts = data.get("concepts", []) if isinstance(data, dict) else []
            for c in concepts:
                if isinstance(c, dict) and "id" in c:
                    ids.add(c["id"])

        elif source == "verse_to_concepts":
            mappings = (
                data.get("verse_concept_mappings", []) if isinstance(data, dict) else []
            )
            for m in mappings:
                for c in m.get("concepts", []):
                    if isinstance(c, dict) and "concept_id" in c:
                        ids.add(c["concept_id"])

        else:
            raise ValueError(f"Unknown source: {source!r}")

        return ids

    # ------------------------------------------------------------------
    # Master ontology builder
    # ------------------------------------------------------------------

    def build_master(self, sources: Optional[Dict[str, Any]] = None) -> Dict:
        """
        Build master_ontology.json.

        Canonical set = scientific concept IDs (from scientific_concepts.json),
        which align 1:1 with the verse_to_concepts.json ID space and represent
        the 400-concept KG canonical count stated in metadata.

        Concepts in domain_mappings (1,002) but not in canonical set are marked
        tier=3, status="candidate".

        Embedding concepts (113 human-readable names) are cross-referenced via
        name matching and flagged with has_embedding=True.
        """
        if sources is None:
            sources = self._sources
        if not sources:
            sources = self.load_all_sources()

        sci_data = sources.get("scientific_concepts", {})
        sci_concepts: list = sci_data.get("concepts", [])

        embed_data = sources.get("embeddings", {})
        embed_raw: Dict[str, Any] = embed_data.get("data", {})
        # normalise embed names for matching
        embed_names_normalised: Set[str] = {
            k.lower().replace(" ", "_") for k in embed_raw
        }

        kg_data = sources.get("kg_mappings", {})
        kg_ids: Set[str] = self.extract_concept_ids("kg_mappings", kg_data)

        domain_data = sources.get("domain_mappings", {})
        domain_ids: Set[str] = self.extract_concept_ids("domain_mappings", domain_data)

        vtc_data = sources.get("verse_to_concepts", {})
        vtc_ids: Set[str] = self.extract_concept_ids("verse_to_concepts", vtc_data)

        # Build concept lookup from scientific_concepts
        sci_lookup: Dict[str, Dict] = {c["id"]: c for c in sci_concepts if "id" in c}

        master_concepts: Dict[str, Dict] = {}

        # ---- Pass 1: Add all scientific concepts (canonical KG set) ----
        # Build O(1) name→id lookup for use in Pass 2
        sci_name_to_id: Dict[str, str] = {}
        for cid, sc in sci_lookup.items():
            name = sc.get("name", cid)
            name_norm = name.lower().replace(" ", "_")
            has_embedding = name_norm in embed_names_normalised
            has_kg = cid in vtc_ids
            has_domain = cid in domain_ids

            # All scientific concepts come from the KG source file
            concept_sources = ["kg"]
            if has_embedding:
                concept_sources.append("embeddings")
            if has_domain:
                concept_sources.append("domain_mappings")

            entry: Dict = {
                "concept_id": cid,
                "name": name,
                "domain": sc.get("domain", "unknown"),
                "tier": sc.get("tier", 1),
                "status": "canonical",
                "has_embedding": has_embedding,
                "has_kg_mapping": has_kg,
                "has_domain_mapping": has_domain,
                "sources": concept_sources,
                "quranic_references": sc.get("quranic_references", []),
                "description": sc.get("definition", ""),
            }
            master_concepts[cid] = entry
            sci_name_to_id[name_norm] = cid

        # ---- Pass 2: Add embedding-only concepts not yet in master ----
        for embed_name, _vec in embed_raw.items():
            name_norm = embed_name.lower().replace(" ", "_")
            embed_cid = f"embed_{name_norm}"

            # O(1) lookup: check if already covered via name match in scientific concepts
            matched_sci_id = sci_name_to_id.get(name_norm)
            if matched_sci_id is not None:
                # Mark the scientific concept as having an embedding
                c = master_concepts[matched_sci_id]
                c["has_embedding"] = True
                if "embeddings" not in c["sources"]:
                    c["sources"].append("embeddings")
                continue

            # Truly embedding-only concept
            master_concepts[embed_cid] = {
                "concept_id": embed_cid,
                "name": embed_name,
                "domain": "theology",
                "tier": 2,
                "status": "embedding_only",
                "has_embedding": True,
                "has_kg_mapping": False,
                "has_domain_mapping": False,
                "sources": ["embeddings"],
                "quranic_references": [],
                "description": f"Concept with AraBERT embedding but no scientific domain mapping.",
            }

        # ---- Pass 3: Add domain_mappings candidate concepts not in master ----
        # domain_ids are synthetic (domain_001 style). Only add if pattern
        # doesn't match an existing scientific_concept.
        sci_domain_ids = set(sci_lookup.keys())
        candidate_ids = domain_ids - sci_domain_ids - vtc_ids
        for cid in candidate_ids:
            # Parse domain from ID pattern (e.g., "physics_042")
            parts = cid.rsplit("_", 1)
            domain = parts[0] if len(parts) == 2 else "unknown"
            master_concepts[cid] = {
                "concept_id": cid,
                "name": cid.replace("_", " "),
                "domain": domain,
                "tier": 3,
                "status": "candidate",
                "has_embedding": False,
                "has_kg_mapping": False,
                "has_domain_mapping": True,
                "sources": ["domain_mappings"],
                "quranic_references": [],
                "description": "Candidate concept from domain statistics; not yet mapped to KG.",
            }

        return {
            "version": "2.0",
            "total_concepts": len(master_concepts),
            "canonical_count": len(sci_lookup),
            "generated_at": _now_iso(),
            "concepts": master_concepts,
        }

    # ------------------------------------------------------------------
    # Discrepancy report
    # ------------------------------------------------------------------

    def generate_report(self, master: Optional[Dict] = None) -> Dict:
        """Generate discrepancy report comparing all three systems."""
        if master is None:
            master = self.build_master()

        sources = self._sources
        if not sources:
            sources = self.load_all_sources()

        sci_data = sources.get("scientific_concepts", {})
        sci_ids: Set[str] = {
            c["id"] for c in sci_data.get("concepts", []) if "id" in c
        }

        embed_data = sources.get("embeddings", {})
        embed_raw = embed_data.get("data", {})
        embed_ids: Set[str] = {f"embed_{k.lower().replace(' ', '_')}" for k in embed_raw}

        domain_data = sources.get("domain_mappings", {})
        domain_ids: Set[str] = self.extract_concept_ids("domain_mappings", domain_data)

        vtc_data = sources.get("verse_to_concepts", {})
        vtc_ids: Set[str] = self.extract_concept_ids("verse_to_concepts", vtc_data)

        # Map embedding names to scientific IDs for comparison
        # (embedding names are human-readable; sci concepts use domain_NNN IDs)
        embed_covered_by_sci: Set[str] = set()
        embed_uncovered: Set[str] = set()
        sci_name_map = {
            c["name"].lower().replace(" ", "_"): c["id"]
            for c in sci_data.get("concepts", [])
            if "id" in c and "name" in c
        }
        for embed_name in embed_raw:
            norm = embed_name.lower().replace(" ", "_")
            if norm in sci_name_map:
                embed_covered_by_sci.add(sci_name_map[norm])
            else:
                embed_uncovered.add(f"embed_{norm}")

        # Three canonical sets for comparison, each using the same ID namespace
        # (sci IDs for embeddings-covered concepts, embed_ prefix for uncovered):
        #   A = sci IDs matched by embedding names + uncovered embed_ IDs
        #   B = sci IDs (canonical KG 400)
        #   C = domain_ids (1,002 synthetic, share namespace with sci IDs)
        #
        # To avoid ID namespace collision, only IDs in embed_covered_by_sci
        # (which are genuine sci IDs) can appear in all-three or ab intersections.
        # embed_uncovered uses the embed_ prefix which never collides with sci/domain IDs.

        a_set = embed_covered_by_sci | embed_uncovered
        b_set = sci_ids
        c_set = domain_ids

        # in_all_three: must be a genuine sci ID present in all three source systems
        # (i.e. covered by an embedding, present in sci_ids, and present in domain_ids)
        in_all_three = sorted(embed_covered_by_sci & b_set & c_set)
        in_ab_only = sorted((embed_covered_by_sci & b_set) - c_set)
        in_ac_only = sorted((embed_covered_by_sci & c_set) - b_set)
        in_bc_only = sorted((b_set & c_set) - a_set)
        embedded_only = sorted(a_set - b_set - c_set)
        kg_only = sorted(b_set - a_set - c_set)
        domain_only = sorted(c_set - a_set - b_set)

        report = {
            "source_counts": {
                "embeddings": len(embed_raw),
                "kg_canonical": len(sci_ids),
                "domain_mappings": len(domain_ids),
                "verse_to_concepts_mapped": len(vtc_ids),
            },
            "in_all_three": in_all_three,
            "in_two_of_three": {
                "embeddings_and_kg_only": in_ab_only,
                "embeddings_and_domain_only": in_ac_only,
                "kg_and_domain_only": in_bc_only,
            },
            "embedded_only": embedded_only,
            "kg_only": kg_only,
            "domain_only": domain_only,
            "summary": {
                "in_all_three_count": len(in_all_three),
                "in_two_of_three_count": len(in_ab_only) + len(in_ac_only) + len(in_bc_only),
                "unique_to_one_source_count": len(embedded_only) + len(kg_only) + len(domain_only),
                "embedded_only_count": len(embedded_only),
                "kg_only_count": len(kg_only),
                "domain_only_count": len(domain_only),
            },
        }
        return report

    # ------------------------------------------------------------------
    # Main pipeline
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Full reconciliation pipeline: load, build master, generate report, save."""
        print("Loading all sources...")
        sources = self.load_all_sources()

        # Report source counts
        embed_count = len(sources.get("embeddings", {}).get("data", {}))
        sci_count = len(sources.get("scientific_concepts", {}).get("concepts", []))
        domain_stats = sources.get("domain_mappings", {}).get("global_statistics", {})
        domain_total = domain_stats.get("total_concepts", 0)
        vtc_meta = sources.get("verse_to_concepts", {}).get("metadata", {})
        vtc_total = vtc_meta.get("total_concepts", 0)

        print(f"  Embeddings: {embed_count} concepts")
        print(f"  Scientific concepts (KG canonical): {sci_count} concepts")
        print(f"  Domain mappings total (stats): {domain_total} concepts")
        print(f"  Verse-to-concepts canonical count: {vtc_total} concepts")

        print("\nBuilding master ontology...")
        master = self.build_master(sources)
        print(f"  Master total concepts: {master['total_concepts']}")

        print("\nGenerating discrepancy report...")
        report = self.generate_report(master)
        master["discrepancy_report"] = report

        # Print summary
        s = report["summary"]
        print("\nDiscrepancy Summary:")
        print(f"  In all three sources:    {s['in_all_three_count']}")
        print(f"  In two of three:         {s['in_two_of_three_count']}")
        print(f"  Unique to one source:    {s['unique_to_one_source_count']}")
        print(f"    Embedding-only:        {s['embedded_only_count']}")
        print(f"    KG-only:               {s['kg_only_count']}")
        print(f"    Domain-only:           {s['domain_only_count']}")

        # Write output
        print(f"\nWriting master ontology to {self.output_path} ...")
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(json.dumps(master, indent=2, ensure_ascii=False))
        print("Done.")


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _now_iso() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


# ------------------------------------------------------------------
# CLI entry point
# ------------------------------------------------------------------

if __name__ == "__main__":
    import os

    worktree = os.environ.get(
        "QURAN_WORKTREE",
        str(Path(__file__).resolve().parents[3]) + '/.claude/worktrees/magical-faraday',
    )
    reconciler = OntologyReconciler(worktree)
    reconciler.run()
