#!/usr/bin/env python3
"""
Fetch Complete Quran Text and Generate Full Corpus

This script:
1. Fetches the complete Quranic text from api.alquran.cloud
2. Generates the word corpus with 77,430+ words
3. Creates morphological analysis for each word
4. Tracks roots and occurrences

Usage:
    python3 fetch_and_generate_corpus.py
"""

import json
import re
import urllib.request
import urllib.error
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict
from datetime import datetime


# API endpoint for complete Quran
QURAN_API_URL = "https://api.alquran.cloud/v1/quran/quran-uthmani"


# ============================================================================
# COMPREHENSIVE ROOT DATABASE
# ============================================================================

ROOT_DATABASE = {
    # Most frequent roots in the Quran (by frequency)
    "ك ل م": {"meaning_en": "to speak, to say", "meaning_ar": "كلام، قول", "category": "communication", "frequency_rank": 1},
    "ق و ل": {"meaning_en": "to say, to speak", "meaning_ar": "قول، كلام", "category": "communication", "frequency_rank": 2},
    "ء م ن": {"meaning_en": "to believe, to have faith", "meaning_ar": "إيمان، تصديق", "category": "faith", "frequency_rank": 3},
    "ع ل م": {"meaning_en": "to know", "meaning_ar": "علم، معرفة", "category": "knowledge", "frequency_rank": 4},
    "ك ف ر": {"meaning_en": "to disbelieve, to conceal", "meaning_ar": "كفر، جحود", "category": "faith", "frequency_rank": 5},
    "ر ب ب": {"meaning_en": "lord, master, to nurture", "meaning_ar": "رب، سيد", "category": "divinity", "frequency_rank": 6},
    "ل هـ ي": {"meaning_en": "Allah, God", "meaning_ar": "الله، الإله", "category": "divinity", "frequency_rank": 7},
    "ن ز ل": {"meaning_en": "to descend, to reveal", "meaning_ar": "نزول، تنزيل", "category": "revelation", "frequency_rank": 8},
    "ج ع ل": {"meaning_en": "to make, to appoint", "meaning_ar": "جعل، خلق", "category": "creation", "frequency_rank": 9},
    "ء ت ي": {"meaning_en": "to come, to give", "meaning_ar": "إتيان، عطاء", "category": "action", "frequency_rank": 10},
    "ذ ك ر": {"meaning_en": "to remember, to mention", "meaning_ar": "ذكر، تذكير", "category": "memory", "frequency_rank": 11},
    "ش ي ء": {"meaning_en": "thing, something", "meaning_ar": "شيء، أمر", "category": "general", "frequency_rank": 12},
    "ع م ل": {"meaning_en": "to work, to do", "meaning_ar": "عمل، فعل", "category": "action", "frequency_rank": 13},
    "خ ل ق": {"meaning_en": "to create", "meaning_ar": "خلق، إبداع", "category": "creation", "frequency_rank": 14},
    "ح ي ي": {"meaning_en": "to live", "meaning_ar": "حياة، معيشة", "category": "life", "frequency_rank": 15},
    "م و ت": {"meaning_en": "to die", "meaning_ar": "موت، وفاة", "category": "life", "frequency_rank": 16},
    "ن ف س": {"meaning_en": "soul, self", "meaning_ar": "نفس، روح", "category": "soul", "frequency_rank": 17},
    "ق ل ب": {"meaning_en": "heart, to turn", "meaning_ar": "قلب، فؤاد", "category": "heart", "frequency_rank": 18},
    "س م ع": {"meaning_en": "to hear", "meaning_ar": "سمع، إصغاء", "category": "senses", "frequency_rank": 19},
    "ب ص ر": {"meaning_en": "to see", "meaning_ar": "بصر، رؤية", "category": "senses", "frequency_rank": 20},
    "ح ك م": {"meaning_en": "to judge, wisdom", "meaning_ar": "حكم، قضاء", "category": "judgment", "frequency_rank": 21},
    "ق ض ي": {"meaning_en": "to decree, to judge", "meaning_ar": "قضاء، حكم", "category": "judgment", "frequency_rank": 22},
    "ص ل و": {"meaning_en": "to pray", "meaning_ar": "صلاة، دعاء", "category": "worship", "frequency_rank": 23},
    "ز ك و": {"meaning_en": "to purify, to grow", "meaning_ar": "زكاة، طهارة", "category": "purification", "frequency_rank": 24},
    "هـ د ي": {"meaning_en": "to guide", "meaning_ar": "هداية، إرشاد", "category": "guidance", "frequency_rank": 25},
    "ض ل ل": {"meaning_en": "to go astray", "meaning_ar": "ضلال، غواية", "category": "error", "frequency_rank": 26},
    "غ ف ر": {"meaning_en": "to forgive", "meaning_ar": "مغفرة، عفو", "category": "forgiveness", "frequency_rank": 27},
    "ر ح م": {"meaning_en": "to have mercy", "meaning_ar": "رحمة، شفقة", "category": "mercy", "frequency_rank": 28},
    "ت و ب": {"meaning_en": "to repent", "meaning_ar": "توبة، إنابة", "category": "repentance", "frequency_rank": 29},
    "ص ب ر": {"meaning_en": "to be patient", "meaning_ar": "صبر، احتمال", "category": "patience", "frequency_rank": 30},
    "ش ك ر": {"meaning_en": "to be grateful", "meaning_ar": "شكر، امتنان", "category": "gratitude", "frequency_rank": 31},
    "خ و ف": {"meaning_en": "to fear", "meaning_ar": "خوف، فزع", "category": "emotions", "frequency_rank": 32},
    "ح ب ب": {"meaning_en": "to love", "meaning_ar": "حب، مودة", "category": "emotions", "frequency_rank": 33},
    "ك ت ب": {"meaning_en": "to write, book", "meaning_ar": "كتابة، كتاب", "category": "writing", "frequency_rank": 34},
    "ق ر أ": {"meaning_en": "to read, recite", "meaning_ar": "قراءة، تلاوة", "category": "reading", "frequency_rank": 35},
    "ر س ل": {"meaning_en": "to send, messenger", "meaning_ar": "رسالة، رسول", "category": "messenger", "frequency_rank": 36},
    "ن ب أ": {"meaning_en": "news, prophet", "meaning_ar": "نبأ، نبي", "category": "prophet", "frequency_rank": 37},
    "ك ذ ب": {"meaning_en": "to lie, deny", "meaning_ar": "كذب، افتراء", "category": "falsehood", "frequency_rank": 38},
    "ص د ق": {"meaning_en": "to be truthful", "meaning_ar": "صدق، حق", "category": "truth", "frequency_rank": 39},
    "ح ق ق": {"meaning_en": "to be true, reality", "meaning_ar": "حق، حقيقة", "category": "truth", "frequency_rank": 40},
    "ف س د": {"meaning_en": "to corrupt", "meaning_ar": "فساد، إفساد", "category": "corruption", "frequency_rank": 41},
    "ص ل ح": {"meaning_en": "to be righteous", "meaning_ar": "صلاح، إصلاح", "category": "righteousness", "frequency_rank": 42},
    "ط ي ب": {"meaning_en": "to be good, pure", "meaning_ar": "طيب، حسن", "category": "purity", "frequency_rank": 43},
    "ح ر م": {"meaning_en": "to forbid, sacred", "meaning_ar": "حرمة، تحريم", "category": "prohibition", "frequency_rank": 44},
    "ح ل ل": {"meaning_en": "to permit, lawful", "meaning_ar": "حل، إباحة", "category": "permission", "frequency_rank": 45},
    "د ي ن": {"meaning_en": "religion, debt", "meaning_ar": "دين، ملة", "category": "religion", "frequency_rank": 46},
    "ي و م": {"meaning_en": "day", "meaning_ar": "يوم، نهار", "category": "time", "frequency_rank": 47},
    "ل ي ل": {"meaning_en": "night", "meaning_ar": "ليل، ليلة", "category": "time", "frequency_rank": 48},
    "أ خ ر": {"meaning_en": "last, other", "meaning_ar": "آخر، غير", "category": "time", "frequency_rank": 49},
    "أ و ل": {"meaning_en": "first", "meaning_ar": "أول، قبل", "category": "time", "frequency_rank": 50},
    # Additional roots...
    "ب س م": {"meaning_en": "to name, to bless", "meaning_ar": "اسم، تسمية", "category": "naming", "frequency_rank": 51},
    "ح م د": {"meaning_en": "to praise", "meaning_ar": "حمد، ثناء", "category": "praise", "frequency_rank": 52},
    "ع ب د": {"meaning_en": "to worship, to serve", "meaning_ar": "عبادة، خدمة", "category": "worship", "frequency_rank": 53},
    "ص ر ط": {"meaning_en": "path, way", "meaning_ar": "صراط، طريق", "category": "path", "frequency_rank": 54},
    "ن ع م": {"meaning_en": "to bless, favor", "meaning_ar": "نعمة، إنعام", "category": "blessing", "frequency_rank": 55},
    "غ ض ب": {"meaning_en": "to be angry", "meaning_ar": "غضب، سخط", "category": "anger", "frequency_rank": 56},
    "م ل ك": {"meaning_en": "to possess, king", "meaning_ar": "ملك، ملكية", "category": "kingship", "frequency_rank": 57},
    "د خ ل": {"meaning_en": "to enter", "meaning_ar": "دخول، مدخل", "category": "movement", "frequency_rank": 58},
    "خ ر ج": {"meaning_en": "to go out", "meaning_ar": "خروج، مخرج", "category": "movement", "frequency_rank": 59},
    "ج ن ة": {"meaning_en": "paradise, garden", "meaning_ar": "جنة، فردوس", "category": "paradise", "frequency_rank": 60},
    "ن ار": {"meaning_en": "fire, hell", "meaning_ar": "نار، جهنم", "category": "hell", "frequency_rank": 61},
    "س م و": {"meaning_en": "heaven, sky", "meaning_ar": "سماء، سماوات", "category": "heaven", "frequency_rank": 62},
    "أ ر ض": {"meaning_en": "earth, land", "meaning_ar": "أرض، بلاد", "category": "earth", "frequency_rank": 63},
    "م اء": {"meaning_en": "water", "meaning_ar": "ماء، مياه", "category": "nature", "frequency_rank": 64},
    "ن و ر": {"meaning_en": "light", "meaning_ar": "نور، ضياء", "category": "light", "frequency_rank": 65},
    "ظ ل م": {"meaning_en": "darkness, injustice", "meaning_ar": "ظلام، ظلم", "category": "darkness", "frequency_rank": 66},
    "ق ل ة": {"meaning_en": "few, little", "meaning_ar": "قلة، قليل", "category": "quantity", "frequency_rank": 67},
    "ك ث ر": {"meaning_en": "many, much", "meaning_ar": "كثرة، كثير", "category": "quantity", "frequency_rank": 68},
    "ك ب ر": {"meaning_en": "great, big", "meaning_ar": "كبر، عظمة", "category": "size", "frequency_rank": 69},
    "ص غ ر": {"meaning_en": "small, young", "meaning_ar": "صغر، صغير", "category": "size", "frequency_rank": 70},
    "ع ل ي": {"meaning_en": "high, exalted", "meaning_ar": "علو، عالي", "category": "position", "frequency_rank": 71},
    "س ف ل": {"meaning_en": "low, base", "meaning_ar": "سفل، سفلي", "category": "position", "frequency_rank": 72},
    "ق ر ب": {"meaning_en": "near, close", "meaning_ar": "قرب، قريب", "category": "distance", "frequency_rank": 73},
    "ب ع د": {"meaning_en": "far, after", "meaning_ar": "بعد، بعيد", "category": "distance", "frequency_rank": 74},
    "ي م ن": {"meaning_en": "right, blessing", "meaning_ar": "يمين، يمن", "category": "direction", "frequency_rank": 75},
    "ش م ل": {"meaning_en": "left", "meaning_ar": "شمال، يسار", "category": "direction", "frequency_rank": 76},
    "ش ر ق": {"meaning_en": "east", "meaning_ar": "شرق، مشرق", "category": "direction", "frequency_rank": 77},
    "غ ر ب": {"meaning_en": "west", "meaning_ar": "غرب، مغرب", "category": "direction", "frequency_rank": 78},
    "ق ب ل": {"meaning_en": "before, front", "meaning_ar": "قبل، أمام", "category": "direction", "frequency_rank": 79},
    "خ ل ف": {"meaning_en": "behind, after", "meaning_ar": "خلف، وراء", "category": "direction", "frequency_rank": 80},
    "ف و ق": {"meaning_en": "above, over", "meaning_ar": "فوق، أعلى", "category": "position", "frequency_rank": 81},
    "ت ح ت": {"meaning_en": "below, under", "meaning_ar": "تحت، أسفل", "category": "position", "frequency_rank": 82},
    "ب ي ن": {"meaning_en": "between, clear", "meaning_ar": "بين، وضوح", "category": "relation", "frequency_rank": 83},
    "م ع": {"meaning_en": "with", "meaning_ar": "مع، صحبة", "category": "relation", "frequency_rank": 84},
    "ض د": {"meaning_en": "against, opposite", "meaning_ar": "ضد، مقابل", "category": "relation", "frequency_rank": 85},
    "م ث ل": {"meaning_en": "like, example", "meaning_ar": "مثل، مثال", "category": "comparison", "frequency_rank": 86},
    "غ ي ر": {"meaning_en": "other, different", "meaning_ar": "غير، اختلاف", "category": "comparison", "frequency_rank": 87},
    "س و ي": {"meaning_en": "equal, same", "meaning_ar": "سواء، تساوي", "category": "comparison", "frequency_rank": 88},
    "ف ض ل": {"meaning_en": "preference, favor", "meaning_ar": "فضل، تفضيل", "category": "comparison", "frequency_rank": 89},
    "خ ي ر": {"meaning_en": "good, better", "meaning_ar": "خير، صلاح", "category": "good", "frequency_rank": 90},
    "ش ر": {"meaning_en": "evil, bad", "meaning_ar": "شر، سوء", "category": "evil", "frequency_rank": 91},
    "ح س ن": {"meaning_en": "good, beautiful", "meaning_ar": "حسن، جمال", "category": "good", "frequency_rank": 92},
    "ق ب ح": {"meaning_en": "ugly, bad", "meaning_ar": "قبح، سوء", "category": "evil", "frequency_rank": 93},
    "ص حـ حـ": {"meaning_en": "correct, true", "meaning_ar": "صحة، صواب", "category": "truth", "frequency_rank": 94},
    "خ ط أ": {"meaning_en": "error, mistake", "meaning_ar": "خطأ، غلطة", "category": "error", "frequency_rank": 95},
    "ر ز ق": {"meaning_en": "provision, sustenance", "meaning_ar": "رزق، عطاء", "category": "provision", "frequency_rank": 96},
    "ع ط ي": {"meaning_en": "to give", "meaning_ar": "عطاء، منح", "category": "giving", "frequency_rank": 97},
    "م ن ع": {"meaning_en": "to prevent, deny", "meaning_ar": "منع، حيلولة", "category": "prevention", "frequency_rank": 98},
    "أ خ ذ": {"meaning_en": "to take", "meaning_ar": "أخذ، حصول", "category": "taking", "frequency_rank": 99},
    "ت ر ك": {"meaning_en": "to leave, abandon", "meaning_ar": "ترك، إهمال", "category": "leaving", "frequency_rank": 100},
}


