# مراجعة أنصاري · Ansari review of the model's claims

Every scholarly claim the code depends on, put to ansari.chat, with the answer kept verbatim in `data/ansari_review.json`. The information in the answers came from ansari.chat; full references are available there on request.


**Protocol.** Each claim is asked 3 times in independent calls; the majority verdict and agreement are recorded. Finding 2026-10-23: Ansari is contrarian under yes/no confirmation framing (it answered 'no' to both 'is Baṣrī 6,204?' and 'is Baṣrī 6,219?'), so a verdict that contradicts a neutral answer or the primary text is adjudicated against that evidence, and the adjudication is recorded in 'action'.

| verdict | claims |
|---|---|
| correct | 29 |
| incorrect | 4 |
| partly | 5 |

**Unstable across independent calls (0):** none. A claim whose samples disagree is not treated as validated.

## U1-pipeline-order — partly (3/3)

**ترتيب مراحل التحليل في الأداة: اللغة، ثم البلاغة، ثم تفسير القرآن بالقرآن، ثم المأثور، ثم أسباب النزول، ثم الأحكام، ثم الترجيح.**

The tool's order of ANALYSIS is: language, then balagha, then Qur'an by Qur'an, then ma'thur (Sunnah, Companions, Successors), then asbab al-nuzul, then rulings, then tarjih. Is this an acceptable order of analysis, and how does it relate to the classical ORDER OF AUTHORITY in usul al-tafsir (e.g. Ibn Taymiyya's Muqaddima fi Usul al-Tafsir, Ibn Kathir's introduction), which begins with tafsir of the Qur'an by the Qur'an?

*Relied on by:* `agent/pipeline.py STAGES`

**Correction (per ansari.chat):** The tool describes a valid **analytical workflow** for comprehensive tafsir research, but it should not be presented as reflecting the classical **order of authority** in usul al-tafsir, where Qur'an-by-Qur'an interpretation holds the highest rank, followed by Sunnah and transmitted sources, with linguistic analysis serving as a foundational tool throughout rather than a hierarchical "first authority."

**Action taken:** ADOPTED. agent/pipeline.py now carries orderKind='analysis' and an explicit AUTHORITY_ORDER beginning with the Qurʾān by the Qurʾān.

## U2-authority-order — correct (3/3)

**مراتب الحجية في التفسير: القرآن بالقرآن، ثم بالسنة، ثم بأقوال الصحابة، ثم بأقوال التابعين، ثم باللغة العربية، ثم بالرأي المحمود المنضبط.**

