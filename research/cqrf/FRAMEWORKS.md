# خريطة علوم القرآن · The classical maps, and where this index stands

Read from the printed editions through turath.io, not from memory. ansari.chat was asked first and declined, saying it had no access to the texts.

- **الإتقان في علوم القرآن** — جلال الدين السيوطي (ت ٩١١هـ)، تحقيق محمد أبو الفضل إبراهيم، الهيئة المصرية العامة للكتاب، ١٣٩٤هـ/١٩٧٤م: **80 / 80** أنواع
- **البرهان في علوم القرآن** — بدر الدين الزركشي (ت ٧٩٤هـ): **47 / 47** نوعاً

## الإتقان: حالة كل نوع في الفهرس

| الحالة | العدد |
|---|---|
| منقول داخل كتب التفسير (cited) | 23 |
| غير محفوظ (absent) | 22 |
| محفوظ بمصدر (held) | 15 |
| جزئي (partial) | 11 |
| لا يحمله فهرس (not_indexable) | 5 |
| محسوب بلا حكم (computed) | 4 |

**الوقف والابتداء (النوع ٢٨)** is held in two sourced taxonomies, kept apart:
- the tiers of al-Sarrāj's *Manāzil al-Qurʾān fī al-Wuqūf* (d. 524; turath.io book 30187) read in full: **6,315 pauses at 3,739 verses** (`core/waqf_tiers.py`, `data/waqf_tiers_snapshot.json`);
- the printed muṣḥaf's six pause marks at **4,359 places** in 2,637 verses, with meanings from printed works (`core/waqf_marks.py`).
It stays *partial*: 2,497 verses have no tier in the book, and the other authorities cited in its footnotes (al-Dānī, al-Naḥḥās, al-Ushmūnī…) are not yet extracted.

