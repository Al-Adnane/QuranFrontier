#!/bin/bash
# MASSIVELY PARALLEL OCR - Uses all 8 CPU cores
# Processes 8 books simultaneously instead of 4

PDF_DIR="/Users/mac/Desktop/QuranFrontier/hadith/data/books/alalbany_library"
OUTPUT_DIR="$PDF_DIR/ocr_output"
LOG_FILE="$PDF_DIR/ocr_progress_fast.log"

mkdir -p "$OUTPUT_DIR"

echo "========================================" > "$LOG_FILE"
echo "MASSIVELY PARALLEL OCR - 8 CORES" >> "$LOG_FILE"
echo "$(date)" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

# Function to process single book
process_book() {
    local pdf="$1"
    local filename=$(basename "$pdf" .pdf)
    local temp_dir="$OUTPUT_DIR/temp_${filename}"
    
    mkdir -p "$temp_dir"
    
    # Convert PDF to PNG images (fast, lower resolution for speed)
    pdftoppm -png -r 150 "$pdf" "$temp_dir/page" 2>/dev/null
    
    # OCR each page with tesseract (fast mode)
    for png in "$temp_dir"/*.png; do
        if [ -f "$png" ]; then
            tesseract "$png" "$png" -l ara+eng --psm 6 2>/dev/null
            rm "$png"
        fi
    done
    
    # Combine all text
    cat "$temp_dir"/*.txt > "$OUTPUT_DIR/${filename}.txt" 2>/dev/null
    
    # Cleanup temp directory
    rm -rf "$temp_dir"
    
    echo "$(date '+%H:%M:%S') - Completed: $filename" >> "$LOG_FILE"
}

export -f process_book
export OUTPUT_DIR

# Get list of PDFs that haven't been processed yet
pdfs=()
for pdf in "$PDF_DIR"/K*.pdf; do
    filename=$(basename "$pdf" .pdf)
    if [ ! -f "$OUTPUT_DIR/${filename}.txt" ] || [ ! -s "$OUTPUT_DIR/${filename}.txt" ]; then
        pdfs+=("$pdf")
    fi
done

total=${#pdfs[@]}
echo "Total PDFs to process: $total" >> "$LOG_FILE"
echo "Starting massively parallel OCR with 8 processes..."
echo ""
echo "Processing $total books with 8 parallel processes..."

# Process 8 books at a time (one per CPU core)
count=0
for pdf in "${pdfs[@]}"; do
    filename=$(basename "$pdf" .pdf)
    
    # Skip if already done
    if [ -f "$OUTPUT_DIR/${filename}.txt" ] && [ -s "$OUTPUT_DIR/${filename}.txt" ]; then
        continue
    fi
    
    echo "Starting: $filename (process $((count+1)))"
    process_book "$pdf" &
    count=$((count+1))
    
    # Wait when we hit 8 parallel processes
    if [ $((count % 8)) -eq 0 ]; then
        wait
        completed=$(ls "$OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)
        echo "Progress: $completed/$total books completed ($(date '+%H:%M:%S'))" >> "$LOG_FILE"
        echo "Batch complete: $completed/$total books done"
    fi
done

# Wait for all remaining processes
wait

# Final count
final_count=$(ls "$OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)

echo "" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"
echo "MASSIVELY PARALLEL OCR COMPLETE" >> "$LOG_FILE"
echo "$(date)" >> "$LOG_FILE"
echo "Total books processed: $final_count" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

echo ""
echo "========================================"
echo "MASSIVELY PARALLEL OCR COMPLETE!"
echo "========================================"
echo "Output: $OUTPUT_DIR"
echo "Books processed: $final_count"
echo "Log: $LOG_FILE"
echo ""
