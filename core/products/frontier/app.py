#!/usr/bin/env python3
"""
QuranFrontier — Unified Research Platform  (port 7482)
Merges: Ijaz Audit DB · Claim Fact-Checker · Translation Analysis · Live Science Modules
"""
import os, sys, json, re, sqlite3, importlib, datetime
from flask import Flask, jsonify, render_template_string, request
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BASE)
app = Flask(__name__)

DB_PATH = os.path.join(BASE, 'infra/database/quran_frontier.db')
INDEX_FILE = os.path.join(BASE, 'products/ijaz_audit/module_index.json')

# ── Load module index ─────────────────────────────────────────────────────────
with open(INDEX_FILE) as f:
    ALL_MODULES = json.load(f)

RISK_ORDER = {'LOW': 0, 'MODERATE': 1, 'HIGH': 2, 'UNRATED': 3}

FLAGS_FILE = os.path.join(BASE, 'products/frontier/flags.json')

# Classical Arabic sūrah names for citation display
SURAH_NAMES = {
    1:'al-Fātiḥa', 2:'al-Baqara', 3:'Āl ʿImrān', 4:'al-Nisāʾ', 5:'al-Māʾida',
    6:'al-Anʿām', 7:'al-Aʿrāf', 9:'al-Tawba', 10:'Yūnus', 11:'Hūd',
    12:'Yūsuf', 13:'al-Raʿd', 14:'Ibrāhīm', 15:'al-Ḥijr', 16:'al-Naḥl',
    17:'al-Isrāʾ', 18:'al-Kahf', 19:'Maryam', 20:'Ṭāhā', 21:'al-Anbiyāʾ',
    22:'al-Ḥajj', 23:'al-Muʾminūn', 24:'al-Nūr', 25:'al-Furqān',
    26:'al-Shuʿarāʾ', 27:'al-Naml', 28:'al-Qaṣaṣ', 29:'al-ʿAnkabūt',
    30:'al-Rūm', 31:'Luqmān', 32:'al-Sajda', 33:'al-Aḥzāb', 35:'Fāṭir',
    36:'Yāsīn', 39:'al-Zumar', 40:'Ghāfir', 41:'Fuṣṣilat', 42:'al-Shūrā',
    43:'al-Zukhruf', 51:'al-Dhāriyāt', 55:'al-Raḥmān', 56:'al-Wāqiʿa',
    57:'al-Ḥadīd', 67:'al-Mulk', 71:'Nūḥ', 75:'al-Qiyāma',
    86:'al-Ṭāriq', 96:'al-ʿAlaq', 103:'al-ʿAṣr',
}

def get_surah_label(verse_str):
    """Return 'Sūrat al-Fātiḥa (1:1)' style label from a verse ref string."""
    if not verse_str: return ''
    try:
        s = int(verse_str.split(':')[0])
        name = SURAH_NAMES.get(s, '')
        return f'Sūrat {name} ({verse_str})' if name else verse_str
    except: return verse_str

def build_citations(m):
    """Extract specific scholarly citations from a module's source field."""
    src = (m.get('source') or '').lower()
    verse = m.get('verse', '')
    cites = []
    if 'ṭabarī' in src or 'tabari' in src:
        cites.append({'scholar': 'al-Ṭabarī', 'work': 'Jāmiʿ al-Bayān ʿan Taʾwīl al-Qurʾān',
                      'died': 'd. 310 AH', 'ref': f'commentary on {verse}' if verse else ''})
    if 'ibn kathīr' in src or 'ibn kathir' in src or 'kathir' in src:
        cites.append({'scholar': 'Ibn Kathīr', 'work': 'Tafsīr al-Qurʾān al-ʿAẓīm',
                      'died': 'd. 774 AH', 'ref': f'commentary on {verse}' if verse else ''})
    if 'qurṭubī' in src or 'qurtubi' in src:
        cites.append({'scholar': 'al-Qurṭubī', 'work': 'al-Jāmiʿ li-Aḥkām al-Qurʾān',
                      'died': 'd. 671 AH', 'ref': f'commentary on {verse}' if verse else ''})
    if 'lisān' in src or 'lisan' in src or 'manẓūr' in src or 'manzur' in src:
        cites.append({'scholar': 'Ibn Manẓūr', 'work': 'Lisān al-ʿArab',
                      'died': 'd. 711 AH', 'ref': 'lexical root entry'})
    if 'zamakhsharī' in src or 'zamakhshari' in src:
        cites.append({'scholar': 'al-Zamakhsharī', 'work': 'al-Kashshāf',
                      'died': 'd. 538 AH', 'ref': f'commentary on {verse}' if verse else ''})
    if 'rāzī' in src or 'razi' in src:
        cites.append({'scholar': 'Fakhr al-Dīn al-Rāzī', 'work': 'Mafātīḥ al-Ghayb',
                      'died': 'd. 606 AH', 'ref': f'commentary on {verse}' if verse else ''})
    if not cites and verse:
        cites.append({'scholar': 'Classical tafsīr tradition', 'work': 'Multiple mufassirūn',
                      'died': '', 'ref': f'See commentary on {verse}'})
    return cites

# ── Qurashi Lexicon cache ─────────────────────────────────────────────────────
_LEXICON_CACHE = {}  # root_ar → lexicon row dict

# ── Word-form → root lookup (bypasses broken al-prefix root extraction) ───────
# Arabic word forms as stored in DB (undiacriticized) → space-separated root consonants
WORD_TO_ROOT = {
    # ━━ Allah / ilah (ا ل هـ) ━━
    'ٱلله':'ا ل هـ','الله':'ا ل هـ','وٱلله':'ا ل هـ','والله':'ا ل هـ',
    'بٱلله':'ا ل هـ','بالله':'ا ل هـ','فٱلله':'ا ل هـ','فالله':'ا ل هـ',
    'لله':'ا ل هـ','تٱلله':'ا ل هـ','تالله':'ا ل هـ',
    'إله':'ا ل هـ','إلهكم':'ا ل هـ','إلهنا':'ا ل هـ','إلهه':'ا ل هـ',
    'إلهي':'ا ل هـ','آلهة':'ا ل هـ','آلهتهم':'ا ل هـ','آلهتكم':'ا ل هـ',
    # ━━ Rabb/Lord (ر ب ب) ━━
    'رب':'ر ب ب','ربك':'ر ب ب','ربنا':'ر ب ب','ربهم':'ر ب ب',
    'ربي':'ر ب ب','ربكم':'ر ب ب','ربه':'ر ب ب','ربها':'ر ب ب',
    # ━━ Rahman/Rahim (ر ح م) ━━
    'ٱلرحمن':'ر ح م','الرحمن':'ر ح م','ٱلرحيم':'ر ح م','الرحيم':'ر ح م',
    'رحمة':'ر ح م','رحمت':'ر ح م','رحمتي':'ر ح م','رحمته':'ر ح م',
    'رحمتنا':'ر ح م','برحمته':'ر ح م','ورحمة':'ر ح م','رحيم':'ر ح م',
    'رحمن':'ر ح م','رحم':'ر ح م','يرحم':'ر ح م','ارحمنا':'ر ح م',
    # ━━ Hamd/praise (ح م د) ━━
    'ٱلحمد':'ح م د','الحمد':'ح م د','حمدا':'ح م د','يحمد':'ح م د',
    'محمود':'ح م د','حامدون':'ح م د',
    # ━━ Alamin/worlds + Alim (ع ل م) ━━
    'ٱلعلمين':'ع ل م','العالمين':'ع ل م','ٱلعليم':'ع ل م','العليم':'ع ل م',
    'علم':'ع ل م','يعلم':'ع ل م','يعلمون':'ع ل م','تعلمون':'ع ل م',
    'علمنا':'ع ل م','العلم':'ع ل م','ٱلعلم':'ع ل م','بعلم':'ع ل م',
    'عالم':'ع ل م','عليم':'ع ل م','عالمون':'ع ل م','علما':'ع ل م',
    'ٱلعلمون':'ع ل م','العلماء':'ع ل م','أعلم':'ع ل م',
    # ━━ Ard/earth (أ ر ض) ━━
    'ٱلأرض':'أ ر ض','الأرض':'أ ر ض','وٱلأرض':'أ ر ض','والأرض':'أ ر ض',
    'بٱلأرض':'أ ر ض','أرض':'أ ر ض','أرضا':'أ ر ض','أرضنا':'أ ر ض',
    # ━━ Kitab/book (ك ت ب) ━━
    'ٱلكتب':'ك ت ب','الكتاب':'ك ت ب','ٱلكتاب':'ك ت ب','كتب':'ك ت ب',
    'كتاب':'ك ت ب','كتابا':'ك ت ب','كتبنا':'ك ت ب','كتبه':'ك ت ب',
    # ━━ Samawat/sky (س م و) ━━
    'ٱلسموت':'س م و','السموات':'س م و','ٱلسمآء':'س م و','السماء':'س م و',
    'وٱلسمآء':'س م و','والسماء':'س م و','سماء':'س م و','سموات':'س م و',
    # ━━ Haqq/truth-right (ح ق ق) ━━
    'ٱلحق':'ح ق ق','الحق':'ح ق ق','بٱلحق':'ح ق ق','بالحق':'ح ق ق',
    'حق':'ح ق ق','حقا':'ح ق ق','بحق':'ح ق ق','حقهم':'ح ق ق',
    'حقوق':'ح ق ق','حقيق':'ح ق ق',
    # ━━ Iman/faith (ء م ن) ━━
    'ٱلمؤمنين':'ء م ن','المؤمنين':'ء م ن','ٱلمؤمنون':'ء م ن','المؤمنون':'ء م ن',
    'آمن':'ء م ن','آمنوا':'ء م ن','ءامنوا':'ء م ن','ءامن':'ء م ن',
    'مؤمن':'ء م ن','مؤمنون':'ء م ن','مؤمنات':'ء م ن',
    'إيمان':'ء م ن','إيمانهم':'ء م ن','الإيمان':'ء م ن','أمنتم':'ء م ن',
    # ━━ Qawm/people + Qiyama (ق و م) ━━
    'ٱلقيمة':'ق و م','القيامة':'ق و م','ٱلقوم':'ق و م','القوم':'ق و م',
    'قوم':'ق و م','قيامة':'ق و م','يقوم':'ق و م','أقاموا':'ق و م',
    'قائم':'ق و م','قيام':'ق و م','يقيمون':'ق و م','أقيموا':'ق و م',
    # ━━ Yawm/day (ي و م) ━━
    'ٱليوم':'ي و م','اليوم':'ي و م','يوم':'ي و م','يوما':'ي و م',
    'ويوم':'ي و م','بيوم':'ي و م','أيام':'ي و م',
    # ━━ Rasul/messenger (ر س ل) ━━
    'ٱلرسول':'ر س ل','الرسول':'ر س ل','رسول':'ر س ل','رسولنا':'ر س ل',
    'رسله':'ر س ل','رسلنا':'ر س ل','ٱلرسل':'ر س ل','الرسل':'ر س ل',
    'أرسلنا':'ر س ل','أرسل':'ر س ل','مرسل':'ر س ل',
    # ━━ Hakim/wisdom (ح ك م) ━━
    'ٱلحكيم':'ح ك م','الحكيم':'ح ك م','حكيم':'ح ك م','حكمة':'ح ك م',
    'ٱلحكمة':'ح ك م','الحكمة':'ح ك م','حكم':'ح ك م','يحكم':'ح ك م',
    'حاكم':'ح ك م','أحكم':'ح ك م','محكم':'ح ك م',
    # ━━ Kafir/ingrate (ك ف ر) ━━
    'ٱلكفرين':'ك ف ر','الكافرين':'ك ف ر','ٱلكافرون':'ك ف ر','الكافرون':'ك ف ر',
    'كفر':'ك ف ر','كافر':'ك ف ر','كفروا':'ك ف ر','يكفر':'ك ف ر',
    'كافرون':'ك ف ر','كفارا':'ك ف ر',
    # ━━ Quran/reading (ق ر أ) ━━
    'ٱلقرءان':'ق ر أ','القرآن':'ق ر أ','قرآن':'ق ر أ','قرءان':'ق ر أ',
    'اقرأ':'ق ر أ','نقرأ':'ق ر أ','قرأ':'ق ر أ',
    # ━━ Mawt/death (م و ت) ━━
    'ٱلموت':'م و ت','الموت':'م و ت','موت':'م و ت','مات':'م و ت',
    'يموت':'م و ت','أموات':'م و ت','ميت':'م و ت','ميتة':'م و ت',
    'موتا':'م و ت','يميت':'م و ت',
    # ━━ Azim/great (ع ظ م) ━━
    'ٱلعظيم':'ع ظ م','العظيم':'ع ظ م','عظيم':'ع ظ م','عظيما':'ع ظ م',
    'عظمة':'ع ظ م','عظم':'ع ظ م','عظيمة':'ع ظ م',
    # ━━ Salah/prayer (ص ل و) ━━
    'ٱلصلوة':'ص ل و','الصلاة':'ص ل و','صلاة':'ص ل و','صلوات':'ص ل و',
    'صلاتك':'ص ل و','صل':'ص ل و','يصلون':'ص ل و','المصلين':'ص ل و',
    # ━━ Layl/night (ل ي ل) ━━
    'ٱليل':'ل ي ل','الليل':'ل ي ل','ليل':'ل ي ل','بٱليل':'ل ي ل',
    'بالليل':'ل ي ل','ليلا':'ل ي ل',
    # ━━ Zulm/oppression-darkness (ظ ل م) ━━
    'ٱلظلمين':'ظ ل م','الظالمين':'ظ ل م','ظلم':'ظ ل م','ظلمات':'ظ ل م',
    'ٱلظلمت':'ظ ل م','الظلمات':'ظ ل م','ظلما':'ظ ل م','ظالم':'ظ ل م',
    'ظالمون':'ظ ل م','ظلموا':'ظ ل م','ظلمه':'ظ ل م',
    # ━━ Khalq/creation (خ ل ق) ━━
    'خلقنا':'خ ل ق','خلق':'خ ل ق','يخلق':'خ ل ق','خلقكم':'خ ل ق',
    'خلقهم':'خ ل ق','خلقه':'خ ل ق','مخلوق':'خ ل ق','خلقا':'خ ل ق',
    # ━━ Abd/servant (ع ب د) ━━
    'عبد':'ع ب د','عبدك':'ع ب د','عبادة':'ع ب د','اعبد':'ع ب د',
    'يعبدون':'ع ب د','نعبد':'ع ب د','تعبدون':'ع ب د','عباد':'ع ب د',
    'عبادي':'ع ب د','ٱلعبد':'ع ب د','العبد':'ع ب د','عابدون':'ع ب د',
    # ━━ Nuzul/revelation (ن ز ل) ━━
    'أنزلنا':'ن ز ل','أنزل':'ن ز ل','ينزل':'ن ز ل','نزل':'ن ز ل',
    'نزلنا':'ن ز ل','تنزيل':'ن ز ل','منزل':'ن ز ل','نازل':'ن ز ل',
    # ━━ Nafs/self (ن ف س) ━━
    'نفس':'ن ف س','نفسك':'ن ف س','نفسه':'ن ف س','أنفسكم':'ن ف س',
    'أنفسهم':'ن ف س','نفسي':'ن ف س','الأنفس':'ن ف س',
    # ━━ Ghafara/forgiveness (غ ف ر) ━━
    'غفور':'غ ف ر','غفر':'غ ف ر','يغفر':'غ ف ر','اغفر':'غ ف ر',
    'مغفرة':'غ ف ر','غفران':'غ ف ر','ٱلغفور':'غ ف ر','الغفور':'غ ف ر',
    'غافر':'غ ف ر','يستغفر':'غ ف ر',
    # ━━ Huda/guidance (ه د ي) ━━
    'هدى':'ه د ي','هداية':'ه د ي','يهدي':'ه د ي','اهدنا':'ه د ي',
    'هدانا':'ه د ي','ٱلهدى':'ه د ي','الهدى':'ه د ي','هدي':'ه د ي',
    'مهتد':'ه د ي','هاد':'ه د ي',
    # ━━ Nur/light (ن و ر) ━━
    'نور':'ن و ر','أنوار':'ن و ر','نورا':'ن و ر','ٱلنور':'ن و ر',
    'النور':'ن و ر','بنوره':'ن و ر','نورهم':'ن و ر',
    # ━━ Mulk/sovereignty (م ل ك) ━━
    'ملك':'م ل ك','مالك':'م ل ك','يملك':'م ل ك','ملكوت':'م ل ك',
    'ملكه':'م ل ك','ملوك':'م ل ك','مالكين':'م ل ك',
    # ━━ Sabr/steadfast endurance (ص ب ر) ━━
    'صبر':'ص ب ر','اصبروا':'ص ب ر','صابرين':'ص ب ر','صبرا':'ص ب ر',
    'الصابرين':'ص ب ر','يصبر':'ص ب ر','صابر':'ص ب ر',
    # ━━ Tawba/repentance (ت و ب) ━━
    'تاب':'ت و ب','تابوا':'ت و ب','يتوبوا':'ت و ب','توبة':'ت و ب',
    'تواب':'ت و ب','التواب':'ت و ب',
    # ━━ Shukr/gratitude (ش ك ر) ━━
    'شكر':'ش ك ر','يشكر':'ش ك ر','شاكر':'ش ك ر','تشكرون':'ش ك ر',
    'الشاكرين':'ش ك ر','شكورا':'ش ك ر',
    # ━━ Dhikr/remembrance (ذ ك ر) ━━
    'ذكر':'ذ ك ر','يذكر':'ذ ك ر','اذكر':'ذ ك ر','ذكرى':'ذ ك ر',
    'تذكرون':'ذ ك ر','ٱلذكر':'ذ ك ر','الذكر':'ذ ك ر','ذكرا':'ذ ك ر',
    # ━━ Jihad/striving (ج ه د) ━━
    'جهاد':'ج ه د','جاهدوا':'ج ه د','يجاهدون':'ج ه د','مجاهدين':'ج ه د',
    'جاهد':'ج ه د','الجهاد':'ج ه د',
    # ━━ Aql/moral restraint (ع ق ل) ━━
    'يعقلون':'ع ق ل','عقل':'ع ق ل','تعقلون':'ع ق ل','عقلوا':'ع ق ل',
    'أفلا تعقلون':'ع ق ل',
    # ━━ Basar/sight (ب ص ر) ━━
    'بصير':'ب ص ر','يبصرون':'ب ص ر','أبصار':'ب ص ر','بصر':'ب ص ر',
    'البصير':'ب ص ر','أبصرت':'ب ص ر',
    # ━━ Samaa/hearing (س م ع) ━━
    'سميع':'س م ع','يسمع':'س م ع','اسمع':'س م ع','سمع':'س م ع',
    'السميع':'س م ع','سمعنا':'س م ع',
    # ━━ Rizq/provision (ر ز ق) ━━
    'رزق':'ر ز ق','رزقكم':'ر ز ق','يرزق':'ر ز ق','رازق':'ر ز ق',
    'ٱلرازقين':'ر ز ق','الرازقين':'ر ز ق','رزقا':'ر ز ق','رزقنا':'ر ز ق',
    # ━━ Qadr/decree (ق د ر) ━━
    'قدر':'ق د ر','يقدر':'ق د ر','قادر':'ق د ر','مقدر':'ق د ر',
    'القدير':'ق د ر','قدير':'ق د ر','تقدير':'ق د ر',
    # ━━ Amr/command (أ م ر) ━━
    'أمر':'أ م ر','يأمر':'أ م ر','أمرنا':'أ م ر','ٱلأمر':'أ م ر',
    'الأمر':'أ م ر','أوامر':'أ م ر','مأمور':'أ م ر',
    # ━━ Alaq/clot (ع ل ق) ━━
    'علق':'ع ل ق','علقة':'ع ل ق','ٱلعلق':'ع ل ق','العلق':'ع ل ق',
    # ━━ Nutfa/sperm-drop (ن ط ف) ━━
    'نطفة':'ن ط ف','نطف':'ن ط ف','النطفة':'ن ط ف',
    # ━━ Mudgha/morsel (م ض غ) ━━
    'مضغة':'م ض غ','المضغة':'م ض غ',
    # ━━ Lahm/flesh (ل ح م) ━━
    'لحما':'ل ح م','لحم':'ل ح م','اللحم':'ل ح م',
    # ━━ Maa/water (م ا ء) ━━
    'ماء':'م ا ء','الماء':'م ا ء','مياه':'م ا ء','بماء':'م ا ء',
    # ━━ Kawn/being (ك و ن) ━━
    'يكون':'ك و ن','كان':'ك و ن','كانوا':'ك و ن','أكون':'ك و ن',
    'كائن':'ك و ن','كونوا':'ك و ن',
    # ━━ Amana/faith-trust (ء م ن) — verb forms ━━
    'أمن':'ء م ن','أمانة':'ء م ن','أمين':'ء م ن','الأمين':'ء م ن',
    # ━━ Fikr/thinking (ف ك ر) ━━
    'يتفكرون':'ف ك ر','تفكرون':'ف ك ر','فكر':'ف ك ر','تفكير':'ف ك ر',
    # ━━ Qalb/heart (ق ل ب) ━━
    'قلب':'ق ل ب','قلبه':'ق ل ب','قلبك':'ق ل ب','قلوب':'ق ل ب',
    'قلوبهم':'ق ل ب','القلب':'ق ل ب',
    # ━━ Qamar/moon (ق م ر) ━━
    'قمر':'ق م ر','القمر':'ق م ر','ٱلقمر':'ق م ر',
    # ━━ Shams/sun (ش م س) ━━
    'شمس':'ش م س','الشمس':'ش م س','ٱلشمس':'ش م س',
    # ━━ Najm/star (ن ج م) ━━
    'نجم':'ن ج م','نجوم':'ن ج م','النجم':'ن ج م',
    # ━━ Rih/wind (ر ي ح) ━━
    'ريح':'ر ي ح','رياح':'ر ي ح','الريح':'ر ي ح',
    # ━━ Falak/ark-orbit (ف ل ك) ━━
    'فلك':'ف ل ك','الفلك':'ف ل ك',
    # ━━ Jabal/mountain (ج ب ل) ━━
    'جبل':'ج ب ل','جبال':'ج ب ل','الجبال':'ج ب ل',
    # ━━ Bahr/sea (ب ح ر) ━━
    'بحر':'ب ح ر','بحار':'ب ح ر','البحر':'ب ح ر',
    # ━━ Sibah/glorification (س ب ح) ━━
    'سبح':'س ب ح','يسبح':'س ب ح','سبحان':'س ب ح','نسبح':'س ب ح',
    'مسبحين':'س ب ح','تسبيح':'س ب ح',
    # ━━ Shahid/witness (ش ه د) ━━
    'شهد':'ش ه د','يشهد':'ش ه د','شهادة':'ش ه د','شاهد':'ش ه د',
    'الشهداء':'ش ه د','شهيد':'ش ه د',
    # ━━ Waliy/guardian (و ل ي) ━━
    'ولي':'و ل ي','أولياء':'و ل ي','الأولياء':'و ل ي','وليه':'و ل ي',
    'وليكم':'و ل ي','توليت':'و ل ي',
    # ━━ Ghayb/unseen (غ ي ب) ━━
    'غيب':'غ ي ب','الغيب':'غ ي ب','ٱلغيب':'غ ي ب','بالغيب':'غ ي ب',
    'بٱلغيب':'غ ي ب','غائب':'غ ي ب',
    # ━━ Taqwa/God-consciousness (ت ق و ي) ━━
    'تقوى':'ت ق و ي','تقواه':'ت ق و ي','اتقوا':'ت ق و ي','اتق':'ت ق و ي',
    'متقين':'ت ق و ي','المتقين':'ت ق و ي','ٱلمتقين':'ت ق و ي',
    'تتقون':'ت ق و ي',
    # ━━ Fikr/thinking (ف ك ر) ━━
    'أفلا يتفكرون':'ف ك ر',
    # ━━ Faad/heart-core (ف ؤ اد) ━━
    'فؤاد':'ف ؤ اد','الفؤاد':'ف ؤ اد','أفئدة':'ف ؤ اد',
    # ━━ Zakat/purification-tithe (ز ك و) ━━
    'زكاة':'ز ك و','الزكاة':'ز ك و','يزكي':'ز ك و','زكاتهم':'ز ك و',
    # ━━ Adl/justice (ع د ل) ━━
    'عدل':'ع د ل','يعدل':'ع د ل','عادل':'ع د ل','عدلا':'ع د ل',
    'العدل':'ع د ل',
    # ━━ Amal/action (ع م ل) ━━
    'عمل':'ع م ل','يعمل':'ع م ل','عملوا':'ع م ل','أعمال':'ع م ل',
    'عملهم':'ع م ل',
    # ━━ Kasb/earning (ك س ب) ━━
    'كسب':'ك س ب','كسبت':'ك س ب','يكسب':'ك س ب','كسبوا':'ك س ب',
    # ━━ Nabi/prophet (ن ب ي) ━━
    'نبي':'ن ب ي','الأنبياء':'ن ب ي','أنبياء':'ن ب ي','النبي':'ن ب ي',
    'ٱلنبي':'ن ب ي','نبيكم':'ن ب ي',
    # ━━ Balagha/reaching (ب ل غ) ━━
    'بلغ':'ب ل غ','يبلغ':'ب ل غ','بلاغ':'ب ل غ','بلغنا':'ب ل غ',
    # ━━ Musaa/expanding (م و س ع) ━━
    'موسعون':'م و س ع','وسعنا':'م و س ع','وسيع':'م و س ع',
    # ━━ Waqt/time (و ق ت) ━━
    'وقت':'و ق ت','أوقات':'و ق ت','مواقيت':'و ق ت',
    # ━━ Ratq/sealed (ر ت ق) ━━
    'رتقا':'ر ت ق','المرتوق':'ر ت ق',
    # ━━ Fatq/opening (ف ت ق) ━━
    'ففتقناهما':'ف ت ق','فتقنا':'ف ت ق',
    # ━━ Yaqin/certainty (ي ق ن) ━━
    'يقين':'ي ق ن','اليقين':'ي ق ن','يوقنون':'ي ق ن','موقنين':'ي ق ن',
    # ━━ Nasiya/forelock (ن ا ص ي ة) ━━
    'ناصية':'ن ا ص ي ة','بالناصية':'ن ا ص ي ة',
    # ━━ Sull/lineage (س ل ل) ━━
    'سلالة':'س ل ل','من سلالة':'س ل ل',
    # ━━ Anfaqa/spending (ن ف ق) ━━
    'ينفقون':'ن ف ق','أنفقوا':'ن ف ق','أنفق':'ن ف ق','إنفاق':'ن ف ق',
    # ━━ Nahy/forbidding (ن ه ي) ━━
    'ينهى':'ن ه ي','ينهون':'ن ه ي','نهى':'ن ه ي',
    # ━━ Abada/eternity (أ ب د) ━━
    'أبد':'أ ب د','أبدا':'أ ب د','للأبد':'أ ب د',
    # ━━ Shirk/association (ش ر ك) ━━
    'شرك':'ش ر ك','يشرك':'ش ر ك','مشركين':'ش ر ك','المشركين':'ش ر ك',
    'شركاء':'ش ر ك',
    # ━━ Barakh/threshold (ب ر ز خ) ━━
    'برزخ':'ب ر ز خ','البرزخ':'ب ر ز خ',
    # ━━ Fassad/corruption (ف س د) ━━
    'فساد':'ف س د','يفسد':'ف س د','مفسدون':'ف س د','فسدوا':'ف س د',
    # ━━ Jaal/making (ج ع ل) ━━
    'جعل':'ج ع ل','جعلنا':'ج ع ل','يجعل':'ج ع ل','جاعل':'ج ع ل',
    # ━━ Hayy/living (ح ي ي) ━━
    'ٱلحى':'ح ي ي','الحي':'ح ي ي','حي':'ح ي ي','يحيا':'ح ي ي',
    'يحيون':'ح ي ي','أحيا':'ح ي ي','أحياء':'ح ي ي','حياة':'ح ي ي',
    'الحياة':'ح ي ي','ٱلحيوة':'ح ي ي','يحيي':'ح ي ي','محيي':'ح ي ي',
    # ━━ Qiyyum/self-sustaining (ق و م) ━━
    'ٱلقيوم':'ق و م','القيوم':'ق و م','قيوم':'ق و م',
    # ━━ Wasaa/expanding (م و س ع) ━━
    'وسع':'م و س ع','وسعت':'م و س ع','وسعنا':'م و س ع','يسع':'م و س ع',
    'واسع':'م و س ع','الواسع':'م و س ع',
    # ━━ Nabi/prophet (ن ب ي) — additional forms ━━
    'نبيين':'ن ب ي','النبيين':'ن ب ي',
    # ━━ Dabt/restraint + Sabr forms ━━
    'اصبر':'ص ب ر','صابروا':'ص ب ر',
    # ━━ Taqwa forms ━━
    'اتقى':'ت ق و ي','يتقون':'ت ق و ي','اتقوه':'ت ق و ي',
    # ━━ Fikr/thinking (ف ك ر) ━━
    'تفكرون':'ف ك ر','يتدبرون':'ف ك ر',
    # ━━ Amal forms ━━
    'أعملوا':'ع م ل','عملت':'ع م ل',
    # ━━ Khalifa/succession (خ ل ف) ━━ (not in lexicon but often searched)
    # ━━ Nur variants ━━
    'نورا':'ن و ر','أنار':'ن و ر','استنار':'ن و ر',
    # ━━ Sama/hearing forms ━━
    'السميع':'س م ع','سميعا':'س م ع',
    # ━━ Basir/seeing forms ━━
    'البصير':'ب ص ر','بصيرا':'ب ص ر',
}

def get_lexicon_cache():
    global _LEXICON_CACHE
    if _LEXICON_CACHE:
        return _LEXICON_CACHE
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('''SELECT root_ar, root_transliteration, primary_meaning_classical,
                              lisan_al_arab, technical_islamic, semantic_range, frequency
                       FROM qurashi_lexicon''')
        for r in cur.fetchall():
            entry = {'translit':r[1],'meaning':r[2],'lisan':r[3],'technical':r[4],
                     'semantic_range':r[5],'frequency':r[6]}
            _LEXICON_CACHE[r[0]] = entry
        conn.close()
    except:
        pass
    return _LEXICON_CACHE

def _norm_word(w):
    """Strip diacritics and normalize for lookup."""
    import unicodedata
    # Remove diacritics (harakat)
    w = ''.join(c for c in w if unicodedata.category(c) != 'Mn')
    # Normalize alef variants
    w = w.replace('ٱ','ا').replace('أ','ا').replace('إ','ا').replace('آ','ا')
    w = w.replace('\u200f','').replace('\ufeff','').strip()
    return w

def enrich_from_lexicon(root_ar, word_ar=None):
    """Match a word to the lexicon: word-form dict first, then root matching."""
    lex = get_lexicon_cache()

    # ── Step 1: Direct word-form lookup (handles al-prefix broken roots) ─────
    if word_ar:
        # Try exact word form
        if word_ar in WORD_TO_ROOT:
            true_root = WORD_TO_ROOT[word_ar]
            if true_root in lex:
                return lex[true_root]
        # Try normalized form
        wn = _norm_word(word_ar)
        if wn in WORD_TO_ROOT:
            true_root = WORD_TO_ROOT[wn]
            if true_root in lex:
                return lex[true_root]

    if not root_ar:
        return None

    # ── Step 2: Exact root match ──────────────────────────────────────────────
    if root_ar in lex:
        return lex[root_ar]

    # ── Step 3: Root via word-form dict (using root_ar as word form key) ─────
    if root_ar in WORD_TO_ROOT:
        true_root = WORD_TO_ROOT[root_ar]
        if true_root in lex:
            return lex[true_root]

    # ── Step 4: Normalize hamzas in root and retry ───────────────────────────
    norm = (root_ar.replace('ٱ','ا').replace('أ','ا').replace('إ','ا').replace('آ','ا')
                   .replace('هـ','ه').replace('\u200f','').strip())
    if norm in lex:
        return lex[norm]

    return None

