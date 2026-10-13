"""
UNIFIED INTEGRATION LAYER

Integrates all hadith mathematical models into a single cohesive system:
- Core models (transformer, authentication, isnad_analysis)
- Advanced enhancements (all 15 enhancements)
- Data pipelines (OCR, extraction)
- API layer

Author: QuranFrontier Team
Date: March 16, 2026
"""

import os
import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, field, asdict
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# ============================================================================
# FALLBACK EMBEDDING MODEL
# ============================================================================

class _FallbackEmbeddingModel:
    """Numpy-only embedding model used when pandas/torch unavailable."""
    def __init__(self, dim: int = 128):
        self.dim = dim
        self._rng = np.random.default_rng(42)

    def encode(self, text: str) -> np.ndarray:
        # Deterministic hash-based embedding (no ML required)
        seed = hash(text) % (2**32)
        rng = np.random.default_rng(seed)
        return rng.random(self.dim).astype(np.float32)

    def encode_batch(self, texts: list) -> np.ndarray:
        return np.stack([self.encode(t) for t in texts])


# ============================================================================
# UNIFIED DATA MODELS
# ============================================================================

@dataclass
class UnifiedHadith:
    """Unified hadith representation across all models"""
    id: str
    collection: str
    book_number: int
    hadith_number: int
    arabic_text: str
    english_text: str
    grade: str
    authenticity_prob: float
    isnad_narrators: List[Dict[str, Any]]
    themes: List[str]
    quran_references: List[Tuple[int, int]]
    
    # Advanced model outputs
    embedding: Optional[np.ndarray] = None
    anomaly_score: Optional[float] = None
    topic_assignment: Optional[int] = None
    lstm_prediction: Optional[float] = None
    ensemble_prediction: Optional[float] = None
    explanation: Optional[Dict[str, Any]] = None
    uncertainty: Optional[Dict[str, float]] = None
    blockchain_hash: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UnifiedHadith':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class UnifiedNarrator:
    """Unified narrator representation"""
    id: str
    name: str
    generation: int
    reliability_score: float
    evaluations: List[Dict[str, Any]]
    connections: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class IntegratedAnalysisResult:
    """Result from integrated analysis"""
    hadith_id: str
    timestamp: str
    core_analysis: Dict[str, Any]
    advanced_analysis: Dict[str, Any]
    integrated_score: float
    confidence: float
    explanations: List[str]
    recommendations: List[str]


# ============================================================================
# UNIFIED MODEL INTEGRATION
# ============================================================================

