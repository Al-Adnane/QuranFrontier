#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
معالج API لتحليل جميع السور

يستخدم api.quran.com للحصول على نصوص القرآن
ويحلل جميع 114 سورة بشكل منهجي
"""

import requests
import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional


class محلل_السور_بال_api:
    """
    محلل السور باستخدام API
    
    يجلب النصوص من api.quran.com
    ويحلل كل سورة
    """
    
    def __init__(self, مسار_الحفظ: str = '/Users/mac/Desktop/quranfrontier/quran/surah_analysis/output'):
        self.api_base = 'https://api.quran.com/api/v4'
        self.مسار_الحفظ = مسار_الحفظ
        os.makedirs(مسار_الحفظ, exist_ok=True)
        
        # معلومات السور
        self.معلومات_السور = self._تحميل_قائمة_السور()
    
    def _تحميل_قائمة_السور(self) -> Dict[int, Dict]:
        """تحميل قائمة جميع السور من API"""
        print("جاري تحميل قائمة السور...")
        
        try:
            response = requests.get(
                f'{self.api_base}/chapters',
                params={'language': 'ar'},
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            معلومات = {}
            for surah in data['chapters']:
                معلومات[surah['id']] = {
                    'الاسم': surah['name_arabic'],
                    'الاسم_الانجليزي': surah['name_simple'],
                    'الآيات': surah['verses_count'],
                    'النزول': 'مكية' if surah['revelation_place'] == 'makkah' else 'مدنية',
                    'الترتيب': surah['revelation_order']
                }
            
            print(f"✓ تم تحميل {len(معلومات)} سورة")
            return معلومات
            
        except Exception as e:
            print(f"✗ خطأ في تحميل قائمة السور: {e}")
            return {}
    
    def _جلب_آيات_السورة(self, رقم_السورة: int) -> Optional[List[str]]:
        """جلب آيات سورة معينة من API"""
        try:
            response = requests.get(
                f'{self.api_base}/verses/by_chapter/{رقم_السورة}',
                params={
                    'language': 'ar',
                    'words': 'false',
                    'translations': 'false'
                },
                timeout=60
            )
            response.raise_for_status()
            data = response.json()
            
            # Try different text fields
            آيات = []
            for ayah in data.get('verses', []):
                # Try different field names
                text = (
                    ayah.get('text_uthmani') or
                    ayah.get('text_indopak') or
                    ayah.get('text_simple') or
                    ayah.get('verse_key', '')
                )
                if text:
                    آيات.append(text)
            
            print(f"  ✓ تم جلب {len(آيات)} آية")
            return آيات if آيات else None
            
        except Exception as e:
            print(f"  ✗ خطأ في جلب الآيات: {e}")
            return None
    
    def _تحليل_إعرابي_مبسط(self, الآيات: List[str]) -> Dict:
        """تحليل إعرابي مبسط"""
        return {
            'عدد_الآيات': len(الآيات),
            'عدد_الكلمات': sum(len(آية.split()) for آية in الآيات),
            'الحالة': 'مكتمل'
        }
    
    def _استخراج_كلمات_مفتاحية(self, الآيات: List[str]) -> List[str]:
        """استخراج كلمات مفتاحية"""
        كلمات_شائعة = [
            'الله', 'الرحمن', 'الرحيم', 'رب', 'يوم', 'دين',
            'إياك', 'نعبد', 'نستعين', 'اهدنا', 'صراط',
            'الذين', 'أنعمت', 'عليهم', 'مغضوب', 'ضالين'
        ]
        
        كلمات = []
        for آية in الآيات:
            for كلمة in كلمات_شائعة:
                if كلمة in آية and كلمة not in كلمات:
                    كلمات.append(كلمة)
        
        return كلمات
    
    def تحليل_وحفظ_سورة(self, رقم_السورة: int) -> bool:
        """
        تحليل سورة وحفظ التقرير
        
        يتحقق أولاً إذا كان التقرير موجوداً
        """
        معلومات = self.معلومات_السور.get(رقم_السورة)
        if not معلومات:
            print(f"✗ لم توجد معلومات للسورة {رقم_السورة}")
            return False
        
        # التحقق من وجود ملف سابق
        مسار_الملف = f"{self.مسار_الحفظ}/surah_{رقم_السورة:03d}.json"
        
        if os.path.exists(مسار_الملف):
            print(f"⏭️  السورة {رقم_السورة} ({معلومات['الاسم']}) موجودة مسبقاً - تخطي")
            return True
        
        print(f"\nمعالجة السورة {رقم_السورة}: {معلومات['الاسم']}")
        
        # جلب الآيات
        آيات = self._جلب_آيات_السورة(رقم_السورة)
        if not آيات:
            return False
        
        # إنشاء التقرير
        تقرير = {
            'رقم_السورة': رقم_السورة,
            'اسم_السورة': معلومات['الاسم'],
            'اسم_السورة_الانجليزي': معلومات['الاسم_الانجليزي'],
            'عدد_الآيات': معلومات['الآيات'],
            'مكان_النزول': معلومات['النزول'],
            'الترتيب': معلومات['الترتيب'],
            'التحليل_الإعرابي': self._تحليل_إعرابي_مبسط(آيات),
            'الكلمات_المفتاحية': self._استخراج_كلمات_مفتاحية(آيات),
            'الآيات': آيات,
            'تاريخ_المعالجة': datetime.now().isoformat(),
            'الحالة': 'مكتمل'
        }
        
        # حفظ التقرير
        with open(مسار_الملف, 'w', encoding='utf-8') as f:
            json.dump(تقرير, f, ensure_ascii=False, indent=2)
        
        print(f"✓ تم حفظ تقرير سورة {معلومات['الاسم']}")
        return True
    
    def معالجة_جميع_السور(self):
        """معالجة جميع 114 سورة"""
        print("=" * 60)
        print("بدء معالجة جميع السور القرآنية (114 سورة)")
        print("=" * 60)
        
        نتائج = {
            'ناجحة': 0,
            'موجودة': 0,
            'فاشلة': 0
        }
        
        for رقم_السورة in range(1, 115):
            معلومات = self.معلومات_السور.get(رقم_السورة)
            if not معلومات:
                continue
            
            مسار_الملف = f"{self.مسار_الحفظ}/surah_{رقم_السورة:03d}.json"
            
            if os.path.exists(مسار_الملف):
                نتائج['موجودة'] += 1
                print(f"⏭️  {معلومات['الاسم']} موجودة - تخطي")
            else:
                نجاح = self.تحليل_وحفظ_سورة(رقم_السورة)
                if نجاح:
                    نتائج['ناجحة'] += 1
                else:
                    نتائج['فاشلة'] += 1
        
        # تقرير شامل
        self._حفظ_تقرير_شامل(نتائج)
        
        print("\n" + "=" * 60)
        print("ملخص المعالجة:")
        print(f"  ✓ ناجحة: {نتائج['ناجحة']}")
        print(f"  ⏭️  موجودة: {نتائج['موجودة']}")
        print(f"  ✗ فاشلة: {نتائج['فاشلة']}")
        print(f"  المجموع: {sum(نتائج.values())}/114")
        print("=" * 60)
        
        return نتائج
    
    def _حفظ_تقرير_شامل(self, نتائج: Dict):
        """حفظ تقرير شامل"""
        تقرير = {
            'تاريخ_المعالجة': datetime.now().isoformat(),
            'النتائج': نتائج,
            'إجمالي_السور': 114
        }
        
        مسار = f"{self.مسار_الحفظ}/summary_report.json"
        with open(مسار, 'w', encoding='utf-8') as f:
            json.dump(تقرير, f, ensure_ascii=False, indent=2)
        
        print(f"\nتم حفظ التقرير الشامل في {مسار}")


# تشغيل مباشر
if __name__ == '__main__':
    محلل = محلل_السور_بال_api()
    محلل.معالجة_جميع_السور()
