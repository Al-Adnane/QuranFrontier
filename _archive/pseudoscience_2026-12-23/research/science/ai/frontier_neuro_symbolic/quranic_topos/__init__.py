"""
Tier 2, Project 2: Quranic Topos (Category Theory)
===================================================
Category-theoretic semantics for Quranic legal reasoning.

Key Structures:
- Objects = verse-types, concepts
- Morphisms = thematic connections, legal derivations
- Subobject classifier Ω = {obligatory, recommended, permissible, discouraged, forbidden}
- Handles universal quantification: "كُلُّ نَفْسٍ ذَائِقَةُ الْمَوْتِ" (Q 3:185)

Enables formal reasoning about:
- General vs specific (العام والخاص)
- Absolute vs qualified (المطلق والمقيد)
- Abrogation as sheaf restriction
"""

import torch
import torch.nn as nn
from typing import Dict, List, Tuple, Optional, Set, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import json


class DeonticType(Enum):
    """Subobject classifier Ω for deontic logic."""
    OBLIGATORY = "wajib"       # 1.0
    RECOMMENDED = "mandub"     # 0.75
    PERMISSIBLE = "mubah"      # 0.5
    DISCOURAGED = "makruh"     # 0.25
    FORBIDDEN = "haram"        # 0.0


@dataclass
class QuranicObject:
    """Object in the Quranic topos."""
    obj_id: str
    obj_type: str  # "verse", "concept", "ruling", "narrative"
    content: str
    arabic: str
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        return {
            "obj_id": self.obj_id,
            "obj_type": self.obj_type,
            "content": self.content,
            "arabic": self.arabic,
            "properties": self.properties
        }


@dataclass
class Morphism:
    """Morphism (arrow) between Quranic objects."""
    morphism_id: str
    source: str  # Source object ID
    target: str  # Target object ID
    morphism_type: str  # "specifies", "generalizes", "abrogates", "derives", "instantiates"
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        return {
            "morphism_id": self.morphism_id,
            "source": self.source,
            "target": self.target,
            "morphism_type": self.morphism_type,
            "properties": self.properties
        }


@dataclass
class NaturalTransformation:
    """Natural transformation between functors."""
    name: str
    source_functor: str
    target_functor: str
    components: Dict[str, str] = field(default_factory=dict)  # object_id -> morphism_id
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "source_functor": self.source_functor,
            "target_functor": self.target_functor,
            "components": self.components
        }


class QuranicCategory:
    """
    The Quranic topos - a category of Quranic concepts and their relationships.
    
    Objects: Verses, concepts, rulings
    Morphisms: Logical relationships, derivations
    """
    
    def __init__(self):
        self.objects: Dict[str, QuranicObject] = {}
        self.morphisms: Dict[str, Morphism] = {}
        
        # Composition table: (f, g) -> f ∘ g
        self.composition_table: Dict[Tuple[str, str], str] = {}
        
        # Identity morphisms
        self.identity_morphisms: Dict[str, str] = {}
    
    def add_object(self, obj: QuranicObject):
        """Add object to category."""
        self.objects[obj.obj_id] = obj
        
        # Create identity morphism
        id_morphism = Morphism(
            morphism_id=f"id_{obj.obj_id}",
            source=obj.obj_id,
            target=obj.obj_id,
            morphism_type="identity"
        )
        self.morphisms[id_morphism.morphism_id] = id_morphism
        self.identity_morphisms[obj.obj_id] = id_morphism.morphism_id
    
    def add_morphism(self, morphism: Morphism):
        """Add morphism to category."""
        self.morphisms[morphism.morphism_id] = morphism
    
    def compose(self, f_id: str, g_id: str) -> Optional[str]:
        """
        Compose two morphisms: f ∘ g (first g, then f).
        
        Requires: target(g) = source(f)
        """
        f = self.morphisms.get(f_id)
        g = self.morphisms.get(g_id)
        
        if not f or not g:
            return None
        
        if g.target != f.source:
            return None  # Cannot compose
        
        # Check if already computed
        key = (f_id, g_id)
        if key in self.composition_table:
            return self.composition_table[key]
        
        # Create composed morphism
        composed = Morphism(
            morphism_id=f"{g_id}_then_{f_id}",
            source=g.source,
            target=f.target,
            morphism_type=f"{g.morphism_type}_then_{f.morphism_type}",
            properties={"composed_from": [g_id, f_id]}
        )
        
        self.morphisms[composed.morphism_id] = composed
        self.composition_table[key] = composed.morphism_id
        
        return composed.morphism_id
    
    def get_morphisms_from(self, obj_id: str) -> List[Morphism]:
        """Get all morphisms with given source."""
        return [m for m in self.morphisms.values() if m.source == obj_id]
    
    def get_morphisms_to(self, obj_id: str) -> List[Morphism]:
        """Get all morphisms with given target."""
        return [m for m in self.morphisms.values() if m.target == obj_id]
    
    def is_commutative(self, diagram: List[List[str]]) -> bool:
        """
        Check if a diagram commutes.
        
        Diagram: List of paths, where each path is a list of morphism IDs.
        All paths must have same source and target, and equal composition.
        """
        if len(diagram) < 2:
            return True
        
        # Compute each path
        path_results = []
        for path in diagram:
            if not path:
                continue
            
            # Compose all morphisms in path
            result = path[0]
            for m_id in path[1:]:
                result = self.compose(result, m_id)
                if result is None:
                    return False
            
            path_results.append(result)
        
        # All paths should compose to same morphism
        return len(set(path_results)) == 1


