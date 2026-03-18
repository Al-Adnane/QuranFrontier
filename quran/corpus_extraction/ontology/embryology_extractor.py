from typing import Dict, List


class EmbryologyExtractor:
    """Extract embryological stage terms from Quranic text.

    Scholarly tier: TIER_4_SPECULATIVE
    MANDATORY DISCLAIMER: Classical tafsir assigns linguistic/descriptive meanings
    to these terms. Mapping them to modern embryological stages is controversial.
    Sources: Classical tafsir for linguistic meanings ONLY.
    """

    SCHOLARLY_TIER = 'TIER_4_SPECULATIVE'
    SOURCE = "Classical tafsir for linguistic meanings ONLY"
    MANDATORY_DISCLAIMER = (
        "SCHOLARLY WARNING: This extractor identifies Quranic terms traditionally "
        "discussed in the context of human creation. The classical tafsir meanings are "
        "provided. Mapping these to modern embryological stages is a speculative modern "
        "exercise that many scholars (including Ansari) explicitly warn against. "
        "The Quran is not a science textbook. Use classical meanings only for scholarly work."
    )

    EMBRYOLOGICAL_TERMS = {
        'نطفة': {
            'stage_english': 'Nutfah',
            'classical_meaning': 'A small drop of fluid; mingled fluid',
            'modern_scientific_claim': 'Fertilized egg / zygote — THIS MAPPING IS DISPUTED',
            'quran_refs': ['22:5', '23:13', '35:11', '36:77', '75:37', '76:2', '80:19'],
        },
        'علقة': {
            'stage_english': 'Alaqa',
            'classical_meaning': 'Something that clings; a leech-like substance; a clot of blood',
            'modern_scientific_claim': 'Implanted embryo / blastocyst — THIS MAPPING IS DISPUTED',
            'quran_refs': ['22:5', '23:14', '40:67', '75:38', '96:2'],
        },
        'مضغة': {
            'stage_english': 'Mudgha',
            'classical_meaning': 'A chewed piece of flesh; something the size of a mouthful',
            'modern_scientific_claim': 'Embryo at somite stage — THIS MAPPING IS DISPUTED',
            'quran_refs': ['22:5', '23:14'],
        },
        'عظام': {
            'stage_english': 'Izam (Bones)',
            'classical_meaning': 'Bones; skeletal formation',
            'modern_scientific_claim': 'Ossification stage — classical sequence order is debated',
            'quran_refs': ['23:14'],
        },
        'لحم': {
            'stage_english': 'Lahm (Flesh)',
            'classical_meaning': 'Flesh/meat; the clothing of bones with flesh — 5th stage in 23:14',
            'modern_scientific_claim': 'Myogenesis (muscle formation) — THIS MAPPING IS DISPUTED',
            'quran_refs': ['23:14'],
        },
    }

    def extract(self, verse: str) -> Dict:
        import re
        stripped = re.sub(r'[\u064b-\u065f]', '', verse)
        found = []
        for arabic_term, meta in self.EMBRYOLOGICAL_TERMS.items():
            if arabic_term in verse or arabic_term in stripped:
                found.append({
                    'stage_arabic': arabic_term,
                    'stage_english': meta['stage_english'],
                    'classical_meaning': meta['classical_meaning'],
                    'modern_scientific_claim': meta['modern_scientific_claim'],
                    'known_quran_refs': meta['quran_refs'],
                })
        return {
            'verse': verse,
            'stages': found,
            'stage_count': len(found),
            'mandatory_disclaimer': self.MANDATORY_DISCLAIMER,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }
