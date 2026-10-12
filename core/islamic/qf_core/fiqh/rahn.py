"""Rahn — collateral pledge validity.

RULE. Sources: Quran 2:283 ("pledges in hand", rihanun maqbudah);
Bukhari 2916 (the Prophet pledged his armour in settled residence).
Three literal conditions: debt within collateral value, possession with
creditor or neutral custodian (qabd), and no creditor benefit from the
pledged asset (any benefit is riba).
"""
from typing import Dict

VALID_POSSESSION = {"creditor", "custodian"}


class Rahn:
    kind = "RULE"
    source = "Quran 2:283; Bukhari 2916"

    def compute(self, debt: float, collateral_value: float,
                possession: str, creditor_benefit: float = 0.0) -> Dict:
        if debt <= 0 or collateral_value <= 0:
            raise ValueError("debt and collateral_value must be positive")
        if creditor_benefit < 0:
            raise ValueError("creditor_benefit cannot be negative")

        ltv = debt / collateral_value
        secured = ltv <= 1.0
        qabd = possession in VALID_POSSESSION
        riba_flag = creditor_benefit > 0
        valid = secured and qabd and not riba_flag

        failures = []
        if not secured:
            failures.append(f"LTV {ltv:.2%} exceeds 100% — collateral insufficient")
        if not qabd:
            failures.append("qabd not satisfied — possession must be with "
                            "creditor or custodian (2:283 'maqbudah')")
        if riba_flag:
            failures.append(f"creditor benefit {creditor_benefit} from pledge is riba")

        return {
            "ltv": round(ltv, 6),
            "secured": secured,
            "qabd": qabd,
            "riba_flag": riba_flag,
            "valid": valid,
            "failures": failures,
            "source": self.source,
        }

    def verify(self) -> bool:
        ok = self.compute(80_000, 100_000, "creditor")
        assert ok["valid"] and not ok["failures"]
        bad = self.compute(120_000, 100_000, "debtor", creditor_benefit=500)
        assert not bad["valid"] and len(bad["failures"]) == 3
        return True
