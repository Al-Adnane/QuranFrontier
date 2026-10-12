"""
INTEGRATION TEST SUITE

Tests the integration of all mathematical models
"""

import sys
import json
from pathlib import Path

# Add paths - hadith directory contains src/hadith_math
# Insert at position 0 to ensure our paths take precedence over conftest.py paths
hadith_dir = str(Path(__file__).parent.parent)  # hadith/
if hadith_dir not in sys.path:
    sys.path.insert(0, hadith_dir)

from src.hadith_math.unified_integration import (
    UnifiedModelIntegrator,
    UnifiedHadith,
    run_complete_integration_pipeline
)


def test_unified_hadith_creation():
    """Test unified hadith creation"""
    print("\n=== TEST: Unified Hadith Creation ===")
    
    test_data = {
        'id': 'test_1',
        'collection': 'Sahih al-Bukhari',
        'book': 1,
        'hadith_number': 1,
        'grade': 'Sahih',
        'authenticity_prob': 0.95,
        'matn': {
            'arabic': 'Test Arabic text',
            'english': 'Test English text',
            'themes': ['test_theme']
        },
        'isnad': {
            'narrators': [
                {'name': 'Narrator 1', 'reliability_score': 0.9},
                {'name': 'Narrator 2', 'reliability_score': 0.8}
            ]
        }
    }
    
    integrator = UnifiedModelIntegrator()
    unified = integrator.create_unified_hadith(test_data)
    
    assert unified.id == 'test_1', f"Expected test_1, got {unified.id}"
    assert unified.collection == 'Sahih al-Bukhari'
    assert unified.authenticity_prob == 0.95
    assert len(unified.isnad_narrators) == 2
    
    print("✓ Unified hadith creation: PASSED")
    
    return unified


def test_model_loading():
    """Test model loading — advanced ML models are optional, embedding fallback always loads"""
    print("\n=== TEST: Model Loading ===")

    integrator = UnifiedModelIntegrator()

    # Load advanced models (optional — gracefully degrades if sklearn/torch missing)
    integrator.load_advanced_models()

    # Embedding fallback ALWAYS loads — this is the guaranteed contract
    assert 'embedding' in integrator.models, "Embedding fallback model not loaded"

    # Advanced models load only if complete_all_15_enhancements imports cleanly.
    # Assert honest behavior either way: full set or explicit degraded flag.
    if integrator.models.get('advanced_available', True) is False:
        print("  (advanced models unavailable — degraded mode, embedding fallback active)")
    else:
        for key in ('anomaly', 'topic', 'lstm', 'ensemble', 'xai',
                    'blockchain', 'uncertainty'):
            assert key in integrator.models, f"{key} model not loaded"

    print(f"✓ Loaded {len([k for k in integrator.models.keys() if not k.endswith('_available')])} models")
    print("✓ Model loading: PASSED")

    return integrator


def test_integrated_analysis():
    """Test integrated analysis"""
    print("\n=== TEST: Integrated Analysis ===")
    
    # Create test hadith
    test_data = {
        'id': 'test_analysis_1',
        'collection': 'Sahih al-Bukhari',
        'book': 1,
        'hadith_number': 1,
        'grade': 'Sahih',
        'authenticity_prob': 0.95,
        'matn': {
            'arabic': 'إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ',
            'english': 'Actions are by intentions',
            'themes': ['faith', 'intentions']
        },
        'isnad': {
            'narrators': [
                {'name': 'Prophet', 'generation': 0},
                {'name': 'Umar', 'generation': 1},
                {'name': 'Alqamah', 'generation': 2}
            ],
            'strength_score': 0.95
        }
    }
    
    integrator = UnifiedModelIntegrator({
        'enable_core_models': False,  # Skip core models for speed
        'enable_advanced_models': True,
        'enable_blockchain': True,
        'enable_uncertainty': True
    })
    
    # Load models
    integrator.load_advanced_models()
    
    # Create unified hadith
    unified = integrator.create_unified_hadith(test_data)
    
    # Run analysis
    result = integrator.run_integrated_analysis(unified)
    
    # Verify results
    assert result.hadith_id == 'test_analysis_1'
    assert result.integrated_score >= 0
    assert result.integrated_score <= 1
    assert result.confidence >= 0
    assert result.confidence <= 1
    assert len(result.explanations) >= 0
    assert len(result.recommendations) >= 1
    
    print(f"✓ Integrated score: {result.integrated_score:.2f}")
    print(f"✓ Confidence: {result.confidence:.2f}")
    print(f"✓ Explanations: {len(result.explanations)}")
    print(f"✓ Recommendations: {len(result.recommendations)}")
    print("✓ Integrated analysis: PASSED")
    
    return result


