#!/usr/bin/env python3
"""Link science modules to Quranic verses.

Builds a mapping: module_name -> List[verse_key]
Based on the modules' own islamic_source attributes and known Quranic references.

Usage:
    from research.science.corpus.quran_linker import QURAN_LINKS, get_verses_for_module

    verses = get_verses_for_module("quantum_isnad_verification")
    # Returns: ["49:6", "17:36"]

    all_links = get_all_linked_modules()
    modules = get_modules_for_verse("2:30")
"""

from typing import Any, Dict, List, Optional

# ──────────────────────────────────────────────────────────────────────────────
# Known Quran verse links for science modules
# Format: module_name -> [verse_key, ...]
# Verse keys use "surah:ayah" format.
# ──────────────────────────────────────────────────────────────────────────────

QURAN_LINKS: Dict[str, List[str]] = {
    # ── Newly implemented modules ─────────────────────────────────────────────
    "quantum_isnad_verification": ["49:6", "17:36", "4:94"],
    "khalifa_stewardship_prismatic": ["2:30", "6:165", "35:39", "7:74"],
    "mizan_balance_homology": ["55:7", "55:8", "55:9", "57:25", "21:47"],
    "ulu_al_albab_algebraic": ["2:269", "3:7", "13:19", "38:43", "39:9"],
    "sufic_renormalization_group": ["91:7", "91:9", "91:10", "89:27", "75:2"],
    "tawhid_unity_field": ["112:1", "112:2", "112:3", "112:4", "2:163"],
    "ilm_yaqqin_knowledge_hierarchy": ["102:5", "102:7", "56:95", "69:51"],
    "qadar_causal_inference": ["54:49", "13:11", "57:22", "35:2"],
    "rizq_stochastic_distribution": ["17:30", "51:22", "6:151", "59:7", "2:3"],
    "tawakkul_trust_random": ["3:159", "65:3", "9:51", "58:10"],
    "tazkiyah_gradient_flow": ["91:9", "91:10", "87:14", "2:151", "35:18"],
    "sakinah_peace_equilibrium": ["48:4", "48:18", "48:26", "13:28", "89:27"],
    "ummah_network_resilience": ["3:103", "49:10", "8:46", "61:4"],
    "wasatiyyah_moderation_extended": ["2:143", "25:67", "17:110", "7:31"],
    "mithaq_covenant_contract": ["5:1", "16:91", "7:172", "3:77", "17:34"],
    "hijrah_migration_dynamics": ["4:97", "4:100", "2:218", "8:72", "16:41"],
    "hikmah_wisdom_extraction": ["2:269", "31:12", "31:13", "17:39"],
    "falah_success_tensor_network": ["2:5", "23:1", "23:9", "87:14", "91:9"],
    "naskh_abrogation_homotopy": ["2:106", "16:101", "13:39", "17:86"],
    "nimah_gratitude_amplification": ["14:7", "16:18", "2:152", "31:12", "34:13"],

    # ── Other modules ─────────────────────────────────────────────────────────
    "game_theory_shura": ["42:38", "3:159", "2:233"],
    "causal_inference_sunnah": ["49:6", "4:83", "4:59"],
    "cellular_automata_tafsir": ["2:164", "3:190", "7:185", "45:13"],
    "information_geometry_iman": ["2:3", "2:4", "2:5", "49:14", "49:15"],
    "entropy_tafsir_compression": ["41:3", "39:28", "54:17", "44:58"],
    "crystallographic_hadith": ["49:6", "17:36"],
    "phylosemantic_linguistics": ["55:1", "55:2", "55:3", "55:4"],
    "maqasid_optimal_transport": ["2:179", "4:29", "5:32", "5:45"],
    "cohomological_hermeneutics": ["3:7", "2:1", "56:77", "56:79"],
    "tropical_jurisprudence": ["2:185", "4:28", "22:78"],
    "stochastic_tawbah": ["39:53", "25:70", "4:17", "4:18"],
    "stochastic_jurisprudence": ["2:286", "65:7", "4:28"],
    "random_matrix_hadith": ["49:6", "17:36"],
    "scriptural_phase_transition": ["41:3", "2:2", "17:9"],
    "cymatic_tajwid_mechanics": ["73:4", "25:32", "17:106"],
    "geometric_langlands_fiqh": ["5:48", "45:18", "42:13"],
    "mirror_symmetry_shariah": ["5:48", "22:67"],
    "fractal_arabesque_dimension": ["27:88", "7:54", "3:190"],
    "floer_ibadah": ["51:56", "2:45", "2:153"],
    "fana_annihilation_category": ["28:88", "55:26", "55:27"],
    "persistent_homology_mystical": ["6:75", "53:11", "81:23"],
    "sacred_information_geometry": ["96:1", "2:31", "96:4", "96:5"],
    "ijma_renormalization_group": ["4:115", "3:103"],
    "knot_theory_isnad": ["49:6", "17:36"],
    "asma_ul_husna_attribution": ["7:180", "17:110", "59:22", "59:23", "59:24"],
    "zakat_hydrodynamics": ["9:60", "2:177", "2:43", "59:7"],
    "algebraic_topology_salah": ["2:238", "4:103", "11:114", "20:14"],
    "bayesian_fiqh_network": ["4:59", "2:286", "5:48"],
    "ergodic_recitation": ["73:4", "25:32", "17:106", "54:17"],
    "topological_qft_hajj": ["3:97", "22:27", "2:196", "22:28"],
    "quantum_walk_tafsir": ["3:7", "41:3", "17:9"],
    "spectral_graph_quran": ["41:3", "2:2", "17:9", "7:52"],
    "conformal_quran_theory": ["15:9", "56:77", "56:78"],
    "nonequilibrium_dawah": ["16:125", "3:104", "41:33"],
    "symplectic_jurisprudence": ["4:59", "5:48", "42:13"],
    "normative_topology": ["4:59", "5:44", "45:18"],
    "geometric_waqf": ["2:261", "2:195", "57:18"],
    "padic_quran": ["41:3", "12:2", "20:113", "43:3"],
    "qibla_directional_alignment": ["2:144", "2:149", "2:150"],
    "miras_inheritance_mechanism": ["4:11", "4:12", "4:176"],
    "turing_arabesque": ["27:88", "3:190"],
    "barzakh_quantum_decoherence": ["23:100", "36:9"],
    "qiyamah_resurrection_topology": ["36:51", "39:68", "75:1"],
    "laylat_qadr_temporal_compression": ["97:1", "97:3", "44:3"],
    "qasas_narrative_complexity": ["12:3", "11:120", "18:13"],
    "dhikr_remembrance_crystalline": ["13:28", "33:41", "33:42"],
    "ihsan_excellence_fracton": ["2:195", "16:90", "55:60"],
    "sirat_bridge_percolation": ["19:71", "37:23", "36:66"],
    "spectral_tradition_theory": ["49:6", "17:36", "4:94"],
    "wahy_revelation_channel": ["42:51", "53:4", "96:1"],
    "wahy_revelation_liquid": ["42:51", "16:2", "40:15"],
    "qalb_heart_dynamical": ["2:10", "7:179", "22:46", "13:28"],
    "fitra_topological_learning": ["30:30", "7:172", "91:7"],
    "taghyir_change_stochastic": ["13:11", "8:53"],
    "sabr_patience_causal_fermion": ["2:155", "2:177", "39:10"],
    "hasad_envy_quantum_causal": ["113:5", "4:54"],
    "salam_peace_homotopical": ["6:127", "10:25", "36:58"],
    "fitnah_trial_phase": ["2:155", "8:28", "29:2"],
    "tafakkur_contemplation_parametric": ["3:191", "7:185", "10:101"],
    "tafakkur_reflective_computation": ["3:191", "45:13", "7:185"],
    "dahr_time_causal_diamond": ["76:1", "45:24", "23:112"],
    "shura_consultation_vertex": ["42:38", "3:159"],
    "sidrat_al_muntaha_boundary": ["53:14", "53:16"],
    "jinn_hidden_sector_physics": ["51:56", "55:33", "72:1"],
    "ajl_resurrection_information": ["3:145", "7:34", "63:11"],
    "kun_be_creation_ambient": ["2:117", "36:82", "16:40"],
    "nur_divine_light_langlands": ["24:35", "33:46"],
    "mubin_clarity_ambient": ["12:1", "26:2", "36:69"],
    "qarin_companion_higher_gauge": ["50:23", "43:36", "41:25"],
    "taharah_purity_cohomology": ["2:222", "4:43", "5:6", "74:4"],
    "tayyibat_purity_operad": ["2:172", "5:5", "7:157"],
    "ayat_semiotic_topology": ["2:164", "3:190", "45:3", "7:185"],
    "afiyah_wellness_sheaf": ["26:80", "16:69", "10:57"],
    "furqan_discrimination_learning": ["2:53", "8:29", "25:1"],
    "araf_boundary_stratified": ["7:46", "7:48"],
    "Ruh_spirit_integration": ["17:85", "32:9", "38:72", "15:29"],
    "khilafa_stewardship_dynamics": ["2:30", "6:165", "38:26"],
    "mithaq_covenant_motivic": ["7:172", "5:1", "16:91"],
    "mizan_balance_nonabelian": ["55:7", "55:8", "55:9", "57:25"],
    "kawn_cosmic_becoming_process": ["36:82", "2:117", "6:73"],
    "lawh_mahfuz_preserved_memory": ["85:22", "56:77", "56:78", "56:79"],
    "sabr_temporal_discounting": ["2:155", "39:10", "3:200"],
    "qisas_retribution_optimal": ["2:179", "5:45", "17:33"],
    "ulu_al_albab_synthetic": ["2:269", "3:7", "13:19"],
    "umm_al_kitab_archetype": ["3:7", "13:39", "43:4"],
    "wahi_revelation_information_channel": ["42:51", "53:4", "96:1"],
    "jamaah_consensus_sheaf": ["4:115", "3:103"],
    "ihsan_optimization": ["2:195", "16:90", "55:60"],
    "toposophic_ontology": ["7:172", "2:30", "51:56"],
    "noor_prophetic_light_sheaf": ["24:35", "33:46", "5:15"],
    "free_energy_revelation": ["42:51", "96:1", "20:114"],
    "falah_success_tensor_network": ["2:5", "23:1", "23:9", "87:14"],
    "hisn_fortification_synthetic": ["2:286", "13:11", "8:62"],
    "ijaz_incompressibility": ["10:38", "2:23", "17:88", "11:13"],
    "sabr_patience_causal_fermion": ["2:155", "39:10"],
}