class UnifiedModelIntegrator:
    """
    Integrates all mathematical models into unified pipeline
    
    Coordinates:
    - Core models (transformer, authentication, isnad)
    - Advanced enhancements (15 enhancements)
    - Data sources (OCR, extractions)
    - Output generation
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._default_config()
        self.models = {}
        self.results = {}
        self.unified_hadiths = {}
        
        logger.info("Unified Model Integrator initialized")
    
    def _default_config(self) -> Dict[str, Any]:
        """Default configuration"""
        _base = Path(__file__).resolve().parents[3]   # core/hadith
        return {
            'data_dir': str(_base / 'data'),
            'output_dir': str(_base / 'data' / 'integrated'),
            'enable_core_models': True,
            'enable_advanced_models': True,
            'enable_blockchain': True,
            'enable_uncertainty': True,
            'ensemble_weights': {
                'bayesian': 0.3,
                'lstm': 0.2,
                'ensemble': 0.3,
                'transfer': 0.2
            }
        }
    
    def load_core_models(self):
        """Load core mathematical models"""
        logger.info("Loading core models...")
        
        try:
            # Import core models with correct path
            import sys
            sys.path.insert(0, str(Path(__file__).parent.parent))
            
            from src.hadith_math.transformer import HadithMathematicalTransformer
            from src.hadith_math.authentication import HadithGrader
            from src.hadith_math.isnad_analysis import IsnadGraphAnalyzer
            
            # Initialize
            self.models['transformer'] = HadithMathematicalTransformer()
            self.models['grader'] = HadithGrader()
            self.models['core_available'] = True
            
            logger.info("Core models loaded successfully")
            
        except ImportError as e:
            logger.warning(f"Could not load core models: {e}")
            self.models['core_available'] = False
    
    def load_advanced_models(self):
        """Load advanced enhancement models"""
        logger.info("Loading advanced models...")

        # Always provide a fallback embedding model
        self.models['embedding'] = _FallbackEmbeddingModel()

        try:
            # Import from complete_all_15_enhancements
            import sys
            sys.path.append('hadith/scripts')
            
            from complete_all_15_enhancements import (
                HadithEmbeddingModel,
                CausalInferenceModel,
                AnomalyDetectionModel,
                TopicModelingModel,
                SequenceModelingLSTM,
                EnsembleModel,
                ExplainableAI,
                ActiveLearningFramework,
                KnowledgeGraphCompletion,
                TimeSeriesAnalysis,
                BlockchainIsnad,
                FederatedLearning,
                TransferLearning,
                UncertaintyQuantification,
                MultiTaskLearning
            )
            
            # Initialize all 15
            self.models['embedding'] = HadithEmbeddingModel()
            self.models['causal'] = CausalInferenceModel()
            self.models['anomaly'] = AnomalyDetectionModel()
            self.models['topic'] = TopicModelingModel()
            self.models['lstm'] = SequenceModelingLSTM()
            self.models['ensemble'] = EnsembleModel()
            self.models['xai'] = ExplainableAI()
            self.models['kg'] = KnowledgeGraphCompletion()
            self.models['time_series'] = TimeSeriesAnalysis()
            self.models['blockchain'] = BlockchainIsnad()
            self.models['federated'] = FederatedLearning()
            self.models['transfer'] = TransferLearning()
            self.models['uncertainty'] = UncertaintyQuantification()
            self.models['multi_task'] = MultiTaskLearning()
            
            # Active learning needs a model
            self.models['active_learning'] = ActiveLearningFramework(
                self.models.get('lstm')
            )
            
            logger.info("Advanced models loaded successfully")
            
        except ImportError as e:
            logger.warning(f"Could not load advanced models: {e}")
            self.models['advanced_available'] = False
    
    def create_unified_hadith(self, hadith_data: Dict[str, Any]) -> UnifiedHadith:
        """Create unified hadith from raw data"""
        
        # Extract core fields
        unified = UnifiedHadith(
            id=hadith_data.get('id', f'hadith_{np.random.randint(10000)}'),
            collection=hadith_data.get('collection', 'Unknown'),
            book_number=hadith_data.get('book', 1),
            hadith_number=hadith_data.get('hadith_number', 0),
            arabic_text=hadith_data.get('matn', {}).get('arabic', ''),
            english_text=hadith_data.get('matn', {}).get('english', ''),
            grade=hadith_data.get('grade', 'Unknown'),
            authenticity_prob=hadith_data.get('authenticity_prob', 0.5),
            isnad_narrators=hadith_data.get('isnad', {}).get('narrators', []),
            themes=hadith_data.get('matn', {}).get('themes', []),
            quran_references=hadith_data.get('quran_references', [])
        )
        
        self.unified_hadiths[unified.id] = unified
        
        return unified
    
    def run_integrated_analysis(self, hadith: UnifiedHadith) -> IntegratedAnalysisResult:
        """Run all available models on a hadith"""
        logger.info(f"Running integrated analysis on {hadith.id}...")
        
        core_results = {}
        advanced_results = {}
        predictions = []
        explanations = []
        
        # Core Models
        if self.config.get('enable_core_models') and self.models.get('grader'):
            try:
                # Grade prediction
                grade_result = self.models['grader'].grade_hadith(
                    collection=hadith.collection,
                    chain_strength=hadith.authenticity_prob,
                    chains=[(hadith.id, hadith.authenticity_prob)],
                    matn_text=hadith.arabic_text
                )
                core_results['grade'] = str(grade_result[0]) if grade_result else 'Unknown'
                core_results['grade_confidence'] = float(grade_result[1]) if grade_result else 0.5
                predictions.append(grade_result[1] if grade_result else 0.5)
                explanations.append(f"Core grade: {core_results['grade']}")
            except Exception as e:
                logger.warning(f"Core model error: {e}")
                core_results['error'] = str(e)
        
        # Advanced Models
        if self.config.get('enable_advanced_models'):
            # Embedding
            if self.models.get('embedding'):
                try:
                    self.models['embedding'].create_hadith_vectors([{
                        'id': hadith.id,
                        'authenticity_prob': hadith.authenticity_prob,
                        'isnad': {'narrators': hadith.isnad_narrators},
                        'matn': {'arabic': hadith.arabic_text}
                    }])
                    hadith.embedding = self.models['embedding'].hadith_vectors.get(hadith.id)
                    advanced_results['embedding_created'] = hadith.embedding is not None
                except Exception as e:
                    logger.warning(f"Embedding error: {e}")
            
            # Anomaly Detection
            if self.models.get('anomaly'):
                try:
                    self.models['anomaly'].detect_anomalies([{
                        'id': hadith.id,
                        'authenticity_prob': hadith.authenticity_prob,
                        'isnad': {'narrators': hadith.isnad_narrators, 'strength_score': hadith.authenticity_prob}
                    }])
                    hadith.anomaly_score = self.models['anomaly'].anomaly_scores.get(hadith.id)
                    advanced_results['anomaly_score'] = hadith.anomaly_score
                    if hadith.anomaly_score and hadith.anomaly_score > 0.5:
                        explanations.append(f"High anomaly score: {hadith.anomaly_score:.2f}")
                except Exception as e:
                    logger.warning(f"Anomaly error: {e}")
            
            # Topic Modeling
            if self.models.get('topic'):
                try:
                    self.models['topic'].discover_topics([{
                        'id': hadith.id,
                        'matn': {'arabic': hadith.arabic_text, 'themes': hadith.themes}
                    }])
                    hadith.topic_assignment = self.models['topic'].topic_assignments.get(hadith.id)
                    advanced_results['topic'] = hadith.topic_assignment
                except Exception as e:
                    logger.warning(f"Topic error: {e}")
            
            # LSTM
            if self.models.get('lstm'):
                try:
                    hadith.lstm_prediction = self.models['lstm'].predict_authenticity({
                        'id': hadith.id,
                        'isnad': {'narrators': hadith.isnad_narrators}
                    })
                    predictions.append(hadith.lstm_prediction)
                    advanced_results['lstm_prediction'] = hadith.lstm_prediction
                except Exception as e:
                    logger.warning(f"LSTM error: {e}")
            
            # Ensemble
            if self.models.get('ensemble'):
                try:
                    ensemble_result = self.models['ensemble'].predict({
                        'id': hadith.id,
                        'authenticity_prob': hadith.authenticity_prob
                    })
                    hadith.ensemble_prediction = ensemble_result.get('prediction')
                    predictions.append(hadith.ensemble_prediction)
                    advanced_results['ensemble'] = ensemble_result
                except Exception as e:
                    logger.warning(f"Ensemble error: {e}")
            
            # XAI
            if self.models.get('xai') and hadith.authenticity_prob:
                try:
                    explanation = self.models['xai'].explain_prediction(
                        {'id': hadith.id, 'isnad': {'narrators': hadith.isnad_narrators}},
                        hadith.authenticity_prob
                    )
                    hadith.explanation = explanation
                    advanced_results['explanation'] = explanation.get('explanation_text', '')
                    explanations.append(explanation.get('explanation_text', ''))
                except Exception as e:
                    logger.warning(f"XAI error: {e}")
            
            # Uncertainty
            if self.config.get('enable_uncertainty') and self.models.get('uncertainty'):
                try:
                    uncertainty = self.models['uncertainty'].quantify_uncertainty(
                        {'id': hadith.id, 'authenticity_prob': hadith.authenticity_prob},
                        None
                    )
                    hadith.uncertainty = uncertainty
                    advanced_results['uncertainty'] = uncertainty
                except Exception as e:
                    logger.warning(f"Uncertainty error: {e}")
            
            # Blockchain
            if self.config.get('enable_blockchain') and self.models.get('blockchain'):
                try:
                    block = self.models['blockchain'].create_block({
                        'id': hadith.id,
                        'isnad': {'narrators': hadith.isnad_narrators},
                        'authenticity_prob': hadith.authenticity_prob,
                        'grade': hadith.grade
                    })
                    hadith.blockchain_hash = block.get('hash')
                    advanced_results['blockchain_block'] = block.get('index')
                except Exception as e:
                    logger.warning(f"Blockchain error: {e}")
        
        # Calculate integrated score
        if predictions:
            integrated_score = np.mean(predictions)
            confidence = 1.0 - np.std(predictions)
        else:
            integrated_score = hadith.authenticity_prob
            confidence = 0.5
        
        # Generate recommendations
        recommendations = self._generate_recommendations(hadith, integrated_score, confidence)
        
        # Create result
        result = IntegratedAnalysisResult(
            hadith_id=hadith.id,
            timestamp=datetime.now().isoformat(),
            core_analysis=core_results,
            advanced_analysis=advanced_results,
            integrated_score=float(integrated_score),
            confidence=float(confidence),
            explanations=explanations,
            recommendations=recommendations
        )
        
        self.results[hadith.id] = result
        
        logger.info(f"Integrated analysis complete for {hadith.id}")
        
        return result
    
    def _generate_recommendations(self, hadith: UnifiedHadith, 
                                  score: float, confidence: float) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Based on score
        if score > 0.9:
            recommendations.append("High authenticity - suitable for scholarly use")
        elif score > 0.7:
            recommendations.append("Good authenticity - verify with additional chains")
        elif score > 0.4:
            recommendations.append("Moderate authenticity - use with caution")
        else:
            recommendations.append("Low authenticity - requires further verification")
        
        # Based on confidence
        if confidence < 0.5:
            recommendations.append("Low confidence - model predictions vary significantly")
        
        # Based on anomaly score
        if hadith.anomaly_score and hadith.anomaly_score > 0.5:
            recommendations.append("High anomaly score - review for potential weaknesses")
        
        # Based on uncertainty
        if hadith.uncertainty and hadith.uncertainty.get('uncertainty_score', 0) > 0.2:
            recommendations.append("High uncertainty - additional evidence recommended")
        
        return recommendations
    
    def analyze_batch(self, hadiths: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze batch of hadiths"""
        logger.info(f"Analyzing batch of {len(hadiths)} hadiths...")
        
        results = []
        for hadith_data in hadiths:
            # Create unified hadith
            unified = self.create_unified_hadith(hadith_data)
            
            # Run analysis
            result = self.run_integrated_analysis(unified)
            
            results.append({
                'hadith_id': unified.id,
                'result': asdict(result),
                'unified': unified.to_dict()
            })
        
        # Summary statistics
        scores = [r['result']['integrated_score'] for r in results]
        confidences = [r['result']['confidence'] for r in results]
        
        summary = {
            'total_analyzed': len(results),
            'avg_score': float(np.mean(scores)),
            'std_score': float(np.std(scores)),
            'avg_confidence': float(np.mean(confidences)),
            'high_authenticity': sum(1 for s in scores if s > 0.9),
            'good_authenticity': sum(1 for s in scores if 0.7 < s <= 0.9),
            'moderate_authenticity': sum(1 for s in scores if 0.4 < s <= 0.7),
            'low_authenticity': sum(1 for s in scores if s <= 0.4)
        }
        
        logger.info(f"Batch analysis complete: {summary}")
        
        return {
            'results': results,
            'summary': summary
        }
    
    def save_integrated_results(self, results: Dict[str, Any], 
                               output_file: Optional[str] = None):
        """Save integrated results"""
        output_dir = Path(self.config.get('output_dir',
                                          str(Path(__file__).resolve().parents[3] / 'data' / 'integrated')))
        output_dir.mkdir(parents=True, exist_ok=True)
        
        if output_file is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f"integrated_analysis_{timestamp}.json"
        
        output_path = output_dir / output_file
        
        # Convert numpy arrays to lists
        def convert_numpy(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, (np.float64, np.float32)):
                return float(obj)
            elif isinstance(obj, dict):
                return {k: convert_numpy(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy(i) for i in obj]
            return obj
        
        results_clean = convert_numpy(results)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results_clean, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Results saved to {output_path}")
        
        return output_path


# ============================================================================
# MAIN INTEGRATION PIPELINE
# ============================================================================

def run_complete_integration_pipeline(hadith_data_path: Optional[str] = None):
    """
    Run complete integration pipeline
    
    Args:
        hadith_data_path: Path to hadith data JSON file
    
    Returns:
        Integration results
    """
    logger.info("="*80)
    logger.info("RUNNING COMPLETE INTEGRATION PIPELINE")
    logger.info("="*80)
    
    # Initialize integrator
    integrator = UnifiedModelIntegrator()
    
    # Load models
    integrator.load_core_models()
    integrator.load_advanced_models()
    
    # Load data
    if hadith_data_path:
        data_path = Path(hadith_data_path)
        if data_path.exists():
            with open(data_path, 'r', encoding='utf-8') as f:
                hadiths = json.load(f)
            
            if isinstance(hadiths, dict) and 'extractions' in hadiths:
                hadiths = hadiths['extractions']
            
            logger.info(f"Loaded {len(hadiths)} hadiths from {data_path}")
        else:
            logger.warning(f"Data file not found: {data_path}")
            hadiths = []
    else:
        # Use sample data
        hadiths = []
        logger.info("No data path provided, using empty dataset")
    
    # Run analysis
    if hadiths:
        results = integrator.analyze_batch(hadiths[:50])  # Sample for speed
    else:
        results = {'results': [], 'summary': {'total_analyzed': 0}}
    
    # Save results
    output_path = integrator.save_integrated_results(results)
    
    logger.info("="*80)
    logger.info("INTEGRATION PIPELINE COMPLETE")
    logger.info("="*80)
    logger.info(f"Results saved to: {output_path}")
    
    return results


if __name__ == "__main__":
    # Run integration pipeline
    results = run_complete_integration_pipeline()
    
    print("\n" + "="*80)
    print("INTEGRATION COMPLETE")
    print("="*80)
    if 'summary' in results:
        print(f"Hadiths Analyzed: {results['summary'].get('total_analyzed', 0)}")
        print(f"Average Score: {results['summary'].get('avg_score', 0):.2f}")
        print(f"Average Confidence: {results['summary'].get('avg_confidence', 0):.2f}")
    print("="*80)
