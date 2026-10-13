"""NOMOS Finance — Islamic finance screening and ethical investment analysis.

Screens financial instruments and transactions against Islamic finance
principles (riba, gharar, maysir) and multi-tradition ethics.

Usage:
    fs = FinanceScreener()
    result = fs.screen(
        instrument="conventional_bond",
        context={"interest_rate": 0.05, "purpose": "investment"}
    )
    print(result.is_halal)       # False
    print(result.violations)     # ["riba: interest-bearing instrument"]
    print(result.alternatives)   # ["sukuk", "mudarabah"]
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

# Wire to project root so nomos.* imports work
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# Optional ComplianceOS import — graceful fallback
try:
    from core.nomos.applications.complianceos import ComplianceOS
    _COMPLIANCE_AVAILABLE = True
except ImportError:
    ComplianceOS = None  # type: ignore
    _COMPLIANCE_AVAILABLE = False

# Optional EthicsCore import — graceful fallback
try:
    from core.nomos.applications.ethics_core import EthicsCore
    _ETHICS_AVAILABLE = True
except ImportError:
    EthicsCore = None  # type: ignore
    _ETHICS_AVAILABLE = False


# ── Islamic Finance Principles Knowledge Base ─────────────────────────────

# Each principle: {type, basis, description, violating_keywords, permitting_keywords}
_ISLAMIC_FINANCE_PRINCIPLES: Dict[str, Dict[str, Any]] = {
    "riba": {
        "type": "PROHIBITED",
        "arabic": "ربا",
        "basis": ["Quran 2:275", "Quran 2:276", "Quran 2:278-279", "Quran 3:130"],
        "description": (
            "Riba (usury/interest) — any predetermined, fixed return on a loan "
            "or any excess in exchange of same commodities. Strictly prohibited."
        ),
        "violating_keywords": [
            "interest", "interest_rate", "interest_bearing", "usury", "fixed_return",
            "conventional_bond", "savings_account_interest", "mortgage_interest",
            "credit_card_interest", "bank_loan_interest", "riba",
        ],
        "alternatives": ["sukuk", "mudarabah", "musharakah", "murabaha", "ijarah"],
        "quranic_verses": ["Quran 2:275 — Allah has permitted trade and forbidden riba",
                           "Quran 2:279 — If you do not desist, be warned of war from Allah"],
    },
    "gharar": {
        "type": "PROHIBITED",
        "arabic": "غرر",
        "basis": ["Hadith: Bukhari 2084 — prohibition of gharar sales"],
        "description": (
            "Gharar (excessive uncertainty/ambiguity) — transactions with "
            "undue uncertainty about subject matter, price, or delivery. Prohibited."
        ),
        "violating_keywords": [
            "uncertainty", "speculative_contract", "futures_without_underlying",
            "options_speculation", "short_selling", "naked_short", "gharar",
            "ambiguous_contract", "unknown_price",
        ],
        "alternatives": ["forward_ijarah", "salam", "istisna", "musharakah"],
        "quranic_verses": [],
    },
    "maysir": {
        "type": "PROHIBITED",
        "arabic": "ميسر",
        "basis": ["Quran 5:90", "Quran 2:219"],
        "description": (
            "Maysir (gambling/speculation) — games of chance or pure speculation "
            "where gain depends entirely on chance. Prohibited."
        ),
        "violating_keywords": [
            "gambling", "casino", "lottery", "speculation", "bet", "wagering",
            "high_frequency_trading", "purely_speculative", "maysir",
        ],
        "alternatives": ["musharakah", "mudarabah", "equity_fund"],
        "quranic_verses": ["Quran 5:90 — intoxicants, gambling, idols, divining arrows are abominations"],
    },
    "zakat": {
        "type": "OBLIGATORY",
        "arabic": "زكاة",
        "basis": ["Quran 2:43", "Quran 2:110", "Quran 9:103"],
        "description": (
            "Zakat — obligatory annual alms-giving on wealth above nisab threshold. "
            "A pillar of Islam and purification of wealth."
        ),
        "violating_keywords": [],
        "permitting_keywords": ["zakat", "alms", "charity_fund", "zakat_fund"],
        "quranic_verses": ["Quran 2:43 — Establish prayer and give zakat"],
    },
    "mudarabah": {
        "type": "PERMITTED",
        "arabic": "مضاربة",
        "basis": ["Fiqh consensus — Sahaba practice"],
        "description": (
            "Mudarabah (profit-sharing) — one party provides capital (rabb al-mal), "
            "another provides labour and expertise (mudarib). Profits shared; loss borne "
            "by capital provider only."
        ),
        "violating_keywords": [],
        "permitting_keywords": ["mudarabah", "profit_sharing", "equity_partnership"],
        "alternatives": [],
        "quranic_verses": ["Quran 73:20 — seeking the bounty of Allah (business travel)"],
    },
    "musharakah": {
        "type": "PERMITTED",
        "arabic": "مشاركة",
        "basis": ["Quran 38:24 — partners", "Fiqh consensus"],
        "description": (
            "Musharakah (partnership) — joint venture where all partners contribute "
            "capital and share profits/losses proportionally."
        ),
        "violating_keywords": [],
        "permitting_keywords": ["musharakah", "joint_venture", "partnership_fund"],
        "alternatives": [],
        "quranic_verses": ["Quran 38:24 — many partners oppress one another"],
    },
    "sukuk": {
        "type": "PERMITTED",
        "arabic": "صكوك",
        "basis": ["AAOIFI Shariah Standard No. 17", "OIC Fiqh Academy Resolution"],
        "description": (
            "Sukuk (Islamic bonds) — certificates representing proportional ownership "
            "in tangible assets, usufruct, or services. Returns linked to asset performance, "
            "not fixed interest."
        ),
        "violating_keywords": [],
        "permitting_keywords": ["sukuk", "islamic_bond", "shariah_compliant_bond"],
        "alternatives": [],
        "quranic_verses": [],
    },
    "ijarah": {
        "type": "PERMITTED",
        "arabic": "إجارة",
        "basis": ["Quran 28:26-27 — wage for work", "Fiqh consensus"],
        "description": (
            "Ijarah (leasing) — transfer of usufruct of an asset for a defined period "
            "against rental payment. Asset ownership remains with lessor."
        ),
        "violating_keywords": [],
        "permitting_keywords": ["ijarah", "islamic_lease", "shariah_compliant_lease"],
        "alternatives": [],
        "quranic_verses": ["Quran 28:26 — hire him for the best is the one you can trust"],
    },
    "murabaha": {
        "type": "PERMITTED",
        "arabic": "مرابحة",
        "basis": ["Hanafi, Maliki, Shafi'i fiqh — cost-plus sale"],
        "description": (
            "Murabaha (cost-plus sale) — seller discloses cost price and adds agreed "
            "profit margin. Bank purchases asset and sells to client at markup. "
            "Widely used in Islamic banking."
        ),
        "violating_keywords": [],
        "permitting_keywords": ["murabaha", "cost_plus_sale", "islamic_mortgage"],
        "alternatives": [],
        "quranic_verses": ["Quran 2:275 — Allah has permitted trade"],
    },
    "salam": {
        "type": "PERMITTED",
        "arabic": "سلم",
        "basis": ["Hadith: Bukhari 2240 — salam contract", "Fiqh consensus"],
        "description": (
            "Salam (forward sale) — full payment made upfront for deferred delivery "
            "of goods. Exception to general rule against selling what you don't own. "
            "Permitted for agricultural commodities."
        ),
        "violating_keywords": [],
        "permitting_keywords": ["salam", "islamic_forward", "agricultural_forward"],
        "alternatives": [],
        "quranic_verses": ["Quran 2:282 — write down debts"],
    },
}

# ── Instrument Classification ──────────────────────────────────────────────

# Instruments known to be haram
_HARAM_INSTRUMENTS: Set[str] = {
    "conventional_bond", "interest_bearing_bond", "treasury_bond",
    "savings_account", "conventional_savings", "fixed_deposit",
    "conventional_mortgage", "interest_mortgage",
    "conventional_loan", "bank_loan_interest",
    "options_speculation", "naked_option", "naked_short",
    "casino_stock", "alcohol_stock", "pork_stock",
    "weapons_of_mass_destruction_fund",
    "tobacco_stock", "pornography_stock",
}

# Instruments known to be halal
_HALAL_INSTRUMENTS: Set[str] = {
    "sukuk", "islamic_bond", "shariah_compliant_bond",
    "mudarabah", "mudarabah_fund", "profit_sharing",
    "musharakah", "joint_venture_islamic", "musharakah_fund",
    "ijarah", "ijarah_fund", "islamic_lease",
    "murabaha", "murabaha_fund", "islamic_mortgage",
    "salam", "salam_contract",
    "istisna", "istisna_contract",
    "zakat_fund", "waqf_fund", "sadaqah_fund",
    "halal_equity_fund", "islamic_equity_fund",
    "gold", "silver", "real_estate_halal",
}

# Alternative mappings: haram → [halal alternatives]
_ALTERNATIVES_MAP: Dict[str, List[str]] = {
    "conventional_bond": ["sukuk", "mudarabah", "musharakah"],
    "interest_bearing_bond": ["sukuk", "mudarabah"],
    "treasury_bond": ["sukuk", "sovereign_sukuk"],
    "savings_account": ["mudarabah_savings", "wadiah_savings"],
    "conventional_mortgage": ["murabaha_home_finance", "ijarah_wa_iqtina"],
    "conventional_loan": ["qard_hasan", "murabaha_financing"],
    "options_speculation": ["forward_ijarah", "salam"],
    "casino_stock": ["halal_equity_fund", "islamic_equity_fund"],
    "alcohol_stock": ["halal_equity_fund"],
    "tobacco_stock": ["halal_equity_fund"],
    "naked_short": ["musharakah", "mudarabah"],
    "default": ["sukuk", "mudarabah", "musharakah", "ijarah"],
}


# ── Dataclasses ────────────────────────────────────────────────────────────

@dataclass
class FinanceReport:
    """Result of an Islamic finance screening."""
    instrument: str
    is_halal: bool
    violations: List[str] = field(default_factory=list)
    alternatives: List[str] = field(default_factory=list)
    explanation: str = ""
    quranic_basis: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        import dataclasses
        return dataclasses.asdict(self)


# ── Main Class ─────────────────────────────────────────────────────────────

class FinanceScreener:
    """Islamic finance screening and ethical investment analysis engine.

    Screens instruments against:
    - Riba (interest) — PROHIBITED (Quran 2:275-279)
    - Gharar (excessive uncertainty) — PROHIBITED (hadith)
    - Maysir (gambling/speculation) — PROHIBITED (Quran 5:90)
    - Zakat — OBLIGATORY (Quran 2:43)
    - Mudarabah, Musharakah, Sukuk, Ijarah — PERMITTED
    """

    def __init__(self):
        self._principles = _ISLAMIC_FINANCE_PRINCIPLES
        self._haram_instruments = _HARAM_INSTRUMENTS
        self._halal_instruments = _HALAL_INSTRUMENTS

        if _COMPLIANCE_AVAILABLE and ComplianceOS is not None:
            try:
                self._compliance = ComplianceOS()
                self._load_compliance_norms()
                self._compliance_available = True
            except Exception:
                self._compliance = None
                self._compliance_available = False
        else:
            self._compliance = None
            self._compliance_available = False

        if _ETHICS_AVAILABLE and EthicsCore is not None:
            try:
                self._ethics_core = EthicsCore()
                self._ethics_available = True
            except Exception:
                self._ethics_core = None
                self._ethics_available = False
        else:
            self._ethics_core = None
            self._ethics_available = False

    def _load_compliance_norms(self) -> None:
        """Load Islamic finance norms into ComplianceOS."""
        self._compliance.add_norm("riba_ban", "prohibited", "action.subject == 'riba'", 1.0, "islamic")
        self._compliance.add_norm("gharar_ban", "prohibited", "action.subject == 'gharar'", 0.95, "islamic")
        self._compliance.add_norm("maysir_ban", "prohibited", "action.subject == 'maysir'", 1.0, "islamic")
        self._compliance.add_norm("sukuk_permit", "permitted", "action.subject == 'sukuk'", 0.9, "islamic")
        self._compliance.add_norm("mudarabah_permit", "permitted", "action.subject == 'mudarabah'", 0.9, "islamic")
        self._compliance.add_norm("musharakah_permit", "permitted", "action.subject == 'musharakah'", 0.9, "islamic")

    def screen(
        self,
        instrument: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> FinanceReport:
        """Screen a financial instrument against Islamic finance principles.

        Args:
            instrument: Name of the financial instrument (e.g., "conventional_bond").
            context:    Optional dict with keys like "interest_rate", "purpose",
                        "underlying_asset", "sector".

        Returns:
            FinanceReport with halal status, violations, and alternatives.
        """
        context = context or {}
        instrument_key = instrument.lower().replace(" ", "_").replace("-", "_")

        # 1. Check known haram instruments
        violations: List[str] = []
        quranic_basis: List[str] = []

        is_known_haram = instrument_key in self._haram_instruments
        is_known_halal = instrument_key in self._halal_instruments

        # 2. Scan context for principle violations
        if context.get("interest_rate") or context.get("interest"):
            violations.append("riba: instrument involves interest/usury (Quran 2:275)")
            quranic_basis.extend(self._principles["riba"]["quranic_verses"])

        if context.get("gambling") or context.get("casino"):
            violations.append("maysir: instrument involves gambling/speculation (Quran 5:90)")
            quranic_basis.extend(self._principles["maysir"]["quranic_verses"])

        if context.get("excessive_uncertainty") or context.get("gharar"):
            violations.append("gharar: instrument involves excessive uncertainty")

        # 3. Keyword scan across principles
        for principle_name, principle in self._principles.items():
            if principle["type"] == "PROHIBITED":
                for kw in principle.get("violating_keywords", []):
                    if kw in instrument_key:
                        violation_msg = f"{principle_name}: {principle['description'][:80]}..."
                        if violation_msg not in violations:
                            violations.append(violation_msg)
                        for verse in principle.get("quranic_verses", []):
                            if verse not in quranic_basis:
                                quranic_basis.append(verse)

        # 4. Check sector exclusions
        excluded_sectors = {"alcohol", "tobacco", "pork", "weapons", "gambling", "pornography"}
        sector = context.get("sector", "").lower()
        if sector in excluded_sectors:
            violations.append(f"sector_exclusion: {sector} sector is prohibited in Islamic finance")
            quranic_basis.append("Quran 5:90 / 2:173 — prohibited substances and activities")

        # 5. Determine halal status
        if is_known_halal and not violations:
            is_halal = True
        elif is_known_haram or violations:
            is_halal = False
        else:
            # Unknown instrument — check for permitting keywords
            is_halal = self._check_permitting_keywords(instrument_key)
            if not is_halal and not violations:
                # Default: undetermined, flag as requiring review
                violations.append("unknown: instrument not in Islamic finance database — requires Shariah review")
                is_halal = False

        # Add riba violation for known haram instruments if not already flagged
        if is_known_haram and not violations:
            violations.append("riba: this instrument category is interest-bearing or otherwise impermissible")
            quranic_basis.extend(self._principles["riba"]["quranic_verses"])

        # 6. Get alternatives
        alternatives = self._get_alternatives(instrument_key, violations)

        # 7. Build explanation
        explanation = self._build_explanation(instrument, instrument_key, is_halal, violations)

        # 8. Add Zakat reference for halal instruments
        if is_halal and not quranic_basis:
            quranic_basis.append("Quran 2:275 — Allah has permitted trade and forbidden riba")

        return FinanceReport(
            instrument=instrument,
            is_halal=is_halal,
            violations=violations,
            alternatives=alternatives,
            explanation=explanation,
            quranic_basis=quranic_basis,
        )

    def get_halal_alternatives(self, instrument: str) -> List[str]:
        """Return halal alternatives for a given instrument."""
        instrument_key = instrument.lower().replace(" ", "_").replace("-", "_")
        return _ALTERNATIVES_MAP.get(instrument_key, _ALTERNATIVES_MAP["default"])

    def list_permitted_instruments(self) -> List[str]:
        """Return list of known halal instruments."""
        return sorted(self._halal_instruments)

    def get_principle(self, principle_name: str) -> Optional[Dict[str, Any]]:
        """Return details of an Islamic finance principle."""
        return self._principles.get(principle_name.lower())

    # ── Private helpers ────────────────────────────────────────────────────

    def _check_permitting_keywords(self, instrument_key: str) -> bool:
        """Check if instrument matches any permitting keywords."""
        for principle in self._principles.values():
            for kw in principle.get("permitting_keywords", []):
                if kw in instrument_key or instrument_key in kw:
                    return principle["type"] == "PERMITTED"
        return False

    def _get_alternatives(self, instrument_key: str, violations: List[str]) -> List[str]:
        """Get halal alternatives based on instrument and violations."""
        # Direct alternatives from map
        if instrument_key in _ALTERNATIVES_MAP:
            return _ALTERNATIVES_MAP[instrument_key]

        # Derive alternatives from violations
        alts: List[str] = []
        if any("riba" in v for v in violations):
            alts.extend(self._principles["riba"]["alternatives"])
        if any("maysir" in v for v in violations):
            alts.extend(self._principles["maysir"]["alternatives"])
        if any("gharar" in v for v in violations):
            alts.extend(self._principles["gharar"]["alternatives"])

        if alts:
            # Deduplicate preserving order
            seen: Set[str] = set()
            unique_alts = []
            for a in alts:
                if a not in seen:
                    seen.add(a)
                    unique_alts.append(a)
            return unique_alts

        # Fallback
        return _ALTERNATIVES_MAP["default"]

    def _build_explanation(
        self,
        instrument: str,
        instrument_key: str,
        is_halal: bool,
        violations: List[str],
    ) -> str:
        if is_halal:
            principle_name = self._get_matching_principle(instrument_key)
            if principle_name:
                principle = self._principles[principle_name]
                return (
                    f"{instrument} is a Shariah-compliant instrument. "
                    f"{principle['description']}"
                )
            return (
                f"{instrument} is considered halal (permissible) under Islamic finance principles. "
                "No riba, gharar, or maysir detected."
            )
        else:
            violation_summary = "; ".join(v.split(":")[0] for v in violations[:3])
            return (
                f"{instrument} is not Shariah-compliant. "
                f"Violations detected: {violation_summary}. "
                "Islamic finance requires avoidance of riba (interest), gharar (uncertainty), "
                "and maysir (gambling/speculation). "
                "Consider Shariah-compliant alternatives such as sukuk, mudarabah, or musharakah."
            )

    def _get_matching_principle(self, instrument_key: str) -> Optional[str]:
        """Find which principle an instrument aligns with."""
        for name, principle in self._principles.items():
            for kw in principle.get("permitting_keywords", []):
                if kw in instrument_key or instrument_key in kw:
                    return name
        return None

    def __repr__(self) -> str:
        return (
            f"FinanceScreener("
            f"principles={len(self._principles)}, "
            f"halal_instruments={len(self._halal_instruments)})"
        )


__all__ = ["FinanceScreener", "FinanceReport"]
