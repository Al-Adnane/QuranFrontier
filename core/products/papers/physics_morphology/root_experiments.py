"""Physics Morphology Paper: Root Module Experiments.

Paper: Physics-Informed Morphological Models of Quranic Root Semantics
Target venue: Physical Review Letters / Nature Communications (interdisciplinary)

This script runs experiments across the root_* physics modules in
/Users/mac/Desktop/QuranFrontier/science/root_*/

Each module encodes a Quranic trilateral root as a physics/math framework
with a compute({}) method that returns numeric outputs.  This experiment:

  1. load_all_root_modules()    — dynamically import all 40 root_* modules.
  2. run_all_experiments()      — run compute({}) on each with default inputs.
  3. compare_to_physical_data() — compare 3 modules against known physics values:
       root_ma_water   -> Clausius-Clapeyron P_sat at 300 K  (ref: 3536 Pa)
       root_nhr_river  -> Manning's Q for default channel     (ref: 17.48 m^3/s)
       root_sma_heavens-> Friedmann H(z=0)                   (ref: 67.4 km/s/Mpc)
  4. print_latex_table(results) — print LaTeX longtable of all modules.

Usage:
    python root_experiments.py
"""

import sys
import os
import importlib
import importlib.util
import math
import traceback
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------

_HERE = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))
_SCIENCE_DIR = os.path.join(_PROJECT_ROOT, "science")

if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)
if _SCIENCE_DIR not in sys.path:
    sys.path.insert(0, _SCIENCE_DIR)

# ---------------------------------------------------------------------------
# Module registry: (module_dir_name, python_filename, class_name)
# Covers all confirmed root_* modules with a compute() method.
# ---------------------------------------------------------------------------

