#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تشغيل معزز الكيانات المسماة على جميع السور"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Fix path - go up 4 levels to quran/
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent))

from linguistic.enhanced_ner import معزز_الكيانات_المسماة


def تحميل_بيانات_السور():
    """تحميل بيانات جميع السور"""
    # Correct path to surah_analysis/output
    مسار_المجلد = Path(__file__).parent.parent.parent.parent.parent / 'surah_analysis' / 'output'
    print(f"Looking for Surah files in: {مسار_المجلد}")
    
    بيانات_السور = {}
    
    for ملف in مسار_المجلد.glob('surah_*.json'):
        if 'summary' in ملف.name:
            continue
        
        try:
            with open(ملف, 'r', encoding='utf-8') as f:
                بيانات = json.load(f)
                رقم_السورة = بيانات['رقم_السورة']
                الآيات = بيانات.get('الآيات', [])
                بيانات_السور[رقم_السورة] = الآيات
                print(f"  ✓ Loaded Surah {رقم_السورة}: {len(الآيات)} ayahs")
        except Exception as e:
            print(f"  ✗ Error loading {ملف.name}: {e}")
    
    print(f"\n✓ تم تحميل {len(بيانات_السور)} سورة")
    return بيانات_السور


def main():
    print("=" * 60)
    print("بدء تحليل الكيانات المسماة لجميع السور")
    print("=" * 60)
    
    بيانات_السور = تحميل_بيانات_السور()
    
    if not بيانات_السور:
        print("✗ No Surah data loaded. Check path.")
        return
    
    معزز = معزز_الكيانات_المسماة()
    جميع_الكيانات = معزز.تحليل_جميع_السور(بيانات_السور)
    
    # Save results
    مسار_الحفظ = Path(__file__).parent / 'ner_output'
    مسار_الحفظ.mkdir(exist_ok=True)
    
    تقرير_شامل = {
        'تاريخ_التحليل': datetime.now().isoformat(),
        'إجمالي_السور': len(جميع_الكيانات),
        'إجمالي_الكيانات': معزز.إحصائيات['إجمالي_الكيانات'],
        'إحصائيات_حسب_النوع': معزز.إحصائيات['حسب_النوع'],
        'إحصائيات_حسب_السورة': معزز.إحصائيات['حسب_السورة']
    }
    
    with open(مسار_الحفظ / 'ner_summary.json', 'w', encoding='utf-8') as f:
        json.dump(تقرير_شامل, f, ensure_ascii=False, indent=2)
    
    for رقم_السورة, كيانات_السورة in جميع_الكيانات.items():
        with open(مسار_الحفظ / f'ner_surah_{رقم_السورة:03d}.json', 'w', encoding='utf-8') as f:
            json.dump([كيان.__dict__ for كيان in كيانات_السورة], f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 60)
    print("ملخص التحليل:")
    print(f"  ✓ إجمالي السور: {len(جميع_الكيانات)}")
    print(f"  ✓ إجمالي الكيانات: {تقرير_شامل['إجمالي_الكيانات']}")
    print(f"  ✓ حسب النوع: {len(تقرير_شامل['إحصائيات_حسب_النوع'])} أنواع")
    print("=" * 60)
    print(f"\n✓ تم حفظ النتائج في: {مسار_الحفظ}")


if __name__ == '__main__':
    main()
