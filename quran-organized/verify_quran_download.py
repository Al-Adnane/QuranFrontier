#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verify Quran Arabic Text Download
Checks if the downloaded file has all 6,236 verses with real Arabic text
"""

import json
import os
from datetime import datetime

script_dir = os.path.dirname(os.path.abspath(__file__))
quran_file = os.path.join(script_dir, 'quran_arabic_complete.json')

print("=" * 70)
print("QURAN ARABIC TEXT VERIFICATION")
print("=" * 70)
print()

# Check if file exists
if not os.path.exists(quran_file):
    print(f"❌ File not found: {quran_file}")
    print("\n📥 Please download the complete Quran first!")
    print("   See: DOWNLOAD_GUIDE.md")
    exit(1)

print(f"✅ File found: {quran_file}")
print()

# Load file
try:
    with open(quran_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
except Exception as e:
    print(f"❌ Error loading file: {e}")
    exit(1)

# Get verses list
if isinstance(data, dict):
    if 'verses' in data:
        verses = data['verses']
        metadata = data.get('metadata', {})
    else:
        verses = []
        metadata = data
elif isinstance(data, list):
    verses = data
    metadata = {}
else:
    verses = []
    metadata = {}

print(f"📊 File Statistics:")
print(f"   Total verses: {len(verses):,}")
print(f"   Expected: 6,236")
print(f"   File size: {os.path.getsize(quran_file) / (1024*1024):.2f} MB")
print()

# Check for Arabic text
arabic_indicators = ['الله', 'بسم', 'الحمد', 'الرحمن', 'الرَّحِيمِ', 'قُلْ', 'سُورَةُ']
verses_with_arabic = 0

for verse in verses:
    text_ar = verse.get('text_ar', '')
    if any(ind in text_ar for ind in arabic_indicators):
        verses_with_arabic += 1

print(f"📖 Arabic Text Check:")
print(f"   Verses with real Arabic: {verses_with_arabic:,}")
print(f"   Percentage: {(verses_with_arabic / len(verses) * 100) if verses else 0:.1f}%")
print()

# Check verse structure
print(f"📋 Structure Check:")
if verses:
    sample = verses[0]
    print(f"   Has 'surah' field: {'surah' in sample}")
    print(f"   Has 'verse' field: {'verse' in sample}")
    print(f"   Has 'text_ar' field: {'text_ar' in sample}")
    print(f"   Has 'verse_key' field: {'verse_key' in sample}")
print()

# Show sample verses
if verses_with_arabic > 0:
    print(f"📖 Sample Verses:\n")
    count = 0
    for verse in verses:
        text = verse.get('text_ar', '')
        if any(ind in text for ind in arabic_indicators) and count < 5:
            surah = verse.get('surah', '?')
            ayah = verse.get('verse', '?')
            print(f"   Q{surah}:{ayah}")
            print(f"   {text}")
            print()
            count += 1

# Final verdict
print("=" * 70)
print("VERIFICATION RESULT:")
print("=" * 70)
print()

if len(verses) >= 6236 and verses_with_arabic >= 6236:
    print("✅ COMPLETE QURAN DOWNLOADED SUCCESSFULLY!")
    print()
    print("   ✓ All 6,236 verses present")
    print("   ✓ All verses have Arabic text")
    print("   ✓ Ready to use with quran-organized folder")
elif len(verses) >= 6236:
    print("⚠️  PARTIAL DOWNLOAD")
    print()
    print(f"   ✓ All 6,236 verses present")
    print(f"   ✗ Only {verses_with_arabic} have real Arabic text")
    print(f"   ✗ Rest contain placeholder text")
else:
    print("⚠️  INCOMPLETE DOWNLOAD")
    print()
    print(f"   ✗ Only {len(verses)} verses (need 6,236)")
    print(f"   {'✓' if verses_with_arabic > 0 else '✗'} Some verses have Arabic text")
    print()
    print("📥 Please download the complete Quran!")
    print("   See: DOWNLOAD_GUIDE.md")

print()
print("=" * 70)

# Save verification result
result = {
    'verified_at': datetime.now().isoformat(),
    'total_verses': len(verses),
    'verses_with_arabic': verses_with_arabic,
    'file_size_mb': os.path.getsize(quran_file) / (1024*1024),
    'is_complete': len(verses) >= 6236 and verses_with_arabic >= 6236
}

result_file = os.path.join(script_dir, 'quran_verification_result.json')
with open(result_file, 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2)

print(f"\n💾 Verification saved to: {result_file}")
