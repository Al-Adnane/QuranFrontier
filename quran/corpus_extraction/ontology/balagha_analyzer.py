from typing import Dict, List


class BalaghAnalyzer:
    """Extract classical Arabic rhetorical devices (Ilm al-Balagha).

    Scholarly tier: TIER_1_CLASSICAL
    Sources: al-Zamakhshari al-Kashshaf; al-Sakkaki Miftah al-Ulum; al-Qazwini
    """

    SCHOLARLY_TIER = 'TIER_1_CLASSICAL'
    SOURCE = 'al-Zamakhshari al-Kashshaf; al-Sakkaki Miftah al-Ulum; al-Qazwini'

    TIBAQ_PAIRS = [
        ('الحياة', 'الموت'), ('النور', 'الظلام'), ('الخير', 'الشر'),
        ('الجنة', 'النار'), ('الحق', 'الباطل'), ('السماء', 'الأرض'),
        ('الليل', 'النهار'), ('الأول', 'الآخر'), ('الظاهر', 'الباطن'),
        ('الغني', 'الفقير'), ('الحر', 'العبد'), ('تبيض', 'تسود'),
    ]

    JINAS_PATTERNS = [
        ('الساعة', 'ساعة'), ('النار', 'نار'), ('العلم', 'يعلم'),
        ('الرحمن', 'الرحيم'), ('يحيي', 'يميت'),
    ]

    ILTIFAT_THIRD_TO_SECOND = ['إياك', 'لك', 'عليك', 'منك']
    ILTIFAT_SECOND_TO_THIRD = ['هو', 'هم', 'هي', 'له', 'لهم']

    def analyze(self, verse: str) -> Dict:
        devices = []
        devices.extend(self._detect_tibaq(verse))
        devices.extend(self._detect_jinas(verse))
        muqabala = self._detect_muqabala(verse)
        if muqabala:
            devices.append(muqabala)
        score = min(len(devices) * 0.2, 1.0)
        return {
            'verse': verse,
            'devices': devices,
            'device_count': len(devices),
            'rhetorical_complexity_score': score,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }

    def detect_iltifat(self, verse: str) -> Dict:
        has_second = any(m in verse for m in self.ILTIFAT_THIRD_TO_SECOND)
        has_third = any(m in verse for m in self.ILTIFAT_SECOND_TO_THIRD)
        # Iltifat occurs when there is a shift to second person (direct address)
        # or when both second and third person markers coexist
        has_iltifat = has_second or (has_second and has_third)
        return {
            'has_iltifat': has_iltifat,
            'shift_type': 'person' if has_iltifat else None,
            'scholarly_tier': self.SCHOLARLY_TIER,
            'source_attribution': self.SOURCE,
        }

    def _detect_tibaq(self, verse: str) -> List[Dict]:
        found = []
        for word_a, word_b in self.TIBAQ_PAIRS:
            if word_a in verse and word_b in verse:
                found.append({'type': 'tibaq', 'pair': (word_a, word_b),
                               'description': f'Antithesis: {word_a} / {word_b}'})
        return found

    def _detect_jinas(self, verse: str) -> List[Dict]:
        found = []
        for word_a, word_b in self.JINAS_PATTERNS:
            if word_a in verse and word_b in verse:
                found.append({'type': 'jinas', 'pair': (word_a, word_b),
                               'description': f'Paronomasia: {word_a} / {word_b}'})
        return found

    def _detect_muqabala(self, verse: str) -> Dict:
        balance_markers = ['و', 'ف', 'ثم']
        clause_count = sum(verse.count(m) for m in balance_markers)
        if clause_count >= 2:
            return {'type': 'muqabala', 'description': 'Structural parallelism detected',
                    'clause_markers': clause_count}
        return None