# ── Translation drift patterns ────────────────────────────────────────────────
DRIFT = {
    "د ي ن": {"term":"دِين","roman":"dīn","classical":"System of obligation, debt, judgment, accountability","common":"religion","drift":"HIGH","alert":"Classically means 'system of obligation/debt/judgment' — not 'religion' in the modern secular sense. Flattens a legal-moral framework into a cultural category.","better":"way of life / system of accountability"},
    "ن ف س": {"term":"نَفْس","roman":"nafs","classical":"Self, person, breath of life, individuality","common":"soul","drift":"MODERATE","alert":"The whole self/person — not a disembodied soul (Greek psyche). 'Soul' imports Neoplatonic dualism absent from classical Arabic.","better":"self / person / inner being"},
    "ص ل و": {"term":"صَلَاة","roman":"ṣalāh","classical":"Bond, connection, following closely","common":"prayer","drift":"MODERATE","alert":"Derives from 'connection/bond'. 'Prayer' (Latin precari, to beg) implies supplication to a distant deity; ṣalāh implies direct maintained connection.","better":"prescribed connection / rite of communion"},
    "ج ه د": {"term":"جِهَاد","roman":"jihād","classical":"Striving, exerting utmost effort, struggle against difficulty","common":"holy war","drift":"HIGH","alert":"Classically means 'striving/effort' in any domain — spiritual, intellectual, physical. 'Holy war' is a post-colonial political retrojection with no classical Arabic basis.","better":"striving / exertion of effort / struggle"},
    "ت ق و": {"term":"تَقْوَى","roman":"taqwā","classical":"Shielding oneself, guarding against harm, protective awareness (root: وقى = shield)","common":"fear of God","drift":"HIGH","alert":"Derives from وِقَايَة (protection/shield). 'Fear' imports dread absent from the root. Classically: protective consciousness, guarding oneself through awareness.","better":"God-consciousness / protective awareness / guarding"},
    "ر ح م": {"term":"رَحْمَة","roman":"raḥma","classical":"Womb-tenderness, intimate maternal compassion — shares root with رَحِم (womb)","common":"mercy","drift":"LOW","alert":"Shares the root رَحِم (raḥim = womb). Connotation is maternal, unconditional tenderness — richer than generic English 'mercy'.","better":"compassion / womb-tenderness / boundless mercy"},
    "ع ق ل": {"term":"عَقْل","roman":"ʿaql","classical":"Tether, restraint — 'that which restrains one from passion' (Lisan al-Arab)","common":"reason / intellect","drift":"MODERATE","alert":"Derives from عَقَلَ (to tether a camel). The ethical dimension of restraint is lost in 'reason'.","better":"moral restraint / discernment / faculty of judgment"},
    "ص ب ر": {"term":"صَبْر","roman":"ṣabr","classical":"Active restraint of the self — حَبْسُ النَّفْسِ (Lisan al-Arab)","common":"patience","drift":"LOW","alert":"Classically means 'restraining the self' — active discipline, not passive waiting.","better":"steadfast endurance / disciplined restraint / forbearance"},
    "أ م م": {"term":"أُمَّة","roman":"umma","classical":"Community united by shared path/leadership","common":"nation","drift":"MODERATE","alert":"Classically a community united by shared path — not a political nation-state. 'Nation' imports 19th-century nationalism.","better":"community / fellowship / people of a shared path"},
    "ز ك و": {"term":"زَكَاة","roman":"zakāh","classical":"Purification, growth — النَّمَاءُ وَالزِّيَادَةُ (Lisan al-Arab)","common":"charity / alms","drift":"MODERATE","alert":"Not charity (voluntary gift) but a purification-tax. 'Charity' implies optional benevolence.","better":"purification tithe / obligatory purification"},
    "ك ف ر": {"term":"كَافِر","roman":"kāfir","classical":"Covering, concealing — one who covers over blessings/truth","common":"infidel / disbeliever","drift":"HIGH","alert":"'Infidel' (Latin infidelis) is a crusader-era polemical term importing Christian categories absent from Qurashi Arabic.","better":"one who covers/conceals / denier / ingrate"},
    "ع ب د": {"term":"عَبْد","roman":"ʿabd","classical":"Service, total submission — not servile slavery","common":"worship / slave","drift":"MODERATE","alert":"'Slave' imports chattel-slavery connotations absent classically. 'Worship' misses the submission-service dimension.","better":"servant / one in total submission / devotee"},
    "ف ت ن": {"term":"فِتْنَة","roman":"fitna","classical":"Trial by fire (smelting metaphor), tribulation, testing","common":"temptation / civil war","drift":"LOW","alert":"Derives from فَتَنَ (to smelt/test metal). Classical: trial/testing — political 'civil strife' is a narrowing.","better":"trial / tribulation / testing"},
    "ح ق ق": {"term":"حَقّ","roman":"ḥaqq","classical":"That which is established, real, objectively due — a right that cannot be denied","common":"truth","drift":"LOW","alert":"Carries the sense of an objective right or claim, closer to 'reality' or 'what is due' than abstract 'truth'.","better":"reality / right / established truth / what is due"},
    "خ ل ف": {"term":"خَلِيفَة","roman":"khalīfa","classical":"Succession, coming after, vicegerency","common":"caliph / successor","drift":"LOW","alert":"'Caliph' is a transliteration that has acquired political baggage; 'vicegerent' better captures the stewardship meaning.","better":"vicegerent / steward / successor-representative"},
}

DRIFT_COLOR = {"HIGH": "#ef4444", "MODERATE": "#f59e0b", "LOW": "#84cc16"}

def normalize_root(r):
    r = (r or '').strip().replace('\ufeff', '')
    r = r.replace('ٱ','ا').replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('هـ','ه')
    return r.strip()

# ── Helpers ───────────────────────────────────────────────────────────────────
def risk_color(r):
    return {'LOW':'#10b981','MODERATE':'#f59e0b','HIGH':'#ef4444','UNRATED':'#64748b'}.get(r,'#64748b')

def tier_color(t):
    if t.startswith('TIER_1'): return '#10b981'
    if t.startswith('TIER_2'): return '#6366f1'
    if t.startswith('TIER_3'): return '#f97316'
    return '#64748b'

def extract_verses(text):
    return re.findall(r'\b(\d{1,3}:\d{1,3}(?:-\d{1,3})?)\b', text)

KEYWORD_BOOSTS = {
    'embryo':['embryo','nutfa','alaqa'],'embryology':['embryo'],'embryological':['embryo'],
    'iron':['hadid','iron'],'nuclear':['nuclear','iron'],'space':['iron','hadid'],
    'outer space':['iron'],'meteor':['iron'],
    'ocean':['bahr','barzakh'],'sea':['bahr'],'barrier':['barzakh'],
    'halocline':['barzakh'],'seas':['barzakh'],
    'honey':['honey','shifa'],'healing':['honey','shifa'],'medicine':['honey'],
    'lightning':['lightning','barq'],'thunder':['thunder','ra3d'],
    'cloud':['sahab','cloud'],'rain':['rain'],
    'planet':['falak','orbital'],'orbit':['falak'],'moon':['lunar','qamar'],
    'sun':['solar','shams'],'universe':['cosmolog','expansion'],
    'big bang':['expansion','cosmolog'],'expanding':['expansion'],
    'dark energy':['expansion','cosmolog'],'pillar':['expansion'],
    'fingerprint':['fingerprint'],'pain':['pain'],
    'sleep':['sleep'],'dream':['dream'],
}

def score_module(mod, tokens, verses):
    score = 0
    nl, sl = mod['name'].lower(), mod['slug'].lower()
    src = mod.get('source','').lower()
    for v in verses:
        if v == mod.get('verse',''): score += 25
        elif v.split(':')[0] == (mod.get('verse','') or ':').split(':')[0]: score += 6
    for t in tokens:
        if t in nl: score += 8
        if t in sl: score += 6
        if t in src: score += 3
    return score

def run_compute(slug):
    try:
        mod = importlib.import_module(f'science.{slug}.{slug}')
        cls_name = ''.join(w.title() for w in slug.split('_'))
        cls = getattr(mod, cls_name, None)
        if not cls:
            for attr in dir(mod):
                obj = getattr(mod, attr)
                if isinstance(obj, type) and hasattr(obj, 'compute'):
                    cls = obj; break
        if cls:
            r = cls().compute({})
            # Trim large outputs
            if isinstance(r, dict):
                return {k: v for k, v in list(r.items())[:8] if not isinstance(v, (list, dict)) or len(str(v)) < 200}
    except Exception as e:
        return None
    return None

def get_verse_analysis(surah, ayah):
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('SELECT text_arabic, text_english FROM verses WHERE surah=? AND ayah=?', (surah, ayah))
        row = cur.fetchone()
        if not row:
            conn.close(); return None
        cur.execute('''SELECT word_position, word_ar, root_ar, classical_meaning, ijaz_risk
                       FROM verse_qurashi_analysis WHERE surah=? AND ayah=? ORDER BY word_position''',
                    (surah, ayah))
        words = []
        for w in cur.fetchall():
            # Enrich from qurashi_lexicon — pass word_ar for word-form lookup
            lex = enrich_from_lexicon(w[2], w[1])
            word = {
                'pos': w[0], 'word': w[1], 'root': w[2],
                'meaning': (lex['meaning'] if lex else None) or w[3],
                'risk': w[4],
                'lisan': lex['lisan'] if lex else None,
                'technical': lex['technical'] if lex else None,
                'translit': lex['translit'] if lex else None,
                'frequency': lex['frequency'] if lex else None,
            }
            words.append(word)
        conn.close()
        # Enrich with drift flags
        for w in words:
            norm = normalize_root(w.get('root',''))
            if norm in DRIFT:
                w['drift'] = DRIFT[norm]
        return {'arabic': row[0], 'english': row[1], 'words': words}
    except Exception as e:
        return None

# ── API ───────────────────────────────────────────────────────────────────────

@app.route('/api/stats')
def api_stats():
    risk = dict(Counter(m['risk'] for m in ALL_MODULES))
    tier = dict(Counter(m['tier'] for m in ALL_MODULES))
    return jsonify({'total': len(ALL_MODULES), 'risk': risk, 'tier': tier})

@app.route('/api/modules')
def api_modules():
    risk_f  = request.args.get('risk','')
    topic_f = request.args.get('topic','')
    q       = request.args.get('q','').lower()
    page    = int(request.args.get('page',1))
    per     = int(request.args.get('per',48))

    items = ALL_MODULES
    if risk_f:  items = [m for m in items if m['risk'] == risk_f]
    if topic_f: items = [m for m in items if m.get('topic','') == topic_f]
    if q:
        items = [m for m in items if
                 q in m['name'].lower() or q in m['slug'] or
                 q in m.get('source','').lower() or q in m.get('verse','')]
    items = sorted(items, key=lambda m: (RISK_ORDER.get(m['risk'],9), m['name']))
    total = len(items)
    items = items[(page-1)*per : page*per]
    return jsonify({'total': total, 'items': items})

@app.route('/api/factcheck', methods=['POST'])
def api_factcheck():
    body = request.get_json(force=True, silent=True) or {}
    claim = body.get('claim','').strip()
    if not claim:
        return jsonify({'error':'No claim provided'}), 400

    tl = claim.lower()
    verses = extract_verses(claim)
    stopwords = {'the','that','this','with','from','about','quran','islam','muslim','says',
                 'said','have','been','were','will','years','ago','verse','chapter','surah',
                 'modern','science','scientists','confirms','proves','proven','predicts'}
    tokens = [w for w in re.findall(r'[a-z]{3,}', tl) if w not in stopwords]
    boost = []
    for kw, bst in KEYWORD_BOOSTS.items():
        if kw in tl: boost.extend(bst)
    tokens = tokens + boost

    scored = [(score_module(m, tokens, verses), m) for m in ALL_MODULES]
    scored = sorted(scored, key=lambda x: -x[0])
    top = [(s, m) for s, m in scored if s > 0][:6]

    if not top:
        return jsonify({'found': False, 'claim': claim,
                        'message': 'No matching modules found in the 828-module corpus.'})

    results = []
    for score, m in top:
        comp = run_compute(m['slug']) if score >= 12 else None
        results.append({
            'score': score, 'slug': m['slug'], 'name': m['name'],
            'model_id': m['model_id'], 'tier': m['tier'], 'tier_label': m['tier_label'],
            'tier_color': tier_color(m['tier']), 'risk': m['risk'],
            'risk_color': risk_color(m['risk']), 'risk_note': m['risk_note'],
            'verse': m['verse'], 'source': m['source'], 'topic': m['topic'],
            'framework': m['framework'], 'computation': comp,
            'citations': build_citations(m),
            'surah_label': get_surah_label(m.get('verse','')),
        })

    top3 = [r['risk'] for r in results[:3]]
    if 'HIGH' in top3:
        verdict, vcolor = 'METAPHORICAL-PROJECTION', '#ef4444'
        vmsg = 'This claim reads a modern scientific concept back into the Quranic text. Classical mufassirūn did not interpret this verse in a way that supports the claim — the correspondence is a post-hoc projection, not a direct linguistic match.'
    elif 'MODERATE' in top3:
        verdict, vcolor = 'INTERPRETIVE-ALIGNMENT', '#f59e0b'
        vmsg = 'The underlying observation is real, but the claimed Quranic correspondence requires interpretive steps that go beyond what classical tafsīr explicitly establishes. Plausible within careful scholarship; overstated in popular discourse.'
    elif all(r=='LOW' for r in top3):
        verdict, vcolor = 'DIRECT-CORRESPONDENCE', '#10b981'
        vmsg = 'The Arabic term, its classical root meaning as established in Lisān al-ʿArab, and the scholarly tradition converge with this claim. No retrofitting of modern terminology is required.'
    else:
        verdict, vcolor = 'MIXED', '#6366f1'
        vmsg = 'The evidence is mixed — some modules show direct correspondence while others require interpretive alignment or flag metaphorical projection.'

    # Auto-load verse analysis if a verse was detected
    verse_analysis = None
    if verses:
        parts = verses[0].split(':')
        if len(parts) == 2:
            try:
                verse_analysis = get_verse_analysis(int(parts[0]), int(parts[1]))
            except: pass

    return jsonify({
        'found': True, 'claim': claim, 'verses': verses,
        'verdict': verdict, 'verdict_color': vcolor, 'verdict_msg': vmsg,
        'matches': results, 'verse_analysis': verse_analysis,
    })

@app.route('/api/flag', methods=['POST'])
def api_flag():
    body = request.get_json(force=True, silent=True) or {}
    entry = {
        'ts': datetime.datetime.utcnow().isoformat() + 'Z',
        'module': (body.get('module') or '')[:200],
        'verdict': (body.get('verdict') or '')[:100],
        'reason': (body.get('reason') or '')[:600],
        'claim': (body.get('claim') or '')[:400],
    }
    try:
        flags = []
        if os.path.exists(FLAGS_FILE):
            with open(FLAGS_FILE) as f:
                flags = json.load(f)
        flags.append(entry)
        with open(FLAGS_FILE, 'w') as f:
            json.dump(flags, f, indent=2, ensure_ascii=False)
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 500
    return jsonify({'ok': True, 'total_flags': len(flags)})

@app.route('/api/surahs')
def api_surahs():
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute('''SELECT surah_id, name_arabic, name_english, verse_count, surah_type
                       FROM surahs ORDER BY surah_id''')
        rows = cur.fetchall()
        conn.close()
        return jsonify([{
            'num': r[0], 'arabic': r[1], 'english': r[2],
            'verses': r[3], 'type': r[4]
        } for r in rows])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/verse')
def api_verse():
    try:
        s = int(request.args.get('s',0))
        a = int(request.args.get('a',0))
    except: return jsonify({'error':'Invalid'}), 400
    data = get_verse_analysis(s, a)
    if not data: return jsonify({'error': f'Verse {s}:{a} not found'}), 404
    return jsonify(data)

# ── UI ────────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template_string(HTML)

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>QuranFrontier</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&family=Amiri:ital,wght@0,400;0,700;1,400;1,700&display=swap" rel="stylesheet">
<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  /* ── Manuscript ivory palette ── */
  --bg:      #f7f4ef;
  --s1:      #ffffff;
  --s2:      #f0ece4;
  --s3:      #e4ddd0;
  --border:  #ddd6c8;
  --border2: #c8bfae;

  /* ── Text ── */
  --text:    #1c1917;
  --text2:   #78716c;
  --text3:   #a8a29e;

  /* ── Teal — Ottoman tile ── */
  --teal:    #0f766e;
  --teal2:   #134e4a;
  --teal3:   #0d9488;
  --tealf:   #f0fdfa;
  --tealb:   rgba(15,118,110,0.08);

  /* ── Gold — zar-i afruz (manuscript gold leaf) ── */
  --gold:    #D4AF37;
  --gold2:   #b8960c;
  --gold3:   #c9a12a;
  --goldf:   #fef9e7;
  --goldb:   rgba(212,175,55,0.12);

  /* ── Semantic ── */
  --green:   #166534;
  --amber:   #92400e;
  --red:     #991b1b;
  --greenf:  #f0fdf4;
  --amberf:  #fffbeb;
  --redf:    #fff1f2;

  --radius:  6px;
}


html { font-size: 16px; scroll-behavior: smooth; }
body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Figtree', 'Helvetica Neue', Helvetica, Arial, sans-serif;
  min-height: 100vh;
  line-height: 1.7;
}

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 2px; }

.app { min-height: 100vh; }

/* ══ MANUSCRIPT HEADER BAND ══ */
.app::before {
  content: '';
  display: block;
  height: 3px;
  background: linear-gradient(90deg,
    var(--teal2) 0%,
    var(--gold) 30%,
    var(--teal) 50%,
    var(--gold) 70%,
    var(--teal2) 100%
  );
}