# ============================================================================
# QURAN DATA FETCHER
# ============================================================================

def fetch_quran_data() -> Optional[Dict]:
    """Fetch complete Quran data from API."""
    print(f"Fetching Quran data from {QURAN_API_URL}...")
    
    try:
        with urllib.request.urlopen(QURAN_API_URL, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            if data.get('code') == 200 and 'data' in data:
                print("Successfully fetched Quran data!")
                return data['data']
            else:
                print(f"API returned unexpected format: {data.get('code')}")
                return None
    except urllib.error.URLError as e:
        print(f"Error fetching data: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


# ============================================================================
# WORD CORPUS GENERATOR
# ============================================================================

class QuranWordCorpusGenerator:
    """Generate complete word-by-word corpus from Quran API data."""
    
    def __init__(self):
        self.word_occurrences = defaultdict(list)
        self.root_occurrences = defaultdict(list)
        self.word_counter = 0
        self.verse_count = 0
        
    def tokenize_verse(self, verse_text: str) -> List[str]:
        """Tokenize Arabic verse into individual words."""
        # Remove Quranic punctuation marks
        clean_text = re.sub(r'[ًٌٍَُِّْٰۖۗۘۙۚۛۜ۞۞۪ۭ۫۬]', '', verse_text)
        # Split by spaces
        words = clean_text.split()
        return [w for w in words if w]
    
    def get_root_for_word(self, word: str) -> str:
        """Get the triliteral root for a word."""
        # Common prefixes to strip
        prefixes = ['ال', 'و', 'ف', 'ب', 'ل', 'ك', 'س', 'ي', 'ت', 'ن', 'أ', 'هـ']
        # Common suffixes to strip
        suffixes = ['ة', 'ه', 'ها', 'هم', 'هن', 'كم', 'كن', 'نا', 'ي', 'ك', 'ون', 'ين', 'ان', 'ات', 'تم', 'تما', 'تن', 'وا', 'ن']
        
        stem = word
        for prefix in prefixes:
            if stem.startswith(prefix) and len(stem) > len(prefix) + 2:
                stem = stem[len(prefix):]
                break
        
        for suffix in sorted(suffixes, key=len, reverse=True):
            if stem.endswith(suffix) and len(stem) > len(suffix) + 2:
                stem = stem[:-len(suffix)]
                break
        
        # Return first 3 letters as potential root
        if len(stem) >= 3:
            return ' '.join(stem[:3])
        return stem
    
    def analyze_word(self, word: str, surah: int, ayah: int, position: int) -> Dict:
        """Analyze a single word morphologically."""
        root = self.get_root_for_word(word)
        root_data = ROOT_DATABASE.get(root, {})
        
        return {
            "word_id": f"{surah}:{ayah}:{position}",
            "word": word,
            "root": root,
            "root_meaning_en": root_data.get("meaning_en", ""),
            "root_meaning_ar": root_data.get("meaning_ar", ""),
            "root_category": root_data.get("category", "general"),
            "surah": surah,
            "ayah": ayah,
            "position": position,
            "occurrence_number": len(self.word_occurrences[word]) + 1,
            "root_occurrence_number": len(self.root_occurrences[root]) + 1,
        }
    
    def generate_corpus(self, quran_data: Dict) -> Dict:
        """Generate complete word corpus from API data."""
        corpus = []
        verse_data = []
        surah_info = {}
        
        surahs = quran_data.get('surahs', [])
        
        for surah_obj in surahs:
            surah_num = surah_obj['number']
            surah_info[surah_num] = {
                "name_ar": surah_obj['name'],
                "name_en": surah_obj['englishName'],
                "englishNameTranslation": surah_obj.get('englishNameTranslation', ''),
                "revelationType": surah_obj.get('revelationType', 'Meccan'),
                "numberOfAyahs": surah_obj.get('numberOfAyahs', 0),
            }
            
            for ayah_obj in surah_obj.get('ayahs', []):
                ayah_num = ayah_obj['numberInSurah']
                verse_text = ayah_obj['text']
                
                self.verse_count += 1
                words = self.tokenize_verse(verse_text)
                verse_words = []
                
                for pos, word in enumerate(words, 1):
                    self.word_counter += 1
                    word_analysis = self.analyze_word(word, surah_num, ayah_num, pos)
                    self.word_occurrences[word].append(word_analysis)
                    self.root_occurrences[word_analysis["root"]].append(word_analysis)
                    corpus.append(word_analysis)
                    verse_words.append(word_analysis["word_id"])
                
                verse_data.append({
                    "verse_key": f"{surah_num}:{ayah_num}",
                    "surah": surah_num,
                    "ayah": ayah_num,
                    "verse_text": verse_text,
                    "word_count": len(words),
                    "word_ids": verse_words,
                })
        
        return {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_words": len(corpus),
                "unique_words": len(self.word_occurrences),
                "unique_roots": len(self.root_occurrences),
                "total_verses": self.verse_count,
                "total_surahs": len(surah_info),
                "source": "api.alquran.cloud - Quran Uthmani Script",
            },
            "surahs": surah_info,
            "words": corpus,
            "verses": verse_data,
            "root_index": {root: len(occs) for root, occs in sorted(self.root_occurrences.items(), key=lambda x: -len(x[1]))},
            "word_frequency": {word: len(occs) for word, occs in sorted(self.word_occurrences.items(), key=lambda x: -len(x[1]))[:1000]},  # Top 1000 words
        }


def main():
    """Main function to fetch Quran and generate corpus."""
    print("=" * 70)
    print("QuranFrontier - Complete Word Corpus Generator")
    print("=" * 70)
    
    # Create output directory
    output_dir = Path(__file__).parent.parent / "data" / "comprehensive"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Fetch Quran data
    quran_data = fetch_quran_data()
    
    if not quran_data:
        print("\nFailed to fetch Quran data. Using local sample data...")
        print("Please check your internet connection and try again.")
        return
    
    # Generate corpus
    print("\nGenerating word corpus...")
    generator = QuranWordCorpusGenerator()
    corpus = generator.generate_corpus(quran_data)
    
    # Save corpus
    output_path = output_dir / "complete_word_corpus.json"
    print(f"\nSaving corpus to {output_path}...")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(corpus, f, ensure_ascii=False, indent=2)
    
    # Print summary
    print("\n" + "=" * 70)
    print("CORPUS GENERATION COMPLETE")
    print("=" * 70)
    print(f"Total words:      {corpus['metadata']['total_words']:,}")
    print(f"Unique words:     {corpus['metadata']['unique_words']:,}")
    print(f"Unique roots:     {corpus['metadata']['unique_roots']:,}")
    print(f"Total verses:     {corpus['metadata']['total_verses']:,}")
    print(f"Total surahs:     {corpus['metadata']['total_surahs']}")
    print(f"\nOutput file: {output_path}")
    print("=" * 70)
    
    # Print top roots
    print("\nTop 20 most frequent roots:")
    for i, (root, count) in enumerate(list(corpus['root_index'].items())[:20], 1):
        root_data = ROOT_DATABASE.get(root, {})
        meaning = root_data.get('meaning_en', 'Unknown')
        print(f"  {i:2}. {root}: {count:,} occurrences - {meaning}")


if __name__ == "__main__":
    main()