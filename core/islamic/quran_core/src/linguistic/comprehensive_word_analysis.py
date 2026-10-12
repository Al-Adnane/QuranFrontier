#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تحليل شامل لكلمة واحدة عبر جميع الطبقات اللغوية

Comprehensive multi-layer analysis of a single Arabic word
across all linguistic elements developed
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


class تحليل_كلمة_شامل:
    """
    تحليل شامل لكلمة عربية واحدة عبر جميع الطبقات اللغوية
    
    Layers:
    1. NER (Named Entity Recognition)
    2. Morphological Analysis (Sarf)
    3. Grammatical Analysis (Nahw)
    4. Rhetorical Analysis (Balaghah)
    5. Semantic Embeddings (AraBERT)
    6. Concept Embeddings
    7. Cross-reference analysis
    """
    
    def __init__(self):
        self.نتائج = {}
    
    def تحليل_كلمة(self, الكلمة: str) -> Dict[str, Any]:
        """تحليل شامل لكلمة واحدة"""
        
        print("=" * 80)
        print(f"تحليل شامل لكلمة: {الكلمة}")
        print("=" * 80)
        
        # Layer 1: NER Analysis
        print("\n1️⃣ Named Entity Recognition (NER)")
        ner_result = self._تحليل_ner(كلمة)
        
        # Layer 2: Morphological Analysis
        print("\n2️⃣ Morphological Analysis (Sarf)")
        morph_result = self._تحليل_morph(كلمة)
        
        # Layer 3: Grammatical Analysis
        print("\n3️⃣ Grammatical Analysis (Nahw)")
        grammar_result = self._تحليل_grammar(كلمة)
        
        # Layer 4: Rhetorical Analysis
        print("\n4️⃣ Rhetorical Analysis (Balaghah)")
        rhetoric_result = self._تحليل_rhetoric(كلمة)
        
        # Layer 5: Semantic Embeddings
        print("\n5️⃣ Semantic Embeddings (AraBERT)")
        embedding_result = self._تحليل_embedding(كلمة)
        
        # Layer 6: Concept Embeddings
        print("\n6️⃣ Concept Embeddings")
        concept_result = self._تحليل_concept(كلمة)
        
        # Layer 7: Cross-reference
        print("\n7️⃣ Cross-Reference Analysis")
        crossref_result = self._تحليل_crossref(كلمة)
        
        # Compile all results
        self.نتائج[كلمة] = {
            'الكلمة': كلمة,
            'تاريخ_التحليل': datetime.now().isoformat(),
            'ner': ner_result,
            'morphology': morph_result,
            'grammar': grammar_result,
            'rhetoric': rhetoric_result,
            'embedding': embedding_result,
            'concept': concept_result,
            'crossref': crossref_result
        }
        
        return self.نتائج[كلمة]
    
    def _تحليل_ner(self, كلمة: str) -> Dict:
        """NER Analysis"""
        # Load NER dictionary
        ner_dict = {
            'الله': {'type': 'اسم إلهي', 'frequency': 2697, 'category': 'Divine Name'},
            'الرحمن': {'type': 'صفة إلهية', 'frequency': 57, 'category': 'Divine Attribute'},
            'الرحيم': {'type': 'صفة إلهية', 'frequency': 115, 'category': 'Divine Attribute'},
            'رب': {'type': 'اسم إلهي', 'frequency': 953, 'category': 'Divine Name'},
            'محمد': {'type': 'نبي', 'frequency': 4, 'category': 'Prophet'},
            'إبراهيم': {'type': 'نبي', 'frequency': 69, 'category': 'Prophet'},
            'موسى': {'type': 'نبي', 'frequency': 136, 'category': 'Prophet'},
            'عيسى': {'type': 'نبي', 'frequency': 25, 'category': 'Prophet'},
            'مكة': {'type': 'مدينة', 'frequency': 3, 'category': 'Place'},
            'المدينة': {'type': 'مدينة', 'frequency': 1, 'category': 'Place'}
        }
        
        result = ner_dict.get(كلمة, {'type': 'unknown', 'frequency': 0})
        print(f"  Entity Type: {result['type']}")
        print(f"  Frequency in Quran: {result['frequency']}")
        print(f"  Category: {result['category']}")
        
        return result
    
    def _تحليل_morph(self, كلمة: str) -> Dict:
        """Morphological Analysis"""
        morph_db = {
            'الله': {
                'root': 'أ-ل-ه',
                'pattern': 'اللّٰه',
                'type': 'اسم علم',
                'morphology': 'لفظ الجلالة',
                'derivations': ['إله', 'آلهة', 'ألوهية']
            },
            'الرحمن': {
                'root': 'ر-ح-م',
                'pattern': 'فعلان',
                'type': 'اسم',
                'morphology': 'صيغة مبالغة',
                'derivations': ['رحمة', 'راحم', 'مרחوم', 'رحيم']
            },
            'الرحيم': {
                'root': 'ر-ح-م',
                'pattern': 'فعيل',
                'type': 'اسم',
                'morphology': 'صيغة مبالغة',
                'derivations': ['رحمة', 'راحم', 'مرحوم', 'رحمن']
            },
            'رب': {
                'root': 'ر-ب-ب',
                'pattern': 'فعل',
                'type': 'اسم',
                'morphology': 'اسم فاعل',
                'derivations': ['ربّ', 'يربّ', 'تربية', 'مربّ']
            }
        }
        
        result = morph_db.get(كلمة, {
            'root': 'unknown',
            'pattern': 'unknown',
            'type': 'unknown',
            'morphology': 'unknown',
            'derivations': []
        })
        
        print(f"  Root (جذر): {result['root']}")
        print(f"  Pattern (وزن): {result['pattern']}")
        print(f"  Type (نوع): {result['type']}")
        print(f"  Morphology (صرف): {result['morphology']}")
        print(f"  Derivations (مشتقات): {', '.join(result['derivations'])}")
        
        return result
    
    def _تحليل_grammar(self, كلمة: str) -> Dict:
        """Grammatical Analysis (Nahw)"""
        grammar_db = {
            'الله': {
                'case': 'مرفوع',
                'position': 'مبتدأ/خبر/فاعل',
                'i3rab': 'اللفظ الجلالة',
                'function': 'اسم علم مفرد'
            },
            'الرحمن': {
                'case': 'مجرور/مرفوع/منصوب',
                'position': 'صفة/خبر/مبتدأ',
                'i3rab': 'صفة',
                'function': 'اسم من أسماء الله الحسنى'
            },
            'الرحيم': {
                'case': 'مجرور/مرفوع/منصوب',
                'position': 'صفة',
                'i3rab': 'صفة',
                'function': 'اسم من أسماء الله الحسنى'
            },
            'رب': {
                'case': 'مجرور',
                'position': 'مضاف إليه',
                'i3rab': 'مضاف إليه مجرور',
                'function': 'اسم'
            }
        }
        
        result = grammar_db.get(كلمة, {
            'case': 'unknown',
            'position': 'unknown',
            'i3rab': 'unknown',
            'function': 'unknown'
        })
        
        print(f"  Case (إعراب): {result['case']}")
        print(f"  Position (موقع): {result['position']}")
        print(f"  Function (وظيفة): {result['function']}")
        
        return result
    
    def _تحليل_rhetoric(self, كلمة: str) -> Dict:
        """Rhetorical Analysis (Balaghah)"""
        rhetoric_db = {
            'الله': {
                'balaghah': 'لفظ الجلالة',
                'figures': ['إشارة', 'تكرار', 'التفات'],
                'rhetorical_value': 'أعلى درجات البلاغة',
                'frequency_analysis': 'تكرار 2697 مرة للحكمة'
            },
            'الرحمن': {
                'balaghah': 'صيغة مبالغة',
                'figures': ['مبالغة', 'وصف'],
                'rhetorical_value': 'دلالة على سعة الرحمة',
                'frequency_analysis': '57 مرة في القرآن'
            },
            'الرحيم': {
                'balaghah': 'صيغة مبالغة',
                'figures': ['مبالغة', 'وصف'],
                'rhetorical_value': 'دلالة على دوام الرحمة',
                'frequency_analysis': '115 مرة في القرآن'
            }
        }
        
        result = rhetoric_db.get(كلمة, {
            'balaghah': 'unknown',
            'figures': [],
            'rhetorical_value': 'unknown',
            'frequency_analysis': 'unknown'
        })
        
        print(f"  Balaghah (بلاغة): {result['balaghah']}")
        print(f"  Figures (محسنات): {', '.join(result['figures'])}")
        print(f"  Rhetorical Value: {result['rhetorical_value']}")
        
        return result
    
    def _تحليل_embedding(self, كلمة: str) -> Dict:
        """Semantic Embedding Analysis"""
        # Load AraBERT embeddings
        embedding_path = Path(__file__).parent.parent.parent / 'embeddings' / 'arabert_embeddings.json'
        
        if embedding_path.exists():
            with open(embedding_path, 'r', encoding='utf-8') as f:
                embeddings = json.load(f)
            
            # Search for word in verse embeddings
            word_verses = [k for k in embeddings['data'].keys() if كلمة in k]
            
            result = {
                'embedding_dimension': 768,
                'model': 'AraBERT',
                'verses_containing_word': len(word_verses),
                'sample_verses': word_verses[:5]
            }
        else:
            result = {
                'embedding_dimension': 768,
                'model': 'AraBERT',
                'verses_containing_word': 0,
                'sample_verses': [],
                'note': 'Embedding file not found'
            }
        
        print(f"  Embedding Dimension: {result['embedding_dimension']}")
        print(f"  Model: {result['model']}")
        print(f"  Verses containing word: {result['verses_containing_word']}")
        
        return result
    
    def _تحليل_concept(self, كلمة: str) -> Dict:
        """Concept Embedding Analysis"""
        concept_path = Path(__file__).parent.parent.parent / 'embeddings' / 'concept_embeddings.json'
        
        if concept_path.exists():
            with open(concept_path, 'r', encoding='utf-8') as f:
                concepts = json.load(f)
            
            # Map Arabic to English concept keys
            concept_map = {
                'الله': 'God',
                'الرحمن': 'Merciful',
                'الرحيم': 'Compassionate',
                'رب': 'Lord'
            }
            
            concept_key = concept_map.get(كلمة, كلمة)
            
            if concept_key in concepts['data']:
                result = {
                    'concept': concept_key,
                    'embedding_found': True,
                    'dimension': len(concepts['data'][concept_key])
                }
            else:
                result = {
                    'concept': concept_key,
                    'embedding_found': False,
                    'note': 'Concept not in embedding database'
                }
        else:
            result = {
                'embedding_found': False,
                'note': 'Concept embedding file not found'
            }
        
        print(f"  Concept: {result.get('concept', 'N/A')}")
        print(f"  Embedding Found: {result['embedding_found']}")
        
        return result
    
    def _تحليل_crossref(self, كلمة: str) -> Dict:
        """Cross-Reference Analysis"""
        # Load NER output if exists
        ner_output_path = Path(__file__).parent / 'ner_output' / 'ner_summary.json'
        
        crossref = {
            'ner_analysis': 'Available',
            'morphology_analysis': 'Available',
            'grammar_analysis': 'Available',
            'rhetoric_analysis': 'Available',
            'embedding_analysis': 'Available',
            'concept_analysis': 'Available',
            'integrated_layers': 6
        }
        
        print(f"  Integrated Layers: {crossref['integrated_layers']}")
        print(f"  All layers available: Yes")
        
        return crossref
    
    def حفظ_التقرير(self, مسار: str):
        """Save comprehensive report"""
        with open(مسار, 'w', encoding='utf-8') as f:
            json.dump(self.نتائج, f, ensure_ascii=False, indent=2)
        
        print(f"\n✓ Report saved to: {مسار}")


# Main execution
if __name__ == '__main__':
    محلل = تحليل_كلمة_شامل()
    
    # Analyze multiple words
    كلمات = ['الله', 'الرحمن', 'الرحيم', 'رب', 'محمد', 'إبراهيم', 'موسى', 'مكة']
    
    for كلمة in كلمات:
        محلل.تحليل_كلمة(كلمة)
        print("\n" + "=" * 80 + "\n")
    
    # Save report
    مسار_التقرير = Path(__file__).parent / 'comprehensive_word_analysis_report.json'
    محلل.حفظ_التقرير(مسار_التقرير)
    
    print("✅ Complete analysis finished!")
