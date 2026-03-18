#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تشغيل تحليل جميع السور

Run all Surah analysis
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from surah_analysis.surah_processor import محلل_السور
from surah_analysis.batch_processor import معالج_الدفعات

if __name__ == '__main__':
    معالج = معالج_الدفعات()
    معالج.معالجة_جميع_السور()
