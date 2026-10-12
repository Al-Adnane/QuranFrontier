#!/usr/bin/env python3
"""
Fast Parallel OCR using PyMuPDF + Tesseract
Optimized for Arabic text extraction from PDF books
"""

import os
import sys
import subprocess
import tempfile
import shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
from datetime import datetime

try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False
    print("ERROR: PyMuPDF not installed. Run: pip3 install pymupdf")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('hadith/data/books/alalbany_library/ocr_pymupdf.log')
    ]
)
logger = logging.getLogger(__name__)


def pdf_to_images(pdf_path: str, temp_dir: str, dpi: int = 150) -> list:
    """Convert PDF pages to PNG images using PyMuPDF"""
    images = []
    try:
        doc = fitz.open(pdf_path)
        for page_num in range(len(doc)):
            page = doc[page_num]
            # Render page to image
            mat = fitz.Matrix(dpi/72, dpi/72)
            pix = page.get_pixmap(matrix=mat)
            img_path = os.path.join(temp_dir, f"page_{page_num:04d}.png")
            pix.save(img_path)
            images.append(img_path)
        doc.close()
        logger.info(f"Converted {len(images)} pages from {Path(pdf_path).name}")
    except Exception as e:
        logger.error(f"Error converting {pdf_path}: {e}")
    return images


def ocr_image(image_path: str, output_base: str) -> str:
    """Run Tesseract OCR on single image"""
    try:
        result = subprocess.run(
            ['tesseract', image_path, output_base, '-l', 'ara+eng', 'quiet'],
            capture_output=True,
            timeout=300
        )
        txt_path = output_base + '.txt'
        if os.path.exists(txt_path):
            with open(txt_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
    except Exception as e:
        logger.debug(f"OCR error on {image_path}: {e}")
    return ""


def process_pdf_book(pdf_path: str, output_dir: str, max_workers: int = 8) -> tuple:
    """Process single PDF book with parallel OCR"""
    pdf_name = Path(pdf_path).stem
    output_txt = os.path.join(output_dir, f"{pdf_name}.txt")
    
    # Skip if already done
    if os.path.exists(output_txt) and os.path.getsize(output_txt) > 0:
        return (pdf_name, "skipped", 0)
    
    temp_dir = tempfile.mkdtemp(prefix=f"ocr_{pdf_name}_")
    
    try:
        # Convert PDF to images
        images = pdf_to_images(pdf_path, temp_dir)
        if not images:
            return (pdf_name, "failed", 0)
        
        # OCR all pages in parallel
        texts = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            for img_path in images:
                out_base = os.path.join(temp_dir, f"out_{Path(img_path).stem}")
                future = executor.submit(ocr_image, img_path, out_base)
                futures[future] = img_path
            
            for future in as_completed(futures):
                text = future.result()
                if text:
                    texts.append(text)
        
        # Combine all text
        combined_text = '\n'.join(texts)
        with open(output_txt, 'w', encoding='utf-8') as f:
            f.write(combined_text)
        
        # Cleanup
        shutil.rmtree(temp_dir)
        
        return (pdf_name, "completed", len(images))
    
    except Exception as e:
        logger.error(f"Error processing {pdf_name}: {e}")
        shutil.rmtree(temp_dir, ignore_errors=True)
        return (pdf_name, "failed", 0)


def main():
    pdf_dir = Path("hadith/data/books/alalbany_library")
    output_dir = pdf_dir / "ocr_output"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Get all PDFs
    pdfs = sorted(pdf_dir.glob("K*.pdf"))
    total = len(pdfs)
    
    # Count already done
    done = sum(1 for p in pdfs if (output_dir / f"{p.stem}.txt").exists() 
               and (output_dir / f"{p.stem}.txt").stat().st_size > 0)
    
    logger.info(f"Total PDFs: {total}, Already done: {done}, Remaining: {total - done}")
    logger.info(f"Starting OCR with PyMuPDF + Tesseract ({datetime.now()})")
    
    completed = 0
    failed = 0
    skipped = done
    
    # Process with 3 parallel books
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {}
        for pdf in pdfs:
            output_txt = output_dir / f"{pdf.stem}.txt"
            if output_txt.exists() and output_txt.stat().st_size > 0:
                continue
            future = executor.submit(process_pdf_book, str(pdf), str(output_dir), 6)
            futures[future] = pdf
        
        for future in as_completed(futures):
            pdf_name, status, pages = future.result()
            if status == "completed":
                completed += 1
                logger.info(f"✓ {pdf_name} ({pages} pages) - Total: {skipped + completed}/{total}")
            elif status == "failed":
                failed += 1
                logger.warning(f"✗ {pdf_name} - failed")
    
    total_done = skipped + completed
    logger.info(f"\n{'='*60}")
    logger.info(f"OCR COMPLETE")
    logger.info(f"Total: {total_done}/{total} books")
    logger.info(f"Completed this run: {completed}")
    logger.info(f"Failed: {failed}")
    logger.info(f"{'='*60}")


if __name__ == "__main__":
    main()
