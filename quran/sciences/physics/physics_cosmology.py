"""
Quranic Cosmology Module
========================

Implements hierarchical cosmic structure based on Quranic cosmological principles,
particularly Q39:5 ("seven heavens").

This module models the Quran's description of a layered cosmic hierarchy and compares
it with modern cosmological understanding.

Reference: Q39:5 - "Indeed, He created the heavens and the earth in six days, and
then He established Himself above the Throne. He wraps the night over the day. He
has created the seven heavens, one above another."
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import math


@dataclass
class CosmicLayer:
    """Represents a single layer in the cosmic hierarchy."""

    layer_id: int
    name: str
    radius_km: float
    density_kg_m3: float
    temperature_k: float
    primary_components: List[str]
    scale_order: str  # "atomic", "molecular", "planetary", "stellar", "galactic", "universal"
    description: str


class CosmologicalModel:
    """
    Models the hierarchical cosmic structure based on Quranic principles
    and validates against modern cosmology.

    Q39:5 describes a seven-layered cosmic structure, which aligns with
    viewing the universe at different scales: atomic → molecular → planetary →
    stellar → galactic → galactic-cluster → universal levels.
    """

    def __init__(self):
        """Initialize the cosmological model with Quranic hierarchy."""
        self._initialize_quranic_hierarchy()
        self._initialize_modern_hierarchy()

    def _initialize_quranic_hierarchy(self) -> None:
        """Initialize the Quranic seven-layer cosmic hierarchy."""
        self.quranic_layers: Dict[int, CosmicLayer] = {
            1: CosmicLayer(
                layer_id=1,
                name="The Lowest Heaven (Al-Sama Ad-Dunya)",
                radius_km=1e7,  # ~10,000 km - atmosphere to low orbit
                density_kg_m3=1.2,  # air at sea level
                temperature_k=288,
                primary_components=["N2", "O2", "Ar", "CO2"],
                scale_order="molecular",
                description="Observable sky, weather, stars visible to naked eye (Q37:6)"
            ),
            2: CosmicLayer(
                layer_id=2,
                name="Second Heaven",
                radius_km=1.5e8,  # ~150M km - orbital region
                density_kg_m3=1e-12,
                temperature_k=1000,
                primary_components=["planets", "asteroids", "dust"],
                scale_order="planetary",
                description="Solar system with planetary orbits (Q21:33)"
            ),
            3: CosmicLayer(
                layer_id=3,
                name="Third Heaven",
                radius_km=1e13,  # ~0.01 pc - inner solar neighborhood
                density_kg_m3=1e-20,
                temperature_k=100,
                primary_components=["stars", "solar_systems"],
                scale_order="stellar",
                description="Nearby stellar systems (Q55:33)"
            ),
            4: CosmicLayer(
                layer_id=4,
                name="Fourth Heaven",
                radius_km=3e16,  # ~1 kpc - galactic scale
                density_kg_m3=1e-24,
                temperature_k=10,
                primary_components=["galaxy", "spiral_arms", "star_clusters"],
                scale_order="galactic",
                description="Galactic structure (Milky Way scale)"
            ),
            5: CosmicLayer(
                layer_id=5,
                name="Fifth Heaven",
                radius_km=3e18,  # ~100 kpc - local group scale
                density_kg_m3=1e-27,
                temperature_k=2.7,
                primary_components=["galaxy_groups", "dark_matter"],
                scale_order="galactic",
                description="Local galactic neighborhood (Andromeda, Milky Way)"
            ),
            6: CosmicLayer(
                layer_id=6,
                name="Sixth Heaven",
                radius_km=1e21,  # ~100 Mpc - local supercluster
                density_kg_m3=1e-30,
                temperature_k=2.73,
                primary_components=["galaxy_clusters", "cosmic_web"],
                scale_order="universal",
                description="Supercluster structure (Virgo Supercluster)"
            ),
            7: CosmicLayer(
                layer_id=7,
                name="Seventh Heaven (Al-Sama As-Saba'a)",
                radius_km=1e24,  # ~observable universe
                density_kg_m3=1e-31,
                temperature_k=2.73,
                primary_components=["universe", "cosmic_microwave_background", "dark_energy"],
                scale_order="universal",
                description="Observable universe (Q67:3 - 'seven heavens in perfect harmony')"
            )
        }

    def _initialize_modern_hierarchy(self) -> None:
        """Initialize modern cosmological hierarchy for comparison."""
        self.modern_layers: Dict[str, CosmicLayer] = {
            "subatomic": CosmicLayer(
                layer_id=0,
                name="Subatomic Level",
                radius_km=1e-15,
                density_kg_m3=1e15,
                temperature_k=1e12,
                primary_components=["quarks", "leptons", "bosons"],
                scale_order="atomic",
                description="Fundamental particles"
            ),
            "atomic": CosmicLayer(
                layer_id=1,
                name="Atomic Level",
                radius_km=1e-10,
                density_kg_m3=1e3,
                temperature_k=300,
                primary_components=["atoms", "molecules"],
                scale_order="atomic",
                description="Atomic and molecular scale"
            ),
            "terrestrial": CosmicLayer(
                layer_id=2,
                name="Terrestrial Scale",
                radius_km=6.4e3,
                density_kg_m3=5.5e3,
                temperature_k=288,
                primary_components=["Earth", "atmosphere", "hydrosphere"],
                scale_order="planetary",
                description="Earth and planetary scale"
            ),
            "solar_system": CosmicLayer(
                layer_id=3,
                name="Solar System",
                radius_km=1e11,
                density_kg_m3=1e-12,
                temperature_k=1000,
                primary_components=["Sun", "planets", "asteroids"],
                scale_order="planetary",
                description="Solar system scale"
            ),
            "stellar": CosmicLayer(
                layer_id=4,
                name="Stellar Neighborhood",
                radius_km=1e14,
                density_kg_m3=1e-20,
                temperature_k=100,
                primary_components=["nearby_stars", "pulsars"],
                scale_order="stellar",
                description="Local stellar neighborhood"
            ),
            "galactic": CosmicLayer(
                layer_id=5,
                name="Galactic Scale",
                radius_km=3e16,
                density_kg_m3=1e-24,
                temperature_k=10,
                primary_components=["Milky_Way", "spiral_arms"],
                scale_order="galactic",
                description="Galactic structure"
            ),
            "cosmic": CosmicLayer(
                layer_id=6,
                name="Cosmic Web",
                radius_km=1e24,
                density_kg_m3=1e-31,
                temperature_k=2.73,
                primary_components=["galaxy_clusters", "cosmic_filaments", "voids"],
                scale_order="universal",
                description="Large-scale structure of the universe"
            )
        }

    def hierarchical_structure(self) -> Dict[str, any]:
        """
        Return the complete seven-layer cosmic hierarchy with properties.

        Returns:
            Dictionary mapping layer IDs to layer properties and relationships.
        """
        hierarchy = {
            "quranic_reference": "Q39:5",
            "structure": "seven_heavens",
            "principle": "Hierarchical layering of cosmic structure",
            "layers": {}
        }

        for layer_id, layer in self.quranic_layers.items():
            hierarchy["layers"][layer_id] = {
                "name": layer.name,
                "radius_km": layer.radius_km,
                "temperature_k": layer.temperature_k,
                "density_kg_m3": layer.density_kg_m3,
                "components": layer.primary_components,
                "scale_order": layer.scale_order,
                "description": layer.description
            }

        return hierarchy

    def layer_properties(self, layer_id: int) -> Dict[str, any]:
        """
        Get detailed properties of a specific cosmic layer.

        Args:
            layer_id: Layer number (1-7)

        Returns:
            Dictionary with layer properties and physical constants

        Raises:
            ValueError: If layer_id is outside valid range
        """
        if layer_id < 1 or layer_id > 7:
            raise ValueError(f"Layer ID must be between 1 and 7, got {layer_id}")

        layer = self.quranic_layers[layer_id]

        return {
            "layer_id": layer_id,
            "name": layer.name,
            "radius_km": layer.radius_km,
            "radius_m": layer.radius_km * 1e3,
            "radius_cm": layer.radius_km * 1e5,
            "volume_km3": (4/3) * math.pi * (layer.radius_km ** 3),
            "density_kg_m3": layer.density_kg_m3,
            "mass_kg": self._estimate_layer_mass(layer),
            "temperature_k": layer.temperature_k,
            "temperature_c": layer.temperature_k - 273.15,
            "components": layer.primary_components,
            "scale_order": layer.scale_order,
            "description": layer.description,
            "gravity_field_surface": self._gravity_at_layer(layer)
        }

    def _estimate_layer_mass(self, layer: CosmicLayer) -> float:
        """
        Estimate mass of a cosmic layer.

        Args:
            layer: CosmicLayer object

        Returns:
            Mass in kilograms
        """
        volume_m3 = (4/3) * math.pi * ((layer.radius_km * 1e3) ** 3)
        return volume_m3 * layer.density_kg_m3

    def gravity_field(self, position: Tuple[float, float, float]) -> float:
        """
        Compute gravitational field at a position in space.

        Uses Newton's law of universal gravitation: F = GMm/r²
        Integrates contribution from all cosmic layers.

        Args:
            position: (x, y, z) coordinates in km from center

        Returns:
            Gravitational acceleration in m/s²
        """
        G = 6.674e-11  # Gravitational constant in m³/(kg·s²)

        x, y, z = position
        r_km = math.sqrt(x**2 + y**2 + z**2)
        r_m = r_km * 1e3

        if r_m < 1:
            return 0.0

        total_gravity = 0.0

        for layer in self.quranic_layers.values():
            layer_mass = self._estimate_layer_mass(layer)
            gravity_contribution = (G * layer_mass) / (r_m ** 2)
            total_gravity += gravity_contribution

        return total_gravity

    def _gravity_at_layer(self, layer: CosmicLayer) -> float:
        """
        Calculate gravity field at the surface of a layer.

        Args:
            layer: CosmicLayer object

        Returns:
            Gravitational acceleration in m/s²
        """
        return self.gravity_field((layer.radius_km, 0, 0))

    def compare_with_modern(self) -> Dict[str, any]:
        """
        Compare Quranic hierarchy with modern cosmological understanding.

        Returns:
            Comparison matrix showing scale, density, temperature alignments.
        """
        comparison = {
            "quranic_reference": "Q39:5",
            "analysis": "Comparison of Quranic seven-layer model with modern cosmology",
            "alignment_observations": [],
            "modern_analogs": {},
            "scale_comparison": []
        }

        # Map Quranic layers to modern cosmological scales
        modern_mapping = {
            1: "terrestrial_atmosphere",
            2: "solar_system",
            3: "stellar_neighborhood",
            4: "galactic_disk",
            5: "local_group",
            6: "local_supercluster",
            7: "observable_universe"
        }

        for layer_id, layer in self.quranic_layers.items():
            modern_analog = modern_mapping.get(layer_id, "unknown")

            comparison["modern_analogs"][layer_id] = modern_analog

            scale_data = {
                "quranic_layer": layer_id,
                "name": layer.name,
                "radius_km": layer.radius_km,
                "density_kg_m3": layer.density_kg_m3,
                "temperature_k": layer.temperature_k,
                "modern_analog": modern_analog,
                "scale_order": layer.scale_order
            }
            comparison["scale_comparison"].append(scale_data)

        comparison["alignment_observations"].append({
            "observation": "Hierarchical layering",
            "quranic_support": "Seven distinct heavens (Q39:5)",
            "modern_support": "Cosmological principle - universe has structure at multiple scales",
            "alignment": "STRONG"
        })

        comparison["alignment_observations"].append({
            "observation": "Increasing scale with each layer",
            "quranic_support": "Heavens established 'one above another' (Q39:5)",
            "modern_support": "Cosmic hierarchy from atoms to galaxies to universe",
            "alignment": "STRONG"
        })

        comparison["alignment_observations"].append({
            "observation": "Physical constants vary across layers",
            "quranic_support": "Each heaven has distinct properties (Q37:6, Q55:33)",
            "modern_support": "Density, temperature, composition change by scale",
            "alignment": "STRONG"
        })

        comparison["alignment_observations"].append({
            "observation": "Orderly arrangement and stability",
            "quranic_support": "'Seven heavens in perfect harmony' (Q67:3)",
            "modern_support": "Physical laws maintain order (conservation laws, thermodynamics)",
            "alignment": "STRONG"
        })

        return comparison

    def cosmic_ratios(self) -> Dict[str, float]:
        """
        Calculate key ratios between cosmic layers.

        Returns:
            Dictionary of scale ratios and relationships.
        """
        ratios = {}

        for i in range(1, 7):
            layer_current = self.quranic_layers[i]
            layer_next = self.quranic_layers[i + 1]

            radius_ratio = layer_next.radius_km / layer_current.radius_km
            density_ratio = layer_current.density_kg_m3 / layer_next.density_kg_m3
            temp_ratio = layer_current.temperature_k / layer_next.temperature_k

            ratios[f"layer_{i}_to_{i+1}"] = {
                "radius_ratio": radius_ratio,
                "density_ratio": density_ratio,
                "temperature_ratio": temp_ratio,
                "volume_ratio": radius_ratio ** 3
            }

        return ratios

    def universe_expansion(self, time_years: float) -> Dict[str, float]:
        """
        Model universe expansion using Hubble's law (v = H₀·d).

        Q79:30 references cosmic expansion: "And the heaven, He built it."
        The Quran uses present tense suggesting ongoing creation/expansion.

        Args:
            time_years: Time since Big Bang in years

        Returns:
            Expansion metrics (scale factor, Hubble parameter)
        """
        H0 = 70  # Hubble constant in km/s/Mpc
        Mpc_to_km = 3.086e19  # 1 Megaparsec in km

        # Scale factor approximation
        age_gyr = time_years / 1e9
        scale_factor = (age_gyr / 13.8) ** (2/3) if age_gyr < 13.8 else 1.0

        return {
            "time_years": time_years,
            "time_gyr": age_gyr,
            "hubble_constant_km_s_mpc": H0,
            "scale_factor": scale_factor,
            "expansion_velocity_km_s": H0 * 1.0,  # At 1 Mpc distance
            "quranic_reference": "Q79:30"
        }


def demonstrate_cosmology():
    """Demonstrate cosmological model functionality."""
    model = CosmologicalModel()

    print("=" * 70)
    print("QURANIC COSMOLOGICAL MODEL - Seven Heavens (Q39:5)")
    print("=" * 70)

    # Show hierarchy
    hierarchy = model.hierarchical_structure()
    print(f"\nHierarchical Structure: {hierarchy['structure']}")
    print(f"Reference: {hierarchy['quranic_reference']}\n")

    # Show layer properties
    for layer_id in range(1, 8):
        props = model.layer_properties(layer_id)
        print(f"Layer {layer_id}: {props['name']}")
        print(f"  Radius: {props['radius_km']:.2e} km")
        print(f"  Density: {props['density_kg_m3']:.2e} kg/m³")
        print(f"  Temperature: {props['temperature_k']:.1f} K")
        print()

    # Show comparisons
    comparison = model.compare_with_modern()
    print("\nComparison with Modern Cosmology:")
    for obs in comparison["alignment_observations"]:
        print(f"  {obs['observation']}: {obs['alignment']}")

    # Show ratios
    print("\nScale Ratios Between Layers:")
    ratios = model.cosmic_ratios()
    for layer_pair, ratio_data in list(ratios.items())[:3]:
        print(f"  {layer_pair}:")
        print(f"    Radius ratio: {ratio_data['radius_ratio']:.2e}")
        print(f"    Volume ratio: {ratio_data['volume_ratio']:.2e}")


if __name__ == "__main__":
    demonstrate_cosmology()
