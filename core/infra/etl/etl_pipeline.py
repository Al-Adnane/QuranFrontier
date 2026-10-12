#!/usr/bin/env python3
"""
Phase 1: Corpus Ingestion ETL Pipeline (Wired with Real Data)
Merges Quranic text, word corpus, morphological database, qiraat variants,
asbab al-nuzul, and tafsir into a unified corpus structure.
"""

import json
import hashlib
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, asdict
import unicodedata


@dataclass
class VerseData:
    """Represents a single Quranic verse with metadata."""
    verse_id: str
    surah_number: int
    surah_name_ar: str
    surah_name_en: str
    ayah_number: int
    text_ar: str
    text_en: str
    text_hash: str
    source: Dict
    revelation_context: Dict
    tafsir: List[Dict]
    hadith_references: List[Dict]

    def to_dict(self) -> Dict:
        return asdict(self)


class UTF8Validator:
    """Validates UTF-8 encoding consistency."""

    @staticmethod
    def validate_text(text: str) -> Tuple[bool, Optional[str]]:
        try:
            text.encode('utf-8').decode('utf-8')
            for char in text:
                if unicodedata.category(char) == 'Cn':
                    return False, f"Invalid Unicode character: U+{ord(char):04X}"
            return True, None
        except UnicodeDecodeError as e:
            return False, f"UTF-8 encoding error: {str(e)}"
        except Exception as e:
            return False, f"Unexpected error: {str(e)}"

    @staticmethod
    def validate_corpus(verses: List[Dict]) -> Dict:
        report = {
            "valid": True,
            "total_verses": len(verses),
            "valid_verses": 0,
            "invalid_verses": [],
            "errors": []
        }
        for verse in verses:
            is_valid, error = UTF8Validator.validate_text(verse.get("text_ar", ""))
            if is_valid:
                report["valid_verses"] += 1
            else:
                report["invalid_verses"].append({
                    "verse_id": verse.get("verse_id"),
                    "error": error
                })
                report["valid"] = False
        return report


