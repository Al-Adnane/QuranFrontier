#!/usr/bin/env python3
"""
Sector Integrations
====================
Cross-domain application index for QuranFrontier science modules.

Maps Islamic science modules (QSM-XXX) to real-world application sectors.
Acts as a registry and router for interdisciplinary research and deployment.

Each sector maps to a list of module IDs and their primary application contexts.
"""

from typing import Any, Dict, List, Optional


SECTOR_MAP = {
    "biology": ["fitra_topological_learning", "teen_salsal_morphogenetic"],
    "physics": ["tawhid_unity_field", "noor_prophetic_light_sheaf", "kursi_throne_geometry"],
    "economics": ["rizq_stochastic_distribution", "zakat_hydrodynamics", "miras_inheritance_mechanism"],
    "social": ["ummah_network_resilience", "shura_consultation_vertex", "adl_justice_equilibrium"],
    "information": ["lawh_mahfuz_preserved_memory", "wahi_revelation_information_channel"],
    "migration": ["hijrah_migration_floer", "hijrah_migration_path_optimization"],
    "eschatology": ["qiyamah_resurrection_topology", "barzakh_quantum_decoherence", "ajl_resurrection_information"],
    "ritual": ["topological_qft_hajj", "floer_ibadah", "algebraic_topology_salah"],
    "purification": ["tazkiyah_information_purification", "taharah_purity_cohomology"],
    "patience": ["sabr_temporal_discounting", "sabr_patience_causal_fermion"],
    "cosmology": ["dahr_time_causal_diamond", "kawn_cosmic_becoming_process"],
    "ethics": ["mizan_balance_homology", "adl_justice_equilibrium", "qisas_retribution_optimal"],
}


