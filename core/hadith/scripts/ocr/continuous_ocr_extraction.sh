#!/bin/bash
# Continuous OCR Extraction and Integration Pipeline
# Runs extraction whenever new OCR files are available

OCR_OUTPUT="hadith/data/books/alalbany_library/ocr_output"
PROCESSED_MARKER="hadith/data/books/alalbany_library/.processed_files"
EXTRACTION_SCRIPT="hadith/tools/scripts/ocr/enhanced_extract_from_ocr.py"
INTEGRATION_SCRIPT="hadith/tools/scripts/ocr/ocr_model_integration.py"

mkdir -p "$(dirname $PROCESSED_MARKER)"
touch "$PROCESSED_MARKER"

echo "========================================"
echo "Continuous OCR Extraction Pipeline"
echo "Started: $(date)"
echo "========================================"

while true; do
    # Get list of new OCR files
    current_files=$(ls "$OCR_OUTPUT"/*.txt 2>/dev/null | sort)
    processed_files=$(cat "$PROCESSED_MARKER" 2>/dev/null | sort)
    
    # Find new files
    new_files=$(comm -23 <(echo "$current_files") <(echo "$processed_files") 2>/dev/null)
    
    if [ -n "$new_files" ]; then
        new_count=$(echo "$new_files" | wc -l)
        echo ""
        echo "[$(date '+%H:%M:%S')] Found $new_count new OCR file(s)"
        
        # Run extraction
        echo "[$(date '+%H:%M:%S')] Running extraction..."
        python3 "$EXTRACTION_SCRIPT" 2>&1 | tail -15
        
        # Run integration
        echo "[$(date '+%H:%M:%S')] Running model integration..."
        python3 "$INTEGRATION_SCRIPT" 2>&1 | tail -10
        
        # Mark files as processed
        echo "$current_files" > "$PROCESSED_MARKER"
        
        # Remove processed OCR files to free space
        echo "$new_files" | while read -r file; do
            if [ -f "$file" ]; then
                rm -f "$file"
                echo "[$(date '+%H:%M:%S')] Removed: $(basename $file)"
            fi
        done
        
        echo "[$(date '+%H:%M:%S')] Extraction cycle complete"
    fi
    
    # Check if OCR is still running
    ocr_running=$(ps aux | grep -E "tesseract|python.*ocr" | grep -v grep | wc -l)
    if [ "$ocr_running" -eq 0 ]; then
        # Wait a bit and check again (OCR might be between books)
        sleep 30
        ocr_running=$(ps aux | grep -E "tesseract|python.*ocr" | grep -v grep | wc -l)
        if [ "$ocr_running" -eq 0 ]; then
            echo ""
            echo "[$(date '+%H:%M:%S')] OCR completed - running final extraction..."
            python3 "$EXTRACTION_SCRIPT" 2>&1 | tail -15
            python3 "$INTEGRATION_SCRIPT" 2>&1 | tail -10
            
            # Cleanup all remaining OCR files
            rm -f "$OCR_OUTPUT"/*.txt 2>/dev/null
            echo "[$(date '+%H:%M:%S')] Pipeline complete!"
            break
        fi
    fi
    
    sleep 60
done

echo "========================================"
echo "Pipeline Finished: $(date)"
echo "========================================"
