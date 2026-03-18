#!/bin/bash
# Fast Parallel OCR for Al-Albany Library
# Processes multiple books simultaneously

PDF_DIR="hadith/data/books/alalbany_library"
OUTPUT_DIR="hadith/data/books/alalbany_library/ocr_output"
LOG_FILE="hadith/data/books/alalbany_library/ocr_progress.log"

mkdir -p "$OUTPUT_DIR"

echo "========================================" > "$LOG_FILE"
echo "PARALLEL OCR PROCESS STARTED" >> "$LOG_FILE"
echo "$(date)" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

# Function to process single book
process_book() {
    local pdf="$1"
    local filename=$(basename "$pdf" .pdf)
    local temp_dir="$OUTPUT_DIR/temp_${filename}"
    
    mkdir -p "$temp_dir"
    
    # Convert PDF to PNG images (lower resolution for speed)
    pdftoppm -png -r 200 "$pdf" "$temp_dir/page" 2>/dev/null
    
    # OCR each page
    local page_count=0
    for png in "$temp_dir"/*.png; do
        if [ -f "$png" ]; then
            tesseract "$png" "$png" -l ara+eng quiet 2>/dev/null
            rm "$png"
            page_count=$((page_count + 1))
        fi
    done
    
    # Combine all text
    cat "$temp_dir"/*.txt > "$OUTPUT_DIR/${filename}.txt" 2>/dev/null
    
    # Cleanup
    rm -rf "$temp_dir"
    
    echo "$(date '+%H:%M:%S') - Completed: $filename ($page_count pages)" >> "$LOG_FILE"
}

export -f process_book
export OUTPUT_DIR

# Get list of PDFs
pdfs=("$PDF_DIR"/K*.pdf)
total=${#pdfs[@]}
processed=0

echo "Total PDFs to process: $total" >> "$LOG_FILE"

# Process in parallel (4 at a time)
for pdf in "${pdfs[@]}"; do
    filename=$(basename "$pdf" .pdf)
    
    # Skip if already done
    if [ -f "$OUTPUT_DIR/${filename}.txt" ] && [ -s "$OUTPUT_DIR/${filename}.txt" ]; then
        echo "Skipping $filename (already done)"
        continue
    fi
    
    echo "Processing: $filename"
    process_book "$pdf" &
    processed=$((processed + 1))
    
    # Limit to 4 parallel processes
    if [ $((processed % 4)) -eq 0 ]; then
        wait
        completed=$(ls "$OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)
        echo "Progress: $completed/$total books completed" >> "$LOG_FILE"
    fi
done

# Wait for all to complete
wait

# Final count
final_count=$(ls "$OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)

echo "" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"
echo "OCR COMPLETE" >> "$LOG_FILE"
echo "$(date)" >> "$LOG_FILE"
echo "Total books processed: $final_count" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

echo ""
echo "========================================"
echo "ALL OCR PROCESSING COMPLETE"
echo "========================================"
echo "Output: $OUTPUT_DIR"
echo "Books processed: $final_count"
echo "Log: $LOG_FILE"
echo ""
