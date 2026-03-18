"""
Consensus Migrator

Migrates scholarly_consensus.json → v2 with corrected classifications
and fixes for false consensus claims.
"""

import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
from .schema import ConsensusRecord, ConsensusLevel


class ConsensusMigrator:
    """Migrates and corrects consensus data."""

    def __init__(self, input_file: str, output_file: str):
        self.input_file = Path(input_file)
        self.output_file = Path(output_file)
        self.corrections: List[Dict] = []
        self.audit_log: List[Dict] = []

    def migrate(self) -> bool:
        """
        Execute migration from v1 to v2.

        Returns:
            True if successful, False otherwise
        """
        try:
            # Load v1 data
            with open(self.input_file, 'r') as f:
                v1_data = json.load(f)

            # Correct known false claims
            v2_data = self._correct_false_claims(v1_data)

            # Write v2 data
            with open(self.output_file, 'w') as f:
                json.dump(v2_data, f, indent=2, ensure_ascii=False)

            # Log migration
            self._log_migration()

            return True
        except Exception as e:
            print(f"Migration failed: {e}")
            return False

    def _correct_false_claims(self, v1_data: Dict) -> Dict:
        """
        Apply corrections to false consensus claims.

        Corrections:
        1. Q51:47 (cosmic expansion): ijma_unanimous → unproven_modern
        2. Q23:12-14 (embryology): document competing positions
        3. Madhab universality claims: reclassify as scholarly_disagreement
        """
        v2_data = {
            'metadata': {
                'version': 2,
                'migrated_date': datetime.now().isoformat(),
                'schema': 'scholarly_consensus_v2',
            },
            'principles': {},
        }

        principles = v1_data.get('principles', {})

        for claim_id, claim in principles.items():
            corrected_claim = claim.copy()

            # Correction 1: Q51:47 (Cosmic Expansion)
            if claim_id == "PHYS_003" or "expanding_universe" in claim.get("concept", "").lower():
                corrected_claim = self._correct_cosmic_expansion(claim)
                self.corrections.append({
                    'claim_id': claim_id,
                    'reason': 'Cosmic expansion is modern science, not ijma',
                    'from': 'ijma_unanimous',
                    'to': 'unproven_modern',
                })

            # Correction 2: Q23:12-14 (Embryology)
            elif "embryology" in claim.get("concept", "").lower():
                corrected_claim = self._correct_embryology(claim)
                self.corrections.append({
                    'claim_id': claim_id,
                    'reason': 'Mudgha interpretation has competing positions',
                    'action': 'Document competing positions',
                })

            # Correction 3: Madhab Claims
            elif "madhab" in claim.get("concept", "").lower():
                corrected_claim = self._correct_madhab_claim(claim)
                self.corrections.append({
                    'claim_id': claim_id,
                    'reason': 'Different madhabs disagree - not consensus',
                    'from': 'scholarly_consensus',
                    'to': 'scholarly_disagreement',
                })

            # Mark all for Ansari review
            corrected_claim['ansari_review_required'] = True

            v2_data['principles'][claim_id] = corrected_claim

        return v2_data

    def _correct_cosmic_expansion(self, claim: Dict) -> Dict:
        """Correct cosmic expansion claim (Q51:47)."""
        corrected = claim.copy()
        corrected['consensus_level'] = ConsensusLevel.MODERN_INTERPRETATION.value
        corrected['description'] = (
            "The universe is expanding. This is modern astrophysical consensus "
            "(1920s onward), not classical Islamic consensus. Classical scholars "
            "did not discuss cosmic expansion."
        )
        corrected['competing_positions'] = [
            "Some classical scholars discussed cosmic creation but not expansion",
            "Modern physics demonstrates metric expansion of spacetime",
        ]
        corrected['confidence_score'] = 0.1  # Not ijma, modern science only
        return corrected

    def _correct_embryology(self, claim: Dict) -> Dict:
        """Correct embryology claim (Q23:12-14)."""
        corrected = claim.copy()
        corrected['consensus_level'] = ConsensusLevel.SCHOLARLY_DISAGREEMENT.value
        corrected['description'] = (
            "Islamic scholars have differing interpretations of the Quranic "
            "description of fetal development (mudgha). Classical tafsir contains "
            "multiple valid interpretations."
        )
        corrected['competing_positions'] = [
            "Mudgha interpreted as unformed/shapeless stage (classical consensus)",
            "Modern embryology identifies this with stage of organ formation",
            "Some scholars see alignment with modern biology",
            "Others emphasize the non-literal nature of Quranic description",
        ]
        corrected['classical_sources'] = [
            "Al-Tabari, Tafsir Al-Tabari (Q23:12-14)",
            "Ibn Kathir, Tafsir Ibn Kathir (Q23:12-14)",
            "Al-Qurtubi, Al-Jami' li-Ahkam Al-Quran (Q23:12-14)",
        ]
        corrected['confidence_score'] = 0.3  # Significant disagreement
        return corrected

    def _correct_madhab_claim(self, claim: Dict) -> Dict:
        """Correct madhab universality claims."""
        corrected = claim.copy()
        corrected['consensus_level'] = ConsensusLevel.SCHOLARLY_DISAGREEMENT.value
        corrected['description'] = (
            "Islamic schools of jurisprudence (madhabs) have legitimate differences. "
            "Each madhab is valid with its own methodology and interpretations."
        )
        corrected['competing_positions'] = [
            "Hanafi school positions",
            "Maliki school positions",
            "Shafi'i school positions",
            "Hanbali school positions",
            "Other valid schools and interpretations",
        ]
        corrected['confidence_score'] = 0.4  # Multiple valid positions
        return corrected

    def _log_migration(self) -> None:
        """Log migration details."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'source': str(self.input_file),
            'destination': str(self.output_file),
            'corrections_applied': len(self.corrections),
            'details': self.corrections,
        }
        self.audit_log.append(log_entry)

    def get_audit_log(self) -> List[Dict]:
        """Get audit log of all migrations and corrections."""
        return self.audit_log
