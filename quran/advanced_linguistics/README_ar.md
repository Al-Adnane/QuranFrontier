# 📚 اللسانيات المتقدمة والدلالات للقرآن الكريم

**نماذج لغوية متقدمة متقدمة للمعالجة الحاسوبية للنص القرآني**

---

## نظرة عامة

هذه الوحدة تنفذ نماذج لغوية متقدمة للتحليل اللساني والدلالي للنص القرآني، بما في ذلك:

1. **التحليل الإعرابي** - محلل التوابع العربية
2. **التعرف على الكيانات** - كاشف الكيانات المسماة
3. **الأدوار الدلالية** - محلل الأدوار الدلالية
4. **الشبكة المعجمية** - شبكة كلمات قرآنية
5. **حل الإحالة** - محلل الإحالة الضميرية
6. **تحليل المشاعر** - محلل المشاعر والعاطفة
7. **نمذجة المواضيع** - كاشف المواضيع القرآنية
8. **تحديد المعاني** - محلل تعدد المعاني
9. **الاستعارة المفهومية** - محلل الاستعارات
10. **التلازمات** - محلل التلازمات اللفظية
11. **أفعال الكلام** - محلل أفعال الكلام
12. **البنية البلاغية** - محلل البنية الخطابية

---

## النماذج المنفذة

### ١. محلل التوابع العربية
**الملف:** `arabic_dependency_parser.py`

**الميزات:**
- تحليل إعرابي كامل
- ٤٨٨ علامة إعرابية
- دقة مستهدفة: >٩٠٪

### ٢. كاشف الكيانات المسماة
**الملف:** `named_entity_recognizer.py`

**أنواع الكيانات:**
- شخص (Person)
- مكان (Location)
- زمن (Time)
- كتاب (Book)
- أمة (Nation)
- نبي (Prophet)
- ملك (Angel)

### ٣. محلل الأدوار الدلالية
**الملف:** `semantic_role_labeler.py`

**الأدوار:**
- فاعل (Agent)
- مفعول (Patient)
- مستفيد (Beneficiary)
- أداة (Instrument)
- مكان (Location)
- زمن (Time)

### ٤. شبكة كلمات قرآنية
**الملف:** `quranic_wordnet.py`

**العلاقات:**
- ترادف (Synonyms)
- تضاد (Antonyms)
- تعميم (Hypernyms)
- تخصص (Hyponyms)

### ٥. محلل الإحالة الضميرية
**الملف:** `coreference_resolver.py`

**الميزات:**
- حل الضمائر
- الإحالة الاسمية
- سلاسل الإحالة

### ٦. محلل المشاعر
**الملف:** `sentiment_analyzer.py`

**المشاعر:**
- إيجابي (Positive)
- سلبي (Negative)
- محايد (Neutral)

### ٧. كاشف المواضيع
**الملف:** `topic_modeler.py`

**المواضيع:**
- عقيدة
- عبادة
- أحكام
- قصص
- أخلاق

### ٨. محلل تعدد المعاني
**الملف:** `word_sense_disambiguator.py`

**الميزات:**
- تحديد المعنى السياقي
- قواعد معجمية
- سياق نصي

### ٩. محلل الاستعارات
**الملف:** `conceptual_metaphor_analyzer.py`

**الاستعارات:**
- الله نور
- الهداية طريق
- العلم حياة
- القلب وعاء

### ١٠. محلل التلازمات
**الملف:** `collocation_analyzer.py`

**التلازمات:**
- بسـم الله
- الرحمن الرحيم
- آمن وعمل
- صلى وزكى

### ١١. محلل أفعال الكلام
**الملف:** `speech_act_analyzer.py`

**الأفعال:**
- أخباري (Assertive)
- توجيهي (Directive)
- تعهدي (Commissive)
- تعبيري (Expressive)
- إعلاني (Declarative)

### ١٢. محلل البنية البلاغية
**الملف:** `rst_parser.py`

**العلاقات:**
- علة-معلول
- شرط-جزاء
- تضاد
- تفصيل
- تأكيد

---

## التكامل

```python
from advanced_linguistics import (
    ArabicDependencyParser,
    NamedEntityRecognizer,
    SemanticRoleLabeler,
    QuranicWordNet,
    CoreferenceResolver,
    SentimentAnalyzer,
    TopicModeler,
    WordSenseDisambiguator,
    ConceptualMetaphorAnalyzer,
    CollocationAnalyzer,
    SpeechActAnalyzer,
    RSTParser
)

# إنشاء جميع المحللات
محلل_إعرابي = ArabicDependencyParser()
كاشف_كيانات = NamedEntityRecognizer()
محلل_أدوار = SemanticRoleLabeler()
شبكة_كلمات = QuranicWordNet()
محلل_إحالة = CoreferenceResolver()
محلل_مشاعر = SentimentAnalyzer()
كاشف_مواضيع = TopicModeler()
محلل_معاني = WordSenseDisambiguator()
محلل_استعارات = ConceptualMetaphorAnalyzer()
محلل_تلازمات = CollocationAnalyzer()
محلل_أفعال = SpeechActAnalyzer()
محلل_بلاغة = RSTParser()

# تحليل آية
آية = "بسم الله الرحمن الرحيم"

تحليل_إعرابي = محلل_إعرابي.parse(آية)
كيانات = كاشف_كيانات.extract(آية)
أدوار = محلل_أدوار.label(آية)
مشاعر = محلل_مشاعر.analyze(آية)
تلازمات = محلل_تلازمات.find(آية)
أفعال = محلل_أفعال.classify(آية)
```

---

## المراجع

### مصادر لغوية
- CamelTools - معمل CAMeL، جامعة نيويورك أبوظبي
- Arabic Treebank - LDC
- PropBank Arabic - جامعة بنسلفانيا

### مصادر كلاسيكية
- لسان العرب - ابن منظور
- تاج العروس - الزبيدي
- القاموس المحيط - الفيروزآبادي

---

*اللسانيات المتقدمة - ١٧ مارس ٢٠٢٦*