class HashVerifier:
    """Manages SHA-256 hashing and verification."""

    @staticmethod
    def compute_hash(text: str) -> str:
        return hashlib.sha256(text.encode('utf-8')).hexdigest()

    @staticmethod
    def verify_hash(text: str, stored_hash: str) -> bool:
        return HashVerifier.compute_hash(text) == stored_hash

    @staticmethod
    def generate_corpus_hash(verses: List[Dict]) -> str:
        corpus_json = json.dumps(verses, ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(corpus_json.encode('utf-8')).hexdigest()


class CorpusExtractor:
    """Main ETL pipeline for corpus extraction and merging."""

    def __init__(self, base_dir: str = None):
        if base_dir is None:
            base_dir = str(Path(__file__).parent.parent.parent)
        self.base_dir = Path(base_dir)
        self.corpus_dir = self.base_dir / "corpus"
        self.output_dir = self.corpus_dir

    def load_json(self, filename: str) -> any:
        """Load a JSON file from corpus directory."""
        filepath = self.corpus_dir / filename
        if not filepath.exists():
            print(f"[WARN] File not found: {filepath}")
            return None
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def extract_quran_base(self) -> List[Dict]:
        """Load real Quranic verses from fetched data."""
        print("[ETL] Loading Quranic base text from corpus/verses_raw.json...")
        verses = self.load_json("verses_raw.json")
        if not verses:
            raise RuntimeError("verses_raw.json not found. Run fetch_quran_corpus.py first.")

        print(f"[ETL] Loaded {len(verses)} verses (real Arabic text)")
        return verses

    def enrich_with_asbab(self, verses: List[Dict]) -> None:
        """Enrich verses with Asbab al-Nuzul revelation context."""
        print("[ETL] Enriching verses with Asbab al-Nuzul...")
        asbab = self.load_json("asbab_corpus.json")
        if not asbab:
            print("[WARN] asbab_corpus.json not found, skipping enrichment")
            return

        entries = asbab.get("entries", {})
        enriched = 0
        # The asbab schema keys each verse entry as
        # {verse_key, has_specific_sabab, period, theme, surah_name}.
        # Fields are read defensively: an absent key must not abort the
        # whole pipeline (it previously raised KeyError: 'occasion').
        for verse in verses:
            vk = verse["verse_key"]
            asbab_entry = entries.get(vk)
            if not asbab_entry:
                continue
            if asbab_entry.get("has_specific_sabab"):
                verse["revelation_context"]["asbab_al_nuzul"] = {
                    "occasion": asbab_entry.get("occasion"),
                    "source": asbab_entry.get("source"),
                    "context_type": asbab_entry.get("theme"),
                    "scholarly_consensus": asbab_entry.get("scholarly_consensus"),
                    "period": asbab_entry.get("period"),
                    "surah_name": asbab_entry.get("surah_name"),
                }
                enriched += 1

        print(f"[ETL] Enriched {enriched} verses with specific asbab al-nuzul")

    def enrich_with_word_data(self, verses: List[Dict]) -> None:
        """Enrich verses with word-level data (root, form, semantic fields)."""
        print("[ETL] Enriching verses with word corpus data...")
        word_corpus = self.load_json("word_corpus.json")
        if not word_corpus:
            print("[WARN] word_corpus.json not found, skipping word enrichment")
            return

        # Build verse_key -> words map
        verse_words = {}
        for w in word_corpus:
            vk = w["verse_key"]
            if vk not in verse_words:
                verse_words[vk] = []
            verse_words[vk].append({
                "word_id": w["word_id"],
                "text_ar": w["text_ar_full"],
                "text_stripped": w["text_ar_stripped"],
                "position": w["position_in_verse"],
                "root": w["root"],
                "word_class": w["word_class"],
                "form_number": w["form_number"],
                "has_definite_article": w["has_definite_article"],
                "occurrence_number": w["occurrence_number"],
                "semantic_fields": w["semantic_fields"],
            })

        enriched = 0
        for verse in verses:
            vk = verse["verse_key"]
            if vk in verse_words:
                verse["words"] = verse_words[vk]
                enriched += 1

        print(f"[ETL] Enriched {enriched} verses with word data")

    def merge_sources(self) -> Dict:
        """Merge all extracted sources into unified corpus."""
        print("[ETL] Merging all sources...")

        # 1. Load base verses (real text)
        verses = self.extract_quran_base()

        # 2. Load chapters metadata
        chapters = self.load_json("chapters.json")

        # 3. Enrich with asbab al-nuzul
        self.enrich_with_asbab(verses)

        # 4. Enrich with word-level data
        self.enrich_with_word_data(verses)

        # 5. Load morphological database
        morpho = self.load_json("morphological_database.json")

        # 6. Load qiraat data
        qiraat = self.load_json("qiraat_corpus.json")

        # 7. Build merged corpus
        corpus = {
            "metadata": {
                "corpus_id": f"corpus_{datetime.now().isoformat()}",
                "created_at": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
                "schema_version": "2.0",
                "total_verses": len(verses),
                "total_chapters": len(chapters) if chapters else 0,
                "total_roots": morpho["metadata"]["total_roots"] if morpho else 0,
                "qiraat_traditions": 10,
                "qiraat_variants": len(qiraat["variants"]) if qiraat else 0,
                "corpus_hash": HashVerifier.generate_corpus_hash(verses),
                "sources": [
                    {
                        "source_id": "quran_com_api",
                        "name": "Quran.com API v4",
                        "type": "Canonical Text",
                        "script": "Uthmani",
                        "url": "https://api.quran.com/api/v4",
                    },
                    {
                        "source_id": "sahih_international",
                        "name": "Sahih International Translation",
                        "type": "English Translation",
                        "translation_id": 20,
                    },
                ],
            },
            "chapters": chapters,
            "verses": verses,
            "morphological_database": morpho,
            "qiraat": qiraat,
        }

        print(f"[ETL] Merged corpus: {len(verses)} verses, "
              f"{len(chapters) if chapters else 0} chapters, "
              f"{morpho['metadata']['total_roots'] if morpho else 0} roots")
        return corpus

    def validate_corpus(self, corpus: Dict) -> Dict:
        """Run validation checks on corpus."""
        print("[VALIDATION] Running quality gates...")
        verses = corpus["verses"]

        validation_report = {
            "validation_timestamp": datetime.now().isoformat(),
            "corpus_id": corpus["metadata"]["corpus_id"],
            "quality_gates": [],
            "overall_status": "PASSED",
            "issues": []
        }

        # Gate 1: UTF-8 Validation
        print("[VALIDATION] Gate 1: UTF-8 Encoding...")
        utf8_validation = UTF8Validator.validate_corpus(verses)
        validation_report["quality_gates"].append({
            "gate_name": "UTF-8 Validation",
            "status": "PASSED" if utf8_validation["valid"] else "FAILED",
            "valid_verses": utf8_validation["valid_verses"],
            "total_verses": utf8_validation["total_verses"],
            "errors": utf8_validation["invalid_verses"][:5]
        })
        if not utf8_validation["valid"]:
            validation_report["overall_status"] = "FAILED"

        # Gate 2: Verse Completeness
        print("[VALIDATION] Gate 2: Verse Completeness...")
        verse_count = len(verses)
        completeness_pct = (verse_count / 6236) * 100
        status = "PASSED" if verse_count >= 6236 else "FAILED"
        validation_report["quality_gates"].append({
            "gate_name": "Verse Completeness",
            "status": status,
            "verses_found": verse_count,
            "verses_expected": 6236,
            "completeness_percent": completeness_pct
        })
        if verse_count < 6236:
            validation_report["overall_status"] = "FAILED"
            validation_report["issues"].append(f"Only {verse_count}/6236 verses found")

        # Gate 3: Hash Verification
        print("[VALIDATION] Gate 3: Hash Verification...")
        hash_failures = 0
        for verse in verses:
            if not HashVerifier.verify_hash(verse["text_ar"], verse["text_hash"]):
                hash_failures += 1
        validation_report["quality_gates"].append({
            "gate_name": "Hash Verification",
            "status": "PASSED" if hash_failures == 0 else "FAILED",
            "total_verses": len(verses),
            "hash_mismatches": hash_failures
        })
        if hash_failures > 0:
            validation_report["overall_status"] = "FAILED"

        # Gate 4: Source Attribution
        print("[VALIDATION] Gate 4: Source Attribution...")
        unattributed = sum(1 for v in verses if not v.get("source"))
        validation_report["quality_gates"].append({
            "gate_name": "Source Attribution",
            "status": "PASSED" if unattributed == 0 else "FAILED",
            "attributed_verses": len(verses) - unattributed,
            "total_verses": len(verses)
        })
        if unattributed > 0:
            validation_report["overall_status"] = "FAILED"

        # Gate 5: Real Text Verification (not placeholder)
        print("[VALIDATION] Gate 5: Real Text Verification...")
        placeholder_count = 0
        for verse in verses:
            text = verse.get("text_ar", "")
            # Check if text is a placeholder like "1:1" or "Verse X of Surah Y"
            if re.match(r'^\d+:\d+$', text.strip()):
                placeholder_count += 1
            elif text.startswith("Verse ") and " of Surah " in text:
                placeholder_count += 1

        real_text_count = len(verses) - placeholder_count
        validation_report["quality_gates"].append({
            "gate_name": "Real Text Verification",
            "status": "PASSED" if placeholder_count == 0 else "FAILED",
            "real_text_verses": real_text_count,
            "placeholder_verses": placeholder_count,
            "total_verses": len(verses)
        })
        if placeholder_count > 0:
            validation_report["overall_status"] = "FAILED"
            validation_report["issues"].append(
                f"{placeholder_count} verses have placeholder text"
            )

        return validation_report

    def save_corpus(self, corpus: Dict, validation_report: Dict) -> Tuple[str, str]:
        """Save merged corpus and validation report to disk."""
        print("[OUTPUT] Writing corpus files...")

        corpus_path = self.output_dir / "merged_corpus.json"
        with open(corpus_path, 'w', encoding='utf-8') as f:
            json.dump(corpus, f, ensure_ascii=False, indent=2)
        size_mb = corpus_path.stat().st_size / (1024 * 1024)
        print(f"[OUTPUT] Corpus saved: {corpus_path} ({size_mb:.1f} MB)")

        report_path = self.output_dir / "validation_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(validation_report, f, ensure_ascii=False, indent=2)
        print(f"[OUTPUT] Validation report saved: {report_path}")

        return str(corpus_path), str(report_path)

    def run(self) -> Dict:
        """Execute complete ETL pipeline."""
        print("\n" + "=" * 70)
        print("PHASE 1: CORPUS INGESTION ETL PIPELINE (REAL DATA)")
        print("=" * 70)

        try:
            corpus = self.merge_sources()
            validation_report = self.validate_corpus(corpus)
            corpus_path, report_path = self.save_corpus(corpus, validation_report)

            print("\n" + "=" * 70)
            print("ETL PIPELINE COMPLETION SUMMARY")
            print("=" * 70)
            print(f"Verses extracted:      {corpus['metadata']['total_verses']}")
            print(f"Chapters extracted:    {corpus['metadata']['total_chapters']}")
            print(f"Unique roots:          {corpus['metadata']['total_roots']}")
            print(f"Qiraat traditions:     {corpus['metadata']['qiraat_traditions']}")
            print(f"Corpus hash:           {corpus['metadata'].get('corpus_hash', 'N/A')[:16]}...")
            print(f"Validation status:     {validation_report['overall_status']}")

            for gate in validation_report["quality_gates"]:
                print(f"  - {gate['gate_name']}: {gate['status']}")

            print(f"\nOutputs:")
            print(f"  - {corpus_path}")
            print(f"  - {report_path}")
            print("=" * 70 + "\n")

            return {
                "status": "SUCCESS",
                "corpus_path": corpus_path,
                "report_path": report_path,
                "corpus_stats": corpus["metadata"],
                "validation": validation_report
            }

        except Exception as e:
            print(f"\n[ERROR] ETL Pipeline failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                "status": "FAILED",
                "error": str(e)
            }


import re


if __name__ == "__main__":
    extractor = CorpusExtractor()
    result = extractor.run()
    sys.exit(0 if result["status"] == "SUCCESS" else 1)
