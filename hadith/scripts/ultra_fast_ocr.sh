#!/bin/bash
# Ultra-Fast Parallel OCR for Al-Albany Library - Optimized Version
# Processes multiple books simultaneously with improved throughput

PDF_DIR="hadith/data/books/alalbany_library"
OUTPUT_DIR="hadith/data/books/alalbany_library/ocr_output"
LOG_FILE="hadith/data/books/alalbany_library/ocr_progress.log"
PROGRESS_FILE="hadith/data/books/alalbany_library/ocr_progress.json"

mkdir -p "$OUTPUT_DIR"

# Initialize log if needed
if [ ! -f "$LOG_FILE" ]; then
    echo "========================================" > "$LOG_FILE"
    echo "PARALLEL OCR PROCESS STARTED" >> "$LOG_FILE"
    echo "$(date)" >> "$LOG_FILE"
    echo "========================================" >> "$LOG_FILE"
fi

# Function to process single book with optimization
process_book_fast() {
    local pdf="$1"
    local filename=$(basename "$pdf" .pdf)
    local temp_dir="$OUTPUT_DIR/temp_${filename}"
    local output_file="$OUTPUT_DIR/${filename}.txt"

    # Skip if already done and has content
    if [ -f "$output_file" ] && [ -s "$output_file" ]; then
        echo "$(date '+%H:%M:%S') - Skipping $filename (already done)" >> "$LOG_FILE"
        return 0
    fi

    mkdir -p "$temp_dir"

    echo "$(date '+%H:%M:%S') - Processing: $filename" >> "$LOG_FILE"

    # Convert PDF to PNG images (optimized resolution)
    # Using -r 150 for speed, -alpha off for better OCR
    pdftoppm -png -r 150 -alpha off "$pdf" "$temp_dir/page" 2>/dev/null

    # Count pages
    local page_count=$(ls "$temp_dir"/page*.png 2>/dev/null | wc -l)

    if [ "$page_count" -eq 0 ]; then
        echo "$(date '+%H:%M:%S') - Failed: $filename (no pages)" >> "$LOG_FILE"
        rm -rf "$temp_dir"
        return 1
    fi

    # OCR each page sequentially (more reliable than parallel for Arabic)
    local page_num=0
    > "$temp_dir/all_text.txt"

    for png in "$temp_dir"/page*.png; do
        if [ -f "$png" ]; then
            # Run Tesseract for Arabic
            tesseract "$png" "$temp_dir/page_${page_num}" -l ara quiet 2>/dev/null
            if [ -f "$temp_dir/page_${page_num}.txt" ]; then
                cat "$temp_dir/page_${page_num}.txt" >> "$temp_dir/all_text.txt"
                echo "" >> "$temp_dir/all_text.txt"
            fi
            page_num=$((page_num + 1))
        fi
    done

    # Move combined text to output
    mv "$temp_dir/all_text.txt" "$output_file"

    # Get output size
    local output_size=$(du -h "$output_file" 2>/dev/null | cut -f1)

    # Cleanup temp files
    rm -rf "$temp_dir"

    echo "$(date '+%H:%M:%S') - Completed: $filename ($page_count pages, ${output_size})" >> "$LOG_FILE"
    return 0
}

export -f process_book_fast
export OUTPUT_DIR
export LOG_FILE

# Get list of PDFs (only K*.pdf files, excluding other files)
pdfs=()
while IFS= read -r pdf; do
    pdfs+=("$pdf")
done < <(ls "$PDF_DIR"/K*.pdf 2>/dev/null | sort)
total=${#pdfs[@]}

# Count already completed
completed_before=$(ls "$OUTPUT_DIR"/K*.txt 2>/dev/null | wc -l)
echo "Total PDFs: $total"
echo "Already completed: $completed_before"
echo "Remaining: $((total - completed_before))"

echo "" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"
echo "OPTIMIZED OCR RESTART" >> "$LOG_FILE"
echo "$(date)" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"
echo "Total PDFs: $total" >> "$LOG_FILE"
echo "Already completed: $completed_before" >> "$LOG_FILE"
echo "Remaining: $((total - completed_before))" >> "$LOG_FILE"

# Process in parallel (4 at a time for better reliability with Arabic)
processed=0
running=0
pids=()

for pdf in "${pdfs[@]}"; do
    filename=$(basename "$pdf" .pdf)

    # Skip if already done
    output_file="$OUTPUT_DIR/${filename}.txt"
    if [ -f "$output_file" ] && [ -s "$output_file" ]; then
        continue
    fi

    echo "Starting: $filename"
    process_book_fast "$pdf" &
    pids+=($!)
    processed=$((processed + 1))
    running=$((running + 1))

    # Limit to 4 parallel processes (reduced for better Arabic OCR reliability)
    if [ $running -ge 4 ]; then
        # Wait for at least one to complete
        wait -n 2>/dev/null || wait ${pids[0]} 2>/dev/null
        running=$((running - 1))
        completed=$(ls "$OUTPUT_DIR"/K*.txt 2>/dev/null | wc -l)
        echo "Progress: $completed/$total"
        echo "Progress: $completed/$total books completed" >> "$LOG_FILE"
    fi
done

# Wait for all remaining to complete
wait

# Final count
final_count=$(ls "$OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)
total_size=$(du -sh "$OUTPUT_DIR" 2>/dev/null | cut -f1)

echo "" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"
echo "OCR COMPLETE" >> "$LOG_FILE"
echo "$(date)" >> "$LOG_FILE"
echo "Total books processed: $final_count/$total" >> "$LOG_FILE"
echo "Total output size: $total_size" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

# Save progress JSON
cat > "$PROGRESS_FILE" << EOF
{
    "total_books": $total,
    "completed_books": $final_count,
    "output_size": "$total_size",
    "completion_time": "$(date -Iseconds)",
    "status": "complete"
}
EOF

echo ""
echo "========================================"
echo "ALL OCR PROCESSING COMPLETE"
echo "========================================"
echo "Output: $OUTPUT_DIR"
echo "Books processed: $final_count/$total"
echo "Total size: $total_size"
echo "Log: $LOG_FILE"
echo ""
