#!/usr/bin/env python3
"""
Enhanced Mathematical Extraction from OCR Results
Integrated with QuranFrontier Tier 1-3 Models

Extracts and formalizes mathematical formulations from core.hadith sciences:
- Isnad analysis (graph structures)
- Probability/certainty grading
- Logical operations (naskh, tarjeeh)
- Statistical patterns

Author: QuranFrontier Team
Date: March 16, 2026
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Set, Tuple, Optional
from dataclasses import dataclass, field, asdict
import logging
from collections import defaultdict
import hashlib
from datetime import datetime
import sys

# Add src to path for hadith integrity imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
try:
    from hadith_math.integrity.narrator_tokenizer import NarratorTokenValidator
except ImportError:
    NarratorTokenValidator = None

# Import from our new reasoning modules
try:
    from core.islamic.quran_core.reasoning.isnad_gnn import Narrator, NarratorReliability, IsnadChain, NarratorEdge
    from core.islamic.quran_core.reasoning.deontic_verification import DeonticMode, DeonticClaim
    from core.islamic.quran_core.reasoning.temporal_graph import RevelationEvent
    HAS_REASONING = True
except ImportError:
    HAS_REASONING = False
    print("Warning: Reasoning modules not available, running in standalone mode")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hadith/data/extracted_knowledge/extraction.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class MathematicalExtraction:
    """Enhanced mathematical extraction from OCR text"""
    id: str
    source_book: str
    source_file: str
    page_number: int
    line_number: int
    category: str
    subcategory: str
    arabic_text: str
    english_translation: str
    mathematical_formalization: str
    logical_structure: Optional[Dict] = None
    graph_representation: Optional[Dict] = None
    variables: Dict[str, str] = field(default_factory=dict)
    conditions: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    confidence: float = 0.0
    raw_context: str = ""
    hash: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> dict:
        return asdict(self)


class EnhancedOCRExtractor:
    """
    Enhanced extractor with integration to Tier 1-3 models.
    
    Extracts mathematical formulations and converts them to:
    - Graph structures (for Isnad GNN)
    - Deontic claims (for Z3 verification)
    - Temporal events (for revelation graph)
    - Quantum states (for tafsir model)
    """

    def __init__(
        self,
        ocr_output_dir: str = "hadith/data/books/alalbany_library/ocr_output",
        output_dir: str = "hadith/data/extracted_knowledge"
    ):
        self.ocr_output_dir = Path(ocr_output_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.extractions: List[MathematicalExtraction] = []
        self.seen_hashes: Set[str] = set()
        
        self.stats = {
            "files_processed": 0,
            "total_lines": 0,
            "extractions_made": 0,
            "duplicates_removed": 0,
            "errors": 0,
            "by_category": defaultdict(int),
            "by_book": defaultdict(int)
        }
        
        # Load comprehensive patterns
        self.patterns = self._load_patterns()
        
        # Initialize model integrations
        if HAS_REASONING:
            self.isnad_converter = IsnadConverter()
            self.deontic_converter = DeonticConverter()
            self.temporal_converter = TemporalConverter()
        
    def _load_patterns(self) -> Dict[str, Dict[str, List[str]]]:
        """Load comprehensive Arabic mathematical patterns"""
        return {
            "grading": {
                "sahih": ["صحيح", "أصح", "صحة", "صح", "السند الصحيح", "إسناد صحيح", "على شرط الشيخين"],
                "hasan": ["حسن", "أحسن", "حسنة", "حسنه", "إسناد حسن", "حسن لذاته", "حسن لغيره"],
                "daif": ["ضعيف", "واهي", "أضعف", "ضعف", "إسناد ضعيف", "وهي", "الضعف", "أوهى"],
                "mawdu": ["موضوع", "مفتري", "كذب", "باطل", "ملفق", "مكذوب", "لا يصح", "مصنوع"],
                "munkar": ["منكر", "نكار", "منكرة", "الإنكار"],
                "mushkil": ["مشكل", "غريب", "مشكلة", "إشكال"],
            },
            "narrator_evaluation": {
                "thiqah": ["ثقة", "موثوق", "ثقات", "العدول", "عادل", "مأمون", "حجة", "إمام", "متقن"],
                "saduq": ["صدوق", "صادق", "صدوقة", "حسن الحديث", "لا بأس به"],
                "daif_narrator": ["ضعيف الحديث", "سيئ الحفظ", "كثير الخطأ", "مضطرب"],
                "matruk": ["متروك", "متهم", "كذاب", "وضّاع"],
                "mubham": ["مبهم", "مجهول", "مجهول العين", "مبهم الاسم"],
            },
            "connectivity": {
                "muttasil": ["متصل", "اتصل", "اتصال", "السند متصل"],
                "munqati": ["منقطع", "انقطع", "انقطاع", "السند منقطع"],
                "muallaq": ["معلق", "علق", "تعليق", "أول السند"],
                "mursal": ["مرسل", "أرسل", "إرسال", "بعد التابعي"],
                "muadal": ["معضل", "عضل", "إعضال", "ذهب رجلين"],
                "mudtarib": ["مضطرب", "اضطرب", "اضطراب", "على أوجه"],
            },
            "logical_operations": {
                "tarjeeh": ["ترجيح", "رجّح", "أرجح", "الراجح", "المختار"],
                "taraqquh": ["تأرجح", "بين رأيين", "متردد"],
                "naskh": ["ناسخ", "منسوخ", "نسخ", "النسخ", "قبل النسخ", "بعد النسخ"],
                "takhsis": ["تخصيص", "خصّص", "مخصص", "العام المخصص"],
                "taqyid": ["تقييد", "قيّد", "مقيد", "المطلق المقيد"],
            },
            "probability_certainty": {
                "certainty": ["يقين", "جزم", "قطع", "أكيد", "لا شك", "تحقق"],
                "probability": ["ظن", "غالب", "محتمل", "يحتمل", "الأظهر", "الراجح"],
                "possibility": ["جائز", "ممكن", "محتمل", "لا يبعد"],
                "doubt": ["شك", "ريب", "وهم", "استبعاد", "بعيد"],
            },
            "quantification": {
                "universal": ["كل", "جميع", "كافة", "عام", "شامل", "كلّ"],
                "particular": ["بعض", "جزئي", "خاص", "فرد", "واحد"],
                "majority": ["أكثر", "جمهور", "أغلب", "معظم"],
                "minority": ["أقل", "قلة", "نادر", "قليل"],
            },
            "conditions_implications": {
                "condition": ["شرط", "إن", "إذا", "متى", "حيثما", "أينما"],
                "premise": ["مقدمة", "فرض", "تقدير", "لو"],
                "conclusion": ["نتيجة", "لذا", "إذن", "فـ", "إذاً"],
                "implication": ["يلزم", "يستلزم", "لوازم", "مقتضى"],
            },
            "numerical": {
                "numbers": ["واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة", "عشرة"],
                "ordinals": ["الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع"],
                "fractions": ["نصف", "ثُلث", "رُبع", "خُمس", "سُدس", "ثُلثا", "نِصفا"],
            }
        }

    def extract_from_file(self, file_path: Path) -> List[MathematicalExtraction]:
        """Extract mathematical formulations from a single OCR file"""
        extractions = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Error reading {file_path}: {e}")
            self.stats["errors"] += 1
            return extractions
        
        # Get book name from filename
        book_name = file_path.stem
        self.stats["files_processed"] += 1
        
        # Process line by line for precise extraction
        lines = content.split('\n')
        for line_num, line in enumerate(lines, 1):
            if len(line.strip()) < 10:  # Skip very short lines
                continue
            
            self.stats["total_lines"] += 1
            
            # Try to match patterns
            for category, subcategories in self.patterns.items():
                for subcategory, patterns in subcategories.items():
                    for pattern in patterns:
                        if pattern in line:
                            extraction = self._create_extraction(
                                line=line,
                                line_number=line_num,
                                book_name=book_name,
                                file_name=file_path.name,
                                category=category,
                                subcategory=subcategory,
                                matched_pattern=pattern
                            )
                            
                            if extraction and extraction.hash not in self.seen_hashes:
                                self.seen_hashes.add(extraction.hash)
                                extractions.append(extraction)
                                self.stats["extractions_made"] += 1
                                self.stats["by_category"][category] += 1
                                self.stats["by_book"][book_name] += 1
                                break
        
        return extractions

    def _create_extraction(
        self,
        line: str,
        line_number: int,
        book_name: str,
        file_name: str,
        category: str,
        subcategory: str,
        matched_pattern: str
    ) -> Optional[MathematicalExtraction]:
        """Create a structured extraction from matched text"""
        
        # Generate unique ID
        extraction_id = f"ext_{book_name}_{line_number}_{hashlib.sha256(line.encode()).hexdigest()[:8]}"
        
        # Create hash for deduplication
        content_hash = hashlib.sha256(f"{book_name}:{line}".encode()).hexdigest()
        
        # Extract mathematical formalization
        formalization = self._formalize(line, category, subcategory)
        
        # Extract logical structure if applicable
        logical_structure = self._extract_logical_structure(line, category)
        
        # Extract graph representation if applicable
        graph_representation = self._extract_graph_structure(line, category)
        
        # Calculate confidence based on pattern clarity
        confidence = self._calculate_confidence(line, matched_pattern, category)
        
        extraction = MathematicalExtraction(
            id=extraction_id,
            source_book=book_name,
            source_file=file_name,
            page_number=0,  # Would need page tracking
            line_number=line_number,
            category=category,
            subcategory=subcategory,
            arabic_text=line.strip(),
            english_translation="",  # Would need translation service
            mathematical_formalization=formalization,
            logical_structure=logical_structure,
            graph_representation=graph_representation,
            confidence=confidence,
            raw_context=line,
            hash=content_hash
        )
        
        return extraction

    def _formalize(self, text: str, category: str, subcategory: str) -> str:
        """Convert Arabic text to mathematical formalization"""
        
        formalizations = {
            "grading": lambda c, s: f"Grade(hadith) = {s.upper()}",
            "narrator_evaluation": lambda c, s: f"Reliability(narrator) = {s.upper()}",
            "connectivity": lambda c, s: f"Isnad.status = {s.upper()}",
            "logical_operations": lambda c, s: f"Logic.op = {s.upper()}(P, Q)",
            "probability_certainty": lambda c, s: f"P(proposition) ∈ [{s.upper()}]",
            "quantification": lambda c, s: f"Quantifier = {s.upper()}(x)",
            "conditions_implications": lambda c, s: f"P → Q [{s.upper()}]",
            "numerical": lambda c, s: f"Count = {s.upper()}",
        }
        
        return formalizations.get(category, lambda c, s: f"Formal({s})")(category, subcategory)

    def _extract_logical_structure(self, text: str, category: str) -> Optional[Dict]:
        """Extract logical structure from text"""
        if category != "logical_operations" and category != "conditions_implications":
            return None
        
        # Detect logical operators
        structure = {
            "type": "unknown",
            "premises": [],
            "conclusion": "",
            "operator": ""
        }
        
        # Check for implication
        if "يلزم" in text or "يستلزم" in text:
            structure["type"] = "implication"
            structure["operator"] = "→"
        elif "إذا" in text or "إن" in text:
            structure["type"] = "conditional"
            structure["operator"] = "→"
        elif "لذا" in text or "إذن" in text:
            structure["type"] = "inference"
            structure["operator"] = "∴"
        
        return structure

    def _extract_graph_structure(self, text: str, category: str) -> Optional[Dict]:
        """Extract graph structure for isnad analysis"""
        if category not in ["narrator_evaluation", "connectivity", "grading"]:
            return None

        # Try to detect narrator chain patterns
        graph = {
            "nodes": [],
            "edges": [],
            "type": "isnad"
        }

        # Look for narrator indicators
        narrator_markers = ["عن", "حدثنا", "أخبرنا", "سمعت", "قال"]

        parts = text.split()
        current_narrator = None

        for i, part in enumerate(parts):
            for marker in narrator_markers:
                if marker in part:
                    if current_narrator:
                        graph["nodes"].append(current_narrator)
                    current_narrator = part.replace(marker, "").strip()
                    if current_narrator and len(current_narrator) > 2:
                        graph["nodes"].append(current_narrator)

        # Step 1: Filter and clean narrator tokens
        if NarratorTokenValidator:
            graph["nodes"] = NarratorTokenValidator.filter_tokens(graph["nodes"])
            graph["nodes"] = NarratorTokenValidator.deduplicate_consecutive(graph["nodes"])

        # Step 2: Create edges between consecutive narrators with self-loop guard
        for i in range(len(graph["nodes"]) - 1):
            source = graph["nodes"][i]
            target = graph["nodes"][i + 1]

            # GUARD: Skip self-loops
            if source != target:
                graph["edges"].append({
                    "source": source,
                    "target": target,
                    "relation": "narrates_from"
                })

        return graph if graph["nodes"] else None

    def _calculate_confidence(self, text: str, pattern: str, category: str) -> float:
        """Calculate confidence score for extraction"""
        confidence = 0.5  # Base confidence
        
        # Longer text = higher confidence
        if len(text) > 50:
            confidence += 0.1
        if len(text) > 100:
            confidence += 0.1
        
        # Multiple pattern matches = higher confidence
        pattern_count = text.count(pattern)
        if pattern_count > 1:
            confidence += 0.1
        
        # Certain categories have higher inherent confidence
        high_confidence_categories = ["grading", "narrator_evaluation"]
        if category in high_confidence_categories:
            confidence += 0.1
        
        return min(confidence, 1.0)

    def process_all(self) -> Dict[str, Any]:
        """Process all OCR output files"""
        logger.info(f"Starting extraction from {self.ocr_output_dir}")
        
        # Find all OCR output files
        ocr_files = list(self.ocr_output_dir.glob("*.txt"))
        
        if not ocr_files:
            logger.warning(f"No OCR files found in {self.ocr_output_dir}")
            return self.stats
        
        logger.info(f"Found {len(ocr_files)} OCR files")
        
        # Process each file
        for ocr_file in ocr_files:
            if ocr_file.name.startswith("K") and not ocr_file.name.count("-"):
                # Process combined book files (not individual pages)
                logger.info(f"Processing {ocr_file.name}")
                extractions = self.extract_from_file(ocr_file)
                self.extractions.extend(extractions)
        
        # Save results
        self.save_results()
        
        return self.stats

    def save_results(self):
        """Save extraction results to JSON"""
        # Save all extractions
        extractions_file = self.output_dir / "mathematical_extractions.json"
        with open(extractions_file, 'w', encoding='utf-8') as f:
            json.dump({
                "extractions": [e.to_dict() for e in self.extractions],
                "total_count": len(self.extractions)
            }, f, ensure_ascii=False, indent=2)
        
        # Save statistics
        stats_file = self.output_dir / "extraction_statistics.json"
        with open(stats_file, 'w', encoding='utf-8') as f:
            # Convert defaultdict to regular dict for JSON
            stats_dict = {
                **self.stats,
                "by_category": dict(self.stats["by_category"]),
                "by_book": dict(self.stats["by_book"])
            }
            json.dump(stats_dict, f, ensure_ascii=False, indent=2)
        
        # Save category breakdown
        self._save_category_breakdown()
        
        logger.info(f"Saved {len(self.extractions)} extractions to {extractions_file}")

    def _save_category_breakdown(self):
        """Save detailed category breakdown"""
        breakdown = defaultdict(list)
        
        for ext in self.extractions:
            breakdown[ext.category].append({
                "subcategory": ext.subcategory,
                "text": ext.arabic_text[:200],  # First 200 chars
                "formalization": ext.mathematical_formalization,
                "confidence": ext.confidence
            })
        
        breakdown_file = self.output_dir / "category_breakdown.json"
        with open(breakdown_file, 'w', encoding='utf-8') as f:
            json.dump(
                {k: v[:50] for k, v in breakdown.items()},  # Limit to 50 per category
                f,
                ensure_ascii=False,
                indent=2
            )


class IsnadConverter:
    """Convert extracted isnad patterns to GNN-ready format"""
    
    def convert(self, extraction: MathematicalExtraction) -> Optional[IsnadChain]:
        """Convert extraction to IsnadChain for GNN processing"""
        if not extraction.graph_representation:
            return None
        
        # Build IsnadChain from graph representation
        nodes = extraction.graph_representation.get("nodes", [])
        edges = extraction.graph_representation.get("edges", [])
        
        if not nodes:
            return None
        
        narrator_edges = []
        for edge in edges:
            narrator_edges.append(NarratorEdge(
                source=edge.get("target", ""),
                target=edge.get("source", ""),
                transmission_type="haddatha",
                is_written=False,
                temporal_gap=10,  # Default
                meeting_probability=0.8
            ))
        
        return IsnadChain(
            hadith_id=extraction.id,
            narrators=nodes,
            edges=narrator_edges,
            grade=extraction.subcategory if extraction.category == "grading" else None
        )


class DeonticConverter:
    """Convert extracted rulings to deontic claims"""
    
    def convert(self, extraction: MathematicalExtraction) -> Optional[DeonticClaim]:
        """Convert extraction to DeonticClaim for Z3 verification"""
        if extraction.category != "grading":
            return None
        
        # Map grading to deontic mode
        grade_to_deontic = {
            "sahih": DeonticMode.OBLIGATORY,
            "hasan": DeonticMode.RECOMMENDED,
            "daif": DeonticMode.DISCOURAGED,
            "mawdu": DeonticMode.FORBIDDEN
        }
        
        deontic_mode = grade_to_deontic.get(extraction.subcategory, DeonticMode.PERMISSIBLE)
        
        return DeonticClaim(
            claim_id=extraction.id,
            action=f"accept_hadith_{extraction.id}",
            deontic_mode=deontic_mode,
            source=extraction.source_book,
            confidence=extraction.confidence
        )


class TemporalConverter:
    """Convert extracted temporal references to revelation events"""
    
    def convert(self, extraction: MathematicalExtraction) -> Optional[RevelationEvent]:
        """Convert extraction to RevelationEvent for temporal graph"""
        if "naskh" not in extraction.category.lower():
            return None
        
        # Extract temporal information
        return RevelationEvent(
            verse_id="",  # Would need to extract from text
            surah=0,
            verse=0,
            timestamp=0.0,
            location="unknown",
            asbab_category="legal",
            historical_context=extraction.arabic_text[:200]
        )


def main():
    """Main extraction pipeline"""
    print("=" * 60)
    print("ENHANCED MATHEMATICAL EXTRACTION")
    print("Integrated with QuranFrontier Tier 1-3 Models")
    print("=" * 60)
    print()
    
    extractor = EnhancedOCRExtractor()
    stats = extractor.process_all()
    
    print()
    print("=" * 60)
    print("EXTRACTION COMPLETE")
    print("=" * 60)
    print(f"Files processed: {stats['files_processed']}")
    print(f"Lines processed: {stats['total_lines']}")
    print(f"Extractions made: {stats['extractions_made']}")
    print(f"Duplicates removed: {stats['duplicates_removed']}")
    print(f"Errors: {stats['errors']}")
    print()
    print("By Category:")
    for category, count in sorted(stats['by_category'].items()):
        print(f"  {category}: {count}")
    print()
    print(f"Output saved to: hadith/data/extracted_knowledge/")
    print("=" * 60)


if __name__ == "__main__":
    main()
