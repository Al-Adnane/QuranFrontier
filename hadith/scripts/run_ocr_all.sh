#!/bin/bash
# Exhaustive OCR for Al-Albany Library (204 PDFs)

PDF_DIR="hadith/data/books/alalbany_library"
OUTPUT_DIR="hadith/data/books/alalbany_library/ocr_output"

mkdir -p "$OUTPUT_DIR"

echo "========================================"
echo "EXHAUSTIVE OCR FOR AL-ALBANY LIBRARY"
echo "========================================"
echo "Processing 204 PDFs with Arabic OCR..."
echo ""

count=0
total=204

for pdf in "$PDF_DIR"/*.pdf; do
    count=$((count + 1))
    filename=$(basename "$pdf" .pdf)
    
    if [ $((count % 10)) -eq 0 ]; then
        echo "Processing PDF $count/$total: $filename"
    fi
    
    # Convert PDF to images and OCR
    # Using pdftoppm for conversion, tesseract for OCR
    pdftoppm -png -r 300 "$pdf" "$OUTPUT_DIR/${filename}_page" 2>/dev/null
    
    # OCR each page
    for png in "$OUTPUT_DIR/${filename}_page"*.png; do
        if [ -f "$png" ]; then
            tesseract "$png" "${png%.png}" -l ara+eng quiet 2>/dev/null
            rm "$png"  # Clean up PNG after OCR
        fi
    done
    
    # Combine all text files for this PDF
    cat "$OUTPUT_DIR/${filename}_page"*.txt > "$OUTPUT_DIR/${filename}.txt" 2>/dev/null
    rm "$OUTPUT_DIR/${filename}_page"*.txt 2>/dev/null
done

echo ""
echo "========================================"
echo "OCR COMPLETE"
echo "========================================"
echo "Output directory: $OUTPUT_DIR"
echo "Files generated: $(ls -1 $OUTPUT_DIR/*.txt 2>/dev/null | wc -l)"
echo ""