/* ══ NAV ══ */
nav {
  position: sticky; top: 0; z-index: 50;
  background: rgba(247,244,239,0.96);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--border);
  padding: 0 3rem;
  display: flex; align-items: center; gap: 0;
  height: 58px;
}
.nav-brand {
  display: flex; align-items: center; gap: 0.7rem;
  text-decoration: none; margin-right: auto;
}
.nav-brand .logo {
  width: 32px; height: 32px;
  display: flex; align-items: center; justify-content: center;
  font-family: 'Amiri', serif; font-size: 1.65rem; font-weight: 400;
  color: var(--teal2); line-height: 1;
}
.nav-brand h1 {
  font-family: 'Amiri', serif;
  font-size: 1.15rem; font-weight: 700; color: var(--text);
  letter-spacing: 0.01em;
}
.nav-brand span { color: var(--teal); }


.nav-tabs { display: flex; gap: 0; height: 100%; }
.nav-tab {
  padding: 0 1.25rem; height: 100%;
  display: flex; align-items: center;
  font-size: 0.82rem; font-weight: 500; font-family: 'Figtree', sans-serif;
  color: var(--text2); cursor: pointer; border: none; background: none;
  border-bottom: 2px solid transparent; transition: all 0.15s;
  letter-spacing: 0.01em; margin-bottom: -1px;
}
.nav-tab:hover { color: var(--text); }
.nav-tab.active { color: var(--teal); border-bottom-color: var(--teal); }

/* ══ PANELS ══ */
.panel { display: none; }
.panel.active { display: block; animation: fadeUp 0.2s ease; }
@keyframes fadeUp { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:none; } }
@keyframes slideUp { from { opacity:0; transform:translateY(10px); } to { opacity:1; transform:none; } }
@keyframes spin { to { transform: rotate(360deg); } }

/* ══ PAGE SHELLS ══ */
.page { max-width: 760px; margin: 0 auto; padding: 5rem 2rem 6rem; }
.page-wide { max-width: 1080px; margin: 0 auto; padding: 0 3rem 5rem; }

/* ══ ORNAMENTAL DIVIDER ══ */
.ornament {
  display: flex; align-items: center; gap: 1rem;
  margin: 1.75rem 0; color: var(--text3);
}
.ornament::before, .ornament::after {
  content: ''; flex: 1; height: 1px; background: var(--border);
}

/* ══ BISMILLAH HEADER ══ */
.bismillah-opener {
  text-align: center;
  margin-bottom: 3rem;
  padding-bottom: 2rem;
  border-bottom: 1px solid var(--border);
}
.bismillah-ar {
  font-family: 'Amiri', serif;
  font-size: 2.2rem;
  color: var(--gold);
  direction: rtl;
  line-height: 2;
  letter-spacing: 0.02em;
  display: block;
  margin-bottom: 0.2rem;
}
.bismillah-roman {
  font-size: 0.65rem; color: var(--text3);
  letter-spacing: 0.14em; text-transform: uppercase;
}
/* ornamental rule between bismillah and hero */
.ornament-gold {
  display: flex; align-items: center; gap: 0.75rem;
  color: var(--gold); font-size: 0.9rem;
  margin: 1.5rem 0;
}
.ornament-gold::before, .ornament-gold::after {
  content: ''; flex: 1; height: 1px;
  background: linear-gradient(90deg, transparent, var(--goldb), transparent);
}

/* ══ CONFIDENCE TIERS ══ */
.conf-badge {
  font-size: 0.55rem; font-weight: 700; padding: 0.12rem 0.45rem;
  border-radius: 3px; letter-spacing: 0.06em; border: 1px solid;
  white-space: nowrap; flex-shrink: 0;
}
.conf-qati  { background: var(--greenf); border-color: rgba(22,101,52,0.3); color: var(--green); }
.conf-zanni { background: var(--amberf); border-color: rgba(146,64,14,0.3); color: var(--amber); }
.conf-ij    { background: var(--redf);   border-color: rgba(153,27,27,0.3); color: var(--red); }

/* ══ SHARE / COPY VERDICT ══ */
.verdict-actions {
  display: flex; align-items: center; gap: 0.5rem;
  margin-top: 1.1rem; padding-top: 0.85rem;
  border-top: 1px solid var(--border);
}
.share-btn {
  font-size: 0.72rem; font-weight: 600;
  padding: 0.4rem 0.9rem; border-radius: 4px;
  border: 1px solid var(--border); background: var(--s1);
  color: var(--text2); cursor: pointer; transition: all 0.15s;
  display: flex; align-items: center; gap: 0.4rem;
}
.share-btn:hover { border-color: var(--teal); color: var(--teal); background: var(--tealb); }
.share-btn.copied { border-color: var(--green); color: var(--green); background: var(--greenf); }

/* ══ CHECK PANEL ══ */
.check-kicker {
  font-size: 0.68rem; font-weight: 600; text-transform: uppercase;
  letter-spacing: 0.18em; color: var(--teal); margin-bottom: 1.25rem;
}
.check-heading {
  font-family: 'Amiri', serif;
  font-size: 2.75rem; font-weight: 700;
  color: var(--text); line-height: 1.2; margin-bottom: 1rem;
  letter-spacing: -0.01em;
}
/* Gold accent on the first word of the heading */
.check-heading .gold-word { color: var(--gold); }
.check-sub {
  color: var(--text2); font-size: 0.95rem; line-height: 1.75;
  max-width: 520px; margin-bottom: 2.75rem;
}

/* ── Search ── */
.search-box {
  background: var(--s1); border: 1px solid var(--border2);
  border-radius: var(--radius); overflow: hidden;
  transition: border-color 0.2s, box-shadow 0.2s;
  margin-bottom: 1rem;
}
.search-box:focus-within {
  border-color: var(--teal3);
  box-shadow: 0 0 0 3px var(--tealb);
}
textarea#claim {
  width: 100%; min-height: 120px; resize: vertical;
  background: transparent; border: none; outline: none;
  color: var(--text); font-family: 'Figtree', sans-serif;
  font-size: 0.95rem; padding: 1.25rem 1.4rem;
  line-height: 1.75; display: block;
}
textarea#claim::placeholder { color: var(--text3); }
.search-footer {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.7rem 1.2rem; border-top: 1px solid var(--border);
  background: var(--s2);
}
.search-hint { font-size: 0.68rem; color: var(--text3); letter-spacing: 0.02em; }
.check-btn {
  background: var(--teal); color: #fff; border: none;
  padding: 0.5rem 1.5rem; border-radius: 4px;
  font-family: 'Figtree', sans-serif;
  font-size: 0.82rem; font-weight: 600; cursor: pointer;
  transition: background 0.15s; display: flex; align-items: center; gap: 0.4rem;
}
.check-btn:hover { background: var(--teal2); }
.check-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.check-btn .spinner {
  width: 12px; height: 12px; border: 2px solid rgba(255,255,255,0.35);
  border-top-color: #fff; border-radius: 50%;
  animation: spin 0.65s linear infinite; display: none;
}
.check-btn.loading .spinner { display: block; }
.check-btn.loading .btn-text { display: none; }

/* ── Methodology strip ── */
.method-strip {
  background: var(--s2); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 0.7rem 1rem;
  margin-bottom: 1.25rem;
  display: flex; flex-direction: column; gap: 0.3rem;
}
.method-label {
  font-size: 0.58rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.14em; color: var(--text3);
}
.method-sources {
  display: flex; flex-wrap: wrap; gap: 0.3rem 0; align-items: center;
  font-size: 0.72rem; color: var(--text2); line-height: 1.6;
}
.method-sources span { display: inline; }
.method-date { color: var(--text3); font-size: 0.62rem; font-style: italic; margin-left: 0.2rem; }
.method-sep { color: var(--border2); margin: 0 0.4rem; }

/* ── Examples ── */
.examples { display: flex; flex-wrap: wrap; gap: 0.4rem 0.85rem; align-items: baseline; margin-top: 0.5rem; }
.examples-label { font-size: 0.7rem; color: var(--text3); letter-spacing: 0.04em; flex-basis: 100%; }
.eg {
  font-size: 0.78rem; font-style: italic;
  color: var(--teal); cursor: pointer; transition: color 0.15s;
  text-decoration: underline; text-decoration-style: dotted; text-underline-offset: 3px;
  text-decoration-color: var(--teal3);
}
.eg:hover { color: var(--teal2); }

/* ── Stats row ── */
.stats-bar {
  margin-top: 3rem; padding-top: 2rem;
  border-top: 1px solid var(--border);
  font-size: 0.78rem; color: var(--text3); line-height: 2;
}
.stat-item { display: inline; }
.stat-num { font-weight: 600; color: var(--text2); }
.stat-label { display: inline; }

/* ── Results ── */
#check-results { margin-top: 2.5rem; }

/* Verdict — plain scholarly ruling, no dashboard chrome */
.verdict {
  padding: 1.75rem 0 1.75rem 1.5rem;
  border-left: 3px solid;
  border-top: none; border-right: none; border-bottom: none;
  margin-bottom: 2.5rem; animation: slideUp 0.3s ease;
  background: none;
}
.verdict-label {
  font-size: 0.6rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.18em; margin-bottom: 0.6rem; color: var(--text3);
}
.verdict-title {
  font-family: 'Amiri', serif; font-size: 1.45rem; font-weight: 700;
  margin-bottom: 0.75rem; line-height: 1.25; color: var(--text);
}
.verdict-msg {
  font-size: 0.9rem; color: var(--text2); line-height: 1.8; max-width: 580px;
}
.verdict-verses {
  font-size: 0.68rem; margin-top: 0.6rem; color: var(--text3); font-family: monospace;
}

/* Match label */
.match-label {
  font-size: 0.64rem; font-weight: 600; text-transform: uppercase;
  letter-spacing: 0.14em; color: var(--text3); margin-bottom: 0.75rem;
  display: flex; align-items: center; gap: 0.75rem;
}
.match-label::before { content: '۞'; font-family: 'Amiri', serif; color: var(--gold); font-size: 0.9rem; font-weight: normal; }
.match-label::after { content: ''; flex: 1; height: 1px; background: var(--border); }

/* Result cards — clean list, no colored bars or badge stacks */
.result-card {
  border-bottom: 1px solid var(--border);
  overflow: hidden; transition: background 0.1s;
}
.result-card:first-of-type { border-top: 1px solid var(--border); }
.result-card:hover { background: var(--s1); }
.rc-summary {
  display: flex; align-items: center;
  padding: 1rem 0; cursor: pointer; user-select: none;
}
.rc-bar { display: none; }
.rc-inner { display: flex; align-items: center; gap: 0.85rem; flex: 1; }
.rc-text { flex: 1; min-width: 0; }
.rc-name {
  font-size: 0.88rem; font-weight: 600; color: var(--text); line-height: 1.4;
}
.rc-sub { font-size: 0.7rem; color: var(--text3); margin-top: 0.1rem; }
.rc-verse-pill {
  font-size: 0.62rem; padding: 0.12rem 0.5rem; border-radius: 2px;
  color: var(--text3); font-family: monospace; white-space: nowrap;
  flex-shrink: 0; border: 1px solid var(--border);
  background: none;
}
.rc-risk-label { font-size: 0.72rem; font-weight: 500; white-space: nowrap; flex-shrink: 0; }
.rc-chevron { font-size: 0.55rem; color: var(--text3); width: 18px; text-align: center; flex-shrink: 0; transition: transform 0.2s; }
.result-card.open .rc-chevron { transform: rotate(180deg); }

.rc-detail {
  display: none; padding: 0 0 1.25rem 0.85rem;
  font-size: 0.8rem; color: var(--text2); line-height: 1.7;
}
.result-card.open .rc-detail { display: block; }
.rc-risk-note {
  font-size: 0.875rem; color: var(--text); padding: 0.75rem 1rem;
  background: var(--s1); border-radius: var(--radius); margin-bottom: 0.85rem;
  border-left: 2px solid; line-height: 1.65;
}
.detail-row { margin-bottom: 0.3rem; font-size: 0.78rem; }
.detail-row strong {
  color: var(--text3); font-weight: 600; font-size: 0.65rem;
  text-transform: uppercase; letter-spacing: 0.07em; margin-right: 0.4rem;
}
.detail-meta { font-size: 0.64rem; color: var(--text3); margin-top: 0.7rem; font-family: monospace; }

/* Computation */
.computation {
  background: var(--s2); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 0.85rem 1rem; margin-top: 0.85rem;
  font-family: 'JetBrains Mono','Fira Code',monospace; font-size: 0.68rem;
  color: var(--teal2); overflow-x: auto; line-height: 1.8;
}
.computation-label {
  font-size: 0.6rem; color: var(--teal); font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.4rem;
  font-family: 'Figtree', sans-serif;
}

/* ── Verse analysis ── */
.verse-analysis {
  background: var(--s1); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 2rem 2rem; margin-top: 2.5rem;
}
.va-label {
  font-size: 0.62rem; font-weight: 600; color: var(--teal); text-transform: uppercase;
  letter-spacing: 0.14em; margin-bottom: 1.5rem; display: flex; align-items: center; gap: 0.75rem;
}
.va-label::before { content: '۞'; color: var(--gold); font-size: 0.95rem; font-family: 'Amiri', serif; }
.va-label::after { content: ''; flex: 1; height: 1px; background: linear-gradient(90deg, var(--goldb), var(--border)); }

.arabic-text {
  font-family: 'Amiri', serif;
  font-size: 2.4rem; direction: rtl; text-align: center; line-height: 2.8;
  color: var(--text); margin-bottom: 1.5rem;
  padding: 1.5rem 1rem;
  /* Double-rule border — Ottoman manuscript convention for framing Quranic text */
  border-top: 3px double var(--teal2);
  border-bottom: 3px double var(--teal2);
  background: none;
}
.english-text {
  font-size: 0.9rem; color: var(--text2); font-style: italic;
  margin-bottom: 1.75rem; line-height: 1.8;
  padding: 0.85rem 1.1rem; border-left: 2px solid var(--teal);
  background: var(--tealf); border-radius: 0 4px 4px 0;
}

/* ══ WORD ANALYSIS TABLE ══ */
.words-grid { display: flex; flex-direction: column; gap: 0; margin-bottom: 1rem; }
.word-chip {
  border-bottom: 1px solid var(--border);
  padding: 0.9rem 0; cursor: pointer; transition: background 0.1s;
  display: grid; grid-template-columns: 3rem 6rem 1fr auto; gap: 0.75rem; align-items: start;
}
.word-chip:first-child { border-top: 1px solid var(--border); }
.word-chip:hover { background: var(--s1); margin: 0 -0.5rem; padding-left: 0.5rem; padding-right: 0.5rem; }
.word-chip.has-drift { background: rgba(239,68,68,0.03); }
.word-chip.drift-MODERATE { background: rgba(245,158,11,0.03); }
.word-chip.drift-LOW { background: rgba(22,101,52,0.03); }
.word-chip.wc-expanded { background: var(--s1); }
.word-num { font-family: 'Amiri', serif; font-size: 0.78rem; color: var(--text3); padding-top: 0.15rem; }
.word-ar { font-family: 'Amiri', serif; font-size: 1.3rem; direction: rtl; color: var(--text); line-height: 1.4; }
.word-body { min-width: 0; }
.word-meaning { font-size: 0.82rem; color: var(--text); line-height: 1.5; }
.word-root { font-size: 0.65rem; color: var(--text3); font-family: monospace; margin-top: 0.15rem; }
.word-translit { font-size: 0.65rem; color: var(--text3); font-style: italic; margin-left: 0.35rem; }
.word-drift-flag { font-size: 0.58rem; font-weight: 700; margin-top: 0.25rem; text-transform: uppercase; letter-spacing: 0.06em; }
.word-right { display: flex; flex-direction: column; align-items: flex-end; gap: 0.2rem; }
.word-freq { font-size: 0.58rem; color: var(--text3); white-space: nowrap; }

/* Expanded word detail */
.word-expanded-body {
  grid-column: 1 / -1; padding: 0.75rem 0 0.5rem 9rem;
  display: none;
}
.word-chip.wc-expanded .word-expanded-body { display: block; }
.lisan-quote {
  font-family: 'Amiri', serif; font-size: 1.05rem; direction: rtl;
  color: var(--teal2); line-height: 2; margin-bottom: 0.6rem;
  padding: 0.6rem 0.85rem; border-right: 3px solid var(--gold);
  background: var(--goldb); border-radius: 0 var(--radius) var(--radius) 0;
}
.lisan-source { font-size: 0.62rem; color: var(--text3); font-style: italic; margin-bottom: 0.6rem; }
.technical-note { font-size: 0.78rem; color: var(--text2); line-height: 1.65; }

