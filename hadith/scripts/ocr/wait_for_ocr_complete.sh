#!/bin/bash
# Wait for OCR to complete and report final status

echo "=== WAITING FOR OCR COMPLETION ==="

# Check every 60 seconds until done
while true; do
    PROCESSES=$(ps aux | grep -E "(tesseract|pdftoppm)" | grep -v grep | wc -l)
    COMPLETED=$(ls /Users/mac/Desktop/QuranFrontier/hadith/data/books/alalbany_library/ocr_output/*.txt 2>/dev/null | wc -l)
    
    if [ "$PROCESSES" -eq 0 ] && [ "$COMPLETED" -ge 200 ]; then
        echo "=== OCR COMPLETED ==="
        break
    fi
    
    echo "OCR running... $COMPLETED books completed, $PROCESSES processes active"
    sleep 60
done

echo ""
echo "=== FINAL OCR STATUS ==="
ls /Users/mac/Desktop/QuranFrontier/hadith/data/books/alalbany_library/ocr_output/*.txt 2>/dev/null | wc -l
echo "TOTAL BOOKS COMPLETED"

echo ""
echo "=== OUTPUT SIZE ==="
du -sh /Users/mac/Desktop/QuranFrontier/hadith/data/books/alalbany_library/ocr_output/

echo ""
echo "=== LAST 30 LINES OF LOG ==="
tail -30 /Users/mac/Desktop/QuranFrontier/hadith/data/books/alalbany_library/ocr_progress.log

echo ""
echo "=== SAMPLE EXTRACTED TEXT ==="
head -10 /Users/mac/Desktop/QuranFrontier/hadith/data/books/alalbany_library/ocr_output/K0009.txt 2>/dev/null