class SectorIntegrations:
    """
    Registry and cross-domain router for QuranFrontier Islamic science modules.

    Enables:
    - Discovery of modules by application sector
    - Cross-sector overlap analysis
    - Module coverage statistics
    - Integration pathway recommendations
    """

    model_id = "QSM-INT-001"
    islamic_source = (
        "Quran 2:269 (yu'ti al-hikmata man yasha' — He grants wisdom to whom He wills); "
        "Quran 96:1-5 (iqra' bi-ism rabbika alladhi khalaqa — the first revelation commands reading); "
        "Hadith: 'utlubu al-'ilm min al-mahd ila al-lahd' (seek knowledge from cradle to grave)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Sector Integrations"
        self.framework = "Cross-domain module registry, interdisciplinary mapping"
        self.sector_map: Dict[str, List[str]] = dict(SECTOR_MAP)

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bipartite graph G = (Sectors, Modules, E) — sector-module membership",
            "Adjacency matrix A[s][m] = 1 if module m belongs to sector s",
            "Module coverage vector c ∈ {0,1}^n for n modules",
            "Sector intersection: S_i ∩ S_j = modules in both sectors",
            "Coverage ratio: ρ_s = |modules_active_in_s| / |modules_total_in_s|",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Coverage ratio: ρ_s = |active ∩ sector_s| / max(|sector_s|, 1)",
            "Integration density: D = |E| / (|Sectors| × |Modules|)",
            "Sector overlap: O(s_i, s_j) = |S_i ∩ S_j| / |S_i ∪ S_j|",
            "Module centrality: c_m = Σ_s A[s][m] / |Sectors|",
            "Wisdom index: W = Σ_m c_m · log₂(c_m + 1) (cross-sector influence)",
        ]

    def get_modules_for_sector(self, sector: str) -> List[str]:
        """Return list of module names for a given sector."""
        return self.sector_map.get(sector, [])

    def get_sectors_for_module(self, module_name: str) -> List[str]:
        """Return list of sectors that include the given module."""
        return [
            sector
            for sector, modules in self.sector_map.items()
            if module_name in modules
        ]

    def get_all_sectors(self) -> List[str]:
        return list(self.sector_map.keys())

    def get_all_modules(self) -> List[str]:
        """Return deduplicated list of all modules across all sectors."""
        seen = set()
        result = []
        for modules in self.sector_map.values():
            for m in modules:
                if m not in seen:
                    seen.add(m)
                    result.append(m)
        return result

    def sector_overlap(self, sector_a: str, sector_b: str) -> float:
        """
        Jaccard overlap between two sectors.
        O(A, B) = |A ∩ B| / |A ∪ B|
        """
        a = set(self.sector_map.get(sector_a, []))
        b = set(self.sector_map.get(sector_b, []))
        union = a | b
        if not union:
            return 0.0
        return round(len(a & b) / len(union), 4)

    def module_centrality(self, module_name: str) -> float:
        """
        Module centrality = fraction of sectors that include this module.
        c_m = |{s : module ∈ sector_s}| / |Sectors|
        """
        n_sectors = len(self.sector_map)
        if n_sectors == 0:
            return 0.0
        count = sum(
            1 for modules in self.sector_map.values() if module_name in modules
        )
        return round(count / n_sectors, 4)

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute sector integration statistics.

        Parameters
        ----------
        inputs : dict
            query_sector : str (optional) — sector to query
            query_module : str (optional) — module to query
            active_modules : list of str (optional) — currently active modules

        Returns
        -------
        dict with integration statistics and query results
        """
        query_sector = inputs.get("query_sector", "")
        query_module = inputs.get("query_module", "")
        active_modules = inputs.get("active_modules", [])

        all_modules = self.get_all_modules()
        all_sectors = self.get_all_sectors()

        # Coverage ratio per sector
        coverage = {}
        for sector in all_sectors:
            sector_mods = set(self.sector_map[sector])
            if active_modules:
                active_in_sector = sector_mods & set(active_modules)
                coverage[sector] = round(len(active_in_sector) / max(len(sector_mods), 1), 4)
            else:
                coverage[sector] = 1.0  # all modules assumed active if not specified

        # Integration density
        total_edges = sum(len(v) for v in self.sector_map.values())
        density = round(
            total_edges / max(len(all_sectors) * max(len(all_modules), 1), 1), 6
        )

        result = {
            "n_sectors": len(all_sectors),
            "n_modules": len(all_modules),
            "integration_density": density,
            "sector_coverage": coverage,
        }

        if query_sector:
            result["sector_modules"] = self.get_modules_for_sector(query_sector)

        if query_module:
            result["module_sectors"] = self.get_sectors_for_module(query_module)
            result["module_centrality"] = self.module_centrality(query_module)

        return result

    def verify(self) -> Dict:
        """Verify registry consistency."""
        checks = []

        # Check 1: sector map is non-empty
        checks.append({
            "check": "sector_map_nonempty",
            "passed": len(self.sector_map) > 0,
        })

        # Check 2: compute returns dict
        result = self.compute({})
        checks.append({
            "check": "compute_returns_dict",
            "passed": isinstance(result, dict),
        })

        # Check 3: all sectors have at least one module
        checks.append({
            "check": "all_sectors_have_modules",
            "passed": all(len(v) > 0 for v in self.sector_map.values()),
        })

        # Check 4: query_sector works
        r = self.compute({"query_sector": "economics"})
        checks.append({
            "check": "query_sector_returns_list",
            "passed": isinstance(r.get("sector_modules"), list),
        })

        # Check 5: query_module works
        r2 = self.compute({"query_module": "zakat_hydrodynamics"})
        checks.append({
            "check": "query_module_returns_list",
            "passed": isinstance(r2.get("module_sectors"), list),
        })

        # Check 6: integration density > 0
        checks.append({
            "check": "integration_density_positive",
            "passed": result["integration_density"] > 0,
        })

        all_passed = all(c["passed"] for c in checks)
        return {"valid": all_passed, "checks": checks}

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