.drift-summary { font-size: 0.8rem; color: var(--text2); margin-bottom: 1.25rem; }
.drift-cards { display: grid; gap: 0.65rem; }
.drift-card { border: 1px solid; border-radius: var(--radius); padding: 1.1rem 1.25rem; }
.dc-header { display: flex; align-items: center; gap: 0.85rem; margin-bottom: 0.6rem; }
.dc-term { font-family: 'Amiri', serif; font-size: 1.35rem; direction: rtl; color: var(--text); }
.dc-roman { font-size: 0.8rem; color: var(--text2); font-style: italic; }
.dc-drift-badge { font-size: 0.6rem; font-weight: 700; padding: 0.15rem 0.55rem; border-radius: 3px; border: 1px solid; letter-spacing: 0.06em; margin-left: auto; }
.dc-row { display: grid; grid-template-columns: 120px 1fr; gap: 0.25rem; font-size: 0.8rem; margin-bottom: 0.25rem; }
.dc-row .lbl { color: var(--text3); font-size: 0.7rem; }
.dc-row .val { color: var(--text2); }
.dc-row .val.better { color: var(--green); }
.dc-alert { font-size: 0.8rem; color: var(--text2); line-height: 1.65; margin-top: 0.65rem; padding-top: 0.65rem; border-top: 1px solid var(--border); }

/* ══ BROWSE PANEL ══ */
.browse-intro {
  display: flex; align-items: flex-start; justify-content: space-between;
  gap: 2rem; flex-wrap: wrap; padding: 3.5rem 0 2rem;
}
.browse-intro h2 {
  font-family: 'Amiri', serif; font-size: 1.75rem; font-weight: 700;
  color: var(--text); margin-bottom: 0.4rem; letter-spacing: -0.01em;
}
.browse-intro p { color: var(--text2); font-size: 0.875rem; line-height: 1.7; }
.risk-legend { display: flex; flex-direction: column; gap: 0.55rem; flex-shrink: 0; }
.rl-item { display: flex; align-items: flex-start; gap: 0.6rem; font-size: 0.75rem; color: var(--text2); line-height: 1.5; }
.rl-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; margin-top: 4px; }

.browse-topbar {
  display: flex; align-items: center; gap: 0.85rem; flex-wrap: wrap;
  padding: 0.75rem 0 1.25rem;
  border-bottom: 1px solid var(--border); margin-bottom: 0;
}
.search-wrap { position: relative; flex: 1; min-width: 240px; }
.search-wrap .si {
  position: absolute; left: 0.8rem; top: 50%; transform: translateY(-50%);
  color: var(--text3); font-size: 0.85rem; pointer-events: none;
}
.search-input {
  width: 100%; background: var(--s1); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 0.5rem 0.9rem 0.5rem 2.2rem; color: var(--text);
  font-family: 'Figtree', sans-serif; font-size: 0.82rem; outline: none;
  transition: border-color 0.15s;
}
.search-input:focus { border-color: var(--teal3); box-shadow: 0 0 0 3px var(--tealb); }

.filter-pills { display: flex; gap: 0.35rem; flex-wrap: wrap; }
.fpill {
  padding: 0.3rem 0.85rem; border-radius: 3px; font-size: 0.72rem; font-weight: 500;
  cursor: pointer; border: 1px solid var(--border); color: var(--text2);
  transition: all 0.15s; white-space: nowrap; background: var(--s1);
}
.fpill:hover { color: var(--text); border-color: var(--border2); }
.fpill.f-low    { color: var(--green); }
.fpill.f-mod    { color: var(--amber); }
.fpill.f-high   { color: var(--red); }
.fpill.f-all.active  { background: var(--tealb); border-color: rgba(15,118,110,0.3); color: var(--teal); }
.fpill.f-low.active  { background: var(--greenf); border-color: rgba(22,101,52,0.3); }
.fpill.f-mod.active  { background: var(--amberf); border-color: rgba(146,64,14,0.3); }
.fpill.f-high.active { background: var(--redf); border-color: rgba(153,27,27,0.3); }
.fpill-count { font-size: 0.6rem; opacity: 0.65; margin-left: 0.2rem; }
.browse-meta { font-size: 0.73rem; color: var(--text3); margin-left: auto; white-space: nowrap; }

/* Module list — fihrist style, text-led */
.module-list { display: flex; flex-direction: column; }
.module-row {
  display: flex; align-items: baseline; gap: 1rem;
  padding: 1.1rem 0;
  border-bottom: 1px solid var(--border);
  cursor: pointer; transition: background 0.1s;
}
.module-row:hover { background: var(--s1); margin: 0 -1.5rem; padding-left: 1.5rem; padding-right: 1.5rem; }
.mr-bar { display: none; }
.mr-num { font-family: 'Amiri', serif; font-size: 0.85rem; color: var(--text3); width: 2rem; text-align: right; flex-shrink: 0; }
.mr-body { flex: 1; min-width: 0; }
.mr-name {
  font-size: 0.9rem; font-weight: 600; color: var(--text);
  line-height: 1.35; margin-bottom: 0.15rem;
}
.mr-meta { font-size: 0.68rem; color: var(--text3); display: flex; gap: 0.75rem; }
.mr-verse { font-family: monospace; }
.mr-right { display: flex; flex-direction: column; align-items: flex-end; gap: 0.25rem; flex-shrink: 0; }
.mr-right .conf-badge { font-size: 0.52rem; }
.mr-risk { font-size: 0.7rem; font-weight: 600; }
.mr-framework { font-size: 0.62rem; color: var(--text3); max-width: 140px; text-align: right; line-height: 1.35; }

.load-more {
  display: flex; align-items: center; justify-content: center; gap: 0.5rem;
  width: 100%; margin-top: 1.5rem; padding: 0.9rem;
  background: none; border: 1px solid var(--border); border-radius: var(--radius);
  color: var(--text2); font-size: 0.82rem; cursor: pointer; transition: all 0.15s;
  font-family: 'Figtree', sans-serif;
}
.load-more:hover { border-color: var(--teal); color: var(--teal); }

/* ══ TRANSLATE PANEL ══ */
/* ══ SURAH NAVIGATOR ══ */
.surah-nav {
  display: flex; align-items: flex-end; gap: 1rem; flex-wrap: wrap;
  margin-bottom: 1.5rem; padding: 1.25rem 1.25rem;
  background: var(--s1); border: 1px solid var(--border);
  border-radius: var(--radius);
}
.surah-select-wrap { display: flex; flex-direction: column; gap: 0.35rem; }
.surah-nav-label {
  font-size: 0.6rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.1em; color: var(--text3);
}
.surah-select {
  background: var(--bg); border: 1px solid var(--border2);
  border-radius: var(--radius); padding: 0.5rem 0.75rem;
  color: var(--text); font-family: 'Figtree', sans-serif;
  font-size: 0.85rem; outline: none; cursor: pointer;
  transition: border-color 0.15s; min-width: 260px;
}
.surah-select:focus { border-color: var(--teal3); }
#v-ayah-select { min-width: 100px; }
.surah-nav-btns { display: flex; gap: 0.4rem; align-items: center; }
.snav-btn {
  background: var(--s2); border: 1px solid var(--border);
  color: var(--text2); width: 34px; height: 34px;
  border-radius: var(--radius); cursor: pointer; font-size: 0.9rem;
  transition: all 0.15s; display: flex; align-items: center; justify-content: center;
}
.snav-btn:hover { border-color: var(--teal); color: var(--teal); }
.snav-btn:disabled { opacity: 0.3; cursor: not-allowed; }

.translate-verse-hero {
  font-family: 'Amiri', serif;
  font-size: 2.6rem; direction: rtl; text-align: center;
  line-height: 2.8; color: var(--text); margin-bottom: 1.5rem;
  padding: 1.5rem 1rem;
  border-top: 3px double var(--teal2);
  border-bottom: 3px double var(--teal2);
  background: none;
}
.translate-english {
  font-size: 0.9rem; color: var(--text2); font-style: italic;
  line-height: 1.8; margin-bottom: 2rem;
  padding: 0.9rem 1.2rem; background: var(--tealf);
  border-left: 2px solid var(--teal); border-radius: 0 var(--radius) var(--radius) 0;
}

.verse-input {
  background: var(--s1); border: 1px solid var(--border2); border-radius: var(--radius);
  padding: 0.6rem 0.9rem; color: var(--text); font-size: 0.9rem; outline: none;
  width: 110px; transition: border-color 0.15s; text-align: center;
  font-family: 'Figtree', sans-serif;
}
.verse-input:focus { border-color: var(--teal3); box-shadow: 0 0 0 3px var(--tealb); }
.verse-btn {
  background: var(--teal); color: #fff; border: none; border-radius: var(--radius);
  padding: 0.6rem 1.35rem; font-size: 0.82rem; font-weight: 600;
  cursor: pointer; transition: background 0.15s; font-family: 'Figtree', sans-serif;
}
.verse-btn:hover { background: var(--teal2); }
.verse-examples { display: flex; gap: 0.4rem; flex-wrap: wrap; align-items: center; }
.ve {
  font-size: 0.78rem; font-style: italic; font-family: 'Figtree', sans-serif;
  color: var(--teal); cursor: pointer; transition: color 0.15s;
  text-decoration: underline; text-decoration-style: dotted; text-underline-offset: 3px;
  text-decoration-color: var(--teal3);
}
.ve:hover { color: var(--teal2); }
.verse-examples { display: flex; flex-wrap: wrap; gap: 0.3rem 1rem; }

.drift-legend {
  background: var(--s1); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 1rem 1.2rem; margin: 1.5rem 0 2rem;
}
.dl-title {
  font-size: 0.62rem; font-weight: 600; text-transform: uppercase;
  letter-spacing: 0.12em; color: var(--text3); margin-bottom: 0.6rem;
}
.dl-items { display: flex; flex-direction: column; gap: 0.35rem; }
.dl-item { font-size: 0.8rem; color: var(--text2); line-height: 1.55; }

/* ══ WITNESS CHAIN ══ */
.witness-chain {
  margin-top: 1.5rem; padding: 1rem 1.1rem;
  background: var(--s2); border: 1px solid var(--border);
  border-radius: var(--radius);
}
.wc-label {
  font-size: 0.58rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.14em; color: var(--gold); margin-bottom: 0.85rem;
  font-family: 'Figtree', sans-serif;
}
.wc-node {
  display: flex; align-items: flex-start; gap: 0.65rem;
  font-size: 0.78rem; color: var(--text2); line-height: 1.55;
  position: relative;
}
.wc-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--teal3); flex-shrink: 0; margin-top: 4px;
}
.wc-dot.wc-gold { background: var(--gold); }
.wc-text strong { color: var(--text); font-weight: 600; }
.wc-connector {
  width: 1px; height: 14px;
  background: var(--border2); margin-left: 3.5px; margin: 3px 0 3px 3.5px;
}
.wc-modern .wc-dot { background: var(--text3); }
.wc-classical .wc-dot { background: var(--teal); }

/* ══ SHARED ══ */
.section-title {
  font-size: 0.62rem; font-weight: 600; text-transform: uppercase;
  letter-spacing: 0.12em; color: var(--text3); margin-bottom: 0.85rem;
}
.no-result { text-align: center; padding: 4rem 1rem; }
.no-result h3 {
  font-family: 'Amiri', serif; font-size: 1.25rem; color: var(--text);
  margin-bottom: 0.6rem; font-weight: 700;
}
.no-result p { font-size: 0.85rem; color: var(--text3); line-height: 1.65; }

/* ══ DRAWER ══ */
.drawer-overlay {
  display: none; position: fixed; inset: 0; z-index: 200;
  background: rgba(28,25,23,0.4); backdrop-filter: blur(2px);
}
.drawer-overlay.open { display: block; }
.drawer {
  position: fixed; right: 0; top: 0; bottom: 0; width: 480px; max-width: 95vw;
  background: var(--bg); border-left: 1px solid var(--border);
  overflow-y: auto; z-index: 201; padding: 2rem;
  transform: translateX(100%); transition: transform 0.22s ease;
}
.drawer.open { transform: none; }
.drawer-close {
  position: absolute; top: 1.25rem; right: 1.25rem;
  background: var(--s2); border: 1px solid var(--border); color: var(--text2);
  width: 30px; height: 30px; border-radius: 4px; cursor: pointer;
  display: flex; align-items: center; justify-content: center; font-size: 0.8rem;
  transition: all 0.15s;
}
.drawer-close:hover { background: var(--s3); color: var(--text); }
.drawer h2 {
  font-family: 'Amiri', serif; font-size: 1.1rem; font-weight: 700;
  margin-bottom: 1.5rem; padding-right: 2.5rem; line-height: 1.5; color: var(--text);
}
.drawer-table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
.drawer-table td { padding: 0.6rem 0; border-bottom: 1px solid var(--border); vertical-align: top; }
.drawer-table td:first-child {
  color: var(--text3); width: 110px; font-size: 0.68rem;
  padding-right: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em;
}

