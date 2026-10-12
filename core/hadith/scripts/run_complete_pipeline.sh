#!/bin/bash
# Master Pipeline: OCR → Extraction → Model Integration → Training
# ===================================================================
# This script orchestrates the complete pipeline from OCR processing
# through model training and integration.
#
# Usage: ./run_complete_pipeline.sh [--resume-ocr] [--skip-ocr] [--train]
#
# Author: QuranFrontier Team
# Date: March 16, 2026

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="/Users/mac/Desktop/QuranFrontier"
OCR_OUTPUT_DIR="$PROJECT_ROOT/hadith/data/books/alalbany_library/ocr_output"
EXTRACTION_DIR="$PROJECT_ROOT/hadith/data/extracted_knowledge"
MODEL_READY_DIR="$PROJECT_ROOT/hadith/data/model_ready_data"
LOG_DIR="$PROJECT_ROOT/hadith/logs"

mkdir -p "$LOG_DIR"
mkdir -p "$MODEL_READY_DIR"

# Parse arguments
RESUME_OCR=true
SKIP_OCR=false
TRAIN_MODELS=false

for arg in "$@"; do
    case $arg in
        --resume-ocr)
            RESUME_OCR=true
            ;;
        --skip-ocr)
            SKIP_OCR=true
            ;;
        --train)
            TRAIN_MODELS=true
            ;;
        --help)
            echo "Usage: $0 [--resume-ocr] [--skip-ocr] [--train]"
            echo ""
            echo "Options:"
            echo "  --resume-ocr    Resume OCR processing (default)"
            echo "  --skip-ocr      Skip OCR, start from extraction"
            echo "  --train         Train models after processing"
            echo "  --help          Show this help"
            exit 0
            ;;
    esac
done

echo -e "${BLUE}========================================================${NC}"
echo -e "${BLUE}QURANFRONTIER COMPLETE PIPELINE${NC}"
echo -e "${BLUE}OCR → Extraction → Model Integration → Training${NC}"
echo -e "${BLUE}========================================================${NC}"
echo ""
echo "Configuration:"
echo "  Project Root: $PROJECT_ROOT"
echo "  OCR Output: $OCR_OUTPUT_DIR"
echo "  Extraction: $EXTRACTION_DIR"
echo "  Model Ready: $MODEL_READY_DIR"
echo ""

# Change to project root
cd "$PROJECT_ROOT"

# ============================================================
# PHASE 1: OCR PROCESSING
# ============================================================
echo -e "${YELLOW}========================================================${NC}"
echo -e "${YELLOW}PHASE 1: OCR PROCESSING${NC}"
echo -e "${YELLOW}========================================================${NC}"

if [ "$SKIP_OCR" = true ]; then
    echo "Skipping OCR processing (--skip-ocr flag set)"
else
    echo "Starting OCR processing..."
    echo "Log: $LOG_DIR/ocr_phase1.log"
    
    # Check if Tesseract is available
    if ! command -v tesseract &> /dev/null; then
        echo -e "${RED}Error: Tesseract not found. Install with: brew install tesseract${NC}"
        exit 1
    fi
    
    # Run optimized OCR
    bash hadith/tools/scripts/ocr/ultra_fast_ocr.sh 2>&1 | tee "$LOG_DIR/ocr_phase1.log"
    
    echo -e "${GREEN}✓ OCR Processing Complete${NC}"
fi

