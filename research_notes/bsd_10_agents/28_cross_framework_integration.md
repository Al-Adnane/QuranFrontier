# 28 — Cross-framework integration: where the Q1/Q2/Q3 mathematics lands in the BSD sprint

Date: 2026-12-27. Owner directive: "find where to use all of these into bsd work creatively."
This memo maps the three pasted frameworks (Q1 effective-independence measurement theory; Q2 recension-cover
cohomology / local-global; Q3 typed-abstention modal logic) onto the BSD sprint's actual artifacts.

**Ground rules (this sprint's discipline applies to the mapping itself):**
- Every connection is labeled: **THEOREM** (cited + verified this session), **PRECISE-TOUCHPOINT** (real shared
  mathematics), **ANALOGY** (framing only — labeled, never promoted), **ORGANIZATIONAL** (bookkeeping gain).
- Nothing here proves anything new about BSD. The two open problems (Ш finiteness at rank ≥ 2; order formula
  at rank 3) remain OPEN. No #Sha claim. No grid status changes are proposed by this memo.
- Framework-side artifacts (`effective_n.py`, T₉/Ω_core texts, the six fixtures, Responses 1/2) are NOT in this
  repo (searched: `find` + `grep` clean for effective_n; only this repo's Fatiha formalization track matches the
  status-predicate vocabulary). Claims about them are taken from the owner's message and marked unverified here.

---

## 1. Q3 (typed abstention) → the richest landing point: the repo already runs a two-sorted status system

### 1.1 Existing structures (repo, cited by path)

- **Grid** (`evidence/bsd_obligation_grid.json` + `tooling/bsd_obligation_grid.py`): two sorts already —
  `status` ∈ {PROVED (30 cells), UNMODELED (8), CONDITIONAL (6), NUMERICAL (4), DERIVED (4), OPEN (3)} ×
  `provenance` ∈ {theoretical (22), machine_bounded (29), numerical (4)}. Existing enforcement (grid code
  lines ~408–412): DERIVED requires a PROVED source; PROVED+machine_bounded requires a note.
- **Hearing docket** (`specs/BSD_HEARING.md`): `DocketStatus` ∈ {ADMITTED, HEARING_OPEN,
  QUARANTINED_REMEDIATION, REFUSED}; "no free assertions" (UNWITNESSED_CLAIM blocks ADMITTED); R6 remediation
  ladder with `remediation_required` + `re_admission_predicate`.
- **Sprint rules in use**: "no #Sha claim" (a prohibition); "CONDITIONAL pending review" (asserted, not proved);
  "OPEN" (neither proved nor refuted); today's quarantine of the fabricated artifacts (status change with
  re-admission upon byte-identical reproduction).

### 1.2 The Q3 typing correction, applied — and already vindicated by this sprint's incidents

Q3's central finding (owner's message): ⊛ (asserted-not-proved) and ⊥? (unmodeled) are **status-layer
predicates, not modal operators**; forcing them into the box family creates type errors. The sprint's own day
vindicates the correction three times:

1. **The fabrication incident**: a content-status claim ("mwrank proved index 1") was conflated with a
   provenance-status claim ("a run was logged"). Type error → quarantine → byte-identical reruns as the
   re-admission predicate.
2. **My own "fabricated" mislabel** (memo 19 Part II): a provenance-status claim asserted without the decisive
   test (reproduction). Type error in the reverse direction; retracted with the corrected rule (reproduction,
   not mtime forensics).
3. **Stale status layers**: the data-note draft's superseded "unconditional" line and README §6's stale
   under-claim (memo 26 item 5) — content unchanged, status superseded. A two-sorted system makes staleness
   detectable: status registers are versioned against content.

### 1.3 Proposed bridge axioms (SCHEMA — organizational, not established mathematics)

Two-sorted: content formulas φ ⊗ status register s ⊗ provenance p. Checkable bridge axioms:

- **B1** s=PROVED(φ) ⇒ □_T φ ∧ receipt exists (certificate/receipt path non-empty; provenance ∈ {theoretical,
  machine_bounded-with-note}).
- **B2** s=CONDITIONAL(φ) ⇒ ⊛φ ∧ ¬□_T φ ∧ the conditional link is named (e.g., E5 cell: completeness lemma).
- **B3** s=UNMODELED(φ) ⇒ ⊥?φ (no class for φ in the current toolchain — e.g., odd Ш[3] for cycle-1 four).
- **B4** s=OPEN(φ) ⇒ ¬□_T φ ∧ ¬□_T ¬φ (the two open problems; every "no claim" rule).
- **B5 (T₉ quarantine schema)** QUARANTINED(φ) ⇒ ⊛φ ∧ ¬□_T φ ∧ ¬□_T ¬φ ∧ □_a(promote φ) — asserted,
  unproved, unrefuted, promotion forbidden absent `re_admission_predicate`. This is exactly today's incident
  shape, and exactly the hearing docket's QUARANTINED_REMEDIATION.