_MODULE_REGISTRY: List[Tuple[str, str, str]] = [
    ("root_ab_father",           "root_ab_father.py",           "RootAbFather"),
    ("root_abd_eternity",        "root_abd_eternity.py",        "RootAbdEternity"),
    ("root_abd_slavery",         "root_abd_slavery.py",         "RootAbdSlavery"),
    ("root_adhb_punishment",     "root_adhb_punishment.py",     "RootAdhbPunishment"),
    ("root_ajl_term",            "root_ajl_term.py",            "RootAjlTerm"),
    ("root_akl_eating",          "root_akl_eating.py",          "RootAklEating"),
    ("root_aml_action",          "root_aml_action.py",          "RootAmlAction"),
    ("root_amn_security",        "root_amn_security.py",        "RootAmnSecurity"),
    ("root_bad_after",           "root_bad_after.py",           "RootBadAfter"),
    ("root_bd_distance",         "root_bd_distance.py",         "RootBdDistance"),
    ("root_bhr_ocean",           "root_bhr_ocean.py",           "RootBhrOcean"),
    ("root_bsr_insight",         "root_bsr_insight.py",         "RootBsrInsight"),
    ("root_btn_hidden",          "root_btn_hidden.py",          "RootBtnHidden"),
    ("root_dhll_humiliation",    "root_dhll_humiliation.py",    "RootDhllHumiliation"),
    ("root_dhr_time",            "root_dhr_time.py",            "RootDhrTime"),
    ("root_dl_justice",          "root_dl_justice.py",          "RootDlJustice"),
    ("root_drab_striking",       "root_drab_striking.py",       "RootDrabStriking"),
    ("root_dry_awareness",       "root_dry_awareness.py",       "RootDryAwareness"),
    ("root_fkr_reflection",      "root_fkr_reflection.py",      "RootFkrReflection"),
    ("root_fqh_understanding",   "root_fqh_understanding.py",   "RootFqhUnderstanding"),
    ("root_fsd_corruption",      "root_fsd_corruption.py",      "RootFsdCorruption"),
    ("root_fwq_above",           "root_fwq_above.py",           "RootFwqAbove"),
    ("root_ghfr_forgiveness",    "root_ghfr_forgiveness.py",    "RootGhfrForgiveness"),
    ("root_hdy_guidance",        "root_hdy_guidance.py",        "RootHdyGuidance"),
    ("root_hfz_preservation",    "root_hfz_preservation.py",    "RootHfzPreservation"),
    ("root_hjb_veil",            "root_hjb_veil.py",            "RootHjbVeil"),
    ("root_hkm_judgment",        "root_hkm_judgment.py",        "RootHkmJudgment"),
    ("root_hll_permitted",       "root_hll_permitted.py",       "RootHllPermitted"),
    ("root_hrm_forbidden",       "root_hrm_forbidden.py",       "RootHrmForbidden"),
    ("root_hsn_beauty",          "root_hsn_beauty.py",          "RootHsnBeauty"),
    ("root_hzm_defeat",          "root_hzm_defeat.py",          "RootHzmDefeat"),
    ("root_ibn_son",             "root_ibn_son.py",             "RootIbnSon"),
    ("root_ilm_knowledge",       "root_ilm_knowledge.py",       "IlmKnowledge"),
    ("root_izzz_might",          "root_izzz_might.py",          "RootIzzzMight"),
    ("root_jl_making",           "root_jl_making.py",           "RootJlMaking"),
    ("root_jnd_army",            "root_jnd_army.py",            "RootJndArmy"),
    ("root_kbr_greatness",       "root_kbr_greatness.py",       "RootKbrGreatness"),
    ("root_khlq_creation",       "root_khlq_creation.py",       "RootKhlqCreation"),
    ("root_khwn_betrayal",       "root_khwn_betrayal.py",       "RootKhwnBetrayal"),
    ("root_khy_brother",         "root_khy_brother.py",         "RootKhyBrother"),
    ("root_khzn_treasury",       "root_khzn_treasury.py",       "RootKhznTreasury"),
    ("root_ksb_earning",         "root_ksb_earning.py",         "RootKsbEarning"),
    ("root_lyl_night",           "root_lyl_night.py",           "RootLylNight"),
    ("root_ma_water",            "root_ma_water.py",            "RootMaWater"),
    ("root_mar_woman",           "root_mar_woman.py",           "RootMarWoman"),
    ("root_mjls_assembly",       "root_mjls_assembly.py",       "RootMjlsAssembly"),
    ("root_mlk_kingship",        "root_mlk_kingship.py",        "RootMlkKingship"),
    ("root_mshy_walking",        "root_mshy_walking.py",        "RootMshyWalking"),
    ("root_nhr_river",           "root_nhr_river.py",           "RootNhrRiver"),
    ("root_njm_star",            "root_njm_star.py",            "RootNjmStar"),
    ("root_nzl_revelation",      "root_nzl_revelation.py",      "RootNzlRevelation"),
    ("root_nzr_vision",          "root_nzr_vision.py",          "RootNzrVision"),
    ("root_qbl_before",          "root_qbl_before.py",          "RootQblBefore"),
    ("root_qd_sitting",          "root_qd_sitting.py",          "RootQdSitting"),
    ("root_qdr_decree",          "root_qdr_decree.py",          "RootQdrDecree"),
    ("root_qrb_nearness",        "root_qrb_nearness.py",        "RootQrbNearness"),
    ("root_qst_proportionality", "root_qst_proportionality.py", "RootQstProportionality"),
    ("root_qtal_fighting",       "root_qtal_fighting.py",       "RootQtalFighting"),
    ("root_qwl_speech",          "root_qwl_speech.py",          "RootQwlSpeech"),
    ("root_qwm_nation",          "root_qwm_nation.py",          "RootQwmNation"),
    ("root_rd_earth",            "root_rd_earth.py",            "RootRdEarth"),
    ("root_rf_knowing",          "root_rf_knowing.py",          "RootRfKnowing"),
    ("root_ryh_wind",            "root_ryh_wind.py",            "RootRyhWind"),
    ("root_rzq_provision",       "root_rzq_provision.py",       "RootRzqProvision"),
    ("root_saa_hour",            "root_saa_hour.py",            "RootSaaHour"),
    ("root_sghr_littleness",     "root_sghr_littleness.py",     "RootSghrLittleness"),
    ("root_shaab_people",        "root_shaab_people.py",        "RootShaabPeople"),
    ("root_shjr_tree",           "root_shjr_tree.py",           "RootShjrTree"),
    ("root_shrb_drinking",       "root_shrb_drinking.py",       "RootShrbDrinking"),
    ("root_slh_reconciliation",  "root_slh_reconciliation.py",  "RootSlhReconciliation"),
    ("root_sm_hearing_cog",      "root_sm_hearing_cog.py",      "RootSmHearingCog"),
    ("root_sma_hearing",         "root_sma_hearing.py",         "RootSmaHearing"),
    ("root_sma_heavens",         "root_sma_heavens.py",         "RootSmaHeavens"),
    ("root_swa_evil",            "root_swa_evil.py",            "RootSwaEvil"),
    ("root_thmr_fruit",          "root_thmr_fruit.py",          "RootThmrFruit"),
    ("root_tht_below",           "root_tht_below.py",           "RootThtBelow"),
    ("root_ukht_sister",         "root_ukht_sister.py",         "RootUkhtSister"),
    ("root_um_mother",           "root_um_mother.py",           "RootUmMother"),
    ("root_ywm_day",             "root_ywm_day.py",             "RootYwmDay"),
    ("root_zhr_manifest",        "root_zhr_manifest.py",        "RootZhrManifest"),
]