/* ══ TOPIC BAR ══ */
.topic-bar {
  display: flex; align-items: flex-start; gap: 0.65rem;
  padding: 0.6rem 0 0.9rem; flex-wrap: wrap;
  border-top: 1px solid var(--border); margin-top: 0.5rem;
}
.topic-label {
  font-size: 0.6rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.12em; color: var(--text3); margin-top: 0.35rem;
  flex-shrink: 0;
}
.topic-pills { display: flex; gap: 0.35rem; flex-wrap: wrap; }
.tpill {
  font-size: 0.67rem; padding: 0.22rem 0.6rem;
  border: 1px solid var(--border); border-radius: 3px;
  color: var(--text2); cursor: pointer; transition: all 0.15s;
  background: var(--s1); font-family: 'Figtree', sans-serif;
  white-space: nowrap;
}
.tpill:hover { border-color: var(--teal); color: var(--teal); }
.tpill.active { background: var(--teal); color: #fff; border-color: var(--teal); font-weight: 600; }

/* ══ MUḤKAM / MUTASHĀBIH BADGE ══ */
.muhkam-badge {
  display: inline-block; font-size: 0.58rem; font-weight: 700;
  padding: 0.18rem 0.5rem; border-radius: 3px; margin-left: 0.4rem;
  letter-spacing: 0.04em; vertical-align: middle;
  font-family: 'Figtree', sans-serif;
}
.muhkam-badge.muh { background: rgba(16,185,129,0.1); color: #065f46; border: 1px solid rgba(16,185,129,0.3); }
.muhkam-badge.znn { background: rgba(245,158,11,0.1); color: #92400e; border: 1px solid rgba(245,158,11,0.3); }
.muhkam-badge.mts { background: rgba(239,68,68,0.1); color: #991b1b; border: 1px solid rgba(239,68,68,0.3); }

/* ══ THEOLOGICAL CAUTION ══ */
.theol-caution {
  margin-top: 1.25rem; padding: 0.9rem 1rem;
  background: rgba(239,68,68,0.05); border: 1px solid rgba(239,68,68,0.2);
  border-left: 3px solid #ef4444; border-radius: var(--radius);
}
.theol-title {
  font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.1em; color: #ef4444; margin-bottom: 0.5rem;
}
.theol-caution p {
  font-size: 0.76rem; color: var(--text2); line-height: 1.65;
}
.theol-caution em { color: var(--text); font-style: italic; }

/* ══ ISNĀD CHAIN (prose style, no dots) ══ */
.isnad-chain {
  font-size: 0.8rem; color: var(--text2); line-height: 1.9;
  padding: 0.1rem 0; flex-wrap: wrap; display: block;
}
.isnad-link { display: inline; }
.isnad-link em { font-style: italic; }
.isnad-link strong { color: var(--text); font-weight: 600; }
.isnad-died { font-size: 0.68rem; color: var(--text3); }
.isnad-arrow { color: var(--gold2); font-size: 0.75rem; margin: 0 0.1rem; }
.isnad-modern { color: var(--text3); font-style: italic; }
.isnad-primary { color: var(--teal2); font-weight: 600; }
.isnad-source-note {
  font-size: 0.72rem; color: var(--text3); margin-top: 0.75rem;
  padding-top: 0.65rem; border-top: 1px solid var(--border);
  line-height: 1.65; font-style: italic;
}

/* Cite button */
.cite-btn {
  font-size: 0.65rem; font-weight: 600; letter-spacing: 0.04em;
  padding: 0.28rem 0.7rem; border-radius: 3px;
  border: 1px solid var(--border); background: var(--s1);
  color: var(--text3); cursor: pointer; transition: all 0.15s;
  font-family: 'Figtree', sans-serif;
}
.cite-btn:hover { border-color: var(--gold); color: var(--gold2); }
.cite-btn.copied { border-color: var(--green); color: var(--green); background: var(--greenf); }

/* ══ FLAG MODAL ══ */
.flag-overlay {
  display: none; position: fixed; inset: 0; z-index: 400;
  background: rgba(28,25,23,0.55); backdrop-filter: blur(3px);
  align-items: center; justify-content: center;
}
.flag-overlay.open { display: flex; }
.flag-modal {
  background: var(--s1); border: 1px solid var(--border);
  border-radius: 8px; padding: 2rem; width: 440px; max-width: 92vw;
  box-shadow: 0 20px 60px rgba(0,0,0,0.18);
  animation: slideUp 0.2s ease;
}
.flag-modal h3 {
  font-family: 'Amiri', serif; font-size: 1.15rem; font-weight: 700;
  color: var(--text); margin-bottom: 0.3rem;
}
.flag-modal .flag-sub {
  font-size: 0.75rem; color: var(--text3); margin-bottom: 1.25rem; line-height: 1.5;
}
.flag-modal .flag-module-name {
  font-size: 0.78rem; font-weight: 600; color: var(--teal);
  background: var(--tealb); border: 1px solid rgba(15,118,110,0.18);
  border-radius: 4px; padding: 0.4rem 0.7rem; margin-bottom: 1rem;
}
.flag-textarea {
  width: 100%; min-height: 100px; resize: vertical;
  background: var(--bg); border: 1px solid var(--border2);
  border-radius: var(--radius); padding: 0.75rem 0.9rem;
  font-family: 'Figtree', sans-serif; font-size: 0.85rem;
  color: var(--text); outline: none; line-height: 1.65;
  transition: border-color 0.15s;
}
.flag-textarea:focus { border-color: var(--teal3); box-shadow: 0 0 0 3px var(--tealb); }
.flag-textarea::placeholder { color: var(--text3); }
.flag-actions {
  display: flex; justify-content: flex-end; gap: 0.6rem; margin-top: 1rem;
}
.flag-cancel {
  padding: 0.5rem 1rem; border-radius: 4px;
  border: 1px solid var(--border); background: var(--s1);
  font-size: 0.82rem; color: var(--text2); cursor: pointer;
  font-family: 'Figtree', sans-serif; transition: all 0.15s;
}
.flag-cancel:hover { border-color: var(--border2); color: var(--text); }
.flag-submit {
  padding: 0.5rem 1.2rem; border-radius: 4px;
  border: 1px solid rgba(239,68,68,0.4); background: rgba(239,68,68,0.06);
  font-size: 0.82rem; font-weight: 600; color: #dc2626; cursor: pointer;
  font-family: 'Figtree', sans-serif; transition: all 0.15s;
}
.flag-submit:hover { background: rgba(239,68,68,0.1); border-color: rgba(239,68,68,0.6); }
.flag-submit:disabled { opacity: 0.5; cursor: not-allowed; }
.flag-success {
  text-align: center; padding: 1rem 0;
  font-size: 0.85rem; color: var(--green); line-height: 1.65;
}
.flag-success strong { display: block; font-size: 1rem; margin-bottom: 0.3rem; }

/* ══ COLLAPSIBLE THEOLOGICAL CAUTION ══ */
details.theol-caution {
  margin-top: 1.25rem;
  background: rgba(239,68,68,0.05); border: 1px solid rgba(239,68,68,0.2);
  border-left: 3px solid #ef4444; border-radius: var(--radius);
}
details.theol-caution summary {
  padding: 0.75rem 1rem; cursor: pointer; list-style: none;
  display: flex; align-items: center; gap: 0.5rem;
  font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.1em; color: #ef4444;
}
details.theol-caution summary::-webkit-details-marker { display: none; }
details.theol-caution summary::after {
  content: '▾'; margin-left: auto; font-size: 0.65rem;
  transition: transform 0.2s;
}
details.theol-caution[open] summary::after { transform: rotate(180deg); }
details.theol-caution .theol-body {
  padding: 0 1rem 0.9rem; font-size: 0.76rem; color: var(--text2); line-height: 1.65;
}
details.theol-caution em { color: var(--text); font-style: italic; }

/* ══ SURAH LABEL ══ */
.surah-label {
  font-size: 0.66rem; color: var(--text3); font-style: italic; margin-top: 0.1rem;
  font-family: 'Amiri', serif;
}

@media (max-width: 640px) {
  .check-heading { font-size: 2rem; }
  nav { padding: 0 1.25rem; gap: 1.5rem; }
  .nav-tab { padding: 0 0.85rem; font-size: 0.76rem; }
  .page { padding: 3rem 1.25rem 5rem; }
  .page-wide { padding: 0 1.25rem 4rem; }
  .browse-intro { padding: 2rem 0 1.25rem; }
  .stats-bar { gap: 1.5rem; }
  .arabic-text { font-size: 1.65rem; }
}
</style>
</head>
<body>
<div class="app">

<!-- NAV -->
<nav>
  <div class="nav-brand">
    <div class="logo">ق</div>
    <h1>Quran<span>Frontier</span></h1>
  </div>
  <div class="nav-tabs">
    <button class="nav-tab active" onclick="showPanel('check')">Investigate</button>
    <button class="nav-tab" onclick="showPanel('browse')">Al-Fihrist</button>
    <button class="nav-tab" onclick="showPanel('translate')">Lexicon</button>
  </div>
</nav>

<!-- CHECK -->
<div class="panel active" id="panel-check">
  <div class="page">
    <div class="check-kicker">Quranic Concordance &amp; Hermeneutic Analysis</div>
    <h1 class="check-heading">Does the Quran<br>actually say that?</h1>
    <p class="check-sub">Many claims about "Quranic miracles" misread Arabic, misquote classical scholars, or extract verses from their exegetical context. This tool checks specific claims against the primary sources: Lisān al-ʿArab, Tafsīr Ibn Kathīr, Al-Qurṭubī, Al-Ṭabarī, and 77,893 word-level corpus annotations. The <em>Quran</em> is not on trial — specific assertions made about it are.</p>

    <div class="search-box">
      <textarea id="claim" placeholder='Paste a claim — e.g. "The Quran described embryo stages 1400 years before science" or "57:25 proves iron came from outer space"'></textarea>
      <div class="search-footer">
        <span class="search-hint">828 modules · Classical Arabic · Live computation</span>
        <button class="check-btn" id="check-btn" onclick="runCheck()">
          <div class="spinner"></div>
          <span class="btn-text">Check claim →</span>
        </button>
      </div>
    </div>

    <div class="method-strip">
      <div class="method-label">Graded against</div>
      <div class="method-sources">
        <span>Lisān al-ʿArab <span class="method-date">Ibn Manẓūr, d. 711 AH</span></span>
        <span class="method-sep">·</span>
        <span>Tafsīr al-Ṭabarī <span class="method-date">d. 310 AH</span></span>
        <span class="method-sep">·</span>
        <span>Tafsīr Ibn Kathīr <span class="method-date">d. 774 AH</span></span>
        <span class="method-sep">·</span>
        <span>Al-Qurṭubī <span class="method-date">d. 671 AH</span></span>
        <span class="method-sep">·</span>
        <span>77,893 corpus annotations</span>
      </div>
    </div>

    <div class="examples">
      <span class="examples-label">Common claims:</span>
      <span class="eg" onclick="setEg(0)">"Embryo stages, 23:12–14"</span>
      <span class="eg" onclick="setEg(1)">"Iron from outer space, 57:25"</span>
      <span class="eg" onclick="setEg(2)">"Two seas barrier, 55:19"</span>
      <span class="eg" onclick="setEg(3)">"Dark energy and the pillars"</span>
      <span class="eg" onclick="setEg(4)">"Honey as healing, 16:69"</span>
    </div>

    <div id="check-results"></div>

    <div class="stats-bar" id="stats-bar" style="display:none">
      <span id="c-total">828</span> modules graded across classical Islamic sources —
      <span id="c-low">–</span> Direct Correspondence ·
      <span id="c-mod">–</span> Interpretive Alignment ·
      <span id="c-high">–</span> Metaphorical Projection
    </div>
  </div>
</div>

<!-- BROWSE -->
<div class="panel" id="panel-browse">
  <div class="page-wide">
    <div class="browse-intro">
      <div>
        <div class="check-kicker" style="margin-bottom:0.65rem">Classical Science Index — Fihrist al-ʿUlūm</div>
        <h2><span style="color:var(--gold)">828</span> Quranic science claims, graded</h2>
        <p>Every claim checked against classical Islamic scholarship and modern evidence.<br>Click any row to see the full analysis in the module drawer.</p>
      </div>
      <div class="risk-legend">
        <div class="rl-item"><span class="rl-dot" style="background:var(--green)"></span><div><strong style="color:var(--green)">Direct Correspondence</strong> — Explicit Arabic term with classical lexical basis; no retrofitting required</div></div>
        <div class="rl-item"><span class="rl-dot" style="background:var(--amber)"></span><div><strong style="color:var(--amber)">Interpretive Alignment</strong> — Plausible within careful tafsīr; the link requires exegetical steps not in the text itself</div></div>
        <div class="rl-item"><span class="rl-dot" style="background:var(--red)"></span><div><strong style="color:var(--red)">Metaphorical Projection</strong> — Modern concept read back into the Arabic; classical mufassirūn did not interpret it this way</div></div>
      </div>
    </div>

    <div class="browse-topbar">
      <div class="search-wrap">
        <span class="si">⌕</span>
        <input class="search-input" id="db-search" placeholder="Search — e.g. 'embryo', '57:25', 'honey', 'orbital'…" oninput="debounce()">
      </div>
      <div class="filter-pills">
        <div class="fpill f-all active" onclick="setFilter('')">All <span class="fpill-count" id="fc-all"></span></div>
        <div class="fpill f-low" onclick="setFilter('LOW')">Direct Correspondence <span class="fpill-count" id="fc-low"></span></div>
        <div class="fpill f-mod" onclick="setFilter('MODERATE')">Interpretive Alignment <span class="fpill-count" id="fc-mod"></span></div>
        <div class="fpill f-high" onclick="setFilter('HIGH')">Metaphorical Projection <span class="fpill-count" id="fc-high"></span></div>
      </div>
      <div class="browse-meta" id="browse-meta"></div>
    </div>

    <div class="topic-bar">
      <span class="topic-label">Domain:</span>
      <div class="topic-pills" id="topic-pills">
        <div class="tpill active" onclick="setTopic('')">All</div>
        <div class="tpill" onclick="setTopic('Embryology')">Embryology</div>
        <div class="tpill" onclick="setTopic('Cosmology')">Cosmology</div>
        <div class="tpill" onclick="setTopic('Astronomy')">Astronomy</div>
        <div class="tpill" onclick="setTopic('Oceanography / Hydrology')">Oceanography</div>
        <div class="tpill" onclick="setTopic('Medicine / Biology')">Medicine</div>
        <div class="tpill" onclick="setTopic('Meteorology')">Meteorology</div>
        <div class="tpill" onclick="setTopic('Nuclear Physics')">Nuclear Physics</div>
        <div class="tpill" onclick="setTopic('Biology / Genetics')">Biology / Genetics</div>
        <div class="tpill" onclick="setTopic('Classical Arabic / Lexicology')">Lexicology</div>
        <div class="tpill" onclick="setTopic('Consciousness / Psychology')">Psychology</div>
        <div class="tpill" onclick="setTopic('Quranic Concept')">Quranic Concept</div>
      </div>
    </div>

    <div class="module-list" id="modules-grid"></div>
    <button class="load-more" id="load-more-btn" onclick="loadMore()" style="display:none">Load more →</button>
  </div>
</div>

<!-- TRANSLATE -->
<div class="panel" id="panel-translate">
  <div class="page">
    <div class="check-kicker">Classical Arabic Lexicon — Lisān al-ʿArab</div>
    <h1 class="check-heading" style="font-size:2.1rem"><span class="gold-word">Reclaim</span><br>the original meaning</h1>
    <p class="check-sub">Standard English translations often flatten classical Arabic into modern Western concepts. Browse any verse to see every word's root meaning from Lisān al-ʿArab (Ibn Manẓūr, d. 711 AH) — and where the English drifts from the classical.</p>

    <!-- Surah selector -->
    <div class="surah-nav">
      <div class="surah-select-wrap">
        <label class="surah-nav-label">Surah</label>
        <select class="surah-select" id="v-surah-select" onchange="onSurahChange()">
          <option value="">— select a surah —</option>
        </select>
      </div>
      <div class="surah-select-wrap">
        <label class="surah-nav-label">Verse</label>
        <select class="surah-select" id="v-ayah-select" onchange="onAyahChange()">
          <option value="">—</option>
        </select>
      </div>
      <div class="surah-nav-btns">
        <button class="snav-btn" id="snav-prev" onclick="navVerse(-1)" title="Previous verse">←</button>
        <button class="snav-btn" id="snav-next" onclick="navVerse(1)" title="Next verse">→</button>
      </div>
    </div>

    <!-- Quick access verses -->
    <div style="margin-bottom:2rem">
      <div style="font-size:0.68rem;color:var(--text3);margin-bottom:0.5rem;text-transform:uppercase;letter-spacing:0.08em">Notable verses</div>
      <div class="verse-examples">
        <div class="ve" onclick="jumpVerse(2,256)">2:256 — No compulsion in religion</div>
        <div class="ve" onclick="jumpVerse(2,255)">2:255 — Āyat al-Kursī</div>
        <div class="ve" onclick="jumpVerse(2,183)">2:183 — Fasting</div>
        <div class="ve" onclick="jumpVerse(9,5)">9:5 — The sword verse</div>
        <div class="ve" onclick="jumpVerse(23,12)">23:12 — Embryo</div>
        <div class="ve" onclick="jumpVerse(55,19)">55:19 — Two seas</div>
        <div class="ve" onclick="jumpVerse(57,25)">57:25 — Iron</div>
        <div class="ve" onclick="jumpVerse(96,1)">96:1 — Iqraʾ</div>
      </div>
    </div>

    <div class="drift-legend">
      <div class="dl-title">Drift flags — where the English departs from classical Arabic</div>
      <div class="dl-items">
        <div class="dl-item"><span style="color:var(--red);font-weight:700">HIGH</span> — English imports concepts foreign to classical Arabic (e.g. "infidel" for كَافِر — a Crusader-era Latin term)</div>
        <div class="dl-item"><span style="color:var(--amber);font-weight:700">MODERATE</span> — Partially correct but loses important nuance from Lisān al-ʿArab</div>
        <div class="dl-item"><span style="color:var(--green);font-weight:700">LOW</span> — The translation works but the classical Arabic is semantically richer</div>
      </div>
    </div>

    <div id="translate-result"></div>
  </div>
</div>

</div><!-- .app -->

<div class="drawer-overlay" id="drawer-overlay" onclick="closeDrawer()"></div>
<div class="drawer" id="drawer">
  <button class="drawer-close" onclick="closeDrawer()">✕</button>
  <div id="drawer-content"></div>
</div>

<!-- FLAG MODAL -->
<div class="flag-overlay" id="flag-overlay" onclick="if(event.target===this)closeFlagModal()">
  <div class="flag-modal">
    <h3>Flag this analysis</h3>
    <p class="flag-sub">Help improve accuracy. If you believe this grading misreads the classical sources, cite your objection below. Flagged entries are reviewed against primary texts.</p>
    <div class="flag-module-name" id="flag-module-name"></div>
    <textarea class="flag-textarea" id="flag-reason" placeholder="e.g. Al-Ṭabarī's commentary on this verse (Vol. 17, p. 12) actually supports the claim because… / The Arabic root here is not…"></textarea>
    <div class="flag-actions">
      <button class="flag-cancel" onclick="closeFlagModal()">Cancel</button>
      <button class="flag-submit" id="flag-submit-btn" onclick="submitFlag()">Submit flag</button>
    </div>
    <div class="flag-success" id="flag-success" style="display:none">
      <strong>✓ Flagged for review</strong>
      Thank you. This will be compared against classical primary sources. If your objection is upheld, the grade will be revised.
    </div>
  </div>
</div>

<script>
// ── Sūrah name lookup ─────────────────────────────────────────────────────────
const SURAH_NAMES = {
  1:'al-Fātiḥa', 2:'al-Baqara', 3:'Āl ʿImrān', 4:'al-Nisāʾ', 5:'al-Māʾida',
  6:'al-Anʿām', 7:'al-Aʿrāf', 9:'al-Tawba', 10:'Yūnus', 11:'Hūd',
  12:'Yūsuf', 16:'al-Naḥl', 17:'al-Isrāʾ', 18:'al-Kahf', 19:'Maryam',
  21:'al-Anbiyāʾ', 22:'al-Ḥajj', 23:'al-Muʾminūn', 24:'al-Nūr',
  25:'al-Furqān', 30:'al-Rūm', 35:'Fāṭir', 36:'Yāsīn', 39:'al-Zumar',
  41:'Fuṣṣilat', 51:'al-Dhāriyāt', 55:'al-Raḥmān', 56:'al-Wāqiʿa',
  57:'al-Ḥadīd', 67:'al-Mulk', 71:'Nūḥ', 75:'al-Qiyāma',
  86:'al-Ṭāriq', 96:'al-ʿAlaq',
};
function getSurahName(verseRef) {
  if (!verseRef) return '';
  const s = parseInt(verseRef);
  const n = SURAH_NAMES[s];
  return n ? `Sūrat ${n}` : '';
}

// ── Flag modal state ───────────────────────────────────────────────────────────
let _flagState = {module: '', verdict: '', claim: ''};

function openFlagModal(claim, verdict, moduleName) {
  _flagState = {module: moduleName||'', verdict: verdict||'', claim: claim||''};
  document.getElementById('flag-module-name').textContent = moduleName || verdict || 'Current analysis';
  document.getElementById('flag-reason').value = '';
  document.getElementById('flag-success').style.display = 'none';
  document.getElementById('flag-submit-btn').disabled = false;
  document.getElementById('flag-submit-btn').textContent = 'Submit flag';
  document.getElementById('flag-overlay').classList.add('open');
}
function closeFlagModal() {
  document.getElementById('flag-overlay').classList.remove('open');
}
async function submitFlag() {
  const reason = document.getElementById('flag-reason').value.trim();
  if (!reason) { document.getElementById('flag-reason').focus(); return; }
  const btn = document.getElementById('flag-submit-btn');
  btn.disabled = true; btn.textContent = 'Submitting…';
  try {
    await fetch('/api/flag', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({..._flagState, reason}),
    });
    document.getElementById('flag-success').style.display = 'block';
    document.getElementById('flag-reason').style.display = 'none';
    document.querySelector('.flag-actions').style.display = 'none';
    setTimeout(closeFlagModal, 3200);
  } catch(e) {
    btn.disabled = false; btn.textContent = 'Submit flag';
    alert('Could not submit — please try again.');
  }
}

// ── Build isnād-style prose Witness Chain (no dots, no connectors) ─────────────
function buildWitnessChain(m) {
  const src = (m.source || '').toLowerCase();
  const verse = m.verse || '';
  const surahName = verse ? getSurahName(verse) : '';

  const scholars = [];
  if (/[ṭt]abar/i.test(src))
    scholars.push({label:'al-Ṭabarī', work:'Jāmiʿ al-Bayān ʿan Taʾwīl al-Qurʾān', died:'d. 310 AH'});
  if (/kathī?r/i.test(src) || /kathir/i.test(src))
    scholars.push({label:'Ibn Kathīr', work:'Tafsīr al-Qurʾān al-ʿAẓīm', died:'d. 774 AH'});
  if (/qurṭubī|qurtubi/i.test(src))
    scholars.push({label:'al-Qurṭubī', work:'al-Jāmiʿ li-Aḥkām al-Qurʾān', died:'d. 671 AH'});
  if (/lisān|lisan|manẓūr|manzur/i.test(src))
    scholars.push({label:'Ibn Manẓūr', work:'Lisān al-ʿArab', died:'d. 711 AH'});
  if (/zamakhshar/i.test(src))
    scholars.push({label:'al-Zamakhsharī', work:'al-Kashshāf', died:'d. 538 AH'});
  if (/rāzī|razi/i.test(src))
    scholars.push({label:'Fakhr al-Dīn al-Rāzī', work:'Mafātīḥ al-Ghayb', died:'d. 606 AH'});

  const verseLabel = surahName
    ? `${surahName} (${verse})`
    : (verse ? verse : 'Quranic corpus');

  // Prose isnād chain — no dots, no graphical connectors
  const scholarLines = scholars.length
    ? scholars.map(s =>
        `<span class="isnad-link"><strong>${s.label}</strong> <span class="isnad-died">${s.died}</span>, <em>${s.work}</em>${verse ? ', commentary on ' + verse : ''}</span>`
      ).join('<span class="isnad-arrow"> ← </span>')
    : `<span class="isnad-link"><em>${m.tier_label || 'Classical tafsīr tradition'}</em></span>`;

  return `
    <div class="isnad-chain">
      <span class="isnad-link isnad-modern">Modern popular claim</span>
      <span class="isnad-arrow"> ← </span>
      ${scholarLines}
      <span class="isnad-arrow"> ← </span>
      <span class="isnad-link isnad-primary">Primary text: ${verseLabel}</span>
    </div>
    ${(m.source||'').length > 10 ? `<div class="isnad-source-note">${(m.source||'').substring(0,160)}${(m.source||'').length>160?'…':''}</div>` : ''}
  `;
}

// ── Copy cite string ───────────────────────────────────────────────────────────
function citeCopy(m, btn) {
  const today = new Date().toLocaleDateString('en-GB',{year:'numeric',month:'long',day:'numeric'});
  const scholars = [];
  const src = (m.source||'').toLowerCase();
  if (/[ṭt]abar/i.test(src)) scholars.push('al-Ṭabarī, Jāmiʿ al-Bayān (d. 310 AH)');
  if (/kathī?r/i.test(src)||/kathir/i.test(src)) scholars.push('Ibn Kathīr, Tafsīr al-Qurʾān al-ʿAẓīm (d. 774 AH)');
  if (/qurṭubī|qurtubi/i.test(src)) scholars.push('al-Qurṭubī, al-Jāmiʿ li-Aḥkām al-Qurʾān (d. 671 AH)');
  if (/lisān|lisan/i.test(src)) scholars.push('Ibn Manẓūr, Lisān al-ʿArab (d. 711 AH)');
  const srcList = scholars.length ? scholars.join('; ') : 'Classical tafsīr tradition';
  const text = `QuranFrontier. "${m.name}." Graded against: ${srcList}. 828-module corpus. Accessed ${today}. <https://quranfrontier.com>`;
  navigator.clipboard.writeText(text).then(() => {
    btn.classList.add('copied'); btn.textContent = 'Copied';
    setTimeout(() => { btn.classList.remove('copied'); btn.textContent = 'Cite'; }, 2200);
  });
}

const EGS = [
  'The Quran described the stages of embryo development 1400 years before science discovered Carnegie stages',
  'Verse 57:25 says "We sent down iron" — modern science proves iron came from outer space, confirming this Quranic miracle',
  'The Quran describes a barrier between two seas in 55:19-20 — proven by modern oceanography discovering haloclines',
  'The Quran says the heavens are held up without pillars — this matches dark energy and modern astrophysics',
  'The Quran says honey is a healing (shifāʾ) for people — 16:69 — modern science confirms its antimicrobial properties',
];

function setEg(i) {
  document.getElementById('claim').value = EGS[i];
}

// ── Panel switching ───────────────────────────────────────────────────────────
function showPanel(id) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
  document.getElementById('panel-' + id).classList.add('active');
  const tabs = document.querySelectorAll('.nav-tab');
  const idx = {check:0, browse:1, translate:2}[id];
  tabs[idx].classList.add('active');
  window.scrollTo(0, 0);
  if (id === 'browse' && !browseLoaded) initBrowse();
  if (id === 'translate') initLexicon();
}

// ── Stats ─────────────────────────────────────────────────────────────────────
async function loadStats() {
  const s = await fetch('/api/stats').then(r => r.json());
  const fc = s.risk;
  const total = Object.values(fc).reduce((a,b)=>a+b,0);
  const el = id => document.getElementById(id);
  // Stats bar in check panel
  if (el('c-total')) el('c-total').textContent = total;
  if (el('c-low'))   el('c-low').textContent   = fc.LOW || 0;
  if (el('c-mod'))   el('c-mod').textContent   = fc.MODERATE || 0;
  if (el('c-high'))  el('c-high').textContent  = fc.HIGH || 0;
  if (el('stats-bar')) el('stats-bar').style.display = 'block';
  // Filter pill counts
  if (el('fc-all'))  el('fc-all').textContent  = total;
  if (el('fc-low'))  el('fc-low').textContent  = fc.LOW || 0;
  if (el('fc-mod'))  el('fc-mod').textContent  = fc.MODERATE || 0;
  if (el('fc-high')) el('fc-high').textContent = fc.HIGH || 0;
}

// ── Fact-Checker ─────────────────────────────────────────────────────────────
async function runCheck() {
  const claim = document.getElementById('claim').value.trim();
  if (!claim) return;
  const btn = document.getElementById('check-btn');
  btn.classList.add('loading'); btn.disabled = true;

  const res = await fetch('/api/factcheck', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({claim})
  });
  const data = await res.json();

  btn.classList.remove('loading'); btn.disabled = false;
  document.getElementById('check-results').innerHTML = renderCheckResult(data);
  setTimeout(() => document.getElementById('check-results').scrollIntoView({behavior:'smooth', block:'start'}), 50);
}

function riskColor(r) {
  return {LOW:'#10b981',MODERATE:'#f59e0b',HIGH:'#ef4444',UNRATED:'#64748b'}[r]||'#64748b';
}
function tierColor(t) {
  if (t && t.startsWith('TIER_1')) return '#10b981';
  if (t && t.startsWith('TIER_2')) return '#6366f1';
  if (t && t.startsWith('TIER_3')) return '#f97316';
  return '#64748b';
}
// Plain-English risk descriptions for non-expert users
const RISK_PLAIN = {
  LOW:      'Direct Correspondence',
  MODERATE: 'Interpretive Alignment',
  HIGH:     'Metaphorical Projection',
  UNRATED:  'Unclassified',
};
const VERDICT_ICONS = {
  'DIRECT-CORRESPONDENCE':   '✦',
  'INTERPRETIVE-ALIGNMENT':  '◈',
  'METAPHORICAL-PROJECTION': '⊘',
  'MIXED':                   '◉',
};
const VERDICT_PLAIN = {
  'DIRECT-CORRESPONDENCE':   'Direct Correspondence',
  'INTERPRETIVE-ALIGNMENT':  'Interpretive Alignment',
  'METAPHORICAL-PROJECTION': 'Metaphorical Projection',
  'MIXED':                   'Mixed — see individual modules',
};

// Toggle collapsible match card
function toggleCard(idx) {
  const card = document.getElementById('mc-' + idx);
  if (card) card.classList.toggle('open');
}

function renderCheckResult(data) {
  if (!data.found) {
    return `<div class="no-result">
      <div style="font-family:'Amiri',serif;font-size:1.75rem;color:var(--gold);direction:rtl;margin-bottom:0.5rem;line-height:2">أَفَلَا يَتَدَبَّرُونَ</div>
      <div style="font-size:0.65rem;color:var(--text3);letter-spacing:0.1em;text-transform:uppercase;margin-bottom:1rem">Do they not reflect? — 4:82</div>
      <h3>No matching modules found</h3>
      <p>Try the verse reference (e.g. "57:25") or a keyword — "embryo", "honey", "ocean", "iron", "orbit". If this claim doesn't exist in our index yet, it may warrant new analysis.</p>
    </div>`;
  }

  const vc = data.verdict_color;
  const plainVerdict = VERDICT_PLAIN[data.verdict] || data.verdict;
  const icon = VERDICT_ICONS[data.verdict] || '◌';

  const shareText = `QuranFrontier Verdict: ${plainVerdict}\n${data.verdict_msg}${data.verses && data.verses.length ? '\nVerse: ' + data.verses.join(', ') : ''}\n\nChecked at QuranFrontier — 828 graded modules · Classical Arabic scholarship`;

  const verdictHTML = `
    <div class="verdict" style="border-left-color:${vc}">
      <div class="verdict-label">Scholarly grading — based on classical sources</div>
      <div class="verdict-title">${plainVerdict}</div>
      <div class="verdict-msg">${data.verdict_msg}</div>
      ${data.verses && data.verses.length ? `<div class="verdict-verses">Detected verse: ${data.verses.join(', ')}</div>` : ''}
      <div class="verdict-actions">
        <button class="share-btn" onclick="copyVerdict(${JSON.stringify(shareText)}, this)">Copy verdict</button>
        <button class="share-btn" onclick="openFlagModal(${JSON.stringify(data.claim||'')}, ${JSON.stringify(plainVerdict)}, 'Overall verdict')">Dispute this grading</button>
      </div>
    </div>`;

  const matchesHTML = data.matches.map((m, i) => {
    const rc = riskColor(m.risk);
    const plainRisk = RISK_PLAIN[m.risk] || m.risk;
    let compHTML = '';
    if (m.computation && typeof m.computation === 'object' && !m.computation.error) {
      const rows = Object.entries(m.computation).slice(0,6)
        .map(([k,v]) => `<span style="color:#8ecae6">"${k}"</span>: <span style="color:#95d5b2">${JSON.stringify(v)}</span>`)
        .join(',\n  ');
      compHTML = `<div class="computation">
        <div class="computation-label">Live computation output</div>{\n  ${rows}\n}</div>`;
    }
    const sourceSnippet = m.source ? m.source.replace(/Quran\s*/i,'').substring(0,110) : '';

    return `<div class="result-card" id="mc-${i}">
      <div class="rc-summary" onclick="toggleCard(${i})">
        <div class="rc-inner">
          <div class="rc-text">
            <div class="rc-name">${m.name}</div>
            ${sourceSnippet ? `<div class="rc-sub">${sourceSnippet}</div>` : ''}
          </div>
          ${m.verse ? `<div class="rc-verse-pill">${m.verse}</div>` : ''}
          ${confBadge(m.risk)}
          <div class="rc-risk-label" style="color:${rc}">${plainRisk}</div>
          <div class="rc-chevron">▾</div>
        </div>
      </div>
      <div class="rc-detail">
        <div class="rc-risk-note" style="border-left-color:${rc}">${m.risk_note}</div>
        ${m.source ? `<div class="detail-row"><strong>Classical source</strong><span style="color:var(--text);font-size:0.8rem">${m.source.substring(0,200)}</span></div>` : ''}
        ${m.framework ? `<div class="detail-row"><strong>Method</strong>${m.framework.substring(0,150)}</div>` : ''}
        ${m.topic ? `<div class="detail-row"><strong>Topic</strong>${m.topic}</div>` : ''}
        <div class="detail-meta">science/${m.slug}/ · ${m.tier}</div>
        ${compHTML}
        <div style="margin-top:0.75rem;display:flex;gap:0.5rem">
          <button class="cite-btn" onclick="event.stopPropagation();citeCopy(${JSON.stringify(m)}, this)">Cite</button>
          <button class="cite-btn" style="color:var(--red);border-color:rgba(239,68,68,0.3)" onclick="event.stopPropagation();openFlagModal('', '${plainRisk.replace(/'/g,"\\'")}', ${JSON.stringify(m.name)})">Flag analysis</button>
        </div>
      </div>
    </div>`;
  }).join('');

  let vaHTML = '';
  if (data.verse_analysis) {
    vaHTML = renderVerseAnalysis(data.verse_analysis, data.verses && data.verses[0]);
  }

  const matchLabel = `<div class="match-label">${data.matches.length} related module${data.matches.length !== 1 ? 's' : ''} found</div>`;
  return `${verdictHTML}${matchLabel}${matchesHTML}${vaHTML}`;
}

function toggleWordChip(el) {
  el.classList.toggle('wc-expanded');
}

function renderVerseAnalysis(va, verseRef) {
  const driftWords = va.words.filter(w => w.drift);
  let wordsHTML = va.words.map((w, i) => {
    const d = w.drift;
    let cls = 'word-chip';
    if (d) cls += ` has-drift drift-${d.drift}`;
    if (w.lisan) cls += ' wc-clickable';

    const driftFlag = d ? `<div class="word-drift-flag" style="color:${driftColor(d.drift)}">${d.drift} drift</div>` : '';
    const meaningText = w.meaning || d?.classical || '';
    const translit = w.translit ? `<span class="word-translit">${w.translit}</span>` : '';
    const freq = w.frequency ? `<div class="word-freq">${w.frequency.toLocaleString()}× in Quran</div>` : '';
    const confBadgeHtml = w.risk && w.risk !== 'NONE' ? confBadge(w.risk) : '';

    // Expanded body — Lisān al-ʿArab quote + technical note
    let expandedBody = '';
    if (w.lisan || w.technical) {
      const lisanHtml = w.lisan ? `<div class="lisan-quote">${w.lisan}</div><div class="lisan-source">Lisān al-ʿArab — Ibn Manẓūr, d. 711 AH</div>` : '';
      const techHtml = w.technical ? `<div class="technical-note">${w.technical}</div>` : '';
      expandedBody = `<div class="word-expanded-body">${lisanHtml}${techHtml}</div>`;
    }

    const clickable = (w.lisan || w.technical) ? `onclick="toggleWordChip(this)"` : '';
    return `<div class="${cls}" ${clickable}>
      <div class="word-num">${i + 1}</div>
      <div class="word-ar">${w.word||''}</div>
      <div class="word-body">
        ${meaningText ? `<div class="word-meaning">${meaningText}</div>` : '<div class="word-meaning" style="color:var(--text3);font-style:italic">grammatical particle</div>'}
        <div class="word-root">${w.root||''}${translit}</div>
        ${driftFlag}
      </div>
      <div class="word-right">${confBadgeHtml}${freq}</div>
      ${expandedBody}
    </div>`;
  }).join('');

  let driftCards = '';
  if (driftWords.length) {
    driftCards = `<div style="margin-top:1.5rem">
      <div class="section-title">Words where the English translation drifts</div>
      <div class="drift-cards">${driftWords.map(w => renderDriftCard(w.drift)).join('')}</div>
    </div>`;
  }

  const driftCount = driftWords.length;
  const driftSummary = driftCount > 0
    ? `<div class="drift-summary">Found <strong style="color:var(--text)">${driftCount} word${driftCount>1?'s':''}</strong> where the standard English loses meaning from the classical Arabic.</div>`
    : `<div class="drift-summary" style="color:var(--green)">✓ No major translation drift detected in this verse.</div>`;

  const withLisan = va.words.filter(w => w.lisan).length;
  const lisanNote = withLisan > 0
    ? `<div style="font-size:0.68rem;color:var(--text3);margin-bottom:1rem;font-style:italic">${withLisan} word${withLisan>1?'s':''} have direct Lisān al-ʿArab citations — click a row to expand.</div>`
    : '';

  return `<div class="verse-analysis">
    <div class="va-label">${verseRef ? verseRef : 'Verse'} — Classical word analysis</div>
    <div class="arabic-text">${va.arabic}</div>
    <div class="english-text">"${va.english}"</div>
    <div class="section-title" style="margin-bottom:0.5rem">Root meanings — Lisān al-ʿArab · Ibn Manẓūr, d. 711 AH</div>
    ${lisanNote}
    <div class="words-grid">${wordsHTML}</div>
    ${driftSummary}
    ${driftCards}
  </div>`;
}

function driftColor(d) {
  return {HIGH:'#ef4444',MODERATE:'#f59e0b',LOW:'#84cc16'}[d]||'#64748b';
}

function renderDriftCard(d) {
  if (!d) return '';
  const c = driftColor(d.drift);
  return `<div class="drift-card" style="border-color:${c}25;background:${c}08">
    <div class="dc-header">
      <span class="dc-term">${d.term||''}</span>
      <span class="dc-roman">${d.roman||''}</span>
      <span class="dc-drift-badge" style="border-color:${c}50;color:${c}">${d.drift}</span>
    </div>
    <div class="dc-row"><span class="lbl">Classical</span><span class="val">${d.classical}</span></div>
    <div class="dc-row"><span class="lbl">Common English</span><span class="val">"${d.common}"</span></div>
    <div class="dc-row"><span class="lbl">Better</span><span class="val better">${d.better}</span></div>
    <div class="dc-alert">${d.alert}</div>
  </div>`;
}

// ── Browse / Database ─────────────────────────────────────────────────────────
let browseLoaded = false, browseFilter = '', browseQ = '', browseTopic = '', browsePage = 1, browseTotal = 0;
const BROWSE_PER = 48;
let browseTimer = null;

async function initBrowse() {
  browseLoaded = true;
  await loadBrowse(true);
}

async function loadBrowse(reset) {
  if (reset) { browsePage = 1; document.getElementById('modules-grid').innerHTML = ''; }
  const url = `/api/modules?risk=${browseFilter}&topic=${encodeURIComponent(browseTopic)}&q=${encodeURIComponent(browseQ)}&page=${browsePage}&per=${BROWSE_PER}`;
  const data = await fetch(url).then(r => r.json());
  browseTotal = data.total;
  document.getElementById('browse-meta').textContent = data.total.toLocaleString() + ' results';

  const grid = document.getElementById('modules-grid');
  data.items.forEach((m, idx) => {
    const rc = riskColor(m.risk);
    const div = document.createElement('div');
    div.className = 'module-row';
    div.onclick = () => openDrawer(m);
    const plainR = RISK_PLAIN[m.risk] || m.risk;
    const rowNum = (browsePage - 1) * BROWSE_PER + idx + 1;
    const frameworkShort = m.framework ? m.framework.substring(0,60) + (m.framework.length > 60 ? '…' : '') : '';
    div.innerHTML = `
      <div class="mr-bar" style="background:${rc}"></div>
      <div class="mr-num">${rowNum}</div>
      <div class="mr-body">
        <div class="mr-name">${m.name}</div>
        <div class="mr-meta">
          ${m.verse ? `<span class="mr-verse">${m.verse}</span>` : ''}
          ${m.topic ? `<span>${m.topic}</span>` : ''}
        </div>
      </div>
      <div class="mr-right">
        ${confBadge(m.risk)}
        <div class="mr-risk" style="color:${rc}">${plainR}</div>
        ${frameworkShort ? `<div class="mr-framework">${frameworkShort}</div>` : ''}
      </div>`;
    grid.appendChild(div);
  });

  const loaded = (browsePage-1)*BROWSE_PER + data.items.length;
  const btn = document.getElementById('load-more-btn');
  btn.style.display = loaded < browseTotal ? '' : 'none';
  if (loaded < browseTotal) btn.textContent = `Load more (${(browseTotal-loaded).toLocaleString()} remaining) ↓`;
}

function loadMore() { browsePage++; loadBrowse(false); }

function debounce() {
  clearTimeout(browseTimer);
  browseTimer = setTimeout(() => { browseQ = document.getElementById('db-search').value; loadBrowse(true); }, 220);
}

function setFilter(r) {
  browseFilter = r;
  document.querySelectorAll('.fpill').forEach(p => {
    p.classList.remove('active');
    if ((r==='' && p.classList.contains('f-all')) ||
        (r==='LOW' && p.classList.contains('f-low')) ||
        (r==='MODERATE' && p.classList.contains('f-mod')) ||
        (r==='HIGH' && p.classList.contains('f-high')) ||
        (r==='UNRATED' && p.classList.contains('f-unr')))
      p.classList.add('active');
  });
  loadBrowse(true);
}

function setTopic(t) {
  browseTopic = t;
  document.querySelectorAll('.tpill').forEach(p => {
    p.classList.toggle('active', p.getAttribute('onclick') === `setTopic('${t}')`);
  });
  loadBrowse(true);
}

// ── Muḥkam/Mutashābih classification ─────────────────────────────────────────
function muhkamBadge(risk) {
  if (risk === 'LOW')
    return '<span class="muhkam-badge muh" title="Muḥkam — the verse\'s meaning is clear and established; classical mufassirūn are in agreement">Muḥkam</span>';
  if (risk === 'MODERATE')
    return '<span class="muhkam-badge znn" title="Ẓannī al-Dalāla — probable signification; the verse admits more than one reading and this claim relies on one interpretation">Ẓannī al-Dalāla</span>';
  if (risk === 'HIGH')
    return '<span class="muhkam-badge mts" title="Mutashābih — verse is ambiguous or multi-interpretable; scientific claims here are most susceptible to eisegesis (taʾwīl al-bāṭil)">Mutashābih</span>';
  return '';
}

// ── Drawer ───────────────────────────────────────────────────────────────────
function openDrawer(m) {
  const rc = riskColor(m.risk);
  const tc = tierColor(m.tier);
  const surahLine = m.verse ? getSurahName(m.verse) : '';

  const theolCaution = m.risk === 'HIGH' ? `
    <details class="theol-caution">
      <summary class="theol-title">⚠ Theological Caution — Mutashābih Verse</summary>
      <div class="theol-body">
        This module's claim relies on reading a modern scientific concept back into a verse that classical mufassirūn classified as <em>mutashābih</em> (ambiguous). Such readings risk <em>tafsīr al-rāʾy al-maẓnūn</em> — speculative personal interpretation without lexical grounding. Al-Ṭabarī and Ibn Kathīr did not interpret this verse in a way that supports the claim as stated. Exercise scholarly caution before citing this.
      </div>
    </details>` : '';

  document.getElementById('drawer-content').innerHTML = `
    <h2>${m.name}</h2>
    <table class="drawer-table">
      ${m.verse ? `<tr><td>Verse</td><td>
        <span style="color:var(--teal);cursor:pointer;font-weight:600" onclick="analyseDirect('${m.verse}')">${m.verse} ↗ analyse</span>
        ${surahLine ? `<div class="surah-label">${surahLine}</div>` : ''}
      </td></tr>` : ''}
      <tr><td>Claim Grade</td><td><span style="color:${rc};font-weight:700">${m.risk}</span> ${confBadge(m.risk)} — <span style="color:var(--text2);font-size:0.8rem">${m.risk_note}</span></td></tr>
      <tr><td>Verse type</td><td>${muhkamBadge(m.risk)} <span style="font-size:0.72rem;color:var(--text3);margin-left:0.3rem">(Uṣūl al-Tafsīr classification)</span></td></tr>
      <tr><td>Tier</td><td><span style="color:${tc};font-weight:700">${m.tier}</span> — ${m.tier_label}</td></tr>
      <tr><td>Domain</td><td>${m.topic||'—'}</td></tr>
      ${m.source ? `<tr><td>Source</td><td style="font-size:0.78rem;line-height:1.6;color:var(--text)">${m.source}</td></tr>` : ''}
      ${m.framework ? `<tr><td>Framework</td><td style="font-size:0.78rem;color:var(--text2);line-height:1.5">${m.framework}</td></tr>` : ''}
      <tr><td>Model ID</td><td style="font-family:monospace;font-size:0.7rem;color:var(--text3)">${m.model_id}</td></tr>
    </table>
    ${theolCaution}
    <div style="margin-top:1.25rem;display:flex;gap:0.5rem">
      <button onclick="checkFromDrawer('${m.name}', '${m.verse||''}')" style="flex:1;background:var(--teal);color:white;border:none;padding:0.55rem 1rem;border-radius:var(--radius);font-size:0.82rem;font-weight:600;cursor:pointer;font-family:'Figtree',sans-serif;">
        Investigate this claim →
      </button>
      <button class="cite-btn" onclick="citeCopy(${JSON.stringify(m)}, this)" style="padding:0.55rem 0.9rem">⎙ Cite</button>
      <button class="cite-btn" style="color:var(--red);border-color:rgba(239,68,68,0.3);padding:0.55rem 0.9rem" onclick="openFlagModal('', '${(m.risk||'').replace(/'/g,"\\'")}', ${JSON.stringify(m.name)})">⚑ Flag</button>
    </div>
    <div style="margin-top:1.75rem;padding-top:1.25rem;border-top:1px solid var(--border)">
      <div style="font-size:0.6rem;font-weight:700;text-transform:uppercase;letter-spacing:0.14em;color:var(--gold2);margin-bottom:0.85rem;font-family:'Figtree',sans-serif">۞ Silsilat al-Riwāya — Interpretation lineage</div>
      ${buildWitnessChain(m)}
    </div>`;
  document.getElementById('drawer-overlay').classList.add('open');
  document.getElementById('drawer').classList.add('open');
}

function closeDrawer() {
  document.getElementById('drawer-overlay').classList.remove('open');
  document.getElementById('drawer').classList.remove('open');
}

function checkFromDrawer(name, verse) {
  closeDrawer();
  document.getElementById('claim').value = verse
    ? `The Quran's verse ${verse} — ${name}`
    : name;
  showPanel('check');
  runCheck();
}

function analyseDirect(verseRef) {
  const parts = verseRef.split(':');
  if (parts.length !== 2) return;
  closeDrawer();
  showPanel('translate');
  jumpVerse(parseInt(parts[0]), parseInt(parts[1]));
}

// ── Translation Analysis — Surah Navigator ───────────────────────────────────
let _surahs = [];  // [{num, arabic, english, verses, type}, ...]
let _curSurah = 0, _curAyah = 0;

async function initLexicon() {
  if (_surahs.length) return;
  _surahs = await fetch('/api/surahs').then(r => r.json());
  const sel = document.getElementById('v-surah-select');
  _surahs.forEach(s => {
    const opt = document.createElement('option');
    opt.value = s.num;
    const translit = SURAH_NAMES[s.num] ? `Sūrat ${SURAH_NAMES[s.num]}` : s.english;
    opt.textContent = `${s.num}. ${s.arabic} — ${translit} (${s.verses} verses)`;
    sel.appendChild(opt);
  });
}

function onSurahChange() {
  const surahNum = parseInt(document.getElementById('v-surah-select').value);
  if (!surahNum) return;
  const surah = _surahs.find(s => s.num === surahNum);
  const ayahSel = document.getElementById('v-ayah-select');
  ayahSel.innerHTML = '';
  if (surah) {
    for (let i = 1; i <= surah.verses; i++) {
      const opt = document.createElement('option');
      opt.value = i; opt.textContent = `Verse ${i}`;
      ayahSel.appendChild(opt);
    }
  }
  _curSurah = surahNum; _curAyah = 1;
  ayahSel.value = 1;
  updateNavBtns(); runTranslate();
}

function onAyahChange() {
  const a = parseInt(document.getElementById('v-ayah-select').value);
  if (!a) return;
  _curAyah = a; updateNavBtns(); runTranslate();
}

function navVerse(dir) {
  const surah = _surahs.find(s => s.num === _curSurah);
  if (!surah) return;
  let newAyah = _curAyah + dir;
  if (newAyah < 1) {
    // go to previous surah last verse
    const idx = _surahs.findIndex(s => s.num === _curSurah);
    if (idx <= 0) return;
    const prev = _surahs[idx - 1];
    document.getElementById('v-surah-select').value = prev.num;
    _curSurah = prev.num; onSurahChange();
    document.getElementById('v-ayah-select').value = prev.verses;
    _curAyah = prev.verses; runTranslate(); return;
  }
  if (newAyah > surah.verses) {
    // go to next surah first verse
    const idx = _surahs.findIndex(s => s.num === _curSurah);
    if (idx >= _surahs.length - 1) return;
    const next = _surahs[idx + 1];
    document.getElementById('v-surah-select').value = next.num;
    _curSurah = next.num; onSurahChange(); return;
  }
  _curAyah = newAyah;
  document.getElementById('v-ayah-select').value = newAyah;
  updateNavBtns(); runTranslate();
}

function updateNavBtns() {
  const surah = _surahs.find(s => s.num === _curSurah);
  document.getElementById('snav-prev').disabled = (_curSurah === 1 && _curAyah === 1);
  document.getElementById('snav-next').disabled = surah && (_curSurah === 114 && _curAyah === surah.verses);
}

function jumpVerse(s, a) {
  initLexicon().then(() => {
    document.getElementById('v-surah-select').value = s;
    onSurahChange();
    setTimeout(() => {
      document.getElementById('v-ayah-select').value = a;
      _curAyah = a; updateNavBtns(); runTranslate();
    }, 50);
  });
}

async function runTranslate() {
  const s = _curSurah || parseInt(document.getElementById('v-surah-select').value);
  const a = _curAyah || parseInt(document.getElementById('v-ayah-select').value);
  if (!s || !a) return;

  document.getElementById('translate-result').innerHTML = '<div style="color:var(--text3);padding:2rem 0">Loading…</div>';
  const res = await fetch(`/api/verse?s=${s}&a=${a}`);
  if (!res.ok) {
    document.getElementById('translate-result').innerHTML = `<div class="no-result"><h3>Verse ${s}:${a} not found</h3><p>Not in the current corpus.</p></div>`;
    return;
  }
  const va = await res.json();
  document.getElementById('translate-result').innerHTML = renderVerseAnalysis(va, `${s}:${a}`);
}

// ── Copy Verdict ───────────────────────────────────────────────────────────────
function copyVerdict(text, btn) {
  navigator.clipboard.writeText(text).then(() => {
    btn.classList.add('copied');
    btn.textContent = 'Copied';
    setTimeout(() => { btn.classList.remove('copied'); btn.textContent = 'Copy verdict'; }, 2000);
  });
}

// ── Scholarly confidence from risk ────────────────────────────────────────────
function confBadge(risk) {
  if (risk === 'LOW')      return '<span class="conf-badge conf-qati" title="Direct Correspondence — explicit Quranic linguistic match confirmed by classical tafsīr">Qaṭʿī</span>';
  if (risk === 'MODERATE') return '<span class="conf-badge conf-zanni" title="Interpretive Alignment — plausible within careful scholarship, not explicitly stated">Ẓannī</span>';
  if (risk === 'HIGH')     return '<span class="conf-badge conf-ij" title="Metaphorical Projection — modern concept read back into classical text without lexical basis">Maẓnūn</span>';
  return '';
}

// ── Init ──────────────────────────────────────────────────────────────────────
loadStats();
</script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(port=7482, debug=False)
