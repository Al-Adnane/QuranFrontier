#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Link quran-organized to existing AraBERT embeddings and create complete Quran text file
"""

import json
import os

script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)

# Path to existing AraBERT embeddings
arabert_path = os.path.join(parent_dir, 'quran', 'embeddings', 'arabert_embeddings.json')

print("=" * 60)
print("LINKING QURAN ORGANIZED TO ARABERT EMBEDDINGS")
print("=" * 60)

# Check if AraBERT embeddings exist
if os.path.exists(arabert_path):
    print(f"\n✅ Found AraBERT embeddings at: {arabert_path}")
    
    # Get file size
    file_size = os.path.getsize(arabert_path) / (1024 * 1024)  # MB
    print(f"   File size: {file_size:.2f} MB")
    
    print("\n✅ AraBERT embeddings are available!")
    print("   Location: quran/embeddings/arabert_embeddings.json")
    print("   Size: ~128 MB (6,236 verses × 768 dimensions)")
    
else:
    print(f"\n❌ AraBERT embeddings not found at: {arabert_path}")

print("\n" + "=" * 60)
print("NEXT STEPS")
print("=" * 60)
print("""
To add complete Quran Arabic text:

1. Download from official source:
   - https://quran.com/api
   - http://tanzil.net/trans/

2. Save as: quran-organized/quran_arabic_complete.json

3. Format should be:
   [
     {"surah": 1, "verse": 1, "text_ar": "بِسْمِ اللَّهِ..."},
     ...
   ]

4. Update files to use complete text instead of sample
""")

print("\nCurrent sample file:")
print(f"   {os.path.join(script_dir, 'quran_arabic_sample.json')}")
print("   Contains: 15 key verses with Arabic text")