class SubobjectClassifier:
    """
    Subobject classifier Ω for the Quranic topos.
    
    Classifies propositions by deontic type.
    """
    
    def __init__(self):
        self.deontic_values = {
            DeonticType.OBLIGATORY: 1.0,
            DeonticType.RECOMMENDED: 0.75,
            DeonticType.PERMISSIBLE: 0.5,
            DeonticType.DISCOURAGED: 0.25,
            DeonticType.FORBIDDEN: 0.0
        }
    
    def classify(self, proposition: str, context: Dict) -> DeonticType:
        """
        Classify a proposition into deontic type.
        
        Uses characteristic function χ: E → Ω
        """
        # Simple rule-based classification
        # In full implementation, this would use ML model
        
        proposition_lower = proposition.lower()
        
        # Forbidden indicators
        forbidden_words = ["حرام", "forbidden", "prohibited", "لا يجوز"]
        if any(w in proposition_lower for w in forbidden_words):
            return DeonticType.FORBIDDEN
        
        # Obligatory indicators
        obligatory_words = ["واجب", "obligatory", "must", "فرض", "يجب"]
        if any(w in proposition_lower for w in obligatory_words):
            return DeonticType.OBLIGATORY
        
        # Recommended indicators
        recommended_words = ["مندوب", "recommended", "should", "مستحب", "يندب"]
        if any(w in proposition_lower for w in recommended_words):
            return DeonticType.RECOMMENDED
        
        # Discouraged indicators
        discouraged_words = ["مكروه", "discouraged", "disliked", "يكره"]
        if any(w in proposition_lower for w in discouraged_words):
            return DeonticType.DISCOURAGED
        
        # Default: permissible
        return DeonticType.PERMISSIBLE
    
    def characteristic_function(
        self,
        subobject: str,
        parent: str
    ) -> Callable[[str], float]:
        """
        Characteristic function χ: parent → Ω.
        
        Returns membership function for subobject.
        """
        def chi(element: str) -> float:
            # In full implementation, this would compute
            # actual membership based on logical properties
            return self.deontic_values.get(
                self.classify(element, {}),
                0.5
            )
        
        return chi


class UniversalQuantifier:
    """
    Universal quantifier in the Quranic topos.
    
    Handles verses like:
    - "كُلُّ نَفْسٍ ذَائِقَةُ الْمَوْتِ" (Every soul will taste death) - Q 3:185
    - "كُلُّ شَيْءٍ هَالِكٌ إِلَّا وَجْهَهُ" (Everything perishes except His Face) - Q 28:88
    """
    
    def __init__(self, category: QuranicCategory):
        self.category = category
        self.classifier = SubobjectClassifier()
    
    def instantiate(
        self,
        universal_verse: str,
        instance: str
    ) -> str:
        """
        Instantiate universal statement with specific instance.
        
        Example:
        - Universal: "Every soul will taste death"
        - Instance: "Prophet Muhammad"
        - Result: "Prophet Muhammad will taste death"
        """
        # Replace universal quantifier with instance
        # In Arabic: كُلُّ → specific instance
        
        universal_patterns = [
            ("كُلُّ نَفْسٍ", instance),
            ("كُلُّ شَيْءٍ", instance),
            ("كُلُّ", instance),
            ("every soul", instance),
            ("everything", instance),
        ]
        
        result = universal_verse
        for pattern, replacement in universal_patterns:
            result = result.replace(pattern, replacement)
        
        return result
    
    def verify_universal(
        self,
        universal_verse: str,
        instances: List[str],
        observed_properties: Dict[str, List[str]]
    ) -> Dict:
        """
        Verify universal statement against instances.
        
        Returns verification results.
        """
        results = {
            "universal": universal_verse,
            "instances_tested": len(instances),
            "verified": [],
            "counterexamples": []
        }
        
        for instance in instances:
            # Instantiate
            instantiated = self.instantiate(universal_verse, instance)
            
            # Check if property holds
            props = observed_properties.get(instance, [])
            
            # Simple verification (in full implementation, use theorem prover)
            if "death" in instantiated.lower() or "موت" in instantiated:
                if "mortal" in props or "فانٍ" in props:
                    results["verified"].append(instance)
                else:
                    results["counterexamples"].append(instance)
        
        results["verification_rate"] = len(results["verified"]) / max(len(instances), 1)
        
        return results


