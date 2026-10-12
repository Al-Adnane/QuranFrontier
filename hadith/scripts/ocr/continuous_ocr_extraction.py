#!/usr/bin/env python3
"""
Continuous OCR Extraction and Integration Pipeline
Monitors OCR output, extracts math sciences, integrates with models, and cleans up
"""

import os
import subprocess
import time
from pathlib import Path
from datetime import datetime

OCR_OUTPUT = Path("hadith/data/books/alalbany_library/ocr_output")
PROCESSED_FILE = Path("hadith/data/books/alalbany_library/.processed_files.txt")
EXTRACTION_SCRIPT = "hadith/tools/scripts/ocr/enhanced_extract_from_ocr.py"
INTEGRATION_SCRIPT = "hadith/tools/scripts/ocr/ocr_model_integration.py"

def get_processed_files():
    """Get set of already processed files"""
    if PROCESSED_FILE.exists():
        with open(PROCESSED_FILE, 'r') as f:
            return set(line.strip() for line in f if line.strip())
    return set()

def save_processed_files(files):
    """Save processed files list"""
    with open(PROCESSED_FILE, 'w') as f:
        for file in sorted(files):
            f.write(file + '\n')

def get_current_ocr_files():
    """Get current OCR output files"""
    return set(str(f) for f in OCR_OUTPUT.glob("*.txt"))

def ocr_is_running():
    """Check if OCR processes are still running"""
    result = subprocess.run(
        "ps aux | grep -E 'tesseract|python.*ocr' | grep -v grep | wc -l",
        shell=True, capture_output=True, text=True
    )
    count = int(result.stdout.strip())
    return count > 0

def run_extraction():
    """Run mathematical extraction"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Running extraction...")
    result = subprocess.run(
        ["python3", EXTRACTION_SCRIPT],
        capture_output=True, text=True, timeout=600
    )
    print(result.stdout[-1000:] if len(result.stdout) > 1000 else result.stdout)
    if result.stderr:
        print(result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)

def run_integration():
    """Run model integration"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Running model integration...")
    result = subprocess.run(
        ["python3", INTEGRATION_SCRIPT],
        capture_output=True, text=True, timeout=300
    )
    print(result.stdout[-800:] if len(result.stdout) > 800 else result.stdout)

def main():
    print("=" * 60)
    print("Continuous OCR Extraction Pipeline")
    print(f"Started: {datetime.now()}")
    print("=" * 60)
    
    processed = get_processed_files()
    
    while True:
        current = get_current_ocr_files()
        new_files = current - processed
        
        if new_files:
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Found {len(new_files)} new OCR file(s)")
            
            # Run extraction
            run_extraction()
            
            # Run integration
            run_integration()
            
            # Update processed files
            processed = current
            save_processed_files(processed)
            
            # Remove processed OCR files
            for file_path in new_files:
                try:
                    Path(file_path).unlink()
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Removed: {Path(file_path).name}")
                except Exception as e:
                    print(f"Error removing {file_path}: {e}")
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Extraction cycle complete")
        
        # Check if OCR is still running
        if not ocr_is_running():
            # Wait and check again
            time.sleep(30)
            if not ocr_is_running():
                print(f"\n[{datetime.now().strftime('%H:%M:%S')}] OCR completed - running final extraction...")
                run_extraction()
                run_integration()
                
                # Cleanup all remaining OCR files
                for f in OCR_OUTPUT.glob("*.txt"):
                    f.unlink()
                
                print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Pipeline complete!")
                break
        
        time.sleep(60)
    
    print("=" * 60)
    print(f"Pipeline Finished: {datetime.now()}")
    print("=" * 60)

if __name__ == "__main__":
    main()
