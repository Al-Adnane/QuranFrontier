#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script to verify Arabic text access from quran-organized folder
"""

import json
import os

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Path to Quran Arabic sample data
quran_path = os.path.join(script_dir, 'quran_arabic_sample.json')

# Path to story/topic index
index_path = os.path.join(script_dir, 'story_topic_index.json')

print("=" * 60)
print("QURAN ORGANIZED - ARABIC TEXT TEST")
print("=" * 60)

# Load the Quran data
print(f"\nLoading Quran from: {quran_path}")
with open(quran_path, 'r', encoding='utf-8') as f:
    quran_data = json.load(f)
    quran = quran_data.get('verses', [])

print(f"✅ Loaded {len(quran)} verses with Arabic text")

# Load the index
print(f"\nLoading index from: {index_path}")
with open(index_path, 'r', encoding='utf-8') as f:
    index = json.load(f)

print(f"✅ Loaded index with {index['metadata']['total_stories']} stories and {index['metadata']['total_topics']} topics")

# Test 1: Show Al-Fatiha (first surah)
print("\n" + "=" * 60)
print("TEST 1: Al-Fatiha (Complete Surah 1)")
print("=" * 60)

fatiha_verses = [v for v in quran if v['surah'] == 1]
print(f"\nSurah Al-Fatiha - {len(fatiha_verses)} verses\n")

for verse in fatiha_verses:
    print(f"Q{verse['surah']}:{verse['verse']}")
    print(f"Arabic: {verse['text_ar']}")
    print()

# Test 2: Show verses from Yusuf story
print("=" * 60)
print("TEST 2: Story of Yusuf - Selected Verses")
print("=" * 60)

yusuf_verses = [v for v in quran if v['surah'] == 12]
print(f"\nSurah Yusuf - {len(yusuf_verses)} verses total\n")

# Show first 5 verses
print("First 5 verses:")
for verse in yusuf_verses[:5]:
    print(f"Q{verse['surah']}:{verse['verse']}")
    print(f"Arabic: {verse['text_ar'][:80]}...")
    print()

# Test 3: Show mercy verses
print("=" * 60)
print("TEST 3: Verses about Mercy (Rahma)")
print("=" * 60)

mercy_verses_refs = [(1, 1), (1, 3), (6, 12), (6, 54), (21, 107), (39, 53)]

print()
for surah, ayah in mercy_verses_refs:
    for verse in quran:
        if verse['surah'] == surah and verse['verse'] == ayah:
            print(f"Q{surah}:{ayah}")
            print(f"Arabic: {verse['text_ar']}")
            print()
            break

# Test 4: Search for Arabic root
print("=" * 60)
print("TEST 4: Search for Arabic Root (ر-ح-م - Mercy)")
print("=" * 60)

mercy_root_count = 0
for verse in quran:
    if 'رحم' in verse.get('text_ar', ''):
        mercy_root_count += 1

print(f"\nVerses containing mercy root (رحم): {mercy_root_count}")

# Show a few examples
print("\nExample verses:")
examples_shown = 0
for verse in quran:
    if 'رحم' in verse.get('text_ar', '') and examples_shown < 3:
        print(f"Q{verse['surah']}:{verse['verse']}")
        print(f"Arabic: {verse['text_ar']}")
        print()
        examples_shown += 1

# Test 5: Show available stories
print("=" * 60)
print("TEST 5: Available Stories in Index")
print("=" * 60)

print()
for story_key, story_data in index['stories'].items():
    print(f"📖 {story_data['name_en']} ({story_data['name_ar']})")
    print(f"   File: {story_data['file']}")
    print(f"   Verses: {story_data.get('total_verses', 'N/A')}")
    print()

# Test 6: Show available topics
print("=" * 60)
print("TEST 6: Available Topics in Index")
print("=" * 60)

print()
for topic_key, topic_data in index['topics'].items():
    print(f"🏷️ {topic_data['name_en']} - {topic_data['name_ar']}")
    print(f"   Root: {topic_data.get('root', 'N/A')}")
    print(f"   Frequency: {topic_data.get('frequency', 'N/A')}")
    print()

print("=" * 60)
print("✅ ALL TESTS COMPLETED SUCCESSFULLY")
print("=" * 60)
print("\nTo explore more:")
print("  1. Read stories/README.md for narrative index")
print("  2. Read topics/README.md for thematic index")
print("  3. Open individual story files (e.g., stories/yusuf_joseph.md)")
print("  4. Open individual topic files (e.g., topics/mercy_rahma.md)")
print()