# Count OCR results
OCR_COUNT=$(ls "$OCR_OUTPUT_DIR"/*.txt 2>/dev/null | wc -l)
echo "OCR files available: $OCR_COUNT"
echo ""

# ============================================================
# PHASE 2: MATHEMATICAL EXTRACTION
# ============================================================
echo -e "${YELLOW}========================================================${NC}"
echo -e "${YELLOW}PHASE 2: MATHEMATICAL EXTRACTION${NC}"
echo -e "${YELLOW}========================================================${NC}"

echo "Running enhanced extraction from OCR..."
echo "Log: $LOG_DIR/extraction_phase2.log"

python3 hadith/tools/scripts/ocr/enhanced_extract_from_ocr.py 2>&1 | tee "$LOG_DIR/extraction_phase2.log"

# Check extraction results
if [ -f "$EXTRACTION_DIR/mathematical_extractions.json" ]; then
    EXTRACTION_COUNT=$(python3 -c "import json; print(len(json.load(open('$EXTRACTION_DIR/mathematical_extractions.json'))['extractions']))")
    echo -e "${GREEN}✓ Extraction Complete: $EXTRACTION_COUNT extractions${NC}"
else
    echo -e "${RED}✗ Extraction failed - no output file${NC}"
    exit 1
fi
echo ""

# ============================================================
# PHASE 3: MODEL INTEGRATION
# ============================================================
echo -e "${YELLOW}========================================================${NC}"
echo -e "${YELLOW}PHASE 3: MODEL INTEGRATION${NC}"
echo -e "${YELLOW}========================================================${NC}"

echo "Integrating OCR extractions with Tier 1-3 models..."
echo "Log: $LOG_DIR/integration_phase3.log"

python3 hadith/tools/scripts/ocr/ocr_model_integration.py 2>&1 | tee "$LOG_DIR/integration_phase3.log"

# Check integration results
echo ""
echo "Integration Results:"
for file in "$MODEL_READY_DIR"/*.json; do
    if [ -f "$file" ]; then
        COUNT=$(python3 -c "import json; print(len(json.load(open('$file'))))" 2>/dev/null || echo "?")
        echo "  - $(basename "$file"): $COUNT items"
    fi
done
echo -e "${GREEN}✓ Model Integration Complete${NC}"
echo ""

# ============================================================
# PHASE 4: MODEL TRAINING (Optional)
# ============================================================
if [ "$TRAIN_MODELS" = true ]; then
    echo -e "${YELLOW}========================================================${NC}"
    echo -e "${YELLOW}PHASE 4: MODEL TRAINING${NC}"
    echo -e "${YELLOW}========================================================${NC}"
    
    echo "Training Isnad GNN..."
    python3 -c "
import sys
sys.path.insert(0, '$PROJECT_ROOT')
from islamic.quran_core.reasoning.isnad_gnn import IsnadAuthenticityPredictor

predictor = IsnadAuthenticityPredictor()
predictor.load_from_ocr_extractions('$MODEL_READY_DIR/isnad_chains.json')
print(f'Loaded {len(predictor.chains)} chains for training')

# Train if we have data
if len(predictor.chains) > 10:
    losses = predictor.train(num_epochs=10, batch_size=16, learning_rate=0.001)
    print(f'Training complete. Final loss: {losses[-1] if losses else \"N/A\"}')
    predictor.save_model('$MODEL_READY_DIR/isnad_gnn.pt')
    print('Model saved')
else:
    print('Not enough data for training (need >10 chains)')
" 2>&1 | tee "$LOG_DIR/training_phase4.log"
    
    echo -e "${GREEN}✓ Model Training Complete${NC}"
    echo ""
else
    echo "Skipping model training (use --train flag to enable)"
    echo ""
fi

# ============================================================
# SUMMARY
# ============================================================
echo -e "${BLUE}========================================================${NC}"
echo -e "${BLUE}PIPELINE COMPLETE${NC}"
echo -e "${BLUE}========================================================${NC}"
echo ""
echo "Summary:"
echo "  OCR Files: $OCR_COUNT"
echo "  Extractions: ${EXTRACTION_COUNT:-0}"
echo "  Model Data: $MODEL_READY_DIR"
echo ""
echo "Output Files:"
echo "  - $EXTRACTION_DIR/mathematical_extractions.json"
echo "  - $EXTRACTION_DIR/extraction_statistics.json"
echo "  - $MODEL_READY_DIR/isnad_chains.json"
echo "  - $MODEL_READY_DIR/deontic_claims.json"
echo "  - $MODEL_READY_DIR/temporal_events.json"
echo ""
echo "Logs:"
echo "  - $LOG_DIR/ocr_phase1.log"
echo "  - $LOG_DIR/extraction_phase2.log"
echo "  - $LOG_DIR/integration_phase3.log"
echo "  - $LOG_DIR/training_phase4.log"
echo ""
echo -e "${GREEN}Next Steps:${NC}"
echo "  1. Review extraction quality in $EXTRACTION_DIR"
echo "  2. Run model training: $0 --train"
echo "  3. Use model-ready data in $MODEL_READY_DIR"
echo ""
echo -e "${BLUE}========================================================${NC}"