| # | النوع | ج/ص | الحالة | المصدر أو ما يسدّه |
|---|---|---|---|---|
| 1 | في معرفة المكي والمدني | 1/36 | محفوظ بمصدر | chapters.json revelationPlace (sūrah level); verse-level exceptions not held |
| 2 | في معرفة الحضري والسفري | 1/73 | غير محفوظ | no structured source; al-Suyūṭī's own lists |
| 3 | معرفة النهاري والليلي | 1/81 | غير محفوظ | no structured source |
| 4 | الصيفي والشتائي | 1/86 | غير محفوظ | no structured source |
| 5 | الفراشي والنومي | 1/88 | غير محفوظ | no structured source |
| 6 | الأرضي والسمائي | 1/90 | غير محفوظ | no structured source |
| 7 | معرفة أول ما نزل | 1/91 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 8 | معرفة آخر ما نزل | 1/101 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 9 | معرفة سبب النزول | 1/107 | محفوظ بمصدر | ayah_content_nozool (201 verses) + al-Wāḥidī spans |
| 10 | فيما أنزل من القرآن على لسان بعض الصحابة | 1/127 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 11 | ما تكرر نزوله | 1/130 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 12 | ما تأخر حكمه عن نزوله وما تأخر نزوله عن حكمه | 1/132 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 13 | ما نزل مفرقا وما نزل جمعا | 1/136 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 14 | ما نزل مشيعا وما نزل مفردا | 1/138 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 15 | ما أنزل منه على بعض الأنبياء وما لم ينزل منه على أحد قبل النبي ﷺ | 1/142 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 16 | في كيفية إنزاله | 1/146 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 17 | في معرفة أسمائه وأسماء سوره | 1/178 | جزئي | surah_content.surahNameInfo |
| 18 | في جمعه وترتيبه | 1/202 | غير محفوظ | a history of the muṣḥaf, not a per-verse layer |
| 19 | في عدد سوره وآياته وكلماته وحروفه | 1/225 | محفوظ بمصدر | core/fawasil.py — al-Dānī's al-Bayān, six schools |
| 20 | في معرفة حفاظه ورواته | 1/244 | غير محفوظ | ṭabaqāt al-qurrāʾ not held |
| 21 | في معرفة العالي والنازل من أسانيده | 1/254 | غير محفوظ | asānīd of the qirāʾāt not held |
| 22 | معرفة المتواتر والمشهور والآحاد والشاذ والموضوع والمدرج | 1/258 | جزئي | the ten readings held (qeraat_info); shādhdh readings not held |
| 23 | معرفة المتواتر والمشهور والآحاد والشاذ والموضوع والمدرج | 1/258 | جزئي | the ten readings held (qeraat_info); shādhdh readings not held |
| 24 | معرفة المتواتر والمشهور والآحاد والشاذ والموضوع والمدرج | 1/258 | جزئي | the ten readings held (qeraat_info); shādhdh readings not held |
| 25 | معرفة المتواتر والمشهور والآحاد والشاذ والموضوع والمدرج | 1/258 | جزئي | the ten readings held (qeraat_info); shādhdh readings not held |
| 26 | معرفة المتواتر والمشهور والآحاد والشاذ والموضوع والمدرج | 1/258 | جزئي | the ten readings held (qeraat_info); shādhdh readings not held |
| 27 | معرفة المتواتر والمشهور والآحاد والشاذ والموضوع والمدرج | 1/258 | جزئي | the ten readings held (qeraat_info); shādhdh readings not held |
| 28 | في معرفة الوقف والابتداء | 1/282 | جزئي | core/waqf_marks.py — the printed muṣḥaf's six marks at 4,359 places; core/waqf_tiers.py — al-Sarrāj, Manāzil al-Qurʾān fī al-Wuqūf, read in full: 6,315 pauses at 3,739 verses |
| 29 | في بيان الموصول لفظا المفصول معنى | 1/309 | غير محفوظ | not held |
| 30 | في الإمالة والفتح وما بينهما | 1/313 | محفوظ بمصدر | qeraat_info (uṣūl) → core/record_layers.riwayat |
| 31 | في الإدغام والإظهار والإخفاء والإقلاب | 1/323 | محفوظ بمصدر | qeraat_info + ayah_content_tajweed |
| 32 | في المد والقصر | 1/333 | محفوظ بمصدر | qeraat_info + ayah_content_tajweed |
| 33 | في تخفيف الهمز | 1/340 | محفوظ بمصدر | qeraat_info |
| 34 | في كيفية تحمله | 1/343 | لا يحمله فهرس | a practice of transmission (talaqqī) |
| 35 | في آداب تلاوته وتاليه | 1/359 | لا يحمله فهرس | adab of recitation |
| 36 | في معرفة غريبه | 2/3 | محفوظ بمصدر | word_content_meaning + four lexicons + al-Rāghib |
| 37 | فيما وقع فيه بغير لغة الحجاز | 2/106 | منقول داخل كتب التفسير | inside the lexicons and tafsīr works |
| 38 | فيما وقع فيه بغير لغة العرب | 2/125 | منقول داخل كتب التفسير | inside the lexicons and tafsīr works |
| 39 | في معرفة الوجوه والنظائر | 2/144 | جزئي | al-Dāmghānī (OCR-damaged; 2 verses confirmed) |
| 40 | في معرفة معاني الأدوات التي يحتاج إليها المفسر | 2/166 | محفوظ بمصدر | word-level iʿrāb (word_content_irab) |
| 41 | في معرفة إعرابه | 2/309 | محفوظ بمصدر | ayah_content_irab + word_content_irab (6,236 verses) |
| 42 | في قواعد مهمة يحتاج المفسر إلى معرفتها | 2/334 | منقول داخل كتب التفسير | uṣūl al-tafsīr, inside the works held |
| 43 | في المحكم والمتشابه | 3/3 | منقول داخل كتب التفسير | semantic mutashābih (3:7) only as cited; not derived |
| 44 | في مقدمه ومؤخره | 3/38 | محسوب بلا حكم | core/mutashabih.py taqdīm/taʾkhīr between verse pairs (partial) |
| 45 | في عامه وخاصه | 3/48 | محسوب بلا حكم | core/usul_signals.py ʿumūm/istithnāʾ form signals; no verdict |
| 46 | في مجمله ومبينه | 3/59 | غير محفوظ | a per-claim uṣūlī judgement |
| 47 | في ناسخه ومنسوخه | 3/66 | جزئي | Makkī al-Īḍāḥ + audited Ibn Ḥazm; 'discussed', never 'mansūkh' |
| 48 | في مشكله وموهم الاختلاف والتناقض | 3/88 | غير محفوظ | mushkil al-Qurʾān works not held |
| 49 | في مطلقه ومقيده | 3/101 | محسوب بلا حكم | core/usul_signals.py sharṭ/ghāya form signals; no verdict |
| 50 | في منطوقه ومفهومه | 3/104 | غير محفوظ | a per-claim uṣūlī judgement |
| 51 | في وجوه مخاطباته | 3/109 | غير محفوظ | not held |
| 52 | في حقيقته ومجازه | 3/120 | منقول داخل كتب التفسير | balāgha works held (al-Kashshāf, al-Bayḍāwī) |
| 53 | في تشبيهه واستعاراته | 3/142 | منقول داخل كتب التفسير | balāgha works held |
| 54 | في كناياته وتعريضه | 3/159 | منقول داخل كتب التفسير | balāgha works held |
| 55 | في الحصر والاختصاص | 3/68 | منقول داخل كتب التفسير | balāgha works held |
| 56 | في الإيجاز والإطناب | 3/179 | منقول داخل كتب التفسير | balāgha works held |
| 57 | في الخبر والإنشاء | 3/256 | منقول داخل كتب التفسير | balāgha works held |
| 58 | في بدائع القرآن | 3/284 | منقول داخل كتب التفسير | balāgha works held |
| 59 | في فواصل الآي | 3/332 | محفوظ بمصدر | core/fawasil.py — al-Dānī + computed fāṣila per verse |
| 60 | في فواتح السور | 3/361 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 61 | في خواتم السور | 3/366 | منقول داخل كتب التفسير | inside the tafsīr works held |
| 62 | في مناسبة الآيات والسور | 3/369 | محفوظ بمصدر | al-Biqāʿī, Naẓm al-Durar (6,236 verses) |
| 63 | في الآيات المشتبهات | 3/390 | محسوب بلا حكم | core/mutashabih.py — 406 pairs, 96 repeat groups; no explanation |
| 64 | في إعجاز القرآن | 4/3 | لا يحمله فهرس | blocked: no index may score iʿjāz (guardrails) |
| 65 | في العلوم المستنبطة من القرآن | 4/28 | غير محفوظ | not held |
| 66 | في أمثال القرآن | 4/44 | جزئي | ʿAlī Fikrī (1 verse confirmed) |
| 67 | في أقسام القرآن | 4/53 | غير محفوظ | Ibn al-Qayyim's al-Tibyān fī Aqsām al-Qurʾān not held |
| 68 | في جدل القرآن | 4/60 | غير محفوظ | not held |
| 69 | فيما وقع في القرآن من الأسماء والكنى والألقاب | 4/67 | غير محفوظ | not held |
| 70 | في المبهمات | 4/93 | غير محفوظ | mubhamāt works not held |
| 71 | في أسماء من نزل فيهم القرآن | 4/119 | منقول داخل كتب التفسير | asbāb sources held |
| 72 | في فضائل القرآن | 4/120 | غير محفوظ | graded ḥadīth not held (Kalimat access pending) |
| 73 | في أفضل القرآن وفاضله | 4/136 | غير محفوظ | graded ḥadīth not held |
| 74 | في مفردات القرآن | 4/148 | محفوظ بمصدر | al-Rāghib, Mufradāt (1,412 roots) |
| 75 | في خواص القرآن | 4/158 | لا يحمله فهرس | khawāṣṣ are not an index field |
| 76 | في مرسوم الخط وآداب كتابته | 4/167 | محفوظ بمصدر | word_content_rasm (77,432 words) |
| 77 | في معرفة تفسيره وتأويله وبيان شرفه والحاجة إليه | 4/192 | محفوظ بمصدر | 17 tafsīr works, 81,050 spans |
| 78 | في معرفة شروط المفسر وآدابه | 4/200 | لا يحمله فهرس | a condition on persons |
| 79 | في غرائب التفسير | 4/231 | غير محفوظ | not held |
| 80 | في طبقات المفسرين | 4/233 | غير محفوظ | not held |