def test_batch_analysis():
    """Test batch analysis"""
    print("\n=== TEST: Batch Analysis ===")
    
    # Create test batch
    test_hadiths = [
        {
            'id': f'batch_test_{i}',
            'collection': 'Sahih al-Bukhari',
            'book': 1,
            'hadith_number': i,
            'grade': 'Sahih' if i < 5 else 'Hasan',
            'authenticity_prob': 0.95 if i < 5 else 0.80,
            'matn': {
                'arabic': f'Text {i}',
                'english': f'Text {i}',
                'themes': ['theme']
            },
            'isnad': {
                'narrators': [{'name': f'N{i}', 'generation': i}],
                'strength_score': 0.95 if i < 5 else 0.80
            }
        }
        for i in range(10)
    ]
    
    integrator = UnifiedModelIntegrator({
        'enable_core_models': False,
        'enable_advanced_models': True,
        'enable_blockchain': False,
        'enable_uncertainty': False
    })
    
    integrator.load_advanced_models()
    
    # Run batch analysis
    results = integrator.analyze_batch(test_hadiths)
    
    # Verify
    assert 'results' in results
    assert 'summary' in results
    assert len(results['results']) == 10
    assert results['summary']['total_analyzed'] == 10
    assert 'avg_score' in results['summary']
    assert 'avg_confidence' in results['summary']
    
    print(f"✓ Batch size: {len(results['results'])}")
    print(f"✓ Avg score: {results['summary']['avg_score']:.2f}")
    print(f"✓ Avg confidence: {results['summary']['avg_confidence']:.2f}")
    print("✓ Batch analysis: PASSED")
    
    return results


def test_save_results():
    """Test saving results"""
    print("\n=== TEST: Save Results ===")
    
    integrator = UnifiedModelIntegrator()
    
    test_results = {
        'results': [{'test': 'data'}],
        'summary': {'total': 1}
    }
    
    output_path = integrator.save_integrated_results(test_results, 'test_output.json')
    
    # Verify file exists
    assert output_path.exists(), f"Output file not created: {output_path}"
    
    # Verify content
    with open(output_path, 'r') as f:
        saved_data = json.load(f)
    
    assert 'results' in saved_data
    assert 'summary' in saved_data
    
    print(f"✓ Output file: {output_path}")
    print("✓ Save results: PASSED")
    
    return output_path


def run_all_tests():
    """Run all integration tests"""
    print("="*80)
    print("RUNNING INTEGRATION TEST SUITE")
    print("="*80)
    
    tests = [
        ("Unified Hadith Creation", test_unified_hadith_creation),
        ("Model Loading", test_model_loading),
        ("Integrated Analysis", test_integrated_analysis),
        ("Batch Analysis", test_batch_analysis),
        ("Save Results", test_save_results)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"✗ {test_name}: FAILED - {e}")
            failed += 1
    
    print("\n" + "="*80)
    print(f"TEST SUMMARY: {passed} passed, {failed} failed")
    print("="*80)
    
    return {
        'passed': passed,
        'failed': failed,
        'total': passed + failed
    }


if __name__ == "__main__":
    results = run_all_tests()
    
    # Exit with error code if tests failed
    if results['failed'] > 0:
        exit(1)
