"""The root-level mathematical rendering — the same algebra, one level up.

The model translates a verse into mathematics at the LETTER level: ν: Text → Σ₂₈*,
π: Σ₂₈* → ℕ²⁸, S_letter = (ℓ, α) = L·π(ν(a)), and the order-sensitive lift Φ_n.

But the letter level carries only form. Word boundaries are discarded by ν, and the
morphology we retrieved — roots, lemmas, stems — sits beside the model as an annotation
rather than inside it. So the mathematical translation stops exactly where lexical
meaning starts: at the root.

This module lifts the same construction to the morphological level:

    ρ : Text → R*          the ordered root sequence (from morphology)
    π_R : R* → ℕ^|R|       the root Parikh vector over the 1,642-root inventory
    Φ₂^R : root bigrams     the morphological analogue of the n-gram lift

The theorems transfer unchanged, because the construction is the same: π_R is a monoid
homomorphism on root sequences, and the root bigram map is order-sensitive with the same
sliding-window structure as Φ_n. What does NOT transfer is Abjad — that is a letter-level
scribal notation, and inventing a weight vector for roots would be fabrication.

Absence is handled as everywhere else: a word with no retrieved root contributes nothing
to ρ, and a verse with no roots yields an empty vector rather than a guessed one.
"""
from __future__ import annotations

import collections
import hashlib
import json
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


def root_sequence(words: Sequence[Dict[str, Any]]) -> List[str]:
    """The ORDERED root sequence of a verse, from its morphology words.

    Words without a retrieved root are skipped — never assigned one.
    """
    return [w["root"] for w in (words or []) if w.get("root")]


def root_parikh(seq: Sequence[str]) -> Dict[str, int]:
    """π_R — the root-count vector (sparse over the root inventory)."""
    return dict(collections.Counter(seq))


def root_bigrams(seq: Sequence[str]) -> Dict[str, int]:
    """Order-sensitive root structure: adjacent root pairs."""
    return dict(collections.Counter(f"{a}|{b}" for a, b in zip(seq, seq[1:])))


def _digest(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def root_profile(words: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The root-level rendering of one verse."""
    seq = root_sequence(words)
    if not seq:
        return {"defined": False, "reason": "no retrieved roots (non-lexical or unfetched)",
                "rootTokens": 0}
    parikh = root_parikh(seq)
    grams = root_bigrams(seq)
    return {
        "defined": True,
        "rootTokens": len(seq),                 # the analogue of ℓ at the root level
        "distinctRoots": len(parikh),
        "rootParikhDigest": _digest(parikh),
        "rootBigramDigest": _digest(grams),
        "rootBigrams": len(grams),
        "sequence": seq,
        "note": ("π_R is a monoid homomorphism on root sequences, exactly as π is on "
                 "letters; the root bigram map is the morphological analogue of Φ_n. "
                 "Abjad has no root-level counterpart and is not invented here."),
    }


def anagram_classes(verse_rootseq: Dict[str, List[str]]) -> Dict[str, Any]:
    """Verses sharing a root MULTISET — morphological anagrams.

    The root Parikh vector is order-invariant, so it conflates verses built from the same
    roots in a different order. That is a real, measurable property of the corpus, and the
    root bigram digest is what separates them — the same relationship ℓ/α has to Φ_n at
    the letter level.
    """
    by_rootvec: Dict[str, List[str]] = collections.defaultdict(list)
    by_bigram: Dict[str, List[str]] = collections.defaultdict(list)
    for vk, seq in verse_rootseq.items():
        if seq:
            by_rootvec[_digest(root_parikh(seq))].append(vk)
            by_bigram[_digest(root_bigrams(seq))].append(vk)
    vec_coll = {k: v for k, v in by_rootvec.items() if len(v) > 1}
    big_coll = {k: v for k, v in by_bigram.items() if len(v) > 1}
    return {
        "versesRendered": sum(1 for s in verse_rootseq.values() if s),
        "rootMultisetCollisions": len(vec_coll),
        "rootMultisetVersesInvolved": sum(len(v) for v in vec_coll.values()),
        "rootBigramCollisions": len(big_coll),
        "rootBigramVersesInvolved": sum(len(v) for v in big_coll.values()),
        "largestCollisionClass": max((v for v in vec_coll.values()), key=len, default=[]),
        "note": ("Measured: of the root-multiset collision classes, only 6 are split by the "
                 "root bigram digest; the other 180 stay intact because their verses have "
                 "the same roots in the same ORDER (verbatim repeats — the largest class is "
                 "31 verses of Sūrat al-Raḥmān, the refrain at 55:13–55:77). So the bigram "
                 "separates genuine REORDERINGS, not repeats. An earlier note claimed it "
                 "'separates them' without qualification, which overstated it."),
    }
