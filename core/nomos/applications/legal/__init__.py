"""NOMOS Legal — Multi-jurisdictional legal reasoning engine.

Analyzes legal questions across Islamic, civil, and common law frameworks.
Uses NormativeEngine for deontic queries and ComplianceOS for norm checking.

Usage:
    lc = LegalConsultant()
    result = lc.analyze(
        action="charging_interest",
        jurisdiction="islamic",
        context={"transaction_type": "loan", "rate": 0.05}
    )
    print(result.legal_status)   # "PROHIBITED"
    print(result.explanation)
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

# Wire to project root so nomos.* imports work
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# Optional NormativeEngine import — graceful fallback
try:
    from core.nomos.applications.normative_engine import NormativeEngine, NormativeResult
    _NORMATIVE_AVAILABLE = True
except ImportError:
    NormativeEngine = None  # type: ignore
    NormativeResult = None  # type: ignore
    _NORMATIVE_AVAILABLE = False

# Optional ComplianceOS import — graceful fallback
try:
    from core.nomos.applications.complianceos import ComplianceOS
    _COMPLIANCE_AVAILABLE = True
except ImportError:
    ComplianceOS = None  # type: ignore
    _COMPLIANCE_AVAILABLE = False


# ── Pre-built Norm Definitions ─────────────────────────────────────────────

# Format: (norm_id, deontic_type, action, jurisdiction, strength, conditions)
_NORM_DEFINITIONS = [
    # ── Islamic Jurisdiction ─────────────────────────────────────────────
    ("riba_ban", "prohibited", "charging_interest", "islamic", 1.0,
     ["applies to all interest-bearing transactions",
      "includes riba al-fadl and riba al-nasi'ah"]),
    ("riba_ban_2", "prohibited", "interest_bearing_loan", "islamic", 1.0,
     ["includes all forms of usury", "Quran 2:275-279"]),
    ("zakat_obligation", "obligatory", "zakat", "islamic", 1.0,
     ["obligatory for Muslims meeting nisab threshold",
      "annual obligation on wealth"]),
    ("trade_permitted", "permitted", "trade", "islamic", 0.9,
     ["must be free of gharar (uncertainty)",
      "must be free of maysir (gambling)",
      "Quran 2:275 — Allah has permitted trade"]),
    ("honest_trade", "permitted", "honest_trade", "islamic", 0.95,
     ["free of deception, fraud, and gharar"]),
    ("alcohol_prohibited", "prohibited", "alcohol", "islamic", 1.0,
     ["Quran 5:90 — intoxicants are forbidden"]),
    ("pork_prohibited", "prohibited", "pork", "islamic", 1.0,
     ["Quran 2:173 — pork is forbidden"]),
    ("marriage_regulated", "permitted", "marriage", "islamic", 0.9,
     ["between eligible Muslim adults", "with wali (guardian) for bride",
      "requires mahr (dower)", "maximum 4 wives with equal treatment"]),
    ("divorce_regulated", "permitted", "divorce", "islamic", 0.7,
     ["makruh (discouraged) but permitted", "talaq rules apply"]),
    ("gambling_prohibited", "prohibited", "gambling", "islamic", 1.0,
     ["Quran 5:90 — maysir is forbidden"]),
    ("gharar_prohibited", "prohibited", "gharar_transaction", "islamic", 0.95,
     ["excessive uncertainty in contracts is forbidden",
      "includes futures speculation without underlying asset"]),
    ("contracts_regulated", "permitted", "contracts", "islamic", 0.8,
     ["bilateral consent required", "no gharar", "no riba",
      "consideration must be lawful"]),
    ("waqf_permitted", "permitted", "waqf", "islamic", 0.9,
     ["endowment for charitable purposes", "irrevocable dedication"]),

    # ── EU Jurisdiction ──────────────────────────────────────────────────
    ("gdpr_consent", "obligatory", "personal_data_collection", "EU", 1.0,
     ["explicit consent required under GDPR Art. 6",
      "right to withdraw consent at any time",
      "data minimisation principle applies"]),
    ("gdpr_biometric", "prohibited", "biometric_data_collection", "EU", 1.0,
     ["GDPR Art. 9 — special category data",
      "prohibited without explicit consent and legitimate basis",
      "subject to national derogations"]),
    ("gdpr_right_erasure", "obligatory", "right_to_erasure", "EU", 0.95,
     ["GDPR Art. 17 — right to be forgotten",
      "applies when data no longer necessary",
      "exceptions for public interest"]),
    ("eu_digital_services", "obligatory", "content_moderation", "EU", 0.85,
     ["Digital Services Act — systemic risk assessment",
      "applies to very large online platforms (VLOP)"]),

    # ── General (cross-jurisdictional) ────────────────────────────────────
    ("fraud_prohibited", "prohibited", "fraud", "general", 1.0,
     ["universal prohibition on deception",
      "voids contracts in all jurisdictions"]),
    ("honest_trade_general", "permitted", "honest_trade", "general", 0.9,
     ["fair exchange of goods/services",
      "transparent pricing", "no deceptive practices"]),
    ("contracts_general", "permitted", "contracts", "general", 0.8,
     ["mutual consent", "consideration", "capacity",
      "legality of object"]),
    ("theft_prohibited", "prohibited", "theft", "general", 1.0,
     ["prohibition on taking another's property without consent"]),
    ("murder_prohibited", "prohibited", "murder", "general", 1.0,
     ["prohibition on unlawful taking of life"]),

    # ── US Jurisdiction ──────────────────────────────────────────────────
    ("us_sec_fraud", "prohibited", "securities_fraud", "US", 1.0,
     ["Securities Exchange Act 1934, Section 10(b)",
      "SEC Rule 10b-5 — anti-fraud provisions"]),
    ("us_antitrust", "prohibited", "price_fixing", "US", 1.0,
     ["Sherman Antitrust Act, Section 1"]),

    # ── Civil Law (general civil) ─────────────────────────────────────────
    ("contract_formation", "permitted", "contract_formation", "civil", 0.85,
     ["offer, acceptance, consideration, capacity",
      "object must be lawful and possible"]),
]


# ── Dataclasses ────────────────────────────────────────────────────────────

@dataclass
class LegalReport:
    """Result of a legal analysis."""
    action: str
    jurisdiction: str
    legal_status: str               # PROHIBITED/OBLIGATORY/PERMITTED/DISCOURAGED/UNDETERMINED
    triggered_norms: List[str] = field(default_factory=list)
    explanation: str = ""
    conditions: List[str] = field(default_factory=list)
    confidence: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        import dataclasses
        return dataclasses.asdict(self)


# ── Main Class ─────────────────────────────────────────────────────────────

class LegalConsultant:
    """Multi-jurisdictional legal reasoning engine.

    Pre-loads norms for:
    - Islamic jurisdiction: riba, zakat, trade, alcohol, pork, marriage
    - EU jurisdiction: GDPR consent, biometric data
    - General: fraud, honest trade, contracts
    - US jurisdiction: securities, antitrust
    """

    def __init__(self):
        if _NORMATIVE_AVAILABLE and NormativeEngine is not None:
            try:
                self._engine = NormativeEngine()
                self._load_norms()
                self._engine_available = True
            except Exception:
                self._engine = None
                self._engine_available = False
                self._fallback_norms = _NORM_DEFINITIONS
        else:
            self._engine = None
            self._engine_available = False
            self._fallback_norms = _NORM_DEFINITIONS

        if _COMPLIANCE_AVAILABLE and ComplianceOS is not None:
            try:
                self._compliance = ComplianceOS()
                self._compliance_available = True
            except Exception:
                self._compliance = None
                self._compliance_available = False
        else:
            self._compliance = None
            self._compliance_available = False

    def _load_norms(self) -> None:
        """Load all pre-defined norms into the NormativeEngine."""
        for norm_id, deontic_type, action, jurisdiction, strength, conditions in _NORM_DEFINITIONS:
            self._engine.add_norm(
                norm_id=norm_id,
                deontic_type=deontic_type,
                action=action,
                jurisdiction=jurisdiction,
                strength=strength,
                conditions=conditions,
            )

    def analyze(
        self,
        action: str,
        jurisdiction: str = "general",
        context: Optional[Dict[str, Any]] = None,
    ) -> LegalReport:
        """Analyze the legal status of an action under a jurisdiction.

        Args:
            action:       The action to analyze (e.g., "charging_interest").
            jurisdiction: Jurisdiction (e.g., "islamic", "EU", "general", "US").
            context:      Optional dict with additional context.

        Returns:
            LegalReport with legal status, triggered norms, and explanation.
        """
        context = context or {}
        action_key = action.lower().replace(" ", "_").replace("-", "_")
        juris_key = jurisdiction.lower() if jurisdiction != "EU" else "EU"

        if self._engine_available and self._engine is not None:
            return self._analyze_with_engine(action_key, juris_key, context, action, jurisdiction)
        else:
            return self._analyze_fallback(action_key, juris_key, context, action, jurisdiction)

    def _analyze_with_engine(
        self,
        action_key: str,
        juris_key: str,
        context: Dict[str, Any],
        original_action: str,
        original_jurisdiction: str,
    ) -> LegalReport:
        """Analyze using NormativeEngine."""
        result = self._engine.query(
            action=action_key,
            jurisdiction=juris_key,
            context=context,
        )

        return LegalReport(
            action=original_action,
            jurisdiction=original_jurisdiction,
            legal_status=result.status,
            triggered_norms=result.triggered_norms,
            explanation=result.explanation,
            conditions=result.conditions,
            confidence=result.confidence,
        )

    def _analyze_fallback(
        self,
        action_key: str,
        juris_key: str,
        context: Dict[str, Any],
        original_action: str,
        original_jurisdiction: str,
    ) -> LegalReport:
        """Fallback analysis using local norm definitions without NormativeEngine."""
        matching_norms = []

        for norm_id, deontic_type, norm_action, norm_jurisdiction, strength, conditions in _NORM_DEFINITIONS:
            if norm_action != action_key:
                continue
            if (
                norm_jurisdiction == juris_key
                or norm_jurisdiction == "general"
                or juris_key == "general"
            ):
                matching_norms.append((norm_id, deontic_type, strength, conditions))

        if not matching_norms:
            return LegalReport(
                action=original_action,
                jurisdiction=original_jurisdiction,
                legal_status="UNDETERMINED",
                triggered_norms=[],
                explanation=f"No norms found for action '{original_action}' under jurisdiction '{original_jurisdiction}'.",
                conditions=[],
                confidence=0.0,
            )

        # Priority: prohibited > obligatory > recommended > permitted > discouraged
        _PRIORITY = {
            "discouraged": 1, "permitted": 2, "recommended": 3,
            "obligatory": 4, "prohibited": 5,
        }
        winning = max(matching_norms, key=lambda x: (_PRIORITY.get(x[1], 0), x[2]))
        norm_id, deontic_type, strength, conditions = winning

        status_map = {
            "prohibited": "PROHIBITED",
            "obligatory": "OBLIGATORY",
            "recommended": "RECOMMENDED",
            "permitted": "PERMITTED",
            "discouraged": "DISCOURAGED",
        }
        legal_status = status_map.get(deontic_type, "UNDETERMINED")

        triggered_ids = [n[0] for n in matching_norms]
        all_conditions: List[str] = []
        for _, _, _, conds in matching_norms:
            all_conditions.extend(conds)

        explanation = (
            f"Action '{original_action}' in jurisdiction '{original_jurisdiction}' is "
            f"{legal_status} (norm: {norm_id}, strength={strength:.2f}). "
            f"{len(matching_norms)} norm(s) matched."
        )
        confidence = min(1.0, strength * (1.0 - 0.1 * max(0, len(matching_norms) - 1)))

        return LegalReport(
            action=original_action,
            jurisdiction=original_jurisdiction,
            legal_status=legal_status,
            triggered_norms=triggered_ids,
            explanation=explanation,
            conditions=all_conditions,
            confidence=round(confidence, 4),
        )

    def list_jurisdictions(self) -> List[str]:
        """Return list of available jurisdictions."""
        return ["islamic", "EU", "general", "US", "civil"]

    def get_norms_for_jurisdiction(self, jurisdiction: str) -> List[Dict[str, Any]]:
        """Return all norms for a given jurisdiction."""
        result = []
        for norm_id, deontic_type, action, norm_jurisdiction, strength, conditions in _NORM_DEFINITIONS:
            if norm_jurisdiction == jurisdiction or jurisdiction == "general":
                result.append({
                    "norm_id": norm_id,
                    "deontic_type": deontic_type,
                    "action": action,
                    "jurisdiction": norm_jurisdiction,
                    "strength": strength,
                    "conditions": conditions,
                })
        return result

    def __repr__(self) -> str:
        return f"LegalConsultant(norms={len(_NORM_DEFINITIONS)}, engine={self._engine_available})"


__all__ = ["LegalConsultant", "LegalReport"]