- **B6 (prohibition, □_a)** for "#Ш = 1" and every cardinality claim: □_a(claim it) — the sprint's no-#Sha
  rule as a modal axiom; a REFUSED docket entry if violated.
- **B7 (derivation)** s=DERIVED(φ from ψ) ⇒ s(ψ)=PROVED ∧ explicit source cell (the grid's existing rule, generalized).

### 1.4 Concrete deliverable: a status type-checker

New tool: validate every grid cell + docket entry against B1–B7; flag status/provenance conflicts, stale
registrations, and attempted promotion without remediation. Expected yield today: the current grid should pass
B1–B4 (it was built under discipline), and the checker would have caught all three incidents of §1.2
mechanically. This institutionalizes the ad-hoc rules at grid lines 408–412 and gives the data note's
provenance claims a machine-checkable semantics.

### 1.5 What Q3 does NOT bring to BSD

□_T here means "receipt exists," not arithmetic provability in a formal theory — the mapping is at the
bookkeeping level. No new arithmetic. Label: ORGANIZATIONAL, with a PRECISE-TOUCHPOINT on the type-error
diagnosis (§1.2), which is real and was demonstrated by this sprint's incidents.

---

## 2. Q1 (effective-independence measurement theory) → verification DAGs, critical links, honest "effective N"

### 2.1 Model-selection warning (owner's counterexample, mechanically verified this session)

The Q1 text's μ = König identification (min vertex cut of s→A→X→t = max matching) is **classically correct for
the simple bipartite split network**. But the `effective_n.py` code builds CHAIN graphs (five attribute nodes
per agent; hybrid paths exist), where flow ≠ matching ≠ α. The owner's 3-agent counterexample was verified by
script this session (`T/opencode/effn_check.py`): **max-flow = 2, α = 1, max matching = 3 — three-way
disagreement CONFIRMED** (M-node bottleneck: only M1, M2 exist as M-attributes; unit vertex capacities cap
flow at 2). Therefore any BSD-side use of Q1 must first pick the model — and for BSD the right graph is NOT
agent-attribute but the **verification dependency DAG**, where min-cut has an exact criticality meaning.

### 2.2 The verification DAG (PRECISE-TOUCHPOINT as bookkeeping; not a theorem)

Nodes: grid cells (claims), evidence runs (logged executions), cited theorems (Schaefer Lemma 3.8; Miller–Stoll
Lemma 6.2/6.3; Dokchitser parity Annals 172; the four-term sequence), machine-bounded inputs (ellrank, LMFDB,
Cremona tables), scripts. Edges: "run r establishes link l given inputs i"; "cell c depends on link l".

- **Min-cut = critical links**: the minimum number of links whose failure would break a cell's status. For
  rank-3 Ш[3]=0 the cut-size-1 links include: Schaefer Lemma 3.8 (cited, fetched, not re-proved); the Cassels
  ratio (original paywalled — bridged via Miller–Stoll §6, itself cut-size 1); the rank inputs (machine-bounded);
  sampling completeness (audited via span⊆image + Schaefer equality + meets; REPRO duality closure on 237
  curves). Review effort should be prioritized by cut size — the data note's "open before circulation" list
  rewritten in that order.
- **Max-flow of independent verification paths = the honest "effective N"**: runs sharing inputs are NOT
  independent paths. Worked example for 201042o1 Ш[3]=0, currently described as "triply supported":
  (1) the descent agent's computation; (2) the reviewer's fresh reproduction — **shares the script** (repro,
  not independence); (3) the reconciliation's independent lattice/local/ratio recomputation — **shares the gp
  build and some inputs**. True independent-path count ≈ 2, with reproducibility on a separate axis. For
  308691b1: descent agent + A-308691's independent exact script + reconciliation = 3 computations, of which
  A-308691 is a genuinely independent implementation. The sprint's prose should state which axis each count
  uses — Q1's core lesson, applied.
- **Family effective N**: 3827 curves span 3563 isogeny classes; same-class curves share L-function/descent
  inputs. The family claim's effective N counts classes, not curves — make this a computed field, per Q1's
  "specify the semantics" rule.

### 2.3 Q1's open problems — recorded, not claimed

The uniqueness-representation theorem and the canonical-sheaf question (Q1 §iii) are OPEN as framed; this
memo claims no progress and the sprint needs none of them — the DAG bookkeeping above uses only max-flow/min-cut
classics (Menger, Ford–Fulkerson), which are THEOREM-level and settled.

---

## 3. Q2 (sheaf cohomology / local-global) → the sprint's descent machinery IS local-global bookkeeping

### 3.1 Parity check = machine-verified local-global reciprocity (THEOREM level)

The family parity check `w(E) = (−1)^{Σ_v v₃(c_v(φ))}` (3827/3827, `parity_ok` flags) is backed by an
**unconditional theorem**: T. & V. Dokchitser, Annals of Math. 172 (2010) 567–596 (arXiv math/0610290) —
p-parity for all E/Q and all p (abstract fetched and verified this session; Q4 memo 25 verified theorem
numbers). Local Cassels factors (cocycle data at each v) must multiply to the global root number: a genuine
local-global compatibility, machine-checked family-wide. The JNT 128 (2008) product formula is
semistability-restricted (Thm 2 — verified) and correctly NOT used; the unconditional p≥3 product formula is
CFKS J. Algebraic Geom. 19 (2010) Thm 2.3 via Česnavičius Crelle 719 (2016) — Q4's proposed citation-chain
fix, for the owner to apply in FAMILY_RESULT/paper sync.

The caveat "a local error by 3², or two compensating errors, would pass" is cohomologically precise in
flavor (ANALOGY label): the check sees only a Z/2 invariant of the local data — it is blind to
parity-preserving redistributions, like seeing a cohomology class rather than a cocycle. State it as parity-
blindness, not as an H¹ computation.

### 3.2 Descent sequences as local-global exact sequences (ORGANIZATIONAL)

Every descent computation in the sprint is an instance of the same template:
`0 → E(Q)/3E(Q) → Sel₃ → Ш[3] → 0` (local data ↔ global obstruction), the φ/φ̂ Selmer sequences, and
`0 → Š[φ] → Š[3] → Š[φ̂]`. Reorganizing the memo 20/23/26 caveat lists into this template (which links are
local data, which are global glue, which are cited theorems, which are machine-checked) would make the audit
trail mechanically traversable and give the data note's methods section a uniform shape.

### 3.3 "Why rank ≥ 2 is the frontier" — one labeled ANALOGY paragraph for the data note

The owner's corrected Q2 claim ("vanishing of H¹ corresponds to a canonical global statement existing, not to
a privileged recension") has a structural twin in BSD: all local data is consistent — 3827 curves' local
conditions, parity, local images; Q = 1.000 numerically; Ш_an = 1 per LMFDB — yet the global invariant does
not glue: per LMFDB's Reliability page (quoted in M0 memo 17), for rank > 1 the BSD-predicted order of Ш "is
not even known to be rational." The two open problems are exactly "locally consistent, no global section"
problems. This explains why no amount of local computation closes them — true, worth stating, and it belongs
in the data note as a **labeled analogy**, never as a theorem.

### 3.4 What Q2 does NOT bring

No new BSD cohomology; no refinement-invariance theorem; no real recension computation; the toy H¹ ≅ Z₂
computation is a toy. The AB contextuality dictionary is a framing device. All labeled accordingly.

---

## 4. Integration plan (ranked; owner decides what to build)

1. **Status type-checker (Q3 → grid)** — new tool implementing B1–B7 over `bsd_obligation_grid.json` +
   docket rules; run on the current grid; institutionalizes lines 408–412; would have caught all three of
   §1.2's incidents mechanically.
2. **Verification DAG + criticality ranking (Q1 → cells)** — map the rank-3 Ш[3] chain, E5, M1, and the two
   certifications into a DAG; compute min-cut critical links; rewrite "open before circulation" in cut-size
   order; add explicit effective-N fields (independent paths vs repro vs class counts).
3. **Local-global audit schema (Q2 → memos)** — reorganize caveat lists into the exact-sequence template;
   add the parity-reciprocity citation (verified) + CFKS/Česnavičius chain fix via owner sync.
4. **"Why open" framing paragraph (Q2 analogy)** — one labeled paragraph in the data note.

## 5. Honesty ledger

**Verified this session**: the 3-agent counterexample by script (2/1/3); Dokchitser Annals + JNT abstracts
(fetched); grid + hearing status vocabulary (grepped, counts above); parity check 3827/3827 (family results);
Q2/Q4 memo contents; the four-term sequence re-derivation (memo 23, checked line-by-line).
**Not verified (framework side, files not in this repo)**: effective_n.py behavior; the six fixtures; T₉/
Ω_core exact texts; Responses 1/2 wording.
**Analogy labels**: §3.3 is analogy; §1.3's bridge axioms are a proposed schema, not established mathematics;
§2.2's DAG is bookkeeping, not a theorem; §3.1's "class vs cocycle" phrasing is flavor, the parity statement
itself is theorem-backed.

BSD remains OPEN. No #Sha claim. Nothing committed by this memo's author.