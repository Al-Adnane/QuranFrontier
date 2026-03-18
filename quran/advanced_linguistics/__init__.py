#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اللسانيات المتقدمة والدلالات للقرآن الكريم

حزمة نماذج لغوية متقدمة للمعالجة الحاسوبية للنص القرآني
"""

from .arabic_dependency_parser import محلل_التوابع_العربية
from .named_entity_recognizer import كاشف_الكيانات_المسماة
from .semantic_role_labeler import محلل_الأدوار_الدلالية
from .quranic_wordnet import شبكة_كلمات_قرآنية

__all__ = [
    'محلل_التوابع_العربية',
    'كاشف_الكيانات_المسماة',
    'محلل_الأدوار_الدلالية',
    'شبكة_كلمات_قرآنية'
]

__version__ = '1.0.0'
__author__ = 'QuranFrontier Team'
