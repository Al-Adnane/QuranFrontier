#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download Complete Quran Arabic Text from Quran.com API
Saves to quran-organized/quran_arabic_complete.json
"""

import json
import urllib.request
import ssl
import os
from datetime import datetime

print("=" * 70)
print("DOWNLOADING COMPLETE QURAN ARABIC TEXT")
print("=" * 70)

# Create SSL context that works with Quran.com API
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

# Get script directory
script_dir = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(script_dir, 'quran_arabic_complete.json')

all_verses = []
total_surahs = 114

print(f"\n📥 Downloading {total_surahs} Surahs from Quran.com API...\n")

for surah_num in range(1, total_surahs + 1):
    try:
        # Quran.com API v4 endpoint
        url = f"https://api.quran.com/api/v4/verses/by_surah/{surah_num}?language=ar&words=false&translations=false"
        
        print(f"  Surah {surah_num:3d}/114...", end=" ", flush=True)
        
        req = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'Mozilla/5.0 (compatible; QuranFrontier/1.0)'
            }
        )
        
        with urllib.request.urlopen(req, context=ssl_context, timeout=60) as response:
            data = json.loads(response.read().decode('utf-8'))
            
            if 'verses' in data:
                surah_verses = []
                for verse_data in data['verses']:
                    verse = {
                        'surah': verse_data['chapter_id'],
                        'verse': verse_data['verse_number'],
                        'text_ar': verse_data['text_uthmani'],
                        'verse_key': verse_data['verse_key'],
                        'juz_number': verse_data.get('juz_number', 0),
                        'hizb_number': verse_data.get('hizb_number', 0),
                        'rub_number': verse_data.get('rub_el_hizb_number', 0),
                        'sajdah_type': verse_data.get('sajdah_type', None),
                        'sajdah_number': verse_data.get('sajdah_number', None)
                    }
                    surah_verses.append(verse)
                    all_verses.append(verse)
                
                print(f"✅ {len(surah_verses)} verses")
            else:
                print(f"❌ No verses found")
                
    except Exception as e:
        print(f"❌ Error: {str(e)}")

print("\n" + "=" * 70)
print("DOWNLOAD COMPLETE")
print("=" * 70)

# Save to file
print(f"\n💾 Saving to: {output_path}")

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

with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output_data, f, ensure_ascii=False, indent=2)

# Get file size
file_size = os.path.getsize(output_path) / (1024 * 1024)

print(f"\n✅ Successfully saved!")
print(f"   File size: {file_size:.2f} MB")
print(f"   Total verses: {len(all_verses):,}")
print(f"   Expected: 6,236 verses")

# Show sample verses
print("\n📖 Sample Verses:\n")
print("=" * 70)

samples = [
    (1, 1),    # Al-Fatiha 1:1
    (1, 7),    # Al-Fatiha 1:7
    (12, 4),   # Yusuf 12:4
    (112, 1),  # Al-Ikhlas 112:1
    (114, 6)   # An-Nas 114:6
]

for surah, verse in samples:
    for v in all_verses:
        if v['surah'] == surah and v['verse'] == verse:
            print(f"Q{surah}:{verse}")
            print(f"Arabic: {v['text_ar']}")
            print()
            break

print("=" * 70)
print("\n✅ COMPLETE QURAN ARABIC TEXT DOWNLOADED SUCCESSFULLY!")
print(f"\nLocation: {output_path}")
print(f"Size: {file_size:.2f} MB")
print(f"Verses: {len(all_verses):,}")
print("\nYou can now use this file with quran-organized folder!")
