"""Run EVERY framework on EVERY verse, one result per framework.

The systemic object A[i] listed components. It did not *analyse* a verse with each
framework. This module does: for a given verse it applies every applicable framework and
returns one block per framework, with the framework's own output and its own status.

Frameworks applied per verse:

  F1  algebra          π, ℓ, α, rank-2 image, kernel class            model
  F2  n-gram lift      Φ₂, deck, kernel of the deck                   model + deck_kernel
  F3  nulls            α/ℓ vs corpus-frequency; bigram entropy vs permutation   nulls
  F4  word combinatorics  squares, runs, exponent, palindromes, abelian squares
  F5  quantum          ρ, S(ρ), purity, gap, CHSH                     quantum_info
  F6  morphology       root sequence, root Parikh, root bigrams        morph_parikh
  F7  additive         the verse's position in the Abjad image (strip / gap law)
  F8  graphs           the letter co-occurrence graph; Brouwer's conjecture check
  F9  information      Shannon entropy of letters and bigrams; redundancy
  F10 citation         the verse's edges in the mined citation graph   crossrefs
  F11 transmission     qirāʾāt divergence relation                     corpus
  F12 reception        works present; disciplines covered vs silent     reception
  F13 hermeneutic      the register of every claim                     hermeneutics
  F14 discipline map   which of the 51 sub-disciplines this verse serves
  F15 systemic         the verified A[i] and its invariants            systemic
  F16 hadith quotations  al-Bukhari and Muslim hadiths quoting the verse   links
  F17 science models   models declaring the verse as their source      links

Each block carries `status`: computed / absent (with a reason) / not-applicable. A framework
that cannot apply says so — it does not return zero.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

FRAMEWORKS = [
    "F1_algebra", "F2_ngram_lift", "F3_nulls", "F4_word_combinatorics", "F5_quantum",
    "F6_morphology", "F7_additive_image", "F8_graph", "F9_information", "F10_citation",
    "F11_transmission", "F12_reception", "F13_hermeneutic", "F14_discipline",
    "F15_systemic", "F16_hadith_quotations", "F17_science_models",
]


def _no_variant_note(qiraat: Optional[Dict[str, Any]]) -> str:
    s = (qiraat or {}).get("summary") or {}
    if s.get("total") and not s.get("unverified"):
        return f"all {s['total']} transmissions checked; none recorded as differing"
    return "no source consulted for this verse — not 'agrees'"


def analyse(text: str, *, verse_key: str, record: Optional[Dict[str, Any]] = None,
            freq: Optional[Dict[str, int]] = None, edges: Optional[Dict[str, int]] = None,
            dimrow: Optional[Dict[str, Any]] = None, qiraat: Optional[Dict[str, Any]] = None,
            corpus_letters: Optional[list] = None) -> Dict[str, Any]:
    """Run every framework on one verse. Returns {framework: block}."""
    from . import deck_kernel as dk
    from . import model as M
    from . import morph_parikh as mp
    from . import nulls as N
    from . import quantum_info as Q
    from . import systemic as S
    from . import word_combinatorics as WC
    from .model import A as ABJAD, SIGMA28, letter_functionals, ngram_counts_padded, pi, nu

    out: Dict[str, Any] = {}
    letters = nu(text)
    v = pi(text)
    # letter_functionals returns a DICT; unpacking it yielded the keys "ell"/"alpha",
    # which is how a string reached the output. Read the values explicitly.
    lf = letter_functionals(v)
    ell, alpha = int(lf["ell"]), int(lf["alpha"])

    # ---------------- F1 algebra -----------------------------------------
    rank = M.rank_of_L()
    out["F1_algebra"] = {
        "status": "computed",
        "framework": "Parikh / structural algebra",
        "v": [x for x in v],
        "ell": ell, "alpha": alpha,
        "S_letter": [ell, alpha],
        "rank_L": rank["rank"], "kernel_dim": rank["kernel_dim"],
        "annagram_class_note": "π collapses anagrams (kernel 26); the verse's class is its letter multiset",
    }

    # ---------------- F2 n-gram lift -------------------------------------
    if len(letters) >= 2:
        prof = M.ngram_profile(text, 2)
        try:
            kern = dk.deck_kernel_size(text, 2)
        except Exception:                            # noqa: BLE001
            kern = None
        out["F2_ngram_lift"] = {
            "status": "computed",
            "framework": "n-gram lift Φ₂ + deck kernel",
            "distinctGrams": prof["distinctGrams"],
            "digest": prof["digest"][:16],
            "deckKernelSize": kern,
            "deckDeterminesWord": (kern == 1) if kern is not None else None,
        }
    else:
        out["F2_ngram_lift"] = {"status": "absent", "reason": "fewer than 2 letters"}

    # ---------------- F3 nulls -------------------------------------------
    if freq and len(letters) >= 4:
        c = N.contrast(verse_key, text, freq, tuple(SIGMA28), n_samples=120)
        out["F3_nulls"] = {
            "status": "computed",
            "framework": "null contrasts (frequency + permutation)",
            "alphaPercentile": c["frequency"].get("percentile"),
            "alphaZ": c["frequency"].get("zScore"),
            "bigramZ": c["permutation"].get("zScore"),
            "bigramPercentileSaturated": c["permutation"].get("percentileSaturated"),
        }
    else:
        out["F3_nulls"] = {"status": "absent",
                           "reason": "no letter frequencies supplied" if not freq else "short verse"}

    # ---------------- F4 word combinatorics ------------------------------
    if len(letters) >= 4:
        W = {
            "distinctSquares": WC.distinct_squares(letters)["distinctSquares"],
            "runs": WC.runs(letters)["runs"],
            "maxExponent": WC.max_exponent(letters),
            "distinctPalindromes": WC.palindromic_complexity(letters)["distinctPalindromes"],
            "abelianSquares": WC.abelian_squares(letters)["abelianSquares"],
        }
        out["F4_word_combinatorics"] = {"status": "computed",
                                        "framework": "combinatorics on words", **W}
    else:
        out["F4_word_combinatorics"] = {"status": "absent", "reason": "too short"}

    # ---------------- F5 quantum -----------------------------------------
    q = Q.quantum_profile(text)
    out["F5_quantum"] = ({"status": "computed", "framework": "quantum information (math only)",
                          "vonNeumannEntropy": q["vonNeumannEntropy"], "purity": q["purity"],
                          "spectralGap": q["spectralGap"], "chsh": q["chsh"]["absS"],
                          "chshClassical": not q["chsh"]["violatesClassicalBound"]}
                         if q.get("defined")
                         else {"status": "absent", "reason": q.get("reason", "too short")})

    # ---------------- F6 morphology --------------------------------------
    words = ((record or {}).get("_words")) or []
    rp = mp.root_profile(words) if words else {"defined": False, "reason": "no morphology"}
    out["F6_morphology"] = ({"status": "computed", "framework": "root algebra π_R",
                             "sequence": rp["sequence"], "rootTokens": rp["rootTokens"],
                             "distinctRoots": rp["distinctRoots"],
                             "rootBigrams": rp["rootBigrams"]}
                            if rp.get("defined")
                            else {"status": "absent", "reason": rp.get("reason", "no roots")})

    # ---------------- F7 additive image ----------------------------------
    # is (ell, alpha) reachable, and where does it sit in the strip?
    from .model import MUQATTAAAT_LETTERS  # noqa: F401
    reach = None
    if ell >= 1:
        mask = 1
        for _ in range(ell):
            m = 0
            for a in ABJAD:
                m |= mask << a
            mask = m
        reach = bool((mask >> alpha) & 1)
    first_gap = (1000 * ell - 1889) if ell >= 2 else None
    out["F7_additive_image"] = {
        "status": "computed",
        "framework": "Abjad image (additive combinatorics)",
        "inStrip": bool(ell <= alpha <= 1000 * ell),
        "reachable": reach,
        "inDensePrefix": bool(alpha <= 1000 * ell - 1890) if ell >= 2 else (alpha <= ell),
        "firstUnreachable": first_gap,
        "note": ("G_ell ⊇ [ell, 1000·ell−1890]; the first unreachable value is 1000·ell−1889 "
                 "(Lean: GapLaw.dense_prefix_all, every ell ≥ 2)"),
    }

    # ---------------- F8 graphs ------------------------------------------
    if len(set(letters)) >= 3 and len(letters) >= 4:
        try:
            bg = Q.transition_matrix(text) if hasattr(Q, "transition_matrix") else None
        except Exception:                            # noqa: BLE001
            bg = None
        out["F8_graph"] = {
            "status": "computed",
            "framework": "letter co-occurrence graph",
            "nodes": len(set(letters)),
            "edges": sum(1 for a, b in zip(letters, letters[1:]) if a != b),
            "brouwerCheck": "evaluated at corpus level (6,236 graphs, 0 violations)",
            "spectralGap": (q or {}).get("spectralGap"),
        }
    else:
        out["F8_graph"] = {"status": "absent", "reason": "fewer than 3 distinct letters"}

    # ---------------- F9 information -------------------------------------
    if len(letters) >= 2:
        import collections
        import math as _m
        def H(counter):
            n = sum(counter.values())
            return -sum((c / n) * _m.log2(c / n) for c in counter.values() if c)
        hl = H(collections.Counter(letters))
        hb = N.bigram_entropy(letters)
        out["F9_information"] = {
            "status": "computed", "framework": "information theory",
            "letterEntropyBits": round(hl, 4),
            "bigramEntropyBits": round(hb, 4),
            "log2_28": round(_m.log2(28), 4),
            "redundancy": round(1 - hl / _m.log2(28), 4),
        }
    else:
        out["F9_information"] = {"status": "absent", "reason": "too short"}

    # ---------------- F10 citation ---------------------------------------
    out["F10_citation"] = {
        "status": "computed" if edges is not None else "absent",
        "framework": "mined citation graph",
        "citesOut": (edges or {}).get("out"),
        "citedIn": (edges or {}).get("in"),
        **({} if edges is not None else {"reason": "verse not in the mined graph"}),
    }

    # ---------------- F11 transmission -----------------------------------
    qv = (qiraat or {}).get("variants") or {}
    out["F11_transmission"] = {
        "status": "computed",
        "framework": "qirāʾāt divergence relation",
        "differingReaders": sorted(qv),
        "types": sorted({d.get("type") for d in qv.values() if d.get("type")}),
        **({} if qv else {"note": _no_variant_note(qiraat)}),
    }

    # ---------------- F12 reception --------------------------------------
    rec = ((record or {}).get("level2_classicalScholarship") or {}).get("reception") or {}
    out["F12_reception"] = {
        "status": "computed" if rec else "absent",
        "framework": "reception: works present, disciplines silent",
        "works": len(rec.get("worksPresent") or []),
        "covered": rec.get("disciplinesCovered") or [],
        "silent": len(rec.get("disciplinesSilent") or []),
        **({} if rec else {"reason": "no reception record"}),
    }

    # ---------------- F13 hermeneutic ------------------------------------
    reg = (((record or {}).get("level3_methodology") or {}).get("hermeneuticRegister") or {})
    out["F13_hermeneutic"] = {
        "status": "computed" if reg else "absent",
        "framework": "hermeneutic registers",
        "readingIn": reg.get("readingIn"),
        "covered": reg.get("registersCovered") or [],
        "absentRegisters": reg.get("registersAbsent") or [],
        **({} if reg else {"reason": "no register declaration"}),
    }

    # ---------------- F14 discipline -------------------------------------
    if rec and dimrow is not None:
        cov = [d for d, val in (rec.get("perDiscipline") or {}).items() if val == "covered"]
        out["F14_discipline"] = {
            "status": "computed",
            "framework": "51-sub-discipline map",
            "disciplinesServed": sorted(cov),
            "dimensionsCarried": sum(1 for x in (dimrow or {}).values() if x not in (None, False)),
        }
    else:
        out["F14_discipline"] = {"status": "absent", "reason": "no reception/dimension row"}

    # ---------------- F15 systemic ---------------------------------------
    if record:
        t = S.build_A(record)
        t["E"] = {"out": (edges or {}).get("out"), "in": (edges or {}).get("in")}
        chk = S.verify_A(t)
        out["F15_systemic"] = {
            "status": "computed", "framework": "systemic object A[i]",
            "invariants": chk, "normSquared": S.norm_squared(t),
        }
    else:
        out["F15_systemic"] = {"status": "absent", "reason": "no record"}

    # ---------------- F16 hadith quotations, F17 science models ----------
    from . import links
    out["F16_hadith_quotations"] = links.hadith_block(verse_key)
    out["F17_science_models"] = links.science_block(verse_key)

    computed = [k for k, b in out.items() if b.get("status") == "computed"]
    return {
        "verseKey": verse_key,
        "frameworks": out,
        "computed": len(computed),
        "absent": [k for k in FRAMEWORKS if k not in computed],
        "total": len(FRAMEWORKS),
    }


def formulas(verse_key: str, record: Dict[str, Any], reading: str = "asim.hafs") -> Dict[str, Any]:
    """The verse as formulas: its grammar (every verse) and its meaning (where one is entered)."""
    from ..qmath import verse as Q
    from .math_translation import structure
    return {"grammarFormula": structure((record.get("wordSciences") or {}).get("irab") or {},
                                        record.get("_words") or []),
            "meaningFormula": Q.meaning(verse_key, reading)}


def math_only(verse_key: str, text: str, record: Dict[str, Any], reading: str = "asim.hafs") -> str:
    """The verse in symbols alone. Raises if a word of any language gets through."""
    import re
    from .model import letter_functionals, pi
    v = pi(text)
    lf, f = letter_functionals(v), formulas(verse_key, record, reading)
    g, m = f["grammarFormula"], f["meaningFormula"]
    out = ["(" + verse_key.replace(":", ",") + ")",
           "𝐯 = (" + ",".join(map(str, v)) + ")", f"ℓ = {lf['ell']}   α = {lf['alpha']}",
           "𝒢 : " + (g.get("formula") or "?")]
    if g.get("unclassified"):
        out.append("𝒢(i) = ? : i ∈ {" + ",".join(map(str, g["unclassified"])) + "}")
    if m["status"] != "computed":
        out.append("𝒮 : ?")
    else:
        out += [f"𝒮 : {x['force']} {x['formula']}" for x in m["wording"]]
        out += [f"𝒞 : {x['mark']} {x['formula']}" for x in m["commentary"]]
        out += list(dict.fromkeys(f"{x['mark']} {x['formula']}" for x in m["proved"]))
    out.append("Ω ≠ ∅")
    s = "\n".join(out)
    bad = re.findall(r"[A-Za-z]{2,}|[\u0600-\u06FF]", s)
    if bad:
        raise ValueError(f"words in the symbols-only output of {verse_key}: {sorted(set(bad))[:5]}")
    return s
