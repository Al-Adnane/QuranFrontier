from typing import Dict, List


class TranslationVarianceMapper:
    """Map translation variance for key Quranic terms across major translations.

    Scholarly tier: TIER_3_MODERN
    Computational linguistics approach; no classical equivalent.
    """

    SCHOLARLY_TIER = 'TIER_3_MODERN'
    SOURCE = "Comparative translation studies; Pickthall, Yusuf Ali, Sahih International, Arberry"

    TERM_TRANSLATIONS = {
        'خليفة': {
            'translations': [
                {'translator': 'Yusuf Ali', 'rendering': 'vicegerent'},
                {'translator': 'Pickthall', 'rendering': 'viceroy'},
                {'translator': 'Sahih International', 'rendering': 'successive authority'},
                {'translator': 'Arberry', 'rendering': 'viceroy'},
                {'translator': 'Asad', 'rendering': 'khalifa (successor)'},
            ],
            'divergence_score': 0.7,
        },
        'الصلاة': {
            'translations': [
                {'translator': 'Yusuf Ali', 'rendering': 'prayer'},
                {'translator': 'Pickthall', 'rendering': 'worship'},
                {'translator': 'Arberry', 'rendering': 'prayer'},
            ],
            'divergence_score': 0.2,
        },
        'تقوى': {
            'translations': [
                {'translator': 'Yusuf Ali', 'rendering': 'righteousness'},
                {'translator': 'Pickthall', 'rendering': 'duty'},
                {'translator': 'Sahih International', 'rendering': 'fearing Allah'},
                {'translator': 'Arberry', 'rendering': 'godfearing'},
                {'translator': 'Asad', 'rendering': 'God-consciousness'},
            ],
            'divergence_score': 0.8,
        },
        'جهاد': {
            'translations': [
                {'translator': 'Yusuf Ali', 'rendering': 'strive'},
                {'translator': 'Pickthall', 'rendering': 'strive'},
                {'translator': 'Sahih International', 'rendering': 'strive in the cause of Allah'},
                {'translator': 'Arberry', 'rendering': 'struggle'},
            ],
            'divergence_score': 0.4,
        },
    }

    def get_translation_variance(self, term: str) -> Dict:
        data = self.TERM_TRANSLATIONS.get(term, {'translations': [], 'divergence_score': 0.0})
        return {
            'term': term,
            'translations': data['translations'],
            'translation_count': len(data['translations']),
            'divergence_score': data['divergence_score'],
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
