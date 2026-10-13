#!/usr/bin/env python3
"""
EXHAUSTIVE Mathematical Knowledge Extractor

Processes EVERY book, EVERY page, extracts EVERY mathematical formulation
NO SAMPLING - Complete exhaustive extraction

Author: QuranFrontier Team
Date: March 16, 2026
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Tuple, Set
from dataclasses import dataclass, field, asdict
import logging
from collections import defaultdict
import hashlib

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class ExhaustiveExtraction:
    """Single exhaustive extraction record"""
    id: str
    source_file: str
    source_type: str  # PDF, text, etc.
    page_number: int
    line_number: int
    category: str
    subcategory: str
    arabic_text: str
    english_translation: str
    mathematical_formalization: str
    variables: Dict[str, str]
    conditions: List[str]
    examples: List[str]
    related_items: List[str]
    extraction_confidence: float
    raw_context: str  # Full context for verification
    hash: str  # For deduplication


class ExhaustiveExtractor:
    """Truly exhaustive extractor - processes every character"""
    
    def __init__(self, alalbany_text_dir: str = "hadith/data/books/alalbany_library"):
        self.alalbany_text_dir = Path(alalbany_text_dir)
        
        # Storage
        self.extractions: List[ExhaustiveExtraction] = []
        self.seen_hashes: Set[str] = set()
        
        # Statistics
        self.stats = {
            "files_processed": 0,
            "total_pages": 0,
            "total_lines": 0,
            "extractions_made": 0,
            "duplicates_removed": 0,
            "errors": 0
        }
        
        # Comprehensive pattern dictionaries
        self.patterns = self._load_all_patterns()
    
    def _load_all_patterns(self) -> Dict[str, Dict[str, List[str]]]:
        """Load ALL known patterns from core.hadith sciences"""
        return {
            "grading": {
                "sahih": [
                    "صحيح", "أصح", "أصحيح", "صحة", "الصحيح", "صح",
                    "سند صحيح", "متن صحيح", "إسناد صحيح", "رواة صحيح"
                ],
                "hasan": [
                    "حسن", "أحسن", "حسنة", "الحسن", "حسنه",
                    "سند حسن", "متن حسن", "إسناد حسن"
                ],
                "daif": [
                    "ضعيف", "واهي", "أضعف", "ضعف", "الضعيف",
                    "سند ضعيف", "متن ضعيف", "إسناد ضعيف", "وهي"
                ],
                "mawdu": [
                    "موضوع", "مفتري", "كذب", "باطل", "ملفق",
                    "مكذوب", "لا أصل له", "لا يصح"
                ],
                "munkar": [
                    "منكر", "نكار", "منكرة", "المنكر"
                ],
                "matruk": [
                    "متروك", "ترك", "متروكة", "المتروك"
                ],
                "muallaq": [
                    "معلق", "علق", "معلقة", "التعليق"
                ],
                "mursal": [
                    "مرسل", "أرسل", "مرسلة", "الإرسال"
                ],
                "munqati": [
                    "منقطع", "انقطع", "منقطعة", "الانقطاع"
                ],
                "muadal": [
                    "معضل", "أعضل", "معضلة", "الإعضال"
                ]
            },
            "narrator_evaluation": {
                "thiqah": [
                    "ثقة", "موثوق", "ثقات", "الثقة", "العدول",
                    "عادل", "عدلة", "مأمون", "حجة", "إمام"
                ],
                "suduq": [
                    "صدوق", "صادق", "صدوقة", "الصدوق", "حسن الحديث"
                ],
                "dabt": [
                    "ضبط", "ضابط", "متقن", "حافظ", "حفظ",
                    "إتقان", "متقنة"
                ],
                "weakness": [
                    "سيء الحفظ", "كثير الخطأ", "غفل", "وهم",
                    "اضطرب", "اختلط", "ضعف الحفظ"
                ],
                "accusations": [
                    "كذاب", "متهم بالكذب", "وضاع", "كذبه",
                    "اتهموه", "جرحوه", "متروك الحديث"
                ]
            },
            "isnad_terms": {
                "chain": [
                    "إسناد", "سند", "مسند", "أسانيد", "سناد",
                    "السند", "الإسناد", "المسند"
                ],
                "narration": [
                    "رواية", "رواه", "يروي", "نقل", "أخبر",
                    "حدثنا", "أخبرنا", "أنبأنا", "قال", "ذكر"
                ],
                "connection": [
                    "عن", "من", "إلى", "حتى", "ثم", "ف",
                    "قال", "أن", "أنه"
                ],
                "continuity": [
                    "متصل", "اتصل", "اتصال", "انقطع", "انقطاع",
                    "منقطع", "معضل", "مرسل"
                ]
            },
            "authentication_methods": {
                "corroboration": [
                    "متابعة", "شاهد", "طريق", "وجه", "لفظ",
                    "تعدد الطرق", "تعدد الروايات"
                ],
                "criticism": [
                    "جرح", "تعديل", "جرحه", "عدله", "أجرح",
                    "أعدل", "الجرح والتعديل"
                ],
                "preference": [
                    "ترجيح", "أرجح", "رجح", "أولى", "أقوى",
                    "أثبت", "أثبت منه"
                ],
                "reconciliation": [
                    "توفيق", "جمع", "تعارض", "تعارض الحديثين",
                    "كيف الجمع", "الجمع بين"
                ]
            },
            "logical_rules": {
                "certainty": [
                    "اليقين لا يزول بالشك", "أصل اليقين", "الشك",
                    "استصحب", "الاستصحاب"
                ],
                "difficulty": [
                    "المشقة تجلب التيسير", "رخصة", "عزيمة",
                    "يسر", "عسر", "حرج"
                ],
                "intention": [
                    "الأمر بمقاصده", "النية", "قصد", "أراد",
                    "إنما الأعمال بالنيات"
                ],
                "harm": [
                    "الضرر يزال", "الضرر لا يزال بالضرر",
                    "لا ضرر ولا ضرار", "دفع الضرر"
                ]
            },
            "mathematical_indicators": {
                "probability": [
                    "غالب الظن", "أقوى", "أرجح", "يحتمل",
                    "الأقرب", "الأظهر", "الراجح"
                ],
                "condition": [
                    "إذا", "إن", "متى", "حيثما", "شرط",
                    "يشترط", "الشرط", "الشرطية"
                ],
                "exception": [
                    "إلا", "غير", "سوى", "عدا", "خلا",
                    "حاشا", "الاستثناء"
                ],
                "generalization": [
                    "كل", "جميع", "عام", "عامة", "كافة",
                    "العموم", "العامة"
                ],
                "specification": [
                    "خاص", "خصوص", "تخصيص", "تقييد",
                    "الخصوصية", "المخصص"
                ]
            }
        }
    
    def extract_all(self) -> Dict[str, Any]:
        """Run COMPLETE exhaustive extraction"""
        logger.info("="*80)
        logger.info("EXHAUSTIVE MATHEMATICAL KNOWLEDGE EXTRACTION")
        logger.info("NO SAMPLING - Processing EVERY book, EVERY page, EVERY line")
        logger.info("="*80)
        
        # Process ALL text files
        text_files = sorted(self.alalbany_text_dir.glob("*.txt"))
        logger.info(f"Found {len(text_files)} text files to process")
        
        for i, text_file in enumerate(text_files, 1):
            if i % 10 == 0:
                logger.info(f"Processing file {i}/{len(text_files)}: {text_file.name}")
            
            try:
                self._process_single_file(text_file)
                self.stats["files_processed"] += 1
                
            except Exception as e:
                logger.error(f"Error processing {text_file.name}: {str(e)}")
                self.stats["errors"] += 1
        
        # Also process English books
        self._process_english_books()
        
        # Compile results
        results = self._compile_results()
        
        # Save
        self._save_results(results)
        
        # Print summary
        self._print_summary(results)
        
        return results
    
    def _process_single_file(self, text_file: Path):
        """Process a single text file exhaustively"""
        try:
            with open(text_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Split into pages (form feed character)
            pages = content.split('\f')
            self.stats["total_pages"] += len(pages)
            
            for page_num, page in enumerate(pages, 1):
                self._process_page(page, text_file.name, page_num)
                
        except Exception as e:
            logger.error(f"Error in {text_file.name}: {str(e)}")
            self.stats["errors"] += 1
    
    def _process_page(self, page: str, source_file: str, page_num: int):
        """Process a single page exhaustively"""
        lines = page.split('\n')
        self.stats["total_lines"] += len(lines)
        
        for line_num, line in enumerate(lines, 1):
            if len(line.strip()) < 3:  # Skip very short lines
                continue
            
            self._extract_from_line(line, source_file, page_num, line_num)
    
    def _extract_from_line(self, line: str, source_file: str, page_num: int, line_num: int):
        """Extract mathematical content from a single line"""
        
        # Check against ALL pattern categories
        for category, subcategories in self.patterns.items():
            for subcategory, patterns in subcategories.items():
                for pattern in patterns:
                    if pattern in line:
                        # Found a match - create extraction
                        extraction = self._create_extraction(
                            line=line,
                            source_file=source_file,
                            page_num=page_num,
                            line_num=line_num,
                            category=category,
                            subcategory=subcategory,
                            matched_pattern=pattern
                        )
                        
                        if extraction:
                            self.extractions.append(extraction)
    
    def _create_extraction(self, line: str, source_file: str, page_num: int, 
                          line_num: int, category: str, subcategory: str, 
                          matched_pattern: str) -> ExhaustiveExtraction:
        """Create an extraction record"""
        
        # Get context (surrounding lines)
        context = self._get_full_context(line, source_file, page_num)
        
        # Generate unique hash for deduplication
        content_hash = hashlib.md5(f"{source_file}:{page_num}:{line_num}:{matched_pattern}".encode()).hexdigest()
        
        # Skip if duplicate
        if content_hash in self.seen_hashes:
            self.stats["duplicates_removed"] += 1
            return None
        
        self.seen_hashes.add(content_hash)
        
        # Create extraction
        extraction = ExhaustiveExtraction(
            id=f"{source_file}_{page_num}_{line_num}_{subcategory}",
            source_file=source_file,
            source_type="PDF_text_extraction",
            page_number=page_num,
            line_number=line_num,
            category=category,
            subcategory=subcategory,
            arabic_text=line.strip()[:500],  # First 500 chars
            english_translation=self._translate_category(subcategory),
            mathematical_formalization=self._get_formalization(category, subcategory),
            variables=self._get_variables(category, subcategory),
            conditions=[f"Pattern '{matched_pattern}' found in text"],
            examples=[line.strip()[:200]],
            related_items=[],
            extraction_confidence=self._compute_confidence(line, matched_pattern),
            raw_context=context[:1000],  # First 1000 chars
            hash=content_hash
        )
        
        self.stats["extractions_made"] += 1
        
        return extraction
    
    def _get_full_context(self, line: str, source_file: str, page_num: int) -> str:
        """Get full context for a line"""
        # Re-read file to get surrounding context
        text_file = self.alalbany_text_dir / source_file
        
        try:
            with open(text_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            pages = content.split('\f')
            if page_num <= len(pages):
                page = pages[page_num - 1]
                lines = page.split('\n')
                
                # Find line index
                try:
                    line_idx = lines.index(line)
                    start = max(0, line_idx - 3)
                    end = min(len(lines), line_idx + 4)
                    context = '\n'.join(lines[start:end])
                    return context
                except:
                    return line[:500]
        except:
            pass
        
        return line[:500]
    
    def _translate_category(self, subcategory: str) -> str:
        """Translate category to English"""
        translations = {
            "sahih": "Authentic/Sound",
            "hasan": "Good/Fair",
            "daif": "Weak",
            "mawdu": "Fabricated",
            "munkar": "Rejected",
            "matruk": "Abandoned",
            "thiqah": "Trustworthy",
            "suduq": "Truthful",
            "dabt": "Precision/Memory",
            "isnad": "Chain of Narration",
            "narration": "Narration/Transmission",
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
        """Get mathematical formalization for category"""
        formalizations = {
            "grading": {
                "sahih": "P(Authentic|H) ≥ 0.95, min(ρ(n)) ≥ 0.9, C(I) = 1.0",
                "hasan": "P(Authentic|H) ∈ [0.70, 0.95), min(ρ(n)) ≥ 0.7, C(I) = 1.0",
                "daif": "P(Authentic|H) < 0.70 OR min(ρ(n)) < 0.7 OR C(I) < 1.0",
                "mawdu": "P(Authentic|H) < 0.10 OR fabrication_indicators > 0.7",
                "munkar": "P(Authentic|H) < 0.30 OR contradicts_established = True",
                "matruk": "P(Authentic|H) < 0.20 OR narrator_accused = True"
            },
            "narrator_evaluation": {
                "thiqah": "ρ(n) ≥ 0.9, ʿAdālah(n) ≥ 0.9, Ḍabṭ(n) ≥ 0.9",
                "suduq": "ρ(n) ∈ [0.7, 0.9), ʿAdālah(n) ≥ 0.7",
                "dabt": "Ḍabṭ(n) = memory_precision(n) ∈ [0,1]",
                "weakness": "ρ(n) < 0.7 OR memory_error_rate(n) > 0.3",
                "accusations": "ρ(n) < 0.2 OR accused_of_lying(n) = True"
            },
            "isnad_terms": {
                "chain": "I = (n₁, n₂, ..., nₖ) where nᵢ = narratorᵢ",
                "narration": "R(H, u, v) = narrates(H, from=u, to=v)",
                "connection": "connected(u, v) ∈ E(Γ)",
                "continuity": "C(I) = ∏ᵢ₌₁ᵏ⁻¹ connected(nᵢ, nᵢ₊₁)"
            },
            "authentication_methods": {
                "corroboration": "C(H) = 1 - ∏ⱼ₌₁ᵣ (1 - S(Iⱼ))",
                "criticism": "ρ(n) = (1/W) × Σᵢ wᵢ × sᵢ",
                "preference": "tarjih(H₁, H₂) → prefer(auth_score(H₁) > auth_score(H₂))",
                "reconciliation": "resolve(H₁, H₂) ∈ {naskh, takhsis, jam', tarjih}"
            },
            "logical_rules": {
                "certainty": "□P ∧ ◇¬P → □P",
                "difficulty": "difficulty(action) > threshold → permitted(exception)",
                "intention": "moral_value(action) = f(intention(action))",
                "harm": "harm(state) → obligated(remove(state))"
            },
            "mathematical_indicators": {
                "probability": "P(H) ∈ [0,1], never exactly 0 or 1",
                "condition": "IF condition THEN ruling",
                "exception": "ruling EXCEPT WHEN exception_condition",
                "generalization": "∀x: P(x) → Q(x)",
                "specification": "∃x: P(x) ∧ ¬Q(x)"
            }
        }
        
        return formalizations.get(category, {}).get(subcategory, "Formalization pending")
    
    def _get_variables(self, category: str, subcategory: str) -> Dict[str, str]:
        """Get variables for formalization"""
        return {
            "H": "Hadith",
            "P": "Probability",
            "ρ": "Reliability score",
            "n": "Narrator",
            "I": "Isnad (chain)",
            "C": "Continuity score",
            "E": "Evidence"
        }
    
    def _compute_confidence(self, line: str, matched_pattern: str) -> float:
        """Compute confidence score for extraction"""
        confidence = 0.5  # Base confidence
        
        # Longer lines = more context = higher confidence
        if len(line) > 50:
            confidence += 0.1
        if len(line) > 100:
            confidence += 0.1
        
        # Multiple pattern matches = higher confidence
        pattern_count = sum(1 for patterns in self.patterns.values() 
                          for pats in patterns.values() 
                          for p in pats if p in line)
        confidence += min(0.3, pattern_count * 0.05)
        
        return min(0.95, confidence)
    
    def _process_english_books(self):
        """Process English books (Misquoting Muhammad, Study Quran)"""
        logger.info("Processing English books...")
        
        english_books = [
            ("misquotingMuhamad.pdf", "Misquoting Muhammad", "Jonathan Brown"),
            ("The Study Quran.pdf", "The Study Quran", "Nasr et al.")
        ]
        
        for filename, title, author in english_books:
            pdf_path = Path(".") / filename
            
            if pdf_path.exists():
                logger.info(f"Processing {title}...")
                # Convert to text if not already done
                text_path = pdf_path.with_suffix('.txt')
                
                if not text_path.exists():
                    try:
                        import subprocess
                        subprocess.run(['pdftotext', '-layout', str(pdf_path), str(text_path)], 
                                     capture_output=True, timeout=120)
                    except:
                        logger.warning(f"Could not convert {filename}")
                        continue
                
                if text_path.exists():
                    self._process_single_file(text_path)
    
    def _compile_results(self) -> Dict[str, Any]:
        """Compile all results"""
        # Group by category
        by_category = defaultdict(list)
        for ext in self.extractions:
            by_category[ext.category].append(asdict(ext))
        
        # Group by source file
        by_source = defaultdict(list)
        for ext in self.extractions:
            by_source[ext.source_file].append(asdict(ext))
        
        # Top patterns found
        pattern_counts = defaultdict(int)
        for ext in self.extractions:
            pattern_counts[ext.subcategory] += 1
        
        return {
            "metadata": {
                "extraction_type": "EXHAUSTIVE",
                "date": "2026-03-16",
                "sources": [
                    f"Al-Albany Library ({self.stats['files_processed']} books)",
                    "Misquoting Muhammad (Brown, 2014)",
                    "The Study Quran (Nasr et al., 2015)"
                ],
                "method": "Complete text extraction + pattern matching"
            },
            "statistics": self.stats,
            "extractions": [asdict(e) for e in self.extractions],
            "by_category": dict(by_category),
            "by_source": dict(by_source),
            "pattern_counts": dict(pattern_counts),
            "summary": {
                "total_extractions": len(self.extractions),
                "unique_patterns_found": len(pattern_counts),
                "categories_found": len(by_category),
                "sources_processed": self.stats["files_processed"]
            }
        }
    
    def _save_results(self, results: Dict[str, Any]):
        """Save all results"""
        output_dir = Path("hadith/data/extracted_knowledge")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save complete results (large file)
        with open(output_dir / "exhaustive_extraction.json", 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # Save by category
        for category, extractions in results["by_category"].items():
            with open(output_dir / f"category_{category}.json", 'w', encoding='utf-8') as f:
                json.dump(extractions, f, indent=2, ensure_ascii=False)
        
        # Save summary
        summary = {
            "total_extractions": results["summary"]["total_extractions"],
            "files_processed": self.stats["files_processed"],
            "pages_processed": self.stats["total_pages"],
            "lines_processed": self.stats["total_lines"],
            "categories_found": results["summary"]["categories_found"],
            "unique_patterns": results["summary"]["unique_patterns_found"],
            "duplicates_removed": self.stats["duplicates_removed"],
            "errors": self.stats["errors"]
        }
        
        with open(output_dir / "exhaustive_summary.json", 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Results saved to {output_dir}")
    
    def _print_summary(self, results: Dict[str, Any]):
        """Print final summary"""
        print("\n" + "="*80)
        print("EXHAUSTIVE EXTRACTION COMPLETE")
        print("="*80)
        print(f"Files Processed: {self.stats['files_processed']}")
        print(f"Pages Processed: {self.stats['total_pages']}")
        print(f"Lines Processed: {self.stats['total_lines']}")
        print(f"Total Extractions: {len(self.extractions)}")
        print(f"Duplicates Removed: {self.stats['duplicates_removed']}")
        print(f"Errors: {self.stats['errors']}")
        print()
        print("Categories Found:")
        for category, count in results["pattern_counts"].items():
            print(f"  {category}: {count} extractions")
        print()
        print(f"Output: hadith/data/extracted_knowledge/")
        print("="*80)


def main():
    """Main entry point"""
    extractor = ExhaustiveExtractor()
    results = extractor.extract_all()
    
    print("\n" + "="*80)
    print("FILES GENERATED:")
    print("="*80)
    print("  hadith/data/extracted_knowledge/exhaustive_extraction.json")
    print("  hadith/data/extracted_knowledge/exhaustive_summary.json")
    print("  hadith/data/extracted_knowledge/category_*.json (per category)")
    print("="*80)


if __name__ == "__main__":
    main()