def get_verses_for_module(module_name: str) -> List[str]:
    """Return list of verse keys linked to this module.

    Args:
        module_name: Name of the science module (directory name).

    Returns:
        List of verse keys like ["2:30", "6:165"], or empty list if unknown.
    """
    return QURAN_LINKS.get(module_name, [])


def get_modules_for_verse(verse_key: str) -> List[str]:
    """Return all modules linked to a specific verse.

    Args:
        verse_key: Verse reference like "2:30" or "55:7".

    Returns:
        List of module names linked to that verse.
    """
    return sorted(
        module for module, verses in QURAN_LINKS.items()
        if verse_key in verses
    )


def get_all_linked_modules() -> Dict[str, List[str]]:
    """Return the full QURAN_LINKS mapping (module -> verses)."""
    return QURAN_LINKS.copy()


def get_coverage_stats() -> Dict[str, int]:
    """Return statistics about verse coverage."""
    all_verses: set = set()
    for verses in QURAN_LINKS.values():
        all_verses.update(verses)
    surahs = {v.split(":")[0] for v in all_verses}
    return {
        "total_modules_linked": len(QURAN_LINKS),
        "total_unique_verses": len(all_verses),
        "total_surahs_covered": len(surahs),
        "avg_verses_per_module": round(
            sum(len(v) for v in QURAN_LINKS.values()) / max(1, len(QURAN_LINKS)), 2
        ),
    }