def _import_class_from_file(module_dir_name: str, py_file: str, class_name: str) -> Any:
    """Import a class from an absolute file path without polluting sys.modules."""
    full_path = os.path.join(_SCIENCE_DIR, module_dir_name, py_file)
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"Module file not found: {full_path}")

    spec = importlib.util.spec_from_file_location(
        f"_root_module_{module_dir_name}", full_path
    )
    mod = importlib.util.module_from_spec(spec)

    # Temporarily add the module's own dir to sys.path for relative imports
    mod_dir = os.path.join(_SCIENCE_DIR, module_dir_name)
    if mod_dir not in sys.path:
        sys.path.insert(0, mod_dir)

    spec.loader.exec_module(mod)
    # Try requested class name first; fall back to any class with compute()
    if hasattr(mod, class_name):
        return getattr(mod, class_name)
    for attr in dir(mod):
        if attr.startswith("_"):
            continue
        obj = getattr(mod, attr)
        if isinstance(obj, type) and callable(getattr(obj, "compute", None)):
            return obj
    raise AttributeError(f"No class with compute() found in {full_path}")


# ---------------------------------------------------------------------------
# 1. load_all_root_modules
# ---------------------------------------------------------------------------

def load_all_root_modules() -> Dict[str, Any]:
    """Dynamically import all root_* modules from science/root_*/.

    Combines the curated _MODULE_REGISTRY with auto-discovery of any additional
    root_* directories not yet registered.

    Returns:
        dict mapping module_name -> instantiated class object.
        Modules that fail to import are skipped with a stderr warning.
    """
    instances: Dict[str, Any] = {}

    registered_dirs = {entry[0] for entry in _MODULE_REGISTRY}

    # Auto-discover extra root_* dirs not in registry
    extra_entries: List[Tuple[str, str, str]] = []
    if os.path.isdir(_SCIENCE_DIR):
        for entry_name in sorted(os.listdir(_SCIENCE_DIR)):
            if not entry_name.startswith("root_"):
                continue
            if entry_name in registered_dirs:
                continue
            mod_dir = os.path.join(_SCIENCE_DIR, entry_name)
            if not os.path.isdir(mod_dir):
                continue
            py_candidates = [
                f for f in os.listdir(mod_dir)
                if f.endswith(".py") and not f.startswith("test") and f != "__init__.py"
            ]
            if not py_candidates:
                continue
            py_file = py_candidates[0]
            # Guess class name: TitleCase of filename stem
            cls_name = "".join(
                w.capitalize() for w in py_file.replace(".py", "").split("_")
            )
            extra_entries.append((entry_name, py_file, cls_name))

    all_entries = list(_MODULE_REGISTRY) + extra_entries

    for module_name, py_file, class_name in all_entries:
        try:
            cls = _import_class_from_file(module_name, py_file, class_name)
            instance = cls()
            instances[module_name] = instance
        except FileNotFoundError:
            pass  # directory or file simply not present — skip silently
        except (ImportError, ModuleNotFoundError) as exc:
            print(f"  [SKIP] {module_name}: ImportError — {exc}", file=sys.stderr)
        except AttributeError as exc:
            print(f"  [SKIP] {module_name}: AttributeError — {exc}", file=sys.stderr)
        except Exception as exc:
            print(
                f"  [SKIP] {module_name}: {type(exc).__name__} — {exc}",
                file=sys.stderr,
            )

    return instances


# ---------------------------------------------------------------------------
# 2. run_all_experiments
# ---------------------------------------------------------------------------

