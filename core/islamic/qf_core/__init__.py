"""qf_core — the defensible core of QuranFrontier.

Every module here passes one of two tests:
  RULE:     the formula is derived from Quran/hadith text itself
            (remove the source and the algorithm has no basis), or
  PRACTICE: established science applied to a real Islamic practice
            (the practice is the reason the computation exists).

Nothing here is a metaphor. No verse-labelled physics. No retrofits.
"""

from core.islamic.qf_core.fiqh.faraid import Faraid
from core.islamic.qf_core.fiqh.kaffara import Kaffara
from core.islamic.qf_core.fiqh.gharar import Gharar
from core.islamic.qf_core.fiqh.zakat import Zakat
from core.islamic.qf_core.fiqh.rahn import Rahn
from core.islamic.qf_core.practice.qibla import Qibla
from core.islamic.qf_core.practice.tajweed import TajweedNoonSakin
from core.islamic.qf_core.practice.crowd import HajjCrowd
from core.islamic.qf_core.practice.adhan import AdhanCoverage
from core.islamic.qf_core.practice.fasting import FastingMetabolism
from core.islamic.qf_core.verify.qiraat_bft import QiraatTransmission
from core.islamic.qf_core.verify.halocline import HaloclineBarrier
from core.islamic.qf_core.verify.honey import HoneyAntimicrobial

REGISTRY = {
    "faraid": Faraid,
    "kaffara": Kaffara,
    "gharar": Gharar,
    "zakat": Zakat,
    "rahn": Rahn,
    "qibla": Qibla,
    "tajweed": TajweedNoonSakin,
    "hajj_crowd": HajjCrowd,
    "adhan": AdhanCoverage,
    "fasting": FastingMetabolism,
    "qiraat": QiraatTransmission,
    "halocline": HaloclineBarrier,
    "honey": HoneyAntimicrobial,
}

__version__ = "1.0.0"
__all__ = ["REGISTRY", *[c.__name__ for c in REGISTRY.values()]]
