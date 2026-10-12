#!/usr/bin/env bash
# Runs every regression test + validation gate across all built physical
# products in one command. Exits non-zero if anything fails.
set -e
cd "$(dirname "${BASH_SOURCE[0]}")"

for product in common story_cards coloring_ar ayah_pattern ayah_garden asl_pendant; do
  echo "=== $product ==="
  python3 "$product"/test_*.py
done

echo "=== dhikr_ring (dev mode) ==="
python3 dhikr_ring/validate_pack.py

echo
echo "All physical_products tests passed."
