#!/usr/bin/env python3
"""
EXHAUSTIVE Mathematical Extraction from OCR Results

Processes ALL OCR output files and extracts EVERY mathematical formulation

Author: QuranFrontier Team
Date: March 16, 2026
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Set
from dataclasses import dataclass, field, asdict
import logging
from collections import defaultdict
import hashlib

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class MathematicalExtraction:
    """Single mathematical extraction from OCR text"""
    id: str
    source_book: str
    source_file: str
    page_number: int
    category: str
    subcategory: str
    arabic_text: str
    english_translation: str
    mathematical_formalization: str
    variables: Dict[str, str]
    conditions: List[str]
    examples: List[str]
    confidence: float
    raw_context: str
    hash: str


class OCRExtractor:
    """Extract mathematics from OCR output"""
    
    def __init__(self, ocr_output_dir: str = "hadith/data/books/alalbany_library/ocr_output"):
        self.ocr_output_dir = Path(ocr_output_dir)
        self.extractions: List[MathematicalExtraction] = []
        self.seen_hashes: Set[str] = set()
        
        self.stats = {
            "files_processed": 0,
            "total_lines": 0,
            "extractions_made": 0,
            "duplicates_removed": 0,
            "errors": 0
        }
        
        # Comprehensive Arabic mathematical patterns
        self.patterns = self._load_patterns()
    
    def _load_patterns(self) -> Dict[str, Dict[str, List[str]]]:
        """Load ALL Arabic mathematical patterns from core.hadith sciences"""
        return {
            "grading": {
                "sahih": ["صحيح", "أصح", "صحة", "صح", "السند الصحيح", "إسناد صحيح"],
                "hasan": ["حسن", "أحسن", "حسنة", "حسنه", "إسناد حسن"],
                "daif": ["ضعيف", "واهي", "أضعف", "ضعف", "إسناد ضعيف", "وهي"],
                "mawdu": ["موضوع", "مفتري", "كذب", "باطل", "ملفق", "مكذوب", "لا يصح"],
                "munkar": ["منكر", "نكار", "منكرة"],
                "matruk": ["متروك", "ترك", "متروكة"],
                "muallaq": ["معلق", "علق", "معلقة", "التعليق"],
                "mursal": ["مرسل", "أرسل", "مرسلة", "الإرسال"],
                "munqati": ["منقطع", "انقطع", "منقطعة", "الانقطاع"]
            },
            "narrator_evaluation": {
                "thiqah": ["ثقة", "موثوق", "ثقات", "العدول", "عادل", "مأمون", "حجة", "إمام"],
                "suduq": ["صدوق", "صادق", "صدوقة", "حسن الحديث"],
                "dabt": ["ضبط", "ضابط", "متقن", "حافظ", "حفظ", "إتقان"],
                "weakness": ["سيء الحفظ", "كثير الخطأ", "غفل", "وهم", "اضطرب", "اختلط"],
                "accusations": ["كذاب", "متهم بالكذب", "وضاع", "كذبه", "متروك الحديث"]
            },
            "isnad_terms": {
                "chain": ["إسناد", "سند", "مسند", "أسانيد", "السند", "الإسناد"],
                "narration": ["رواية", "رواه", "يروي", "نقل", "أخبر", "حدثنا", "أخبرنا", "أنبأنا"],
                "connection": ["عن", "من", "إلى", "حتى", "ثم", "ف"],
                "continuity": ["متصل", "اتصل", "اتصال", "انقطع", "انقطاع", "منقطع"]
            },
            "authentication_methods": {
                "corroboration": ["متابعة", "شاهد", "طريق", "وجه", "تعدد الطرق", "تعدد الروايات"],
                "criticism": ["جرح", "تعديل", "جرحه", "عدله", "الجرح والتعديل"],
                "preference": ["ترجيح", "أرجح", "رجح", "أولى", "أقوى", "أثبت"],
                "reconciliation": ["توفيق", "جمع", "تعارض", "الجمع بين"]
            },
            "logical_rules": {
                "certainty": ["اليقين لا يزول بالشك", "أصل اليقين", "الشك", "استصحب", "الاستصحاب"],
                "difficulty": ["المشقة تجلب التيسير", "رخصة", "عزيمة", "يسر", "عسر"],
                "intention": ["الأمر بمقاصده", "النية", "قصد", "أراد", "إنما الأعمال بالنيات"],
                "harm": ["الضرر يزال", "الضرر لا يزال بالضرر", "لا ضرر ولا ضرار"]
            },
            "mathematical_indicators": {
                "probability": ["غالب الظن", "أقوى", "أرجح", "يحتمل", "الأقرب", "الأظهر", "الراجح"],
                "condition": ["إذا", "إن", "متى", "حيثما", "شرط", "يشترط"],
                "exception": ["إلا", "غير", "سوى", "عدا", "خلا", "حاشا", "الاستثناء"],
                "generalization": ["كل", "جميع", "عام", "عامة", "كافة", "العموم"],
                "specification": ["خاص", "خصوص", "تخصيص", "تقييد", "الخصوصية"]
            },
            "ibn_taymiyyah_terms": {
                "attributes": ["صفة", "صفات", "العلو", "الفوقية", "الاستواء", "النزول"],
                "methodology": ["منهج", "السلف", "أهل السنة", "الطائفة المنصورة"],
                "refutation": ["رد", "درء", "تعطيل", "تشبيه", "تمثيل", "تأويل"]
            }
        }
    
    def extract_all(self) -> Dict[str, Any]:
        """Run complete extraction from all OCR files"""
        logger.info("="*80)
        logger.info("EXHAUSTIVE EXTRACTION FROM OCR OUTPUT")
        logger.info("="*80)
        
        # Get all text files
        text_files = list(self.ocr_output_dir.glob("*.txt"))
        logger.info(f"Found {len(text_files)} text files to process")
        
        # Process each file
        for i, text_file in enumerate(text_files, 1):
            if i % 50 == 0:
                logger.info(f"Processing file {i}/{len(text_files)}: {text_file.name}")
            
            try:
                self._process_file(text_file)
                self.stats["files_processed"] += 1
            except Exception as e:
                logger.error(f"Error processing {text_file.name}: {str(e)}")
                self.stats["errors"] += 1
        
        # Compile results
        results = self._compile_results()
        
        # Save
        self._save_results(results)
        
        # Print summary
        self._print_summary(results)
        
        return results
    
    def _process_file(self, text_file: Path):
        """Process a single OCR text file"""
        try:
            with open(text_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            if not content.strip():
                return
            
            lines = content.split('\n')
            self.stats["total_lines"] += len(lines)
            
            # Extract book name from filename
            book_name = text_file.stem
            
            for line_num, line in enumerate(lines, 1):
                if len(line.strip()) < 5:
                    continue
                
                self._extract_from_line(line, book_name, text_file.name, line_num)
                
        except Exception as e:
            logger.error(f"Error in {text_file.name}: {str(e)}")
            self.stats["errors"] += 1
    
    def _extract_from_line(self, line: str, book_name: str, filename: str, line_num: int):
        """Extract mathematical content from a single line"""
        
        # Check against ALL pattern categories
        for category, subcategories in self.patterns.items():
            for subcategory, patterns in subcategories.items():
                for pattern in patterns:
                    if pattern in line:
                        extraction = self._create_extraction(
                            line=line,
                            book_name=book_name,
                            filename=filename,
                            line_num=line_num,
                            category=category,
                            subcategory=subcategory,
                            matched_pattern=pattern
                        )
                        
                        if extraction:
                            self.extractions.append(extraction)
    
    def _create_extraction(self, line: str, book_name: str, filename: str, 
                          line_num: int, category: str, subcategory: str, 
                          matched_pattern: str) -> MathematicalExtraction:
        """Create an extraction record"""
        
        # Generate unique hash
        content_hash = hashlib.md5(f"{filename}:{line_num}:{matched_pattern}".encode()).hexdigest()
        
        # Skip duplicates
        if content_hash in self.seen_hashes:
            self.stats["duplicates_removed"] += 1
            return None
        
        self.seen_hashes.add(content_hash)
        
        # Create extraction
        extraction = MathematicalExtraction(
            id=f"{book_name}_{line_num}_{subcategory}",
            source_book=book_name,
            source_file=filename,
            page_number=0,  # OCR doesn't track pages
            category=category,
            subcategory=subcategory,
            arabic_text=line.strip()[:500],
            english_translation=self._translate_category(subcategory),
            mathematical_formalization=self._get_formalization(category, subcategory),
            variables={"H": "Hadith", "P": "Probability", "ρ": "Reliability"},
            conditions=[f"Pattern '{matched_pattern}' found"],
            examples=[line.strip()[:200]],
            confidence=self._compute_confidence(line, matched_pattern),
            raw_context=line.strip()[:1000],
            hash=content_hash
        )
        
        self.stats["extractions_made"] += 1
        
        return extraction
    
    def _translate_category(self, subcategory: str) -> str:
        """Translate to English"""
        translations = {
            "sahih": "Authentic/Sound",
            "hasan": "Good/Fair",
            "daif": "Weak",
            "mawdu": "Fabricated",
            "thiqah": "Trustworthy",
            "suduq": "Truthful",
            "dabt": "Precision/Memory",
            "isnad": "Chain of Narration",
            "corroboration": "Supporting Evidence",
            "criticism": "Criticism/Modification",
            "probability": "Probability/Preference",
            "certainty": "Certainty Principle",
            "difficulty": "Difficulty Facilitation",
            "intention": "Intention/Objectives",
            "harm": "Harm Elimination"
        }
        return translations.get(subcategory, subcategory)
    
    def _get_formalization(self, category: str, subcategory: str) -> str:
        """Get mathematical formalization"""
        formalizations = {
            "grading": {
                "sahih": "P(Authentic|H) ≥ 0.95, min(ρ(n)) ≥ 0.9, C(I) = 1.0",
                "hasan": "P(Authentic|H) ∈ [0.70, 0.95), min(ρ(n)) ≥ 0.7",
                "daif": "P(Authentic|H) < 0.70 OR min(ρ(n)) < 0.7",
                "mawdu": "P(Authentic|H) < 0.10 OR fabrication_indicators > 0.7"
            },
            "narrator_evaluation": {
                "thiqah": "ρ(n) ≥ 0.9, ʿAdālah(n) ≥ 0.9, Ḍabṭ(n) ≥ 0.9",
                "suduq": "ρ(n) ∈ [0.7, 0.9)",
                "dabt": "Ḍabṭ(n) = memory_precision(n) ∈ [0,1]"
            },
            "isnad_terms": {
                "chain": "I = (n₁, n₂, ..., nₖ)",
                "narration": "R(H, u, v) = narrates(H, from=u, to=v)",
                "continuity": "C(I) = ∏ᵢ₌₁ᵏ⁻¹ connected(nᵢ, nᵢ₊₁)"
            },
            "authentication_methods": {
                "corroboration": "C(H) = 1 - ∏ⱼ₌₁ᵣ (1 - S(Iⱼ))",
                "criticism": "ρ(n) = (1/W) × Σᵢ wᵢ × sᵢ",
                "preference": "tarjih(H₁, H₂) → prefer(auth_score(H₁) > auth_score(H₂))"
            },
            "logical_rules": {
                "certainty": "□P ∧ ◇¬P → □P",
                "difficulty": "difficulty(action) > threshold → permitted(exception)",
                "intention": "moral_value(action) = f(intention(action))",
                "harm": "harm(state) → obligated(remove(state))"
            }
        }
        
        return formalizations.get(category, {}).get(subcategory, "Formalization pending")
    
    def _compute_confidence(self, line: str, matched_pattern: str) -> float:
        """Compute confidence score"""
        confidence = 0.5
        
        if len(line) > 50:
            confidence += 0.1
        if len(line) > 100:
            confidence += 0.1
        
        # Count pattern matches
        pattern_count = sum(1 for cats in self.patterns.values() 
                          for pats in cats.values() 
                          for p in pats if p in line)
        confidence += min(0.3, pattern_count * 0.05)
        
        return min(0.95, confidence)
    
    def _compile_results(self) -> Dict[str, Any]:
        """Compile all results"""
        by_category = defaultdict(list)
        for ext in self.extractions:
            by_category[ext.category].append(asdict(ext))
        
        by_book = defaultdict(list)
        for ext in self.extractions:
            by_book[ext.source_book].append(asdict(ext))
        
        pattern_counts = defaultdict(int)
        for ext in self.extractions:
            pattern_counts[ext.subcategory] += 1
        
        return {
            "metadata": {
                "extraction_type": "OCR_EXHAUSTIVE",
                "date": "2026-03-16",
                "source": "Al-Albany Library OCR Output"
            },
            "statistics": self.stats,
            "extractions": [asdict(e) for e in self.extractions],
            "by_category": dict(by_category),
            "by_book": dict(by_book),
            "pattern_counts": dict(pattern_counts),
            "summary": {
                "total_extractions": len(self.extractions),
                "files_processed": self.stats["files_processed"],
                "lines_processed": self.stats["total_lines"],
                "categories_found": len(by_category),
                "books_with_extractions": len(by_book)
            }
        }
    
    def _save_results(self, results: Dict[str, Any]):
        """Save results"""
        output_dir = Path("hadith/data/extracted_knowledge")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save complete results
        with open(output_dir / "ocr_extraction_complete.json", 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # Save by category
        for category, extractions in results["by_category"].items():
            with open(output_dir / f"ocr_category_{category}.json", 'w', encoding='utf-8') as f:
                json.dump(extractions, f, indent=2, ensure_ascii=False)
        
        # Save summary
        summary = {
            "total_extractions": results["summary"]["total_extractions"],
            "files_processed": self.stats["files_processed"],
            "lines_processed": self.stats["total_lines"],
            "categories_found": results["summary"]["categories_found"],
            "books_with_extractions": results["summary"]["books_with_extractions"]
        }
        
        with open(output_dir / "ocr_extraction_summary.json", 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Results saved to {output_dir}")
    
    def _print_summary(self, results: Dict[str, Any]):
        """Print summary"""
        print("\n" + "="*80)
        print("OCR EXTRACTION COMPLETE")
        print("="*80)
        print(f"Files Processed: {self.stats['files_processed']}")
        print(f"Lines Processed: {self.stats['total_lines']}")
        print(f"Total Extractions: {len(self.extractions)}")
        print(f"Duplicates Removed: {self.stats['duplicates_removed']}")
        print()
        print("Categories Found:")
        for category, count in results["pattern_counts"].items():
            print(f"  {category}: {count} extractions")
        print()
        print(f"Output: hadith/data/extracted_knowledge/")
        print("="*80)


def main():
    """Main entry point"""
    extractor = OCRExtractor()
    results = extractor.extract_all()
    
    print("\n" + "="*80)
    print("FILES GENERATED:")
    print("="*80)
    print("  hadith/data/extracted_knowledge/ocr_extraction_complete.json")
    print("  hadith/data/extracted_knowledge/ocr_extraction_summary.json")
    print("  hadith/data/extracted_knowledge/ocr_category_*.json")
    print("="*80)


if __name__ == "__main__":
    main()
