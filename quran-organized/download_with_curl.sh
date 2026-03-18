#!/bin/bash
# Download Complete Quran Arabic Text using curl
# Saves to quran-organized/quran_arabic_complete.json

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
OUTPUT_FILE="$SCRIPT_DIR/quran_arabic_complete.json"
TEMP_DIR="$SCRIPT_DIR/quran_temp"

echo "======================================================================"
echo "DOWNLOADING COMPLETE QURAN ARABIC TEXT"
echo "======================================================================"
echo ""

# Create temp directory
mkdir -p "$TEMP_DIR"

# Download all surahs
echo "📥 Downloading 114 Surahs from Quran.com API..."
echo ""

for i in $(seq 1 114); do
    printf "  Surah %3d/114... " $i
    curl -s "https://api.quran.com/api/v4/verses/by_surah/$i?language=ar&words=false" \
        -o "$TEMP_DIR/surah_$i.json"
    
    if [ -f "$TEMP_DIR/surah_$i.json" ] && [ -s "$TEMP_DIR/surah_$i.json" ]; then
        # Count verses
        verse_count=$(python3 -c "import json; d=json.load(open('$TEMP_DIR/surah_$i.json')); print(len(d.get('verses', [])))" 2>/dev/null || echo "0")
        echo "✅ $verse_count verses"
    else
        echo "❌ Failed"
    fi
done

echo ""
echo "======================================================================"
echo "PROCESSING DOWNLOADED DATA"
echo "======================================================================"
echo ""

# Process and combine all surahs
python3 << 'PYTHON_SCRIPT'
import json
import os
from datetime import datetime
from pathlib import Path

script_dir = Path(os.path.dirname(os.path.abspath(__file__)))
temp_dir = script_dir / "quran_temp"
output_file = script_dir / "quran_arabic_complete.json"

print("Combining all surahs...")

all_verses = []
total_surahs = 114

for surah_num in range(1, total_surahs + 1):
    surah_file = temp_dir / f"surah_{surah_num}.json"
    
    if surah_file.exists():
        try:
            with open(surah_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if 'verses' in data:
                for verse_data in data['verses']:
                    verse = {
                        'surah': verse_data['chapter_id'],
                        'verse': verse_data['verse_number'],
                        'text_ar': verse_data['text_uthmani'],
                        'verse_key': verse_data['verse_key'],
                        'juz_number': verse_data.get('juz_number', 0),
                        'hizb_number': verse_data.get('hizb_number', 0),
                        'rub_number': verse_data.get('rub_el_hizb_number', 0),
                        'sajdah_type': verse_data.get('sajdah_type'),
                        'sajdah_number': verse_data.get('sajdah_number')
                    }
                    all_verses.append(verse)
        except Exception as e:
            print(f"  Error processing Surah {surah_num}: {e}")

# Create output
output_data = {
    'metadata': {
        'source': 'quran.com API v4',
        'text_type': 'Uthmani',
        'downloaded_at': datetime.now().isoformat(),
        'total_surahs': 114,
        'total_verses': len(all_verses)
    },
    'verses': all_verses
}

# Save to file
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(output_data, f, ensure_ascii=False, indent=2)

# Get file size
file_size = os.path.getsize(output_file) / (1024 * 1024)

print(f"\n✅ Successfully saved!")
print(f"   File: {output_file}")
print(f"   Size: {file_size:.2f} MB")
print(f"   Total verses: {len(all_verses):,}")
print(f"   Expected: 6,236 verses")

# Show sample
print("\n📖 Sample Verses:\n")
print("=" * 70)

samples = [(1, 1), (1, 7), (12, 4), (112, 1), (114, 6)]
for surah, verse in samples:
    for v in all_verses:
        if v['surah'] == surah and v['verse'] == verse:
            print(f"Q{surah}:{verse}")
            print(f"Arabic: {v['text_ar']}")
            print()
            break

print("=" * 70)
PYTHON_SCRIPT

# Cleanup
echo ""
echo "Cleaning up temporary files..."
rm -rf "$TEMP_DIR"

echo ""
echo "======================================================================"
echo "✅ DOWNLOAD COMPLETE!"
echo "======================================================================"
