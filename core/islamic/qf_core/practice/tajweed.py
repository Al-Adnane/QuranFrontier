"""Tajweed — noon sakinah / tanwin rules as a deterministic automaton.

PRACTICE. The four rules (izhar, idgham, iqlab, ikhfa) are exact
phonological transitions codified in classical ilm al-tajweed. Given
noon sakinah or tanwin followed by any Arabic letter, the rule is fully
determined — a finite-state function, which is why recitation-checking
software can exist at all.
"""
from typing import Dict

IZHAR = set("ءهعحغخ")                 # throat letters
IDGHAM_GHUNNAH = set("ينمو")          # yarmaloon with nasalisation
IDGHAM_NO_GHUNNAH = set("رل")
IQLAB = set("ب")

ARABIC_LETTERS = set("ءابتثجحخدذرزسشصضطظعغفقكلمنهوي")


class TajweedNoonSakin:
    kind = "PRACTICE"
    source = "Classical ilm al-tajweed (tartil, Quran 73:4)"

    def compute(self, next_letter: str) -> Dict:
        if len(next_letter) != 1 or next_letter not in ARABIC_LETTERS:
            raise ValueError(f"expected a single Arabic letter, got {next_letter!r}")

        if next_letter in IZHAR:
            rule, desc = "izhar", "clear pronunciation of the noon"
        elif next_letter in IDGHAM_GHUNNAH:
            rule, desc = "idgham_with_ghunnah", "merge into next letter with nasalisation"
        elif next_letter in IDGHAM_NO_GHUNNAH:
            rule, desc = "idgham_without_ghunnah", "merge into next letter, no nasalisation"
        elif next_letter in IQLAB:
            rule, desc = "iqlab", "convert noon to meem before ba"
        else:
            rule, desc = "ikhfa", "conceal the noon with light nasalisation"

        return {"next_letter": next_letter, "rule": rule,
                "description": desc, "source": self.source}

    def verify(self) -> bool:
        assert self.compute("ه")["rule"] == "izhar"
        assert self.compute("ي")["rule"] == "idgham_with_ghunnah"
        assert self.compute("ر")["rule"] == "idgham_without_ghunnah"
        assert self.compute("ب")["rule"] == "iqlab"
        assert self.compute("ت")["rule"] == "ikhfa"
        # The five rule classes partition all 29 letters — totality check
        classes = {self.compute(c)["rule"] for c in ARABIC_LETTERS}
        assert classes == {"izhar", "idgham_with_ghunnah",
                           "idgham_without_ghunnah", "iqlab", "ikhfa"}
        return True