def get_verse_arabic(surah: int, ayah: int) -> Optional[str]:
    """Return Arabic text for a verse from the corpus.

    Args:
        surah: Surah number (1-114).
        ayah: Ayah number.

    Returns:
        Arabic text string, or None if not found.
    """
    from research.science.corpus.corpus_bridge import get_corpus

    return get_corpus().get_verse_arabic(surah, ayah)


def get_verse_english(surah: int, ayah: int) -> Optional[str]:
    """Return English translation for a verse from the corpus.

    Args:
        surah: Surah number (1-114).
        ayah: Ayah number.

    Returns:
        English translation string, or None if not found.
    """
    from research.science.corpus.corpus_bridge import get_corpus

    return get_corpus().get_verse_english(surah, ayah)


def get_verses_for_module(module_name: str) -> List[Dict[str, Any]]:
    """Return verse data (with text) linked to this module.

    Each entry includes the verse key, Arabic text, and English
    translation from the corpus.

    Args:
        module_name: Name of the science module (directory name).

    Returns:
        List of dicts with keys: verse_key, text_ar, text_en.
        Returns empty list if the module is unknown.
    """
    from research.science.corpus.corpus_bridge import get_corpus

    bridge = get_corpus()
    verse_keys = QURAN_LINKS.get(module_name, [])
    results = []
    for vk in verse_keys:
        parts = vk.split(":")
        if len(parts) != 2:
            continue
        try:
            surah, ayah = int(parts[0]), int(parts[1])
        except ValueError:
            continue
        verse = bridge.get_verse(surah, ayah)
        results.append({
            "verse_key": vk,
            "text_ar": verse.get("text_ar") if verse else None,
            "text_en": verse.get("text_en") if verse else None,
        })
    return results


def get_verses_for_module_keys(module_name: str) -> List[str]:
    """Return list of verse keys linked to this module (legacy name).

    Args:
        module_name: Name of the science module (directory name).

    Returns:
        List of verse keys like ["2:30", "6:165"], or empty list if unknown.
    """
    return QURAN_LINKS.get(module_name, [])


if __name__ == "__main__":
    print("QURAN LINKER — Module-Verse Mapping")
    print("=" * 50)
    stats = get_coverage_stats()
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print()
    print("quantum_isnad_verification ->", get_verses_for_module("quantum_isnad_verification"))
    print("khalifa_stewardship_prismatic ->", get_verses_for_module("khalifa_stewardship_prismatic"))
    print("modules for 2:30 ->", get_modules_for_verse("2:30"))