def run_all_experiments(
    instances: Optional[Dict[str, Any]] = None,
) -> Dict[str, Dict[str, Any]]:
    """Run compute({}) on every loaded root module with default inputs.

    Args:
        instances: Dict from load_all_root_modules(). Loaded fresh if None.

    Returns:
        Dict mapping module_name -> {
            "computation_valid": bool,
            "num_outputs":       int,
            "numeric_outputs":   dict[str, float],
            "framework":         str,
            "error":             str or None,
        }
    """
    if instances is None:
        instances = load_all_root_modules()

    results: Dict[str, Dict[str, Any]] = {}

    for module_name, instance in instances.items():
        entry: Dict[str, Any] = {
            "computation_valid": False,
            "num_outputs": 0,
            "numeric_outputs": {},
            "framework": getattr(instance, "framework", "unknown"),
            "error": None,
        }
        try:
            output = instance.compute({})
            if not isinstance(output, dict):
                raise TypeError(
                    f"compute() returned {type(output).__name__}, expected dict"
                )

            # Collect all finite numeric scalar values
            numeric: Dict[str, float] = {}
            for k, v in output.items():
                if isinstance(v, bool):
                    continue
                if isinstance(v, (int, float)) and math.isfinite(float(v)):
                    numeric[k] = float(v)

            entry["computation_valid"] = True
            entry["num_outputs"] = len(output)
            entry["numeric_outputs"] = numeric

            # Prefer the framework string from the output dict if present
            if "framework" in output and isinstance(output["framework"], str):
                entry["framework"] = output["framework"]

        except Exception as exc:
            entry["error"] = f"{type(exc).__name__}: {exc}"

        results[module_name] = entry

    return results


# ---------------------------------------------------------------------------
# 3. compare_to_physical_data
# ---------------------------------------------------------------------------

# Physical reference values (literature / NIST / Planck 2018)
_PHYSICAL_REFERENCES: Dict[str, Dict[str, Any]] = {
    "root_ma_water": {
        "description": (
            "Clausius-Clapeyron saturation pressure of water at T=300 K. "
            "NIST Antoine equation gives P_sat(300K) ~ 3536 Pa."
        ),
        "output_key": "saturation_pressure_Pa",
        "reference_value": 3536.0,
        "unit": "Pa",
    },
    "root_nhr_river": {
        "description": (
            "Manning's equation volumetric flow rate Q for default rectangular "
            "channel: w=5m, d=1.5m, n=0.013, S=0.001. Analytical: Q = 17.476 m^3/s."
        ),
        "output_key": "flow_rate_m3s",
        "reference_value": 17.4756,
        "unit": "m^3/s",
    },
    "root_sma_heavens": {
        "description": (
            "Friedmann H(z=0) — Hubble constant today. "
            "Planck Collaboration 2018: H0 = 67.4 km/s/Mpc."
        ),
        "output_key": "Hubble_today_km_s_Mpc",
        "reference_value": 67.4,
        "unit": "km/s/Mpc",
    },
}


def compare_to_physical_data(
    experiment_results: Optional[Dict[str, Dict[str, Any]]] = None,
    instances: Optional[Dict[str, Any]] = None,
) -> Dict[str, Dict[str, Any]]:
    """Compare three key module outputs against known physical reference values.

    Args:
        experiment_results: Output of run_all_experiments(). Run fresh if None.
        instances:          Output of load_all_root_modules(). Used if
                            experiment_results is None.

    Returns:
        Dict mapping module_name -> {
            "description":    str,
            "computed":       float or None,
            "reference":      float,
            "relative_error": float or None,   # |computed - ref| / |ref|
            "unit":           str,
            "within_10pct":   bool,
        }
    """
    if experiment_results is None:
        experiment_results = run_all_experiments(instances)

    comparison: Dict[str, Dict[str, Any]] = {}

    for module_name, ref_spec in _PHYSICAL_REFERENCES.items():
        output_key = ref_spec["output_key"]
        ref_val = ref_spec["reference_value"]

        mod_entry = experiment_results.get(module_name, {})
        numeric = mod_entry.get("numeric_outputs", {})
        computed_val: Optional[float] = numeric.get(output_key)

        if computed_val is None:
            comparison[module_name] = {
                "description": ref_spec["description"],
                "computed": None,
                "reference": ref_val,
                "relative_error": None,
                "unit": ref_spec["unit"],
                "within_10pct": False,
                "error": f"Key '{output_key}' not found in module output. "
                         f"Available keys: {list(numeric.keys())[:8]}",
            }
            continue

        rel_err = (
            abs(computed_val - ref_val) / abs(ref_val)
            if ref_val != 0 else float("inf")
        )
        comparison[module_name] = {
            "description": ref_spec["description"],
            "computed": computed_val,
            "reference": ref_val,
            "relative_error": rel_err,
            "unit": ref_spec["unit"],
            "within_10pct": rel_err < 0.10,
        }

    return comparison


