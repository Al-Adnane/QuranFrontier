#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download complete Quran Arabic text from quran.com API
and save to quran-organized folder for easy access
"""

import json
import urllib.request
import os

print("Downloading Quran Arabic text from quran.com API...")

# Get all surahs
surahs = []
for surah_num in range(1, 115):
    print(f"Downloading Surah {surah_num}...")
    
    url = f"https://api.quran.com/api/v4/verses/by_surah/{surah_num}?language=ar&words=false"
    
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            
            if 'verses' in data:
                for verse_data in data['verses']:
                    verse = {
                        'surah': verse_data['chapter_id'],
                        'verse': verse_data['verse_number'],
                        'text_ar': verse_data['text_uthmani'],
                        'verse_key': verse_data['verse_key']
                    }
                    surahs.append(verse)
                    
    except Exception as e:
        print(f"Error downloading Surah {surah_num}: {e}")

print(f"\n✅ Downloaded {len(surahs)} verses")

# Save to quran-organized folder
script_dir = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(script_dir, 'quran_arabic_text.json')

with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(surahs, f, ensure_ascii=False, indent=2)

print(f"✅ Saved to: {output_path}")

# Show sample
print("\n📖 Sample verses:")
print("=" * 60)
for verse in surahs[:3]:
    print(f"Q{verse['surah']}:{verse['verse']}")
    print(f"Arabic: {verse['text_ar']}")
    print()

print("=" * 60)
print(f"\nTotal verses: {len(surahs)}")
print("Expected: 6236 verses")
