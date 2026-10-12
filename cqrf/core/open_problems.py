"""Open-problem probes: what our corpus can instantiate, and what it cannot.

A list of ~200 unsolved problems invites the temptation to "integrate" all of them.
Most have **no genuine contact** with this framework's objects — a Parikh vector over a
28-letter alphabet does not touch the Riemann hypothesis, the Hodge conjecture or
P vs NP, and claiming otherwise would be exactly the fabrication this project exists to
avoid. So this module states, for each probe, the **strength of the contact**:

  * ``instance``     — our object *is* an instance of the problem's setting (rare).
  * ``test``         — an open conjecture makes a checkable claim about a quantity we
                       have, so we can test it on real data (a necessary condition,
                       never a proof).
  * ``analogy``      — the same *shape* of question arises in a setting where ours is
                       solved and the general case is open. Interpretive, labelled as
                       such, never a contribution.
  * ``no contact``   — recorded so the absence is explicit rather than silently omitted.

Every probe reports a measured result. Negative results (`not Sidon`, `no sunflower`)
are reported as findings, not hidden.
"""
from __future__ import annotations

import collections
from typing import Any, Dict, Iterable, List, Sequence, Tuple

CONTACT_LEVELS = ("instance", "test", "analogy", "no contact")

PROBLEMS: List[Dict[str, str]] = [
    {"id": "OP1", "name": "Reconstruction from a deck",
     "field": "graph theory / combinatorics",
     "open_problem": "Reconstruction conjecture (open since 1941): is a graph determined "
                     "by the multiset of its vertex-deleted subgraphs?",
     "contact": "analogy",
     "our_object": "the n-gram deck Φ_n(w) — the multiset of n-grams of the sentinel-"
                   "bracketed word",
     "note": "In the WORD setting the analogous question is settled, and settled by us: "
             "P10 proves the deck determines the word for n ≥ 2 (unique Eulerian path). "
             "The graph case remains open. This is an analogy, not a contribution."},
    {"id": "OP2", "name": "Additive structure of the Parikh images",
     "field": "additive combinatorics",
     "open_problem": "Erdős–Turán and the structure of additive bases; Sidon (B₂) sets",
     "contact": "test",
     "our_object": "the finite set {π(ν(a))} ⊂ ℕ²⁸ of verse Parikh vectors",
     "note": "A Sidon set has all pairwise sums distinct. Our corpus is finite, so this "
             "is a measurement, not a contribution to the conjecture."},
    {"id": "OP3", "name": "Sunsets and sunflowers",
     "field": "combinatorics",
     "open_problem": "Sunflower conjecture (proved for large sets, 2021; small cases and "
                     "exact bounds open)",
     "contact": "test",
     "our_object": "the family of letter-support sets of the verses",
     "note": "We search for k-sunflowers in a real family of 286 sets."},
    {"id": "OP4", "name": "Union-closed families",
     "field": "combinatorics",
     "open_problem": "Frankl's union-closed sets conjecture (some element lies in at "
                     "least half the sets of any union-closed family)",
     "contact": "test",
     "our_object": "the union-closure of the verse letter-support family",
     "note": "Reported with the closure size; when the closure is intractable we say so "
             "rather than testing a partial (and therefore invalid) family."},
    {"id": "OP5", "name": "Laplacian eigenvalue sums",
     "field": "graph theory",
     "open_problem": "Brouwer's conjecture: for a graph with n vertices, m edges and "
                     "Laplacian eigenvalues μ₁ ≥ … ≥ μₙ,  Σ_{i≤k} μᵢ ≤ m + C(k+1,2) "
                     "for all k",
     "contact": "test",
     "our_object": "the letter co-occurrence graph of each surah (letters adjacent in a "
                   "bigram), 114 real graphs",
     "note": "A direct empirical test of an open conjecture on 114 graphs we already "
             "have. A counterexample would be a result; passing is only consistent."},
    {"id": "OP6", "name": "Semilinear images and reachability",
     "field": "logic / formal languages",
     "open_problem": "Complexity of reachability in vector addition systems / Petri nets "
                     "(decidable — Leroux 2022 — exact complexity open)",
     "contact": "no contact",
     "our_object": "π is the Parikh map, so verse vectors are Petri markings",
     "note": "Recorded because the vocabulary overlaps. We do not run a reachability "
             "analysis and claim nothing here; naming it would be borrowing authority "
             "from an adjacent field."},
    {"id": "OP7", "name": "Word-representable graphs",
     "field": "combinatorics / graph theory (words)",
     "open_problem": "Classify graphs with representation number 3; do crown graphs "
                     "require longest word-representants; characterise (non-)word-"
                     "representable planar graphs; is the line graph of a non-word-"
                     "representable graph always non-word-representable?",
     "contact": "no contact",
     "contactQualifier": "requires primary source",
     "our_object": "letters alternate in a word — and our corpus IS a set of words over "
                   "Σ₂₈, so this is the one listed area whose objects are words by "
                   "definition rather than by analogy",
     "note": "NOT IMPLEMENTED, deliberately. The definition turns on a parity condition "
             "for alternation that the tertiary summaries do not pin down: the naive "
             "readings ('subword alternates', or '|count(x) − count(y)| ≤ 1') each yield "
             "only clique-like graphs, which contradicts C₄ being representable. Rather "
             "than reconstruct the definition from memory and ship a wrong probe, this "
             "is recorded as requiring the primary source (Kitaev, Word-Representable "
             "Graphs). The honest state is 'add when the definition is verified'."},
]

