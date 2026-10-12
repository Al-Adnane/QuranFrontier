"""Kaffara — expiation with capability-gated substitution chains.

RULE. Sources: Quran 5:89 (broken oath), 58:3-4 (zihar), 4:92
(accidental homicide). Each verse orders the tiers explicitly and gates
the fallback on inability: "fa-man lam yajid" — whoever cannot find the
means. The algorithm is the verse.
"""
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Tier:
    action: str
    resource: str
    required: int


CHAINS: Dict[str, Dict] = {
    "oath": {
        "source": "Quran 5:89",
        "primary": [
            Tier("feed_ten_poor", "food_units", 10),
            Tier("clothe_ten_poor", "clothing_units", 10),
            Tier("free_slave", "slaves_owned", 1),
        ],
        "fallback": Tier("fast_three_days", "fasting_days", 3),
        "primary_is_choice": True,   # 5:89 'aw' — jurists differ takhyir/tartib
    },
    "zihar": {
        "source": "Quran 58:3-4",
        "primary": [
            Tier("free_slave", "slaves_owned", 1),
            Tier("fast_two_months_consecutive", "consecutive_fasting_days", 60),
        ],
        "fallback": Tier("feed_sixty_poor", "food_units", 60),
        "primary_is_choice": False,  # 58:3-4 is explicitly sequential
    },
    "homicide_accidental": {
        "source": "Quran 4:92",
        "primary": [
            Tier("free_believing_slave", "slaves_owned", 1),
        ],
        "fallback": Tier("fast_two_months_consecutive", "consecutive_fasting_days", 60),
        "primary_is_choice": False,
    },
}


class Kaffara:
    kind = "RULE"
    source = "Quran 5:89, 58:3-4, 4:92"

    def compute(self, kaffara_type: str, resources: Dict[str, int]) -> Dict:
        if kaffara_type not in CHAINS:
            raise ValueError(f"unknown kaffara type: {kaffara_type!r}; "
                             f"expected one of {sorted(CHAINS)}")
        chain = CHAINS[kaffara_type]

        def affordable(t: Tier) -> bool:
            return resources.get(t.resource, 0) >= t.required

        affordable_primary = [t for t in chain["primary"] if affordable(t)]
        if affordable_primary:
            prescribed = affordable_primary[0]
            fallback_used = False
        else:
            prescribed = chain["fallback"]
            fallback_used = True

        return {
            "type": kaffara_type,
            "prescribed": prescribed.action,
            "requires": {prescribed.resource: prescribed.required},
            "fallback_used": fallback_used,
            "affordable_primary_tiers": [t.action for t in affordable_primary],
            "primary_is_choice": chain["primary_is_choice"],
            "source": chain["source"],
        }

    def verify(self) -> bool:
        # Rich person breaking an oath: first tier applies
        r = self.compute("oath", {"food_units": 20, "clothing_units": 0,
                                  "slaves_owned": 0, "fasting_days": 30})
        assert r["prescribed"] == "feed_ten_poor" and not r["fallback_used"]
        # Destitute person: fallback unlocks only when nothing else affordable
        r = self.compute("oath", {"food_units": 3, "clothing_units": 2,
                                  "slaves_owned": 0, "fasting_days": 30})
        assert r["prescribed"] == "fast_three_days" and r["fallback_used"]
        # Zihar order is sequential: slave before fasting
        r = self.compute("zihar", {"slaves_owned": 1,
                                   "consecutive_fasting_days": 60})
        assert r["prescribed"] == "free_slave"
        return True
