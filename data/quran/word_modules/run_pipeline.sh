#!/bin/bash
# Run the complete Quranic Word Modules pipeline

set -e

echo "=========================================="
echo "Quranic Word Modules Pipeline"
echo "Modeling 77,430 words across 6,236 verses"
echo "=========================================="
echo ""

# Set output directory
OUTPUT_DIR="${1:-/Users/mac/Desktop/QuranFrontier/quran/word_modules/output}"
echo "Output directory: $OUTPUT_DIR"
echo ""

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Step 1: Extract words
echo "Step 1: Extracting words from Quran corpus..."
python3 pipeline.py --extract --output-dir "$OUTPUT_DIR"
echo ""

# Step 2: Run multi-agent analysis
echo "Step 2: Running multi-agent analysis..."
python3 pipeline.py --analyze --output-dir "$OUTPUT_DIR"
echo ""

# Step 3: Generate word modules
echo "Step 3: Generating individual word modules..."
python3 pipeline.py --generate --output-dir "$OUTPUT_DIR"
echo ""

# Step 4: Build relationship graphs
echo "Step 4: Building relationship graphs..."
python3 pipeline.py --graphs --output-dir "$OUTPUT_DIR"
echo ""

echo "=========================================="
echo "Pipeline Complete!"
echo "=========================================="
echo ""
echo "Output locations:"
echo "  - Data: $OUTPUT_DIR/data/"
echo "  - Modules: $OUTPUT_DIR/modules/"
echo "  - Graphs: $OUTPUT_DIR/graphs/"
echo ""
echo "To start the API server:"
echo "  python3 -m word_modules.api.server"