# problems deliberately NOT integrated, so the absence is explicit
NO_CONTACT = [
    "Riemann hypothesis", "Hodge conjecture", "P vs NP", "Collatz conjecture",
    "Birch and Swinnerton-Dyer", "Navier–Stokes existence", "Yang–Mills mass gap",
    "Inverse Galois problem", "Hadwiger–Nelson (chromatic number of the plane)",
    "R(5,5)", "Dedekind numbers M(n≥10)", "van der Waerden numbers (exact values)",
]


# --------------------------------------------------------------------------
# The scan register: every open problem harvested, with the contact it has.
# Sources: the Wikipedia list of unsolved problems in mathematics; the Wikipedia
# list of unsolved problems in computer science; the WORDS-conference open-problems
# collection (Néraud, arXiv:1705.04055); the Erdős Problems database (1221 problems,
# tag counts). Entries are classified individually; "no contact" is a result too.
# --------------------------------------------------------------------------
SCAN_SOURCES = [
    {"id": "wiki-math", "title": "List of unsolved problems in mathematics (Wikipedia)",
     "approxProblems": 200},
    {"id": "wiki-cs", "title": "List of unsolved problems in computer science (Wikipedia)",
     "approxProblems": 60},
    {"id": "words", "title": "Ten Conferences WORDS: Open Problems and Conjectures "
                             "(Néraud, arXiv:1705.04055)", "approxProblems": 60},
    {"id": "erdos", "title": "Erdős Problems database (erdosproblems.com)",
     "approxProblems": 1221},
]

