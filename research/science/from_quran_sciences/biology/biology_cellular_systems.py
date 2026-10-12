"""
Quranic Cellular Systems Module
Quranic Reference: Q24:45 (Life from Water)
"And Allah has created every animal from water. Of them are some that creep on their bellies;
some that walk on two legs; and some that walk on four."

All life originates from water, which comprises 70% of every cell.
This module explores water's critical role in cellular processes.

Scientific accuracy: Based on biochemistry and cell biology
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple
import logging
import math


logger = logging.getLogger(__name__)


class TransportMechanism(Enum):
    """Types of molecular transport across membranes"""
    SIMPLE_DIFFUSION = "simple_diffusion"
    FACILITATED_DIFFUSION = "facilitated_diffusion"
    ACTIVE_TRANSPORT = "active_transport"
    OSMOSIS = "osmosis"
    EXOCYTOSIS = "exocytosis"
    ENDOCYTOSIS = "endocytosis"


class OrganelleType(Enum):
    """Major cellular organelles"""
    NUCLEUS = "nucleus"
    MITOCHONDRIA = "mitochondria"
    RIBOSOME = "ribosome"
    ENDOPLASMIC_RETICULUM = "endoplasmic_reticulum"
    GOLGI_APPARATUS = "golgi_apparatus"
    LYSOSOME = "lysosome"
    PEROXISOME = "peroxisome"
    CHLOROPLAST = "chloroplast"


@dataclass
class Molecule:
    """Represents a biological molecule"""
    name: str
    molecular_formula: str
    molecular_weight: float  # Daltons
    charge: float  # Net charge
    is_hydrophobic: bool
    function: str


@dataclass
class Lipid:
    """Represents a lipid molecule"""
    name: str
    phosphate_group: bool
    hydrocarbon_tails: int
    hydrophobic_score: float


@dataclass
class TransportEvent:
    """Records a molecular transport event"""
    molecule_name: str
    mechanism: TransportMechanism
    direction: str  # "inward" or "outward"
    quantity: int  # Number of molecules
    atp_consumed: float  # If applicable
    time_seconds: float


class CellMembrane:
    """Models the phospholipid bilayer and transport"""

    def __init__(self, cell_type: str = "typical_mammalian"):
        """
        Initialize cell membrane with lipid bilayer.

        Args:
            cell_type: Type of cell (affects membrane composition)
        """
        self.cell_type = cell_type
        self.lipids = self._initialize_lipid_bilayer()
        self.proteins = self._initialize_membrane_proteins()
        self.surface_area_micrometers2 = self._calculate_surface_area()
        self.fluidity = 0.7  # 0.0 = solid, 1.0 = liquid

    def _initialize_lipid_bilayer(self) -> Dict:
        """Initialize lipid bilayer composition"""
        return {
            "phospholipids": {
                "name": "Amphipathic molecules with hydrophilic head and hydrophobic tails",
                "percentage": 50,
                "organization": "Bilayer - hydrophobic core, hydrophilic surface",
                "molecules_per_micrometer2": 600,
            },
            "cholesterol": {
                "percentage": 20,
                "function": "Regulates fluidity and membrane stability",
                "concentration": "Higher in animal cells, absent in plants/bacteria"
            },
            "glycolipids": {
                "percentage": 5,
                "function": "Cell recognition and immune response",
                "location": "Outer surface only"
            },
            "fatty_acid_composition": {
                "saturated": 0.45,
                "unsaturated": 0.55,
                "effect": "Unsaturated increases fluidity"
            }
        }

    def _initialize_membrane_proteins(self) -> Dict:
        """Initialize integral and peripheral proteins"""
        return {
            "integral_proteins": {
                "percentage": 50,
                "function": ["Transport", "Signaling", "Cell adhesion"],
                "transmembrane_domains": "1-12 alpha helices",
                "examples": ["Ion channels", "Receptors", "Transporters"]
            },
            "peripheral_proteins": {
                "percentage": 20,
                "location": "Surface of membrane",
                "function": "Support and regulation",
                "attachment": "Ionic or hydrogen bonds"
            },
            "glycoproteins": {
                "percentage": 10,
                "carbohydrate_content": 0.3,
                "function": "Recognition and protection"
            },
            "protein_to_lipid_ratio": 1.0  # 1:1 by mass
        }

    def _calculate_surface_area(self) -> float:
        """Calculate membrane surface area"""
        # Typical mammalian cell: ~30 micrometers diameter (spherical)
        radius = 15  # micrometers
        return 4 * math.pi * radius ** 2

    def selective_permeability(self, molecule: Molecule) -> Dict:
        """
        Determine if molecule can cross membrane passively.

        Small, hydrophobic, or polar molecules can cross easily.
        Large or charged molecules require transport proteins.

        Args:
            molecule: Molecule to test

        Returns:
            Dict with permeability characteristics
        """
        can_cross = False
        mechanism = None
        permeability_coefficient = 0.0

        if molecule.is_hydrophobic:
            # Hydrophobic molecules dissolve in lipid bilayer
            can_cross = True
            mechanism = TransportMechanism.SIMPLE_DIFFUSION
            permeability_coefficient = 0.8
        elif molecule.molecular_weight < 100 and molecule.charge == 0:
            # Small, uncharged molecules (like water, glucose small molecules)
            can_cross = True
            mechanism = TransportMechanism.SIMPLE_DIFFUSION
            permeability_coefficient = 0.7
        elif molecule.molecular_weight > 1000 or abs(molecule.charge) > 2:
            # Large or charged molecules need help
            can_cross = True
            mechanism = TransportMechanism.FACILITATED_DIFFUSION
            permeability_coefficient = 0.3
        else:
            mechanism = TransportMechanism.ACTIVE_TRANSPORT
            permeability_coefficient = 0.5

        return {
            "molecule": molecule.name,
            "passive_crossing": can_cross,
            "required_mechanism": mechanism.value,
            "permeability_coefficient": permeability_coefficient,
            "crossing_rate_per_second": int(1000 * permeability_coefficient) if can_cross else 0,
            "energy_required": mechanism == TransportMechanism.ACTIVE_TRANSPORT,
        }

    def osmotic_balance(self, external_osmolarity: float, internal_osmolarity: float) -> Dict:
        """
        Calculate water movement due to osmotic pressure.

        Water moves from hypotonic (low solute) to hypertonic (high solute).

        Args:
            external_osmolarity: External solution osmolarity (osmoles/liter)
            internal_osmolarity: Internal cell osmolarity (osmoles/liter)

        Returns:
            Dict with osmotic balance and water movement
        """
        osmotic_gradient = internal_osmolarity - external_osmolarity
        osmotic_pressure_atm = osmotic_gradient * 0.0821 * 310  # van't Hoff equation at 37°C

        if osmotic_gradient > 0:
            water_direction = "inward"
            cell_condition = "Hypotonic environment - cell swells"
        elif osmotic_gradient < 0:
            water_direction = "outward"
            cell_condition = "Hypertonic environment - cell shrinks"
        else:
            water_direction = "balanced"
            cell_condition = "Isotonic - no net water movement"

        return {
            "external_osmolarity": external_osmolarity,
            "internal_osmolarity": internal_osmolarity,
            "osmotic_gradient": osmotic_gradient,
            "osmotic_pressure": f"{osmotic_pressure_atm:.2f} atm",
            "water_movement_direction": water_direction,
            "cell_condition": cell_condition,
            "turgor_pressure_develops": water_direction == "inward",
            "plasmolysis_risk": water_direction == "outward",
        }


class CellularRespiration:
    """Models ATP generation through cellular respiration"""

    @staticmethod
    def glycolysis() -> Dict:
        """
        Model cytoplasmic glycolysis.

        Glucose → 2 Pyruvate + 2 ATP + 2 NADH

        Returns:
            Dict with glycolysis details
        """
        return {
            "process": "Glycolysis",
            "location": "Cytoplasm",
            "substrate": "1 Glucose (C6H12O6)",
            "products": [
                "2 Pyruvate (C3H3O3-)",
                "2 ATP (net)",
                "2 NADH"
            ],
            "atp_generated": 2,
            "nadh_generated": 2,
            "steps": 10,
            "key_enzymes": [
                "Hexokinase",
                "Phosphofructokinase",
                "Pyruvate kinase"
            ],
            "time_minutes": 1,
            "efficiency": "2% of glucose energy captured",
            "note": "Occurs with or without oxygen"
        }

    @staticmethod
    def krebs_cycle() -> Dict:
        """
        Model citric acid cycle (Krebs cycle).

        Acetyl-CoA → CO2 + NADH + FADH2 + GTP

        Returns:
            Dict with Krebs cycle details
        """
        return {
            "process": "Citric Acid Cycle (Krebs Cycle)",
            "location": "Mitochondrial matrix",
            "substrate": "1 Acetyl-CoA (derived from Pyruvate)",
            "products": [
                "2 CO2",
                "3 NADH",
                "1 FADH2",
                "1 GTP (≈ATP)"
            ],
            "atp_equivalent_generated": 1,
            "nadh_generated": 3,
            "fadh2_generated": 1,
            "steps": 8,
            "key_enzymes": [
                "Isocitrate dehydrogenase",
                "Alpha-ketoglutarate dehydrogenase",
                "Succinate dehydrogenase"
            ],
            "turns_per_glucose": 2,  # One glucose yields 2 Acetyl-CoA
            "total_atp_per_glucose": 2,
            "total_nadh_per_glucose": 6,
            "total_fadh2_per_glucose": 2,
            "efficiency": "8-10% of glucose energy captured (cumulative with glycolysis)"
        }

    @staticmethod
    def electron_transport_chain() -> Dict:
        """
        Model mitochondrial electron transport and oxidative phosphorylation.

        NADH + FADH2 + O2 → H2O + ATP

        Returns:
            Dict with ETC and ATP synthesis
        """
        return {
            "process": "Electron Transport Chain & Oxidative Phosphorylation",
            "location": "Inner mitochondrial membrane",
            "substrates": [
                "NADH",
                "FADH2",
                "Oxygen"
            ],
            "products": [
                "Water",
                "ATP",
                "Heat"
            ],
            "nadh_atp_ratio": 2.5,
            "fadh2_atp_ratio": 1.5,
            "oxygen_per_glucose": 6,
            "total_atp_from_nadh": 15,  # 6 NADH × 2.5
            "total_atp_from_fadh2": 3,  # 2 FADH2 × 1.5
            "total_atp_per_glucose": 32,
            "total_process_atp": 38,  # With glycolysis and Krebs
            "proton_pumped_per_nadh": 10,
            "chemiosmotic_potential": "Proton gradient drives ATP synthase",
            "efficiency": 38 / 686  # 686 kcal/mol glucose
        }

    @staticmethod
    def anaerobic_respiration() -> Dict:
        """
        Model anaerobic respiration (fermentation).

        Glucose → Lactate/Ethanol + ATP (no oxygen required)

        Returns:
            Dict with anaerobic pathway
        """
        return {
            "process": "Anaerobic Respiration (Lactate Fermentation)",
            "location": "Cytoplasm",
            "substrate": "1 Glucose",
            "products": [
                "2 Lactate",
                "2 ATP (net)",
                "No NADH (regenerated)"
            ],
            "atp_generated": 2,
            "oxygen_required": False,
            "nadh_regeneration": "NAD+ regenerated for continued glycolysis",
            "tissues_using_this": ["Red blood cells", "Exercising muscle", "Cancer cells"],
            "lactate_accumulation": "Causes muscle fatigue and pH drop",
            "warburg_effect": "Cancer cells prefer fermentation despite oxygen availability",
            "efficiency": 2 / 686,  # Only 0.3% of glucose energy captured
            "advantage": "Rapid ATP generation without oxygen"
        }


class CellSignaling:
    """Models cellular signal transduction"""

    @staticmethod
    def signal_transduction_cascade(signal_molecule: str) -> Dict:
        """
        Model a typical signal transduction cascade.

        Signal → Receptor → Second Messengers → Gene Expression

        Args:
            signal_molecule: Name of signaling molecule (e.g., "Growth Factor")

        Returns:
            Dict with transduction cascade steps
        """
        return {
            "signal": signal_molecule,
            "cascade_steps": [
                {
                    "step": 1,
                    "event": "Signal molecule binds to receptor",
                    "location": "Cell surface",
                    "molecules": 1,
                },
                {
                    "step": 2,
                    "event": "Receptor activates G-protein or tyrosine kinase",
                    "location": "Cytoplasm",
                    "amplification": 2,
                },
                {
                    "step": 3,
                    "event": "Second messenger production (cAMP, IP3, DAG, Ca2+)",
                    "location": "Cytoplasm",
                    "amplification": 10,
                },
                {
                    "step": 4,
                    "event": "Protein kinase activation",
                    "location": "Cytoplasm",
                    "amplification": 10,
                },
                {
                    "step": 5,
                    "event": "Transcription factor phosphorylation",
                    "location": "Nucleus",
                    "amplification": 10,
                },
                {
                    "step": 6,
                    "event": "Gene expression changes",
                    "location": "Nucleus",
                    "outcome": "Cellular response"
                }
            ],
            "total_amplification": 2 * 10 * 10 * 10,  # ~2000x amplification
            "response_time": "Seconds to minutes",
            "reversibility": "Signal removed → cascade stops → response ceases"
        }

    @staticmethod
    def common_pathways() -> Dict:
        """Describe common cell signaling pathways"""
        return {
            "G_protein_coupled_receptors": {
                "number_in_human": 800,
                "signal_examples": ["Adrenaline", "Serotonin", "Light"],
                "second_messenger": ["cAMP", "IP3", "Ca2+"],
                "cellular_responses": ["Metabolism change", "Gene expression", "Movement"]
            },
            "receptor_tyrosine_kinases": {
                "number_in_human": 50,
                "signal_examples": ["Growth factors", "Insulin", "EGF"],
                "second_messenger": "Phosphorylated tyrosines",
                "cellular_responses": ["Cell division", "Differentiation", "Survival"]
            },
            "notch_signaling": {
                "molecules": ["Notch", "Delta", "Jagged"],
                "cellular_responses": ["Cell fate", "Differentiation", "Proliferation"]
            },
            "wnt_signaling": {
                "pathway": "Wnt → Frizzled → β-catenin stabilization",
                "cellular_responses": ["Cell fate", "Stem cell maintenance"]
            }
        }


class CellularSystems:
    """
    Complete cellular systems implementation based on Q24:45.

    All life created from water - explores water's role in:
    - Cell composition (70% water)
    - Membrane dynamics
    - Osmotic balance
    - Cellular respiration
    - Signal transduction
    """

    def __init__(self):
        """Initialize cellular systems module"""
        self.membrane = CellMembrane()
        self.respiration = CellularRespiration()
        self.signaling = CellSignaling()
        logger.info("CellularSystems module initialized per Q24:45")

    def cell_composition(self) -> Dict:
        """
        Get typical eukaryotic cell composition by mass.

        Returns:
            Dict with cellular components and percentages
        """
        return {
            "water": {
                "percentage": 70,
                "role": "Solvent for all reactions, maintains structure, provides medium for life"
            },
            "proteins": {
                "percentage": 15,
                "role": "Enzymes, structure, transport, signaling"
            },
            "lipids": {
                "percentage": 8,
                "role": "Membrane structure, signaling, energy storage"
            },
            "carbohydrates": {
                "percentage": 4,
                "role": "Energy, structural support, cell recognition"
            },
            "nucleic_acids": {
                "percentage": 2,
                "role": "Genetic information storage and expression"
            },
            "minerals": {
                "percentage": 1,
                "role": "Enzyme cofactors, signaling, structural support"
            },
            "quranic_basis": "Q24:45 - All animals created from water"
        }

    def membrane_dynamics(self) -> Dict:
        """
        Get information about membrane properties and dynamics.

        Returns:
            Dict with membrane composition and function
        """
        return {
            "membrane_structure": self.membrane.lipids,
            "membrane_proteins": self.membrane.proteins,
            "surface_area": f"{self.membrane.surface_area_micrometers2:.0f} micrometers²",
            "fluidity": self.membrane.fluidity,
            "fluidity_factors": [
                "Temperature (increases fluidity)",
                "Cholesterol (decreases fluidity)",
                "Unsaturated fatty acids (increase fluidity)",
                "Saturated fatty acids (decrease fluidity)"
            ],
            "selective_permeability": "Hydrophobic molecules pass easily, charged molecules need transporters",
            "functions": [
                "Compartmentalization",
                "Transport",
                "Communication",
                "Energy production (in mitochondria)"
            ]
        }

    def osmotic_balance(self, external_osmolarity: float = 0.3, internal_osmolarity: float = 0.3) -> Dict:
        """
        Calculate osmotic balance for typical cell.

        Args:
            external_osmolarity: External solution (default = isotonic)
            internal_osmolarity: Internal cell (default = isotonic)

        Returns:
            Dict with osmotic analysis
        """
        return self.membrane.osmotic_balance(external_osmolarity, internal_osmolarity)

    def cellular_respiration(self, glucose_molecules: int = 1) -> Dict:
        """
        Calculate ATP generation from glucose oxidation.

        Args:
            glucose_molecules: Number of glucose molecules (default = 1)

        Returns:
            Dict with complete respiratory pathway analysis
        """
        glycolysis = self.respiration.glycolysis()
        krebs = self.respiration.krebs_cycle()
        etc = self.respiration.electron_transport_chain()

        atp_total = (
            glycolysis["atp_generated"] +
            krebs["total_atp_per_glucose"] +
            etc["total_atp_per_glucose"]
        ) * glucose_molecules

        energy_captured = (etc["efficiency"] * 686) * glucose_molecules  # kcal/mol

        return {
            "glucose_molecules": glucose_molecules,
            "glycolysis": glycolysis,
            "krebs_cycle": krebs,
            "electron_transport": etc,
            "total_atp_generated": atp_total,
            "energy_captured_kcal": f"{energy_captured:.0f}",
            "efficiency": f"{etc['efficiency']:.1%}",
            "time_required_minutes": 10,
            "equation": "C6H12O6 + 6O2 → 6CO2 + 6H2O + 38 ATP",
            "water_requirement": "Essential for every step of respiration"
        }

    def cell_signaling(self, signal_molecule: str = "Growth Factor") -> Dict:
        """
        Get cell signaling cascade details.

        Args:
            signal_molecule: Type of signal

        Returns:
            Dict with signaling pathway information
        """
        cascade = self.signaling.signal_transduction_cascade(signal_molecule)
        pathways = self.signaling.common_pathways()

        return {
            "signal_molecule": signal_molecule,
            "transduction_cascade": cascade,
            "common_pathways": pathways,
            "water_role": "Medium in which all signaling molecules diffuse"
        }


def main():
    """Example usage and demonstrations"""
    cells = CellularSystems()

    print("=" * 70)
    print("QURANIC CELLULAR SYSTEMS (Q24:45 - Life from Water)")
    print("=" * 70)

    # Example 1: Cell composition
    print("\n1. CELL COMPOSITION")
    print("-" * 70)
    composition = cells.cell_composition()
    for component, data in composition.items():
        if isinstance(data, dict):
            percentage = data.get("percentage", "")
            role = data.get("role", "")
            if percentage:
                print(f"{component:20s}: {percentage:3d}% - {role}")

    # Example 2: Membrane dynamics
    print("\n2. MEMBRANE STRUCTURE AND DYNAMICS")
    print("-" * 70)
    membrane_info = cells.membrane_dynamics()
    print(f"Surface area: {membrane_info['surface_area']}")
    print(f"Fluidity index: {membrane_info['fluidity']:.1f}")
    print("Key functions:")
    for func in membrane_info['functions']:
        print(f"  • {func}")

    # Example 3: Osmotic balance
    print("\n3. OSMOTIC BALANCE (Isotonic environment)")
    print("-" * 70)
    osmotic = cells.osmotic_balance(0.3, 0.3)
    print(f"Environment: {osmotic['cell_condition']}")
    print(f"Water movement: {osmotic['water_movement_direction']}")

    # Example 4: Cellular respiration
    print("\n4. CELLULAR RESPIRATION - ATP GENERATION")
    print("-" * 70)
    respiration = cells.cellular_respiration(glucose_molecules=1)
    print(f"Glucose oxidized: 1")
    print(f"ATP generated: {respiration['total_atp_generated']}")
    print(f"Energy captured: {respiration['energy_captured_kcal']} kcal/mol")
    print(f"Efficiency: {respiration['efficiency']}")
    print(f"\nEquation: {respiration['equation']}")

    # Example 5: Cell signaling
    print("\n5. CELL SIGNALING CASCADE")
    print("-" * 70)
    signaling = cells.cell_signaling("Adrenaline")
    print(f"Signal: {signaling['signal_molecule']}")
    print("Cascade steps:")
    for step in signaling['transduction_cascade']['cascade_steps'][:3]:
        print(f"  Step {step['step']}: {step['event']}")
    print(f"  ... (total 6 steps)")
    print(f"Total amplification: {signaling['transduction_cascade']['total_amplification']}x")


if __name__ == "__main__":
    main()
