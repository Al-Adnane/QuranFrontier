#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تحليل السور القرآنية - سورة بسورة

معالجة شاملة لجميع ١١٤ سورة من القرآن الكريم
مع التحليل اللساني والدلالي والإعرابي
"""

from .surah_processor import محلل_السور
from .batch_processor import معالج_الدفعات

__all__ = [
    'محلل_السور',
    'معالج_الدفعات'
]

__version__ = '1.0.0'
__author__ = 'QuranFrontier Team'