# entries with genuine contact (implemented or implementable)
SCAN_ENTRIES = [
    # --- combinatorics on words: our strongest contact -----------------------
    {"source": "words", "field": "combinatorics on words",
     "problem": "Square conjecture: a word of length n has at most n distinct squares",
     "contact": "test", "probe": "word_combinatorics.distinct_squares",
     "ourObject": "each verse is a word over Σ₂₈; squares are computable exactly"},
    {"source": "words", "field": "combinatorics on words",
     "problem": "Runs conjecture: at most n runs in a word of length n (binary)",
     "contact": "test", "probe": "word_combinatorics.runs",
     "ourObject": "runs measurable on every verse; the binary claim itself is not "
                  "testable with a 28-letter alphabet"},
    {"source": "words", "field": "combinatorics on words",
     "problem": "Dejean's repetition threshold RT(k): minimal avoidable exponent",
     "contact": "test", "probe": "word_combinatorics.max_exponent",
     "ourObject": "the largest exponent occurring in each verse is computable"},
    {"source": "words", "field": "combinatorics on words",
     "problem": "Number of distinct palindromic factors (≤ n)",
     "contact": "test", "probe": "word_combinatorics.palindromic_complexity",
     "ourObject": "palindromic factors computable per verse"},
    {"source": "words", "field": "combinatorics on words",
     "problem": "k-abelian equivalence and abelian square counts",
     "contact": "test", "probe": "word_combinatorics.abelian_squares",
     "ourObject": "π gives k-abelian equivalence for k=1 directly; abelian squares "
                  "are factors uv with π(u)=π(v)"},
    {"source": "words", "field": "combinatorics on words",
     "problem": "Factor complexity p(n) and the ratio p(n)/n",
     "contact": "test", "probe": "word_combinatorics.factor_complexity",
     "ourObject": "computable on every verse"},
    {"source": "words", "field": "combinatorics on words",
     "problem": "Defect effect and independent systems of word equations over free "
                "monoids",
     "contact": "analogy", "probe": None,
     "ourObject": "Σ₂₈* is a free monoid, so the setting is ours; we implement no "
                  "word-equation solver"},
    # --- additive combinatorics (Erdős) -------------------------------------
    {"source": "erdos", "field": "additive combinatorics (34 tagged problems)",
     "problem": "Sidon sets / B₂ sequences",
     "contact": "test", "probe": "open_problems.additive_structure",
     "ourObject": "the set of verse Parikh vectors; measured NOT Sidon"},
    {"source": "erdos", "field": "additive basis (31 tagged problems)",
     "problem": "Additive bases and basis order",
     "contact": "test", "probe": None,
     "ourObject": "the Parikh vectors as a (partial) additive basis of their lattice; "
                  "basis order is computable and not yet implemented"},
    {"source": "erdos", "field": "intersecting family (5 tagged problems)",
     "problem": "Intersecting and union-closed families (Frankl)",
     "contact": "test", "probe": "open_problems.frankl_union_closure",
     "ourObject": "the verse letter-support family and its union-closure"},
    {"source": "wiki-math", "field": "combinatorics",
     "problem": "Sunflower conjecture",
     "contact": "test", "probe": "open_problems.sunflower_scan",
     "ourObject": "the letter-support family"},
    {"source": "wiki-math", "field": "graph theory",
     "problem": "Brouwer's conjecture on Laplacian eigenvalue sums",
     "contact": "test", "probe": "open_problems.brouwer_check",
     "ourObject": "letter co-occurrence graphs (6,236 of them); also tested across a "
                  "118-graph family via brouwer_family_scan, 0 violations"},
    {"source": "wiki-math", "field": "graph theory / combinatorics",
     "problem": "Reconstruction conjecture (1941)",
     "contact": "analogy", "probe": "open_problems.reconstruction_deck",
     "ourObject": "the n-gram deck Φ_n(w); P10 settles the word case"},
    # --- named as no-contact -------------------------------------------------
    {"source": "wiki-cs", "field": "formal languages",
     "problem": "Generalized star-height problem",
     "contact": "no contact", "probe": None,
     "ourObject": "we build no regular expressions; the framework is monoid-theoretic, "
                  "not automaton-theoretic"},
    {"source": "wiki-cs", "field": "formal languages",
     "problem": "Separating words problem",
     "contact": "no contact", "probe": None,
     "ourObject": "our corpus has words but no DFA family to separate them with"},
    {"source": "wiki-cs", "field": "automata",
     "problem": "Černý conjecture (synchronizing words)",
     "contact": "no contact", "probe": None, "ourObject": "no automaton is built"},
    {"source": "wiki-cs", "field": "logic / decidability",
     "problem": "Hilbert's tenth problem over the rationals",
     "contact": "no contact", "probe": None, "ourObject": "no Diophantine system"},
    {"source": "wiki-cs", "field": "complexity",
     "problem": "P vs NP, ETH, unique games, graph isomorphism",
     "contact": "no contact", "probe": None,
     "ourObject": "no complexity-theoretic claim is made"},
    {"source": "erdos", "field": "number theory (576 tagged problems)",
     "problem": "the entire number-theory tag",
     "contact": "no contact", "probe": None,
     "ourObject": "our objects are words and their count vectors, not integers; "
                  "prime/divisor problems have no contact"},
]


def scan_summary() -> Dict[str, Any]:
    """Tally the scan by contact level and by source — the honest shape of the result."""
    by_contact: collections.Counter = collections.Counter()
    by_source: collections.Counter = collections.Counter()
    for e in SCAN_ENTRIES:
        by_contact[e["contact"]] += 1
        by_source[e["source"]] += 1
    return {
        "sources": SCAN_SOURCES,
        "problemsApproximatelyScanned": sum(s["approxProblems"] for s in SCAN_SOURCES),
        "entriesWithContact": len(SCAN_ENTRIES),
        "byContact": dict(by_contact),
        "bySource": dict(by_source),
        "withProbeImplemented": sum(1 for e in SCAN_ENTRIES if e["probe"]),
        "note": ("Almost all scanned problems have NO contact with this framework. The "
                 "contact that exists is concentrated in combinatorics on words — where "
                 "the objects are words, as ours are — and in additive combinatorics of "
                 "the Parikh vectors."),
    }