The order of authority in tafsir is: Qur'an by Qur'an, then Sunnah, then the Companions, then the Successors (with conditions), then the Arabic language, then disciplined opinion (ra'y mahmud).

*Relied on by:* `agent/epistemic.py, agent/pipeline.py`

## U3-zanni-qati — correct (3/3)

**الدليل الظني لا يقدَّم على الدليل القطعي عند التعارض.**

A zanni (probabilistic) proof may not override a qat'i (definitive) one where they conflict.

*Relied on by:* `agent/epistemic.py R1`

## U4-daif — correct (3/3)

**الحديث الضعيف ليس حجة في الأحكام، ويجوز ذكره في الفضائل والقصص مع بيان ضعفه عند من أجاز ذلك بشروطه.**

A da'if hadith is not a proof (hujjah) for rulings; it may be cited in fada'il and qisas with its weakness disclosed, according to those who permitted that under conditions.

*Relied on by:* `agent/epistemic.py R2`

## U5-ihdath — partly (3/3)

**إذا اختلف السلف على قولين لم يجز إحداث قول ثالث يرفعهما، ولا يُنسب قول واحد إلى الإسلام مطلقاً في مسائل الخلاف.**

Where the early scholars differed on two positions, inventing a third position that negates both (ihdath qawl thalith) is not permitted, and one position in a disputed matter may not be presented as 'the view of Islam'.

*Relied on by:* `agent/epistemic.py R3`

**Correction (per ansari.chat):** The first principle is sound when the Salaf's limitation to two views represents consensus. The second principle should read: "In matters of legitimate scholarly disagreement, one should not present a single position as the exclusive view of Islam without acknowledging the valid difference of opinion, though the stronger or majority view may be identified as such."

**Action taken:** ADOPTED. R3 now allows identifying the stronger or majority view with the difference acknowledged; the prohibition applies to presenting one view as the exclusive view of Islam.

## U6-dalala-per-claim — correct (3/3)

**الدلالة (قطعية أو ظنية) تُنسب إلى الحكم المستنبط من النص ومذهب المستنبط، لا إلى الآية جملةً.**

Dalala (definitive or probabilistic signification) attaches to a specific claim derived from a text, within a school, not to a verse as a whole.

*Relied on by:* `agent/epistemic.py R4; core/usul_signals.py`

## U7-amr — correct (3/3)

**صيغة الأمر (افعل) لا يُحكم بأنها للوجوب أو الندب بمجرد الصيغة؛ ذلك اجتهاد أصولي تختلف فيه المذاهب والقرائن.**

The imperative form (if'al) does not by its form alone settle whether a command is obligatory (wujub) or recommended (nadb); that is an usuli judgement on which schools and contextual indicators (qara'in) differ, though the majority hold the default is wujub.

*Relied on by:* `core/usul_signals.py`

## U8-umum-sabab — correct (3/3)

**العبرة بعموم اللفظ لا بخصوص السبب.**

The rule 'al-'ibra bi-'umum al-lafz la bi-khusus al-sabab' (the general wording, not the particular occasion, governs) is the majority position.

*Relied on by:* `agent/pipeline.py 5_asbab`

## N1-naskh-discussed — correct (3/3)

**ذكرُ آيةٍ في كتب الناسخ والمنسوخ لا يعني أنها منسوخة؛ فهذه الكتب تذكر آيات لترد دعوى النسخ فيها.**

That a verse is discussed in a work on al-nasikh wa-l-mansukh does not mean it is abrogated; those works also discuss verses in order to reject a claim of abrogation.

*Relied on by:* `core/record_layers.py naskh_literature`

## N2-naskh-kinds — correct (3/3)

**أنواع النسخ في القرآن ثلاثة: نسخ الحكم دون التلاوة، ونسخ التلاوة دون الحكم، ونسخ الحكم والتلاوة معاً.**

Naskh in the Qur'an is of three kinds: the ruling abrogated with the recitation remaining, the recitation abrogated with the ruling remaining, and both abrogated.

*Relied on by:* `data/quran/corpus_extraction/classical/extractors.py NASKH_KINDS`

## N3-ibn-hazm — incorrect (3/3)

**كتاب «الناسخ والمنسوخ» المنسوب إلى ابن حزم الأندلسي، وكتاب «الإيضاح لناسخ القرآن ومنسوخه» لمكي بن أبي طالب، من مصادر علم الناسخ والمنسوخ.**

The work 'al-Nasikh wa-l-Mansukh' attributed to Ibn Hazm al-Andalusi, and Makki ibn Abi Talib's 'al-Idah li-Nasikh al-Qur'an wa-Mansukhih', are sources of the science of abrogation. Is the attribution of the naskh work to Ibn Hazm al-Andalusi secure, or is it disputed (e.g. attributed to another Ibn Hazm)?

*Relied on by:* `data/quran/corpus_extraction/classical/sources/editions.json`

**Correction (per ansari.chat):** The work 'al-Nasikh wa-l-Mansukh' is attributed to Abu Bakr Muhammad ibn Hazm (d. circa 320 AH), not Ibn Hazm al-Andalusi (d. 456 AH). Makki ibn Abi Talib's 'al-Idah li-Nasikh al-Qur'an wa-Mansukhih' is correctly attributed and both are sources in the science of abrogation.

**Action taken:** ADOPTED in part. The attribution to Ibn Ḥazm al-Andalusī is recorded as disputed (sources/editions.json). The alternative author is NOT adopted: the samples named different people (d. 320 vs d. 535).

## Q1-readers — incorrect (3/3)

**القراء العشرة ورواتهم: نافع (ورش وقالون)، ابن كثير (البزي وقنبل)، أبو عمرو (الدوري والسوسي)، ابن عامر (هشام وابن ذكوان)، عاصم (حفص وشعبة)، حمزة (خلف وخلاد)، الكسائي (أبو الحارث والدوري)، أبو جعفر (ابن وردان وابن جماز)، يعقوب (رويس وروح)، خلف العاشر (إسحاق وإدريس).**

The ten readers and their two transmitters each: Nafi' (Warsh, Qalun), Ibn Kathir (al-Bazzi, Qunbul), Abu 'Amr (al-Duri, al-Susi), Ibn 'Amir (Hisham, Ibn Dhakwan), 'Asim (Hafs, Shu'ba), Hamza (Khalaf, Khallad), al-Kisa'i (Abu al-Harith, al-Duri), Abu Ja'far (Ibn Wardan, Ibn Jammaz), Ya'qub (Ruways, Rawh), Khalaf al-'Ashir (Ishaq, Idris).

*Relied on by:* `core/classical_sources.py QIRAAT_READERS`

**Correction (per ansari.chat):** The ten readers and their transmitters are correctly listed, but it should be clarified that al-Kisa'i's transmitters are Abu al-Harith and Hafs al-Duri (not the same al-Duri who transmitted from Abu 'Amr). All other pairings in the claim are correct according to classical sources.

**Action taken:** KEPT, clarified. The verdict label says 'incorrect' but every sample's text says the list is correct and asks only that al-Dūrī be identified as one person (Ḥafṣ b. ʿUmar) transmitting from both Abū ʿAmr and al-Kisāʾī; added to core/classical_sources.py.

## Q2-acceptance — correct (3/3)

**شروط القراءة المقبولة ثلاثة: صحة السند، وموافقة الرسم العثماني ولو احتمالاً، وموافقة وجه من وجوه العربية.**

The conditions of an accepted reading are three: a sound chain, agreement with the Uthmani rasm even if only potentially, and agreement with a valid aspect of Arabic (as stated by Ibn al-Jazari in al-Nashr).

*Relied on by:* `core/record_layers.py riwayat`

## Q3-usul-farsh — correct (3/3)

**الخلاف بين القراء نوعان: أصول (كالإمالة والإدغام وصلة الهاء والمدود) وفرش الحروف؛ وكلاهما من الخلاف المروي.**

Differences between the readers are of two kinds: usul (general rules such as imala, idgham, sila of the pronoun ha', and lengths of madd) and farsh al-huruf (word-specific differences); both are transmitted differences, so a transmitter who differs from Hafs only in usul still differs from Hafs.

*Relied on by:* `core/record_layers.py riwayat`

## Q4-tawjih — partly (3/3)

**توجيه القراءات علمٌ يبيّن وجه كل قراءة في العربية والمعنى، ككتاب الحجة لأبي علي الفارسي، والكشف لمكي، ومفاتيح الأغاني للكرماني.**

Tawjih al-qira'at is the science that explains the linguistic and semantic justification of each reading, with works such as Abu 'Ali al-Farisi's al-Hujja, Makki's al-Kashf, and Abu al-'Ala' al-Kirmani's Mafatih al-Aghani.

*Relied on by:* `core/tawjih.py`

**Correction (per ansari.chat):** The third work should likely reference a different title by al-Kirmani or another classical scholar's work in *tawjih al-qira'at*, such as Ibn Khalawayh's *al-Hujja fi al-qira'at al-sab'* or al-'Ukbari's *I'rab al-qira'at al-shawadhdh*.

**Action taken:** KEPT. Ansari denies that a tawjīh work 'Mafātīḥ al-Aghānī' exists and conflates Abū al-ʿAlāʾ al-Kirmānī (after 563) with Tāj al-Qurrāʾ al-Kirmānī (al-Burhān). The work's text is on disk: 661 verses fetched from tafsir.app/mafateeh-alaghanee, e.g. 2:106 discussing ننسخ/ننسها readings.

## A1-hafs-kufi — incorrect (3/3)

**رواية حفص عن عاصم تتبع العدد الكوفي، وعدد آي القرآن فيه ٦٢٣٦ آية، وفي العدد البصري ٦٢٠٤.**

The riwaya of Hafs 'an 'Asim follows the Kufi count, which totals 6,236 verses; the Basri count totals 6,204.

*Relied on by:* `core/fawasil.py`

**Correction (per ansari.chat):** رواية حفص عن عاصم تتبع العدد الكوفي، وعدد آي القرآن فيه ٦٢٣٦ آية، وفي العدد البصري ٦٢٠٥.

**Action taken:** KEPT. Ansari's 3/3 'incorrect' (Baṣrī = 6,219) is an artefact of confirmation framing: asked neutrally it answers 6,204 (2/2), and asked 'is it 6,219?' it answers 'no, 6,204'. Al-Dānī's own text in the store sums to Baṣrī 6,204 across all 114 sūrahs (core/fawasil.py).

## A2-dani-bayan — correct (3/3)

**كتاب «البيان في عد آي القرآن» لأبي عمرو الداني من أمهات كتب علم العدد، وقد روى عن شيخه أبي الفتح فارس بن أحمد.**

'Al-Bayan fi 'Add Ay al-Qur'an' by Abu 'Amr al-Dani is a principal work of the science of verse counting, and al-Dani transmitted from his teacher Abu al-Fath Faris ibn Ahmad.

*Relied on by:* `core/fawasil.py SOURCE`

## A3-schools — correct (3/3)

**مدارس العدد ستة: المدني الأول، والمدني الأخير، والمكي، والكوفي، والبصري، والشامي.**

The counting schools are six: Madani I, Madani II, Makki, Kufi, Basri and Shami (some add Himsi as a seventh).

*Relied on by:* `core/fawasil.py SCHOOLS`

## A4-abu-jafar — correct (3/3)

**العدد المدني الأول مروي عن أبي جعفر يزيد بن القعقاع وشيبة بن نصاح.**

The first Madani count is transmitted from Abu Ja'far Yazid ibn al-Qa'qa' and Shayba ibn Nisah, so where al-Dani names Abu Ja'far alone he is reporting a split within Madani I.

*Relied on by:* `core/fawasil.py schools_in`

## W1-tiers — partly (3/3)

**أقسام الوقف عند الداني في «المكتفى»: التام، والكافي، والحسن، والقبيح.**

The categories of waqf in al-Dani's al-Muktafa are: tamm, kafi, hasan and qabih; and they cannot be assigned to a verse without a waqf authority stating them.

*Relied on by:* `core/waqf.py TIERS`

**Correction (per ansari.chat):** The categories of waqf in al-Dani's al-Muktafa are: tamm, kafi, hasan, and qabih. These categories are determined based on grammatical, semantic, and contextual principles that al-Dani systematically outlined, though he also references the preferences of earlier authorities.

**Action taken:** ADOPTED as rationale. Tiers follow criteria al-Dānī sets out; applying them is a qualified reader's judgement, which this index does not make (core/waqf.py).

## M1-mutashabih — correct (3/3)

**المتشابه اللفظي (الآيات المتشابهة في ألفاظها مع اختلاف يسير) غير المتشابه المذكور في آية آل عمران ٣:٧، ومن كتبه «البرهان في متشابه القرآن» للكرماني و«ملاك التأويل» لابن الزبير الغرناطي.**

Verbal mutashabih (verses alike in wording with small differences) is distinct from the mutashabih of Al 'Imran 3:7; works on it include al-Kirmani's al-Burhan fi Mutashabih al-Qur'an and Ibn al-Zubayr al-Gharnati's Milak al-Ta'wil.

*Relied on by:* `core/mutashabih.py`

## M2-types — correct (3/3)

**من أنواع الاختلاف في المتشابه اللفظي: التقديم والتأخير، والزيادة والنقص، والإبدال، والتعريف والتنكير، والإفراد والجمع، واختلاف الحروف.**

Types of difference in verbal mutashabih include: taqdim/ta'khir, ziyada/naqs, ibdal, ta'rif/tankir, ifrad/jam' (and other changes of form), and exchange of particles.

*Relied on by:* `core/mutashabih.py classify`

## H1-batn — correct (3/3)

**حديث «لكل آية ظهر وبطن، ولكل بطن بطن إلى سبعة أبطن» ضعيف أو لا يصح بهذا اللفظ.**

The report 'every verse has an outward and an inward meaning, and every inward meaning has an inward meaning, up to seven' is weak or not authentic in this wording.

*Relied on by:* `core/hermeneutics.py`

## H2-registers — correct (3/3)

**التفسير الإشاري مقبول عند كثير من العلماء بشروط: ألا ينافي الظاهر، وأن يشهد له شاهد شرعي، وألا يُدّعى أنه المراد وحده.**

Ishari (allusive) tafsir is accepted by many scholars under conditions: it must not contradict the outward meaning, must have supporting evidence in the Shari'a, and must not be claimed as the sole intended meaning.

*Relied on by:* `core/hermeneutics.py`

## H3-muqattaat — correct (3/3)

**للعلماء في الحروف المقطعة أقوال، منها: التفويض (الله أعلم بمراده)، والتأويل (أسماء للسور أو إشارة إلى الإعجاز)، ولا يُرجَّح قول منها في الأداة.**

Scholars hold several positions on the disjointed letters (al-muqatta'at), including tafwid (God knows best what is meant) and ta'wil (names of surahs, or an indication of inimitability); the tool records the positions and does not choose among them.

*Relied on by:* `build_corpus omega positions`

## R1-dagger-alif — correct (3/3)

**الألف الخنجرية في الرسم العثماني حرف (ألف) يُنطق، وليست علامة تشكيل.**

The dagger alif (alif khanjariyya) in the Uthmani rasm represents a pronounced letter alif, not a vowel diacritic.

*Relied on by:* `core/normalizer.py`

## R2-abjad — correct (3/3)

**حساب الجُمَّل (الأبجدي) نظام عدّ اصطلاحي، ولا تُبنى عليه أحكام ولا دلالات في القرآن.**

Hisab al-jummal (abjad numerals) is a conventional counting system; no rulings or meanings of the Qur'an may be derived from it.

*Relied on by:* `core/abjad.py`

## I1-ijaz-block — correct (3/3)

**لا يجوز أن تُعطي أداة حاسوبية «درجة إعجاز» أو «احتمال معجزة» لآية، وعلم الإعجاز يُنقل من كتبه (كالباقلاني والجرجاني) لا يُحسب.**

A computational tool must not assign a 'miracle score' or 'probability of miracle' to a verse; i'jaz is reported from its works (e.g. al-Baqillani, al-Jurjani), not computed.

*Relied on by:* `core/guardrails.py FORBIDDEN_KEYS`

## I2-numerical — correct (3/3)

**دعاوى «الإعجاز العددي» المبنية على عدّ الحروف والكلمات ليست من الإعجاز الذي قرره العلماء، وكثير منها مبني على عدّ انتقائي.**

Claims of 'numerical miracles' built on counting letters and words are not part of the i'jaz established by the scholars, and many rest on selective counting.

*Relied on by:* `core/guardrails.py`

## O1-ontology-fusion — partly (3/3)

**لا يصح إعطاء درجات عددية (بين ٠ و١) لتعلّق الآية بالغيب أو الوحي أو الآخرة؛ والصواب تصنيف وصفي منسوب إلى مصدر.**

Assigning numeric degrees (between 0 and 1) to how much a verse concerns al-ghayb, revelation or the akhira is not appropriate; the correct practice is a categorical, source-cited classification.

*Relied on by:* `core/models.py ontologyFusion`

**Correction (per ansari.chat):** ** Assigning numeric degrees to thematic elements in verses is methodologically permissible if the system is clearly defined, transparent in its criteria, and properly attributed to the researcher's analytical framework rather than claimed as a transmitted classification from classical sources. Source citation remains essential for any categorical claims about verse meanings.

**Action taken:** ADOPTED. Ansari permits numeric degrees only as a transparent method with sourced criteria; ontologyFusion had neither values nor sourced criteria and was removed.

## T1-epistemic — correct (3/3)

**المصادر الأصلية: القرآن والسنة الصحيحة؛ والمصادر التابعة: التفسير المنقول وأصول الفقه؛ والمقاييس الحاسوبية أداة مساعدة لا يُستنبط منها معنى.**

Primary sources are the Qur'an and authentic Sunnah; classical tafsir and usul al-fiqh are secondary; computational metrics are auxiliary tools from which no meaning is derived.

*Relied on by:* `models.py epistemologicalHierarchy`

## T2-ijma-not-indexed — correct (3/3)

**الإجماع، وتنزيل الآية على حال القارئ، والإشارات، والاجتهاد في النوازل، لا يحملها فهرس حاسوبي؛ وإنما يُنقل عن أهلها.**

Ijma', applying a verse to the reader's own situation, spiritual allusions, and ijtihad for new cases cannot be held by a computational index; they are transmitted from qualified scholars.

*Relied on by:* `discipline_map notHeldByAnyIndex`

## L1-lexicons — correct (3/3)

**من المعاجم المعتمدة في تفسير ألفاظ القرآن: «مفردات ألفاظ القرآن» للراغب، و«مقاييس اللغة» لابن فارس، و«لسان العرب» لابن منظور، و«القاموس المحيط» للفيروزآبادي.**

Lexicons relied on for the words of the Qur'an include al-Raghib's Mufradat, Ibn Faris's Maqayis al-Lugha, Ibn Manzur's Lisan al-'Arab and al-Firuzabadi's al-Qamus al-Muhit.

*Relied on by:* `tools/fetch_tafsir_app_json.py LEXICONS`

## L2-ahkam-works — correct (3/3)

**«أحكام القرآن» للجصاص يمثل المذهب الحنفي، و«أحكام القرآن» لابن العربي يمثل المذهب المالكي، و«الجامع لأحكام القرآن» للقرطبي مالكي.**

Al-Jassas's Ahkam al-Qur'an represents the Hanafi school, Ibn al-'Arabi's Ahkam al-Qur'an the Maliki school, and al-Qurtubi's al-Jami' li-Ahkam al-Qur'an is Maliki; a balanced index should add a Shafi'i (e.g. Ilkiya al-Harrasi) and a Hanbali source.

*Relied on by:* `tools/fetch_tafsir_app_json.py VERSE_WORKS`

## L3-tafsir-lenses — correct (3/3)

**تصنيف التفاسير: الطبري وابن كثير والبغوي تفسير بالمأثور، والرازي تفسير بالرأي مع عناية بالكلام، والزمخشري والبيضاوي عناية بالبلاغة، والبقاعي بالمناسبات، وابن عاشور بالمقاصد.**

Classification of tafsir works: al-Tabari, Ibn Kathir and al-Baghawi are tafsir bi-l-ma'thur; al-Razi is tafsir bi-l-ra'y with emphasis on kalam; al-Zamakhshari and al-Baydawi emphasise balagha (with al-Zamakhshari's Mu'tazili positions to be read with caution); al-Biqa'i emphasises munasabat; Ibn 'Ashur emphasises maqasid.

*Relied on by:* `core/tafsir_app.py CATALOGUE`

## L4-kashshaf-itizal — correct (3/3)

**ينبغي أن ينبّه الفهرس إلى الاعتزال في «الكشاف» للزمخشري، كما نبّه عليه ابن المنيّر في «الانتصاف».**

An index citing al-Zamakhshari's al-Kashshaf should flag its Mu'tazili positions, as Ibn al-Munayyir did in al-Intisaf.

*Relied on by:* `core/tafsir_app.py`

## O2-embedding-audience — incorrect (3/3)

**لا يصح أن تصنّف أداة حاسوبية آيةً بأنها عن المؤمنين أو الكافرين أو المنافقين بقياس تشابه متجهي (embedding)؛ وإنما يُنقل هذا التقسيم عن المفسرين.**

A computational tool should not classify a verse as being about the believers, the disbelievers or the hypocrites by vector-embedding similarity (cosine to group centroids); such a classification should only be reported from the mufassirun with a citation.

*Relied on by:* `tools/build_corpus.py vector_embedding nearest_group; core/models.py ontologyAssignment`

**Correction (per ansari.chat):** A computational tool may classify verses by topic (including whether they discuss believers, disbelievers, or hypocrites) using vector embeddings or similar methods, provided the classification is accurate, transparent, and verifiable. Such classifications should be presented as analytical findings and, when appropriate, cross-referenced with classical tafsir for theological context.

**Action taken:** ADOPTED with its own condition. Ansari permits computational audience classification if accurate and verifiable; the embedding's centroids are fitted to the verses they would label, so it is not verifiable. The nearest-group label was removed; cosines stay, marked circular.

## O3-baqara-opening — correct (3/3)

**مطلع سورة البقرة: الآيات ٢–٥ في المؤمنين، و٦–٧ في الكافرين، و٨–٢٠ في المنافقين، وهو قول مروي عن مجاهد وذكره الطبري وابن كثير.**

The opening of al-Baqara: verses 2-5 concern the believers, 6-7 the disbelievers, and 8-20 the hypocrites; this division is reported from Mujahid and cited by al-Tabari and Ibn Kathir.

*Relied on by:* `core/models.py ontologyAssignment basis`

**Action taken:** ADOPTED. The M/K/N assignment now cites the division reported from Mujāhid via al-Ṭabarī and Ibn Kathīr.
