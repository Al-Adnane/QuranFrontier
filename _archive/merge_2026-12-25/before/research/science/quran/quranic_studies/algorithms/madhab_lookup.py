from typing import Dict, List, Optional


class MadhahRulingLookup:
    """Lookup Islamic jurisprudence rulings by madhab (school of thought)."""

    MADHABS = ['Hanafi', 'Maliki', 'Shafi\'i', 'Hanbali']

    def __init__(self):
        """Initialize with madhab rulings data."""
        # Simple in-memory store for demo
        self.rulings = {
            'Hanafi': {'prayer': 'Five daily', 'fasting': 'Lunar month'},
            'Maliki': {'prayer': 'Five daily', 'fasting': 'Lunar month'},
            'Shafi\'i': {'prayer': 'Five daily', 'fasting': 'Lunar month'},
            'Hanbali': {'prayer': 'Five daily', 'fasting': 'Lunar month'}
        }

    def get_ruling_by_madhab(self, topic: str, madhab: str) -> Optional[str]:
        """Get ruling for topic in specific madhab.

        Args:
            topic: Islamic topic (e.g., 'prayer', 'fasting')
            madhab: School of thought ('Hanafi', 'Maliki', etc)

        Returns:
            Ruling string or None if not found
        """
        if madhab in self.rulings and topic in self.rulings[madhab]:
            return self.rulings[madhab][topic]
        return None

    def compare_madhabs(self, topic: str) -> Dict[str, str]:
        """Compare ruling across all madhabs.

        Args:
            topic: Islamic topic

        Returns:
            Dict mapping madhab name to ruling
        """
        result = {}
        for madhab in self.MADHABS:
            ruling = self.get_ruling_by_madhab(topic, madhab)
            if ruling:
                result[madhab] = ruling
        return result

    def find_consensus(self, topic: str) -> bool:
        """Check if all madhabs agree on topic (ijma').

        Args:
            topic: Islamic topic

        Returns:
            True if all madhabs have same ruling
        """
        rulings_by_madhab = self.compare_madhabs(topic)
        if not rulings_by_madhab:
            return False

        ruling_values = list(rulings_by_madhab.values())
        return len(set(ruling_values)) == 1

    def register_ruling(self, madhab: str, topic: str, ruling: str) -> bool:
        """Register or update a ruling in the system.

        Args:
            madhab: School of thought
            topic: Islamic topic
            ruling: Ruling text

        Returns:
            True if successful
        """
        if madhab in self.rulings:
            self.rulings[madhab][topic] = ruling
            return True
        return False

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