# ---------------------------------------------------------------------------
# 4. print_latex_table
# ---------------------------------------------------------------------------

# Abbreviated framework labels for LaTeX column
_FRAMEWORK_LABELS: Dict[str, str] = {
    "root_ab_father":          "Genealogical Graph",
    "root_abd_eternity":       "Transfinite Induction",
    "root_abd_slavery":        "Servitude Ordering",
    "root_adhb_punishment":    "Dynamical Systems",
    "root_ajl_term":           "Survival Analysis",
    "root_akl_eating":         "Metabolic Network",
    "root_aml_action":         "Game Theory",
    "root_amn_security":       "Lyapunov Stability",
    "root_bad_after":          "Relativistic Spacetime",
    "root_bd_distance":        "Non-Euclidean Geometry",
    "root_bhr_ocean":          "Hydrodynamics",
    "root_bsr_insight":        "Computer Vision Geom.",
    "root_btn_hidden":         "Hidden Markov Model",
    "root_dhll_humiliation":   "Subordinate Set Member.",
    "root_dhr_time":           "Ergodic Theory",
    "root_dl_justice":         "Fair Division Theory",
    "root_drab_striking":      "Impact Force Metrics",
    "root_dry_awareness":      "Perceptual Manifold",
    "root_fkr_reflection":     "Bayesian Inference",
    "root_fqh_understanding":  "Concept Lattice",
    "root_fsd_corruption":     "Entropy of Disorder",
    "root_fwq_above":          "Lattice Theory",
    "root_ghfr_forgiveness":   "Markov Decision Process",
    "root_hdy_guidance":       "Graph Theory",
    "root_hfz_preservation":   "Error-Correcting Code",
    "root_hjb_veil":           "Barrier Topology",
    "root_hkm_judgment":       "Modal Logic",
    "root_hll_permitted":      "Constraint Satisfaction",
    "root_hrm_forbidden":      "Barrier Function Method",
    "root_hsn_beauty":         "Aesthetic Measure Theory",
    "root_hzm_defeat":         "Victory Boundary Topology",
    "root_ibn_son":            "Filial Graph Metrics",
    "root_ilm_knowledge":      "Epistemic Lattice Theory",
    "root_izzz_might":         "Dominance Partial Order",
    "root_jl_making":          "Category Theory",
    "root_jnd_army":           "Force Composition Algebra",
    "root_kbr_greatness":      "Order Theory",
    "root_khlq_creation":      "Algebraic Topology",
    "root_khwn_betrayal":      "Trust Network Algebra",
    "root_khy_brother":        "Sibling Lattice",
    "root_khzn_treasury":      "Resource Reservoir Graph",
    "root_ksb_earning":        "Information Theory",
    "root_lyl_night":          "Circadian Harmonic Anal.",
    "root_ma_water":           "Thermodynamics (C-C)",
    "root_mar_woman":          "Gender Algebra",
    "root_mjls_assembly":      "Convex Set Theory",
    "root_mlk_kingship":       "Authority Lattice",
    "root_mshy_walking":       "Riemannian Geometry",
    "root_nhr_river":          "Open Channel Flow",
    "root_njm_star":           "Celestial Mechanics",
    "root_nzl_revelation":     "Signal Processing",
    "root_nzr_vision":         "Projective Geometry",
    "root_qbl_before":         "Causal Set Theory",
    "root_qd_sitting":         "Topological Spaces",
    "root_qdr_decree":         "Measure Theory",
    "root_qrb_nearness":       "Metric Space",
    "root_qst_proportionality":"Cooperative Game Theory",
    "root_qtal_fighting":      "Conflict Dynamics",
    "root_qwl_speech":         "Formal Language Theory",
    "root_qwm_nation":         "Community Graph",
    "root_rd_earth":           "Differential Geometry",
    "root_rf_knowing":         "Recognition Automata",
    "root_ryh_wind":           "Vector Field Theory",
    "root_rzq_provision":      "Stochastic Control",
    "root_saa_hour":           "Point Process Theory",
    "root_sghr_littleness":    "Scale Space Theory",
    "root_shaab_people":       "Population Partition",
    "root_shjr_tree":          "Fractal Geometry",
    "root_shrb_drinking":      "Fluid Dynamics",
    "root_slh_reconciliation": "Nash Equilibrium",
    "root_sm_hearing_cog":     "Auditory Scene Analysis",
    "root_sma_hearing":        "Fourier Analysis",
    "root_sma_heavens":        "Friedmann Cosmology",
    "root_swa_evil":           "Moral Calculus",
    "root_thmr_fruit":         "Yield Optimization",
    "root_tht_below":          "Duality Principle",
    "root_ukht_sister":        "Gender-sym. Cohomology",
    "root_um_mother":          "Matrilineal Cohomology",
    "root_ywm_day":            "Temporal Logic",
    "root_zhr_manifest":       "Observable Algebra",
}


