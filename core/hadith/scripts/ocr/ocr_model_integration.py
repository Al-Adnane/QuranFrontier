"""
OCR Integration Module - Connects OCR output to Tier 1-3 Models
=================================================================

This module bridges the gap between raw OCR extractions and the
advanced reasoning models implemented in the Ensemble Roadmap.

Data Flow:
  OCR Text → Enhanced Extraction → Model-Specific Formats → Model Training/Inference
  
Integrations:
  1. Isnad GNN ← Narrator chains from OCR
  2. Deontic Checker ← Legal rulings from OCR
  3. Temporal Graph ← Naskh references from OCR
  4. Ijma Monitor ← Scholarly opinions from OCR
  5. Quantum Tafsir ← Interpretation variants from OCR
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class OCRIntegrationResult:
    """Result of integrating OCR data with models"""
    extractions_loaded: int
    isnad_chains_created: int
    deontic_claims_created: int
    temporal_events_created: int
    tafsir_interpretations_created: int
    files_generated: List[str]
    
    def to_dict(self) -> dict:
        return {
            "extractions_loaded": self.extractions_loaded,
            "isnad_chains_created": self.isnad_chains_created,
            "deontic_claims_created": self.deontic_claims_created,
            "temporal_events_created": self.temporal_events_created,
            "tafsir_interpretations_created": self.tafsir_interpretations_created,
            "files_generated": self.files_generated
        }


class OCRModelIntegrator:
    """
    Integrates OCR extractions with Tier 1-3 models.
    
    Converts extracted mathematical formulations into model-ready formats.
    """
    
    def __init__(
        self,
        extractions_path: str = "hadith/data/extracted_knowledge/mathematical_extractions.json",
        output_dir: str = "hadith/data/model_ready_data"
    ):
        self.extractions_path = Path(extractions_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.extractions = []
        self.isnad_data = []
        self.deontic_data = []
        self.temporal_data = []
        self.tafsir_data = []
    
    def load_extractions(self) -> bool:
        """Load mathematical extractions from OCR"""
        if not self.extractions_path.exists():
            logger.error(f"Extractions file not found: {self.extractions_path}")
            return False
        
        with open(self.extractions_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.extractions = data.get("extractions", [])
        logger.info(f"Loaded {len(self.extractions)} extractions")
        return True
    
    def process_for_isnad_gnn(self) -> List[Dict]:
        """
        Process extractions for Isnad GNN model.
        
        Extracts narrator chains and converts to graph format.
        """
        isnad_chains = []
        
        for ext in self.extractions:
            if ext.get("category") in ["grading", "narrator_evaluation", "connectivity"]:
                graph_rep = ext.get("graph_representation")
                if graph_rep and graph_rep.get("nodes"):
                    chain = {
                        "hadith_id": ext["id"],
                        "narrators": graph_rep["nodes"],
                        "edges": graph_rep.get("edges", []),
                        "grade": ext.get("subcategory") if ext["category"] == "grading" else None,
                        "source_book": ext["source_book"],
                        "confidence": ext.get("confidence", 0.5)
                    }
                    isnad_chains.append(chain)
        
        self.isnad_data = isnad_chains
        
        # Save to file
        output_file = self.output_dir / "isnad_chains.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                "chains": isnad_chains,
                "total_count": len(isnad_chains)
            }, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Created {len(isnad_chains)} isnad chains")
        return isnad_chains
    
    def process_for_deontic_checker(self) -> List[Dict]:
        """
        Process extractions for Z3 Deontic Consistency Checker.
        
        Extracts legal rulings and converts to deontic claims.
        """
        deontic_claims = []
        
        # Grade to deontic mode mapping
        grade_to_deontic = {
            "sahih": "wajib",
            "hasan": "mandub",
            "daif": "makruh",
            "mawdu": "haram",
            "munkar": "haram"
        }
        
        for ext in self.extractions:
            if ext["category"] == "grading":
                subcategory = ext.get("subcategory", "")
                deontic_mode = grade_to_deontic.get(subcategory, "mubah")
                
                claim = {
                    "claim_id": ext["id"],
                    "action": f"accept_hadith_{ext['id']}",
                    "deontic_mode": deontic_mode,
                    "source": ext["source_book"],
                    "conditions": [],
                    "confidence": ext.get("confidence", 0.5),
                    "arabic_text": ext.get("arabic_text", "")[:200]
                }
                deontic_claims.append(claim)
            
            elif ext["category"] == "logical_operations":
                # Handle naskh (abrogation) claims
                if "naskh" in ext.get("subcategory", ""):
                    claim = {
                        "claim_id": ext["id"],
                        "action": f"abrogation_{ext['id']}",
                        "deontic_mode": "wajib",  # Naskh is established fact
                        "source": ext["source_book"],
                        "naskh_status": "abrogated_ruling",
                        "confidence": ext.get("confidence", 0.5)
                    }
                    deontic_claims.append(claim)
        
        self.deontic_data = deontic_claims
        
        # Save to file
        output_file = self.output_dir / "deontic_claims.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                "claims": deontic_claims,
                "total_count": len(deontic_claims)
            }, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Created {len(deontic_claims)} deontic claims")
        return deontic_claims
    
    def process_for_temporal_graph(self) -> List[Dict]:
        """
        Process extractions for Temporal Revelation Graph.
        
        Extracts temporal references and naskh events.
        """
        temporal_events = []
        
        for ext in self.extractions:
            if "naskh" in ext.get("category", "") or "naskh" in ext.get("subcategory", ""):
                event = {
                    "event_id": f"naskh_{ext['id']}",
                    "verse_id": "",  # Would need extraction
                    "surah": 0,
                    "verse": 0,
                    "timestamp": 0.0,  # Would need extraction
                    "location": "unknown",
                    "asbab_category": "legal",
                    "historical_context": ext.get("arabic_text", "")[:200],
                    "related_concepts": ["naskh", "abrogation"]
                }
                temporal_events.append(event)
        
        self.temporal_data = temporal_events
        
        # Save to file
        output_file = self.output_dir / "temporal_events.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                "events": temporal_events,
                "total_count": len(temporal_events)
            }, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Created {len(temporal_events)} temporal events")
        return temporal_events
    
    def process_for_ijma_monitor(self) -> List[Dict]:
        """
        Process extractions for Ijma Consensus Monitor.
        
        Extracts scholarly opinions and interpretations.
        """
        tafsir_interpretations = []
        
        # Group extractions by topic to find scholarly differences
        topic_scholars = {}
        
        for ext in self.extractions:
            if ext["category"] == "narrator_evaluation":
                # Extract scholar name from text (simplified)
                scholar = "Unknown Scholar"  # Would need NER
                interpretation_type = ext.get("subcategory", "literal")
                
                interpretation = {
                    "tafsir_id": f"tafsir_{ext['id']}",
                    "verse_id": "",  # Would need extraction
                    "scholar": scholar,
                    "scholar_death_year": 0,  # Would need extraction
                    "school": "sunni",  # Default
                    "interpretation_text": ext.get("arabic_text", "")[:300],
                    "arabic_text": ext.get("arabic_text", ""),
                    "interpretation_type": interpretation_type
                }
                tafsir_interpretations.append(interpretation)
        
        self.tafsir_data = tafsir_interpretations
        
        # Save to file
        output_file = self.output_dir / "tafsir_interpretations.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                "interpretations": tafsir_interpretations,
                "total_count": len(tafsir_interpretations)
            }, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Created {len(tafsir_interpretations)} tafsir interpretations")
        return tafsir_interpretations
    
    def process_for_quantum_tafsir(self) -> List[Dict]:
        """
        Process extractions for Quantum Tafsir model.
        
        Extracts interpretation variants for superposition modeling.
        """
        quantum_states = []
        
        # Group by verse to create superposition states
        verse_interpretations = {}
        
        for ext in self.extractions:
            if ext["category"] in ["logical_operations", "probability_certainty"]:
                # Create basis state
                basis = ext.get("subcategory", "literal")
                
                state = {
                    "verse_id": f"ocr_{ext['id']}",
                    "scholar": ext["source_book"],
                    "school": "classical",
                    "amplitudes": {
                        basis: 1.0  # Simplified amplitude
                    }
                }
                quantum_states.append(state)
        
        # Save to file
        output_file = self.output_dir / "quantum_tafsir_states.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                "states": quantum_states,
                "total_count": len(quantum_states)
            }, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Created {len(quantum_states)} quantum tafsir states")
        return quantum_states
    
    def run_full_integration(self) -> OCRIntegrationResult:
        """
        Run complete integration pipeline.
        
        Processes OCR extractions for all compatible models.
        """
        # Load extractions
        if not self.load_extractions():
            return OCRIntegrationResult(
                extractions_loaded=0,
                isnad_chains_created=0,
                deontic_claims_created=0,
                temporal_events_created=0,
                tafsir_interpretations_created=0,
                files_generated=[]
            )
        
        # Process for each model
        self.process_for_isnad_gnn()
        self.process_for_deontic_checker()
        self.process_for_temporal_graph()
        self.process_for_ijma_monitor()
        self.process_for_quantum_tafsir()
        
        # Collect generated files
        files_generated = [
            str(self.output_dir / f) for f in [
                "isnad_chains.json",
                "deontic_claims.json",
                "temporal_events.json",
                "tafsir_interpretations.json",
                "quantum_tafsir_states.json"
            ]
        ]
        
        return OCRIntegrationResult(
            extractions_loaded=len(self.extractions),
            isnad_chains_created=len(self.isnad_data),
            deontic_claims_created=len(self.deontic_data),
            temporal_events_created=len(self.temporal_data),
            tafsir_interpretations_created=len(self.tafsir_data),
            files_generated=files_generated
        )


def main():
    """Main integration pipeline"""
    print("=" * 60)
    print("OCR TO MODEL INTEGRATION")
    print("Connecting OCR extractions to Tier 1-3 models")
    print("=" * 60)
    print()
    
    integrator = OCRModelIntegrator()
    result = integrator.run_full_integration()
    
    print()
    print("=" * 60)
    print("INTEGRATION COMPLETE")
    print("=" * 60)
    print(f"Extractions loaded: {result.extractions_loaded}")
    print(f"Isnad chains created: {result.isnad_chains_created}")
    print(f"Deontic claims created: {result.deontic_claims_created}")
    print(f"Temporal events created: {result.temporal_events_created}")
    print(f"Tafsir interpretations created: {result.tafsir_interpretations_created}")
    print()
    print("Generated files:")
    for f in result.files_generated:
        print(f"  - {f}")
    print("=" * 60)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    main()
