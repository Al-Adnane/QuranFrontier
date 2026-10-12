#!/bin/bash
# CONTINUOUS INTEGRATION PIPELINE
# Monitors OCR completion and automatically integrates into advanced models

OCR_OUTPUT_DIR="/Users/mac/Desktop/QuranFrontier/hadith/data/books/alalbany_library/ocr_output"
EXTRACTION_DIR="/Users/mac/Desktop/QuranFrontier/hadith/data/extracted_knowledge"
MODEL_DIR="/Users/mac/Desktop/QuranFrontier/hadith/data/complete_advanced_models"
LOG_FILE="/Users/mac/Desktop/QuranFrontier/hadith/data/continuous_integration.log"

mkdir -p "$EXTRACTION_DIR"
mkdir -p "$MODEL_DIR"

echo "========================================" > "$LOG_FILE"
echo "CONTINUOUS INTEGRATION PIPELINE" >> "$LOG_FILE"
echo "Started: $(date)" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

last_count=0

while true; do
    # Count completed OCR files
    current_count=$(ls "$OCR_OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)
    
    # Check if new books completed
    if [ "$current_count" -gt "$last_count" ]; then
        new_books=$((current_count - last_count))
        echo "" >> "$LOG_FILE"
        echo "=== NEW BOOKS DETECTED: $new_books ===" >> "$LOG_FILE"
        echo "$(date): $new_books new books completed (Total: $current_count)" >> "$LOG_FILE"
        
        # Run extraction if we have at least 10 new books
        if [ "$new_books" -ge 10 ] || [ "$current_count" -ge 200 ]; then
            echo "$(date): Running extraction..." >> "$LOG_FILE"
            
            cd /Users/mac/Desktop/QuranFrontier
            source venv/bin/activate
            
            # Run comprehensive extraction
            echo "$(date): Running comprehensive math extraction..." >> "$LOG_FILE"
            python3 hadith/tools/scripts/extract/comprehensive_math_extraction.py >> "$LOG_FILE" 2>&1
            
            # Run AraBERT extraction
            echo "$(date): Running AraBERT extraction..." >> "$LOG_FILE"
            python3 hadith/tools/scripts/extract/arabert_extraction.py >> "$LOG_FILE" 2>&1
            
            # Run advanced integration
            echo "$(date): Running advanced integration..." >> "$LOG_FILE"
            python3 hadith/tools/scripts/complete_advanced_integration.py >> "$LOG_FILE" 2>&1
            
            echo "$(date): Integration complete!" >> "$LOG_FILE"
            
            last_count=$current_count
        else
            echo "$(date): Waiting for more books (need 10+ for batch processing)" >> "$LOG_FILE"
            last_count=$current_count
        fi
    fi
    
    # Exit if all 200 books completed
    if [ "$current_count" -ge 200 ]; then
        echo "" >> "$LOG_FILE"
        echo "========================================" >> "$LOG_FILE"
        echo "ALL 200 BOOKS COMPLETED!" >> "$LOG_FILE"
        echo "Final integration running..." >> "$LOG_FILE"
        
        # Final full integration
        cd /Users/mac/Desktop/QuranFrontier
        source venv/bin/activate
        
        python3 hadith/tools/scripts/extract/comprehensive_math_extraction.py >> "$LOG_FILE" 2>&1
        python3 hadith/tools/scripts/extract/arabert_extraction.py >> "$LOG_FILE" 2>&1
        python3 hadith/tools/scripts/complete_advanced_integration.py >> "$LOG_FILE" 2>&1
        
        echo "========================================" >> "$LOG_FILE"
        echo "COMPLETE INTEGRATION FINISHED" >> "$LOG_FILE"
        echo "Completed: $(date)" >> "$LOG_FILE"
        echo "========================================" >> "$LOG_FILE"
        
        break
    fi
    
    # Wait 60 seconds before next check
    sleep 60
done

echo "Continuous integration pipeline complete!"