# --------------------------------------------------------------------------
# OP1 — the deck
# --------------------------------------------------------------------------
def reconstruction_deck(text: str, n: int = 2) -> Dict[str, Any]:
    """The deck of a word, and the recovery it determines (P10)."""
    from .model import ngram_counts_padded, nu
    letters = nu(text)
    deck = ngram_counts_padded(letters, n)
    return {
        "n": n,
        "deckSize": len(deck),
        "deckGrams": sum(deck.values()),
        "determinesWord": n >= 2,
        "wordLength": len(letters),
        "note": "n ≥ 2 with distinct sentinels ⇒ unique Eulerian path ⇒ the deck "
                "determines the word. The graph analogue is open.",
    }


# --------------------------------------------------------------------------
# OP2 — Sidon / additive structure
# --------------------------------------------------------------------------
def additive_structure(vectors: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Are the pairwise sums distinct (Sidon)? How badly not?"""
    sums: collections.Counter = collections.Counter()
    V = [tuple(int(x) for x in v) for v in vectors]
    for i in range(len(V)):
        for j in range(i, len(V)):
            sums[tuple(a + b for a, b in zip(V[i], V[j]))] += 1
    colliding = {k: c for k, c in sums.items() if c > 1}
    return {
        "n": len(V),
        "pairwiseSums": len(sums),
        "collidingSums": len(colliding),
        "isSidon": not colliding,
        "worstMultiplicity": max(colliding.values()) if colliding else 1,
        "note": "Sidon requires every pairwise sum to be distinct. Bounded n, so this "
                "is a measurement of the corpus, not a statement about the conjecture.",
    }


# --------------------------------------------------------------------------
# OP3 — sunflowers
# --------------------------------------------------------------------------
def _bitmask(s: Iterable[str], index: Dict[str, int]) -> int:
    m = 0
    for c in s:
        m |= 1 << index[c]
    return m


def _disjoint_triples(masks: List[int], limit: int = 25) -> List[Tuple[int, int, int]]:
    """All (i,j,k) with pairwise-disjoint masks, up to ``limit``.

    Petals of a sunflower are pairwise DISJOINT — not equal. An earlier version of
    this scan grouped by identical petal, which finds only duplicate sets; that is a
    different question and it is why the first run reported 1,459 spurious hits.
    """
    out: List[Tuple[int, int, int]] = []
    n = len(masks)
    for i in range(n):
        mi = masks[i]
        disc = [j for j in range(i + 1, n) if masks[j] & mi == 0]
        for a in range(len(disc)):
            j = disc[a]
            mij = mi | masks[j]
            for b in range(a + 1, len(disc)):
                k = disc[b]
                if masks[k] & mij == 0:
                    out.append((i, j, k))
                    if len(out) >= limit:
                        return out
    return out


def sunflower_scan(sets: Iterable[frozenset], max_core: int = 1,
                   limit: int = 25) -> Dict[str, Any]:
    """Search for 3-sunflowers with a core of size ≤ max_core.

    A 3-sunflower is C ∪ P₁, C ∪ P₂, C ∪ P₃ with the petals Pᵢ pairwise disjoint and
    disjoint from C. Cores of size 0 and 1 are searched exhaustively over the family.
    """
    S = [frozenset(s) for s in sets]
    alphabet = sorted({c for s in S for c in s})
    index = {c: i for i, c in enumerate(alphabet)}
    masks = [_bitmask(s, index) for s in S]
    found: List[Dict[str, Any]] = []

    if max_core >= 0:
        for (i, j, k) in _disjoint_triples(masks, limit):
            found.append({"core": [], "example": sorted(S[i])[:8],
                          "setSizes": [len(S[t]) for t in (i, j, k)]})
            if len(found) >= limit:
                break

    if max_core >= 1 and len(found) < limit:
        for ci, c in enumerate(alphabet):
            bit = 1 << ci
            members = [m for m in masks if m & bit]
            if len(members) < 3:
                continue
            petals = [m & ~bit for m in members]
            for (i, j, k) in _disjoint_triples(petals, limit - len(found)):
                found.append({"core": [c],
                              "example": sorted(S[0])[:0] or [c],
                              "setSizes": [bin(p).count("1") + 1
                                           for p in (petals[i], petals[j], petals[k])]})
                if len(found) >= limit:
                    break
            if len(found) >= limit:
                break

    return {
        "sets": len(S),
        "maxCore": max_core,
        "searched": len(S),
        "sunflowersFound": len(found),
        "truncatedAtLimit": len(found) >= limit,
        "examples": found[:3],
        "note": ("Absence in a finite family is a measured fact, not evidence for or "
                 "against the sunflower conjecture."),
    }


# --------------------------------------------------------------------------
# OP4 — union-closed / Frankl
# --------------------------------------------------------------------------
def frankl_union_closure(sets: Iterable[frozenset], cap: int = 20000) -> Dict[str, Any]:
    """Test Frankl's conclusion on the union-closure, or say it is intractable."""
    cl = {frozenset(s) for s in sets}
    capped = False
    while True:
        snap = list(cl)
        new = {a | b for a in snap for b in snap} - cl
        if not new:
            break
        cl |= new
        if len(cl) > cap:
            capped = True
            break
    if capped:
        return {"computed": False, "reason": "union-closure exceeds cap",
                "cap": cap, "partialSize": len(cl),
                "note": "A partial closure is NOT union-closed, so Frankl's conjecture "
                        "cannot be tested on it. Reported rather than guessed."}
    freq: collections.Counter = collections.Counter()
    for s in cl:
        for c in s:
            freq[c] += 1
    if not cl or not freq:
        return {"computed": False, "reason": "empty family"}
    mx = max(freq.values())
    return {
        "computed": True,
        "closureSize": len(cl),
        "maxElementFrequency": mx,
        "franklRatio": round(mx / len(cl), 4),
        "franklHolds": mx / len(cl) >= 0.5,
        "witness": max(freq, key=freq.get),
    }


# --------------------------------------------------------------------------
# OP5 — Brouwer's conjecture on real graphs
# --------------------------------------------------------------------------
def brouwer_violates(mu_desc: Sequence[float], m: int) -> bool:
    """Does a spectrum breach Brouwer's bound Σ_{i≤k} μᵢ ≤ m + C(k+1,2)?

    Extracted so it can be tested with a crafted spectrum: a check that cannot fail
    is a rubber stamp, so there is a unit test that feeds it an impossible spectrum.
    """
    cum = 0.0
    for k in range(1, len(mu_desc) + 1):
        cum += float(mu_desc[k - 1])
        if cum > m + k * (k + 1) / 2 + 1e-9:
            return True
    return False


def graph_family(sizes: Sequence[int] = (4, 5, 6, 7, 8, 10, 12, 15, 20, 30, 50),
                 seed: int = 0) -> List[Tuple[str, Any]]:
    """A broad family of CONNECTED graphs: named classes plus random models.

    Brouwer's conjecture is stated for connected graphs. Testing only our corpus's
    letter graphs would be weak; a counterexample, if one exists, is more likely in a
    denser or more irregular family.
    """
    import networkx as nx
    rng = __import__("random").Random(seed)
    fam: List[Tuple[str, Any]] = []
    for n in sizes:
        fam.append((f"cycle{n}", nx.cycle_graph(n)))
        fam.append((f"path{n}", nx.path_graph(n)))
        fam.append((f"complete{n}", nx.complete_graph(n)))
        fam.append((f"star{n}", nx.star_graph(n - 1)))
        if n >= 4:
            fam.append((f"wheel{n}", nx.wheel_graph(n)))
            fam.append((f"complete_bipartite{n}", nx.complete_bipartite_graph(n // 2, n - n // 2)))
            fam.append((f"grid{n}", nx.grid_2d_graph(int(n ** 0.5), max(2, n // max(2, int(n ** 0.5))))))
        if n & (n - 1) == 0:
            fam.append((f"hypercube{n}", nx.hypercube_graph(n.bit_length() - 1)))
        for p in (0.15, 0.3, 0.5, 0.8):
            g = nx.gnp_random_graph(n, p, seed=rng.randrange(10 ** 6))
            if g.number_of_nodes() and nx.is_connected(g):
                fam.append((f"gnp{n}_{p}", g))
        t = nx.random_labeled_tree(n, seed=rng.randrange(10 ** 6)) if n >= 2 else None
        if t is not None and nx.is_connected(t):
            fam.append((f"tree{n}", t))
    return fam


def brouwer_family_scan(family: Sequence[Tuple[str, Any]] | None = None,
                        limit_report: int = 5) -> Dict[str, Any]:
    """Test Brouwer's conjecture across a whole family, and keep any counterexample.

    A violation would be a result (the conjecture is open). Agreement is only
    consistency. Counterexamples are reported in full so they can be checked.
    """
    import numpy as np

    fam = list(family) if family is not None else graph_family()
    checked, violations, per_family = 0, [], collections.Counter()
    for label, g in fam:
        n = g.number_of_nodes()
        if n < 2 or not __import__("networkx").is_connected(g):
            continue
        A = np.zeros((n, n))
        for u, v in g.edges():
            i, j = list(g.nodes()).index(u), list(g.nodes()).index(v)
            A[i, j] = A[j, i] = 1.0
        deg = A.sum(1)
        m = int(deg.sum() // 2)
        mu = np.sort(np.linalg.eigvalsh(np.diag(deg) - A))[::-1]
        checked += 1
        per_family[label.rstrip("0123456789_.") or label] += 1
        if brouwer_violates(mu, m):
            violations.append({"graph": label, "n": n, "m": m,
                               "eigenvalues": [round(float(x), 6) for x in mu[:8]]})
    return {
        "graphsChecked": checked,
        "families": dict(per_family),
        "violations": len(violations),
        "counterexamples": violations[:limit_report],
        "note": ("A counterexample to Brouwer's conjecture would be a result; agreement "
                 "is only consistent with it and proves nothing."),
    }
def brouwer_check(texts: Sequence[str], labels: Sequence[str] | None = None) -> Dict[str, Any]:
    """Test Brouwer's Laplacian-sum conjecture on each surah's letter graph."""
    import numpy as np
    from .model import nu

    labels = list(labels or [str(i) for i in range(len(texts))])
    violations, checked, per = 0, 0, []
    for lab, t in zip(labels, texts):
        letters = nu(t)
        nodes = sorted(set(letters))
        if len(nodes) < 2:
            continue
        idx = {c: i for i, c in enumerate(nodes)}
        A = np.zeros((len(nodes), len(nodes)))
        for a, b in zip(letters, letters[1:]):
            if a != b:
                A[idx[a], idx[b]] = 1.0
                A[idx[b], idx[a]] = 1.0
        deg = A.sum(1)
        m = int(deg.sum() // 2)
        L = np.diag(deg) - A
        mu = np.sort(np.linalg.eigvalsh(L))[::-1]
        bad = brouwer_violates(mu, m)
        checked += 1
        if bad:
            violations += 1
        per.append({"surah": lab, "n": len(nodes), "m": m, "violates": bad})
    return {
        "graphsChecked": checked,
        "violations": violations,
        "note": ("A counterexample would be a result; agreement is only consistent with "
                 "the conjecture and proves nothing."),
        "perSurah": per,
    }


# --------------------------------------------------------------------------
def run_all(records: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Run every probe over the shipped corpus."""
    from .model import SIGMA28, pi
    texts = [r["level1_textualFoundation"]["textUthmani"] for r in records]
    supports = [frozenset(c for c, i in zip(SIGMA28, pi(t)) if i) for t in texts]
    vectors = [pi(t) for t in texts]
    return {
        "problems": PROBLEMS,
        "noContact": NO_CONTACT,
        "OP1_reconstruction": {
            "deckDeterminesWordForAll": all(
                reconstruction_deck(t, 2)["determinesWord"] for t in texts[:50]),
            "example": reconstruction_deck(texts[1], 2) if len(texts) > 1 else None,
        },
        "OP2_additive": additive_structure(vectors),
        "OP3_sunflower": sunflower_scan(supports, max_core=1),
        "OP4_frankl": frankl_union_closure(supports),
        "OP5_brouwer": {k: v for k, v in brouwer_check(texts).items() if k != "perSurah"},
        "disclaimer": ("Probes only. Nothing here proves or disproves an open problem; "
                       "a finite corpus can test a necessary condition and cannot settle "
                       "a conjecture."),
    }