## البرهان للزركشي

| # | النوع | ج/ص |
|---|---|---|
| 1 | معرفة أسباب النزول | 1/22 |
| 2 | معرفة المناسبات بين الآيات | 1/35 |
| 3 | معرفة الفواصل ورؤوس الآي | 1/53 |
| 4 | في جمع الوجوه والنظائر | 1/102 |
| 5 | علم المتشابه | 1/112 |
| 6 | علم المبهمات | 1/155 |
| 7 | في أسرار الفواتح والسور | 1/164 |
| 8 | في خواتم السور | 1/182 |
| 9 | معرفة المكي والمدني | 1/187 |
| 10 | معرفة أول مانزل من القرآن وآخر مانزل | 1/206 |
| 11 | معرفة على كم لغة نزل | 1/211 |
| 12 | في كيفية إنزاله | 1/228 |
| 13 | في بيان جمعه ومن حفظه من الصحابة ﵃ | 1/233 |
| 14 | معرفة تقسيمه بحسب سوره وترتيب السور والآيات وعددها | 1/244 |
| 15 | معرفة أسمائه واشتقاقاتها | 1/273 |
| 16 | معرفة ما وقع فيه من غير لغة أهل الحجاز من قبائل العرب | 1/283 |
| 17 | معرفة ما فيه من غير لغة العرب | 1/287 |
| 18 | معرفة غريبه | 1/291 |
| 19 | معرفة التصريف | 1/297 |
| 20 | معرفة الأحكام من جهة إفرادها وتركيبها | 1/301 |
| 21 | معرفة كون اللفظ والتركيب أحسن وأفصح | 1/311 |
| 22 | معرفة اختلاف الألفاظ بزيادة أو نقص أو تغيير حركة أو إثبات لفظ بدل آخر | 1/318 |
| 23 | معرفة توجيه القراءات وتبيين وجه ما ذهب إليه كل قارئ | 1/339 |
| 24 | معرفة الوقف والابتداء | 1/342 |
| 25 | علم مرسوم الخط | 1/376 |
| 26 | معرفة فضائله | 1/432 |
| 27 | معرفة خواصيه | 1/434 |
| 28 | هل في القرآن شيء أفضل من شيء | 1/438 |
| 29 | في آداب تلاوتها وكيفيتها | 1/449 |
| 30 | في أنه هل يجوز في التصانيف والرسائل والخطب استعمال بعض آيات القرآن | 1/481 |
| 31 | معرفة الأمثال الكائنة فيه | 1/486 |
| 32 | معرفة أحكامه | 2/3 |
| 33 | في معرفة جدله | 2/24 |
| 34 | معرفة ناسخه من منسوخه | 2/28 |
| 35 | معرفة موهم المختلف | 2/45 |
| 36 | معرفة المحكم من المتشابه | 2/68 |
| 37 | في حكم الآيات المتشابهات الواردة في الصفات | 2/78 |
| 38 | معرفة إعجازه | 2/90 |
| 39 | معرفة وجوب تواتره | 2/125 |
| 40 | في بيان معاضدة السنة للقرآن | 2/129 |
| 41 | معرفة تفسيره وتأويله | 2/146 |
| 42 | في وجوه المخاطبات والخطاب في القرآن | 2/217 |
| 43 | في بيان حقيقته ومجازه | 2/254 |
| 44 | في الكنايات والتعريض في القرآن | 2/300 |
| 45 | في أقسام معنى الكلام | 2/316 |
| 46 | في أساليب القرآن وفنونه البليغة | 2/382 |
| 47 | في الكلام على المفردات والأدوات | 4/175 |

Statuses are this index's own, auditable in `core/frameworks.STATUS`. Reproduce: `python3 -c "from research.cqrf.core import frameworks; print(frameworks.catalogue()['itqanStatus'])"`.
