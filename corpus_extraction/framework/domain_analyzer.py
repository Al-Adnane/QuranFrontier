"""Domain Analyzer for extracting scientific content from Quranic verses"""
from typing import Dict, Optional, List


class DomainAnalyzer:
    """Extract scientific domain content from Quranic verses"""

    # Domain-specific keyword definitions
    PHYSICS_KEYWORDS = {
        "sky", "heavens", "stars", "cosmos", "gravity", "water", "heat",
        "light", "motion", "layers", "expanding", "universe", "celestial",
        "firmament", "dawn", "rays", "darkness"
    }

    BIOLOGY_KEYWORDS = {
        "seed", "sperm", "creation stages", "growth", "creatures", "genetics",
        "immunity", "cells", "life", "species", "embryo", "offspring", "living",
        "organism", "develop", "nature", "vegetation"
    }

    MEDICINE_KEYWORDS = {
        "healing", "cure", "medicine", "remedy", "disease", "health", "treatment",
        "harm", "honey", "ailment", "recovery", "physician", "therapy", "heal",
        "sick", "pain", "sickness"
    }

    ENGINEERING_KEYWORDS = {
        "build", "structure", "craft", "architecture", "vessels", "brass", "iron",
        "strength", "construction", "furnace", "forge", "created", "made", "wall",
        "ship", "foundation", "tower"
    }

    AGRICULTURE_KEYWORDS = {
        "plants", "crops", "soil", "rain", "gardens", "trees", "fruits", "harvest",
        "vegetation", "field", "water", "seed", "grow", "vegetation", "herb",
        "produce", "sprout", "grain"
    }

    def __init__(self, cache_layer=None):
        """Initialize with optional cache layer"""
        self.cache_layer = cache_layer

    def analyze_verse(self, verse_text: str, verse_key: str) -> Dict[str, Optional[Dict]]:
        """
        Analyze verse for all 5 domains.

        Args:
            verse_text: The text of the verse
            verse_key: The verse reference (e.g., "Q39:5")

        Returns:
            Dictionary with keys for each domain containing analysis or None
        """
        return {
            "physics": self._analyze_physics(verse_text, verse_key),
            "biology": self._analyze_biology(verse_text, verse_key),
            "medicine": self._analyze_medicine(verse_text, verse_key),
            "engineering": self._analyze_engineering(verse_text, verse_key),
            "agriculture": self._analyze_agriculture(verse_text, verse_key),
        }

    def _analyze_physics(self, verse_text: str, verse_key: str = None) -> Optional[Dict]:
        """Extract physics concepts (cosmology, forces, thermodynamics, optics, fluid dynamics)"""
        return self._analyze_domain(verse_text, self.PHYSICS_KEYWORDS, verse_key, "physics")

    def _analyze_biology(self, verse_text: str, verse_key: str = None) -> Optional[Dict]:
        """Extract biology concepts (genetics, immunity, cellular, ecosystems)"""
        return self._analyze_domain(verse_text, self.BIOLOGY_KEYWORDS, verse_key, "biology")

    def _analyze_medicine(self, verse_text: str, verse_key: str = None) -> Optional[Dict]:
        """Extract medicine concepts (pharmacology, pathophysiology, nutrition)"""
        return self._analyze_domain(verse_text, self.MEDICINE_KEYWORDS, verse_key, "medicine")

    def _analyze_engineering(self, verse_text: str, verse_key: str = None) -> Optional[Dict]:
        """Extract engineering concepts (structures, materials, mechanics)"""
        return self._analyze_domain(verse_text, self.ENGINEERING_KEYWORDS, verse_key, "engineering")

    def _analyze_agriculture(self, verse_text: str, verse_key: str = None) -> Optional[Dict]:
        """Extract agriculture concepts (soil, crops, irrigation, pests, climate)"""
        return self._analyze_domain(verse_text, self.AGRICULTURE_KEYWORDS, verse_key, "agriculture")

    def _analyze_domain(
        self,
        verse_text: str,
        keywords: set,
        verse_key: str = None,
        domain_name: str = None
    ) -> Optional[Dict]:
        """
        Generic domain analysis method.

        Args:
            verse_text: The verse text to analyze
            keywords: Set of keywords for the domain
            verse_key: Optional verse reference
            domain_name: Optional domain name for inferred principles

        Returns:
            Dictionary with analysis results or None if no keywords found
        """
        # Convert verse text to lowercase for keyword matching
        verse_lower = verse_text.lower()

        # Find matching keywords
        found_concepts = []
        for keyword in keywords:
            if keyword.lower() in verse_lower:
                found_concepts.append(keyword)

        # Return None if no concepts found
        if not found_concepts:
            return None

        # Calculate confidence score
        confidence = self._calculate_confidence(found_concepts, verse_text)

        # Infer scientific principles based on found concepts
        principles = self._infer_principles(found_concepts, domain_name)

        # Prepare references
        references = [verse_key] if verse_key else []

        return {
            "concepts": found_concepts,
            "principles": principles,
            "references": references,
            "confidence": confidence,
        }

    def _calculate_confidence(self, concepts: List[str], verse_text: str) -> float:
        """
        Calculate confidence score based on keyword matches.

        Base: 0.5
        +0.1 for each keyword match (max +0.3, so max 3 matches)
        +0.2 if multiple distinct concepts found
        Final: min(confidence, 1.0)
        """
        confidence = 0.5

        # Add points for keyword matches (up to 3 matches)
        keyword_bonus = min(len(concepts) * 0.1, 0.3)
        confidence += keyword_bonus

        # Add bonus if multiple distinct concepts found
        if len(concepts) > 1:
            confidence += 0.2

        # Cap at 1.0
        return min(confidence, 1.0)

    def _infer_principles(self, concepts: List[str], domain_name: str) -> List[str]:
        """
        Infer scientific principles based on found concepts.

        This method generates principle descriptions based on the keywords found.
        """
        principles = []

        if not concepts:
            return principles

        # Map concept keywords to potential scientific principles
        principle_map = {
            # Physics principles
            "sky": "Celestial mechanics and atmospheric composition",
            "heavens": "Cosmological structure and celestial bodies",
            "stars": "Stellar phenomena and astronomical observations",
            "gravity": "Gravitational forces and mass attraction",
            "expanding": "Cosmic expansion and big bang theory",
            "light": "Optics and electromagnetic radiation",
            "heat": "Thermodynamics and energy transfer",
            "motion": "Classical mechanics and kinetics",
            "water": "Fluid dynamics and hydrodynamics",
            "layers": "Atmospheric or structural stratification",

            # Biology principles
            "seed": "Germination and plant biology",
            "sperm": "Reproductive biology and genetics",
            "growth": "Developmental biology and ontogeny",
            "creatures": "Zoology and biodiversity",
            "genetics": "Heredity and molecular biology",
            "immunity": "Immunology and immune systems",
            "cells": "Cell biology and histology",
            "life": "Biology and life sciences",
            "develop": "Embryology and growth patterns",

            # Medicine principles
            "healing": "Medical treatment and recovery",
            "cure": "Therapeutic interventions",
            "medicine": "Pharmacology and medical science",
            "remedy": "Treatment modalities",
            "disease": "Pathophysiology and medical conditions",
            "health": "Health sciences and wellness",
            "treatment": "Clinical medicine",
            "honey": "Natural remedies and nutritional science",

            # Engineering principles
            "build": "Construction and structural engineering",
            "structure": "Structural mechanics",
            "craft": "Engineering design and manufacturing",
            "brass": "Materials science and metallurgy",
            "iron": "Metallurgy and material properties",
            "strength": "Mechanical strength and durability",
            "vessel": "Naval engineering and design",

            # Agriculture principles
            "plants": "Botany and plant science",
            "crops": "Agronomy and crop science",
            "soil": "Soil science and pedology",
            "rain": "Hydrology and precipitation",
            "gardens": "Horticulture and garden design",
            "trees": "Dendrology and forestry",
            "harvest": "Agricultural practices and production",
            "irrigation": "Water management in agriculture",
        }

        # Collect principles from found concepts
        found_principles = set()
        for concept in concepts:
            if concept.lower() in principle_map:
                found_principles.add(principle_map[concept.lower()])

        return list(found_principles)