def _sanitize_latex(s: str) -> str:
    """Escape LaTeX special characters."""
    for old, new in [
        ("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"),
        ("$", r"\$"), ("#", r"\#"), ("_", r"\_"),
        ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]:
        s = s.replace(old, new)
    return s


def _get_representative_value(
    numeric_outputs: Dict[str, float],
) -> Optional[float]:
    """Return one representative numeric value from compute() output.

    Priority order:
        1. saturation_pressure_Pa  (root_ma_water)
        2. flow_rate_m3s           (root_nhr_river)
        3. Hubble_today_km_s_Mpc   (root_sma_heavens)
        4. First key not containing 'weight', 'count', 'index', 'occurrence'
        5. First numeric value available
    """
    for priority in ["saturation_pressure_Pa", "flow_rate_m3s", "Hubble_today_km_s_Mpc"]:
        if priority in numeric_outputs:
            return numeric_outputs[priority]

    skip = ("weight", "count", "index", "occurrence", "model_id")
    for k, v in numeric_outputs.items():
        if not any(s in k.lower() for s in skip):
            return v

    return next(iter(numeric_outputs.values()), None)


def print_latex_table(results: Dict[str, Dict[str, Any]]) -> None:
    """Print a LaTeX longtable of all discovered modules.

    Columns:
        # | Module (short) | Physics Framework | Status | Key Value
    """
    print()
    print(r"% ============================================================")
    print(r"% Auto-generated by root_experiments.py — QuranFrontier")
    print(r"% Physics Morphology: Root Module Summary Table")
    print(r"% ============================================================")
    print(r"\begin{longtable}{rlllr}")
    print(r"\toprule")
    print(
        r"\textbf{\#} & \textbf{Module} & \textbf{Physics Framework} "
        r"& \textbf{Status} & \textbf{Key Value} \\"
    )
    print(r"\midrule")
    print(r"\endfirsthead")
    print(r"\multicolumn{5}{c}{\emph{(continued from previous page)}} \\")
    print(r"\toprule")
    print(
        r"\textbf{\#} & \textbf{Module} & \textbf{Physics Framework} "
        r"& \textbf{Status} & \textbf{Key Value} \\"
    )
    print(r"\midrule")
    print(r"\endhead")
    print(r"\midrule")
    print(r"\multicolumn{5}{r}{\emph{Continued on next page}} \\")
    print(r"\endfoot")
    print(r"\bottomrule")
    print(r"\endlastfoot")

    for row_idx, (module_name, entry) in enumerate(
        sorted(results.items(), key=lambda x: x[0]), start=1
    ):
        display_name = _sanitize_latex(module_name.replace("root_", ""))
        framework = _FRAMEWORK_LABELS.get(
            module_name,
            str(entry.get("framework") or "—")[:40],
        )
        framework = _sanitize_latex(framework)

        valid = entry.get("computation_valid", False)
        status = r"\checkmark" if valid else r"\texttimes{}"

        numeric = entry.get("numeric_outputs", {})
        rep = _get_representative_value(numeric) if valid else None
        if rep is not None:
            if abs(rep) >= 1e4 or (0 < abs(rep) < 1e-3):
                val_str = f"{rep:.3e}"
            else:
                val_str = f"{rep:.4f}"
        else:
            val_str = r"—"

        print(
            f"{row_idx} & \\texttt{{{display_name}}} & {framework} "
            f"& {status} & {val_str} \\\\"
        )
        if row_idx % 10 == 0:
            print(r"\midrule")

    print(r"\end{longtable}")
    print()


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the full physics morphology experiment pipeline."""
    print("=" * 70)
    print("  QuranFrontier — Physics Morphology Root Experiments")
    print("  Paper: Physics-Informed Morphological Models of Quranic Roots")
    print("=" * 70)

    # Step 1: Load all modules
    print("\n[1/4] Loading all root_* modules ...")
    instances = load_all_root_modules()
    print(f"      Loaded {len(instances)} modules successfully.")
    if not instances:
        print("  [ERROR] No modules loaded. Check science/root_*/ directories.")
        return

    # Step 2: Run all experiments
    print("\n[2/4] Running compute({}) on all modules ...")
    results = run_all_experiments(instances)
    valid_count = sum(1 for r in results.values() if r["computation_valid"])
    error_count = len(results) - valid_count
    print(f"      Valid: {valid_count}  |  Errors: {error_count}  |  Total: {len(results)}")

    print()
    print(f"  {'Module':<42}  {'Status':>6}  {'Outputs':>7}  {'Sample Value':>14}")
    print("  " + "-" * 76)
    for module_name, entry in sorted(results.items()):
        ok_str = "OK" if entry["computation_valid"] else "FAIL"
        n_out = entry.get("num_outputs", 0)
        numeric = entry.get("numeric_outputs", {})
        rep = _get_representative_value(numeric)
        if rep is not None:
            val_disp = f"{rep:.5g}"
        else:
            val_disp = (entry.get("error") or "—")[:16]
        print(f"  {module_name:<42}  {ok_str:>6}  {n_out:>7}  {val_disp:>14}")

    # Step 3: Physical data comparison
    print("\n[3/4] Comparing to physical reference data ...")
    comparison = compare_to_physical_data(results, instances)
    print()
    print(
        f"  {'Module':<25}  {'Computed':>16}  {'Reference':>12}  "
        f"{'RelErr':>8}  {'<10%':>5}"
    )
    print("  " + "-" * 76)
    for module_name, cmp in comparison.items():
        computed = cmp.get("computed")
        ref = cmp.get("reference")
        rel_err = cmp.get("relative_error")
        within = cmp.get("within_10pct", False)
        unit = cmp.get("unit", "")
        short = module_name.replace("root_", "")
        if computed is not None:
            c_str = f"{computed:.4f} {unit}"
            e_str = f"{rel_err*100:.2f}%"
        else:
            c_str = "N/A"
            e_str = "N/A"
        pass_str = "PASS" if within else ("—" if computed is None else "DIFF")
        print(
            f"  {short:<25}  {c_str:>16}  {ref:>12.4f}  {e_str:>8}  {pass_str:>5}"
        )

    print()
    for module_name, cmp in comparison.items():
        computed = cmp.get("computed")
        ref = cmp.get("reference")
        rel_err = cmp.get("relative_error")
        unit = cmp.get("unit", "")
        desc = cmp.get("description", "")
        print(f"  [{module_name}]")
        print(f"    Description : {desc}")
        if computed is not None:
            print(f"    Computed    : {computed:.6f} {unit}")
            print(f"    Reference   : {ref:.6f} {unit}")
            print(f"    Rel. Error  : {rel_err*100:.3f}%")
            assessment = "WITHIN 10%" if rel_err < 0.10 else f"OUTSIDE 10% (err={rel_err*100:.1f}%)"
            print(f"    Assessment  : {assessment}")
        else:
            print(f"    Error       : {cmp.get('error', 'unknown')}")
        print()

    # Step 4: LaTeX table
    print("[4/4] LaTeX Table")
    print_latex_table(results)

    # Summary
    all_pass = all(
        cmp.get("within_10pct", False)
        for cmp in comparison.values()
        if cmp.get("computed") is not None
    )
    print("=" * 70)
    print(f"  Summary: {valid_count}/{len(results)} modules computed successfully.")
    if all_pass:
        print("  All physical reference comparisons passed (within 10%).")
    else:
        print("  Some comparisons deviated >10% from reference values.")
    print("=" * 70)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    main()