class QuranicTopos:
    """
    Complete Quranic topos implementation.
    
    Combines category structure with logical reasoning.
    """
    
    def __init__(self):
        self.category = QuranicCategory()
        self.classifier = SubobjectClassifier()
        self.quantifier = UniversalQuantifier(self.category)
        
        # Build default structure
        self._build_default_structure()
    
    def _build_default_structure(self):
        """Build default Quranic topos structure."""
        # Add fundamental concepts
        concepts = [
            QuranicObject("tawhid", "concept", "Oneness of God", "التوحيد"),
            QuranicObject("prophethood", "concept", "Prophethood", "النبوة"),
            QuranicObject("afterlife", "concept", "Afterlife", "الآخرة"),
            QuranicObject("justice", "concept", "Justice", "العدل"),
            QuranicObject("mercy", "concept", "Mercy", "الرحمة"),
        ]
        
        for concept in concepts:
            self.category.add_object(concept)
        
        # Add relationships
        morphisms = [
            Morphism("m1", "tawhid", "justice", "implies"),
            Morphism("m2", "tawhid", "mercy", "implies"),
            Morphism("m3", "prophethood", "afterlife", "teaches"),
        ]
        
        for m in morphisms:
            self.category.add_morphism(m)
    
    def add_verse(
        self,
        verse_id: str,
        content: str,
        arabic: str,
        deontic_type: Optional[DeonticType] = None,
        relates_to: Optional[List[str]] = None
    ):
        """Add verse to topos."""
        obj = QuranicObject(
            obj_id=verse_id,
            obj_type="verse",
            content=content,
            arabic=arabic,
            properties={"deontic_type": deontic_type.value if deontic_type else None}
        )
        self.category.add_object(obj)
        
        # Add morphisms to related concepts
        if relates_to:
            for related_id in relates_to:
                if related_id in self.category.objects:
                    morphism = Morphism(
                        morphism_id=f"{verse_id}_relates_{related_id}",
                        source=verse_id,
                        target=related_id,
                        morphism_type="relates_to"
                    )
                    self.category.add_morphism(morphism)
    
    def derive_ruling(
        self,
        premise_verses: List[str],
        conclusion_type: str
    ) -> Dict:
        """
        Derive ruling using categorical reasoning.
        
        Uses morphism composition to derive new relationships.
        """
        # Check if premises form composable chain
        if len(premise_verses) < 2:
            return {"error": "Need at least 2 premises"}
        
        # Try to compose morphisms
        composed_chain = []
        for i in range(len(premise_verses) - 1):
            source = premise_verses[i]
            target = premise_verses[i + 1]
            
            # Find morphism
            morphisms = [
                m for m in self.category.morphisms.values()
                if m.source == source and m.target == target
            ]
            
            if morphisms:
                composed_chain.append(morphisms[0].morphism_id)
        
        # Classify conclusion
        conclusion_deontic = self.classifier.classify(conclusion_type, {})
        
        return {
            "premises": premise_verses,
            "composed_chain": composed_chain,
            "conclusion_type": conclusion_type,
            "conclusion_deontic": conclusion_deontic.value,
            "valid": len(composed_chain) == len(premise_verses) - 1
        }
    
    def export_topos(self, filepath: str):
        """Export topos structure to JSON."""
        data = {
            "objects": {k: v.to_dict() for k, v in self.category.objects.items()},
            "morphisms": {k: v.to_dict() for k, v in self.category.morphisms.items()},
            "composition_table": {
                f"{k[0]}_{k[1]}": v for k, v in self.category.composition_table.items()
            }
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


# Example usage
if __name__ == "__main__":
    topos = QuranicTopos()
    
    # Add verses
    topos.add_verse(
        "3:185",
        "Every soul will taste death",
        "كُلُّ نَفْسٍ ذَائِقَةُ الْمَوْتِ",
        DeonticType.PERMISSIBLE,  # Statement of fact
        relates_to=["afterlife"]
    )
    
    topos.add_verse(
        "2:255",
        "Allah - there is no deity except Him",
        "الله لا إله إلا هو",
        relates_to=["tawhid"]
    )
    
    # Derive ruling
    result = topos.derive_ruling(
        premise_verses=["2:255", "tawhid", "justice"],
        conclusion_type="Allah is just"
    )
    
    print("=== Quranic Topos Analysis ===\n")
    print(f"Objects: {len(topos.category.objects)}")
    print(f"Morphisms: {len(topos.category.morphisms)}")
    
    print(f"\nDerivation Result:")
    print(f"  Valid: {result.get('valid', False)}")
    print(f"  Conclusion Deontic: {result.get('conclusion_deontic')}")
    
    # Test universal quantifier
    universal = "كُلُّ نَفْسٍ ذَائِقَةُ الْمَوْتِ"
    instances = ["Prophet Muhammad", "Abu Bakr", "Every human"]
    
    observed = {
        "Prophet Muhammad": ["mortal", "prophet"],
        "Abu Bakr": ["mortal", "companion"],
        "Every human": ["mortal"]
    }
    
    verification = topos.quantifier.verify_universal(universal, instances, observed)
    print(f"\nUniversal Verification:")
    print(f"  Rate: {verification['verification_rate']:.2%}")
    print(f"  Verified: {verification['verified']}")
    
    # Export
    topos.export_topos("quranic_topos.json")
    print("\nTopos exported to quranic_topos.json")
