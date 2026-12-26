# Verification alignment: the Riemann replay and CQRF

**Question answered:** what in the 2026-11-20 Alpöge / Riemann-Hypothesis episode corresponds
to something in our model, and what did running the correspondence actually change here?

**Short answer.** Not the theorem — the *protocol*. The episode is a worked example of three
claims that fail independently: a source that builds, a theorem whose statement was not
weakened, and a claim whose axiom base is accounted for. We had a live instance of the first
failure sitting in `research/math/formal/` and did not know it. It is fixed, and all three
stages are now executable in one command.

---

## 1. What the episode actually is (as of 2026-11-20)

| Component | Fact | Source |
|---|---|---|
| Claim | "I believe I have, working with Claude, discovered a proof of the Riemann hypothesis" — Levent Alpöge, 2026-11-20 | announcement PDF at `alpo.ge/remark.pdf` |
| Artifact | Lean archive, 14 parts, **175,187 modules**, **2,858 work packets** | `rohanarun/alpoge-rh-replay` README |
| Pin | toolchain `leanprover/lean4:v4.33.1`; Mathlib `0df444a360eaa60ab8c11dca51a86af692955474` | `verify.sh` |
| Integrity | `sha256sum -c parts.sha256` **before** extraction | `verify.sh` |
| Status | "The full source build, axiom audit and fresh-kernel verification of RH are **pending**." No verification receipt exists. | `STATUS.md`, updated 19:48 UTC |

So: **the claim is currently unverified**, including by the replay built to check it. Nothing
in our model should treat RH as established. What is worth importing is the gate.

## 2. The gate, in three independent stages

From `verify.sh` and `Audit.lean` (read directly, 2026-11-20):

1. `REPLAY_SOURCE_BUILD_PASSED` — `lake build +Main:olean` under the pinned toolchain.
2. `REPLAY_AXIOM_AUDIT_PASSED` — `collectAxioms` over each public theorem, with a **whitelist**:
   ```lean
   let allowed : Array Name := #[`propext, `Classical.choice, `Quot.sound]
   ... unless allowed.contains ax do logError m!"Unexpected axiom {ax} in {target}"
   ```
3. `REPLAY_FRESH_KERNEL_PASSED` — `leanchecker --fresh Main`: the kernel replays the proof
   terms from the olean, independent of the elaborator that produced them.

Plus a fourth discipline that is not a script: `Audit.lean` **restates** each public theorem
against Mathlib-only definitions "so a change to `Statements.lean` cannot weaken a result
unnoticed."

The gate is a whitelist rather than a blacklist. That is the whole design idea: an unknown
dependency fails closed, because the failure mode is not a wrong axiom you can enumerate but
a dependency you did not think of.

## 3. The correspondence, and what it found in our repo

| Replay discipline | CQRF counterpart | State now |
|---|---|---|
| Pinned toolchain | `lean-toolchain` at repo root (`v4.34.1`) | pinned; was implicitly the machine default |
| Pinned dependency SHA | no Mathlib dependency; nothing to pin | n/a, recorded in the audit JSON |
| `lake build` stage | `lake build` → `lean_lib CQRFMath` | **10 jobs, 8 roots, success** |
| Axiom whitelist | `research/math/formal/axiom_audit.py --strict` | **53/53 KERNEL_SAFE** |
| Fresh-kernel stage | same script, `--fresh` | **8/8 modules ok** |
| Statement restatement | `test_sigma28_image_abjad_table_matches_our_source_of_truth` (the Lean table must be a projection of `core/abjad.py`); the eight works cited by each axiom in `core/fatiha_theory.py` | present, enforced |
| Base consistency (the whitelist's other half) | `fatiha_theory.consistency()` — all 8 axioms asserted together | **added today: `sat`, so the 8 PROVED results are non-vacuous** |
| "Let's see if it compiles first" (Buzzard) | `BehrendLemma.lean` did **not** compile | fixed today |

Three defects the gate exposed here, all of which were invisible without it:

**a. A file in `formal/` whose theorem was not proved.** `BehrendLemma.lean` used
`linear_combination`, a Mathlib-only tactic, under a toolchain with no Mathlib. Four
elaboration errors meant `isThreeAP_iff` had **never** been checked, while the file sat in a
directory named `formal` and its own header said "Status target: MACHINE_CHECKED". Replacing
the two `linear_combination` steps with core `omega`, and dropping an unused hypothesis, gives
a stronger statement that does compile. The lesson is not "Mathlib missing"; it is that a
folder name is not a verdict.

**b. `native_decide` is a trusted-compiler dependency, not a proof.** `r3_small_length` used
it; the audit reports `Lean.ofReduceBool`. Plain `decide` closes the same goal and rests on
no axioms, so it was switched. This is the same distinction the replay's whitelist makes: the
statement is probably true either way, but only one of them is *checked by the kernel*.

**c. Unpinned toolchains resolve by working directory.** Measured on this machine today:
`lean --version` returns **4.34.1** inside the repo and **4.36.0** in `/tmp`. The first
version of the audit ran its probe in `/tmp`, i.e. under a different kernel than the repo's
own pin. The script now runs with `cwd` inside the repo, so elan walks up to the single
`lean-toolchain`. Without this, "it passes" means "it passed somewhere, under something".

Result, verified by execution:

```
$ lake build                                  # 10 jobs, success
$ python3 -m research.math.formal.axiom_audit --strict --fresh
KERNEL_SAFE     53      # 0 SORRY, 0 DOES_NOT_COMPILE, 0 UNEXPECTED, 0 TRUSTED_NATIVE
fresh: BehrendLemma … TopBoundary   ok   # 8 modules, fresh kernel
EXIT=0
```

Enforced by `research/cqrf/tests/test_axiom_audit.py` (8 tests): the whitelist behaviour is
unit-tested without Lean (`sorryAx` → SORRY, `Lean.ofReduceBool` → TRUSTED_NATIVE, any unknown
constant → UNEXPECTED), and the full audit is run when a toolchain is present.

**d. A theorem count that could have been vacuous.** The Z3 theory of al-Fātiḥa reports
8/8 `PROVED`; each verdict is `unsat(axioms ∧ ¬theorem)`. That proves nothing if the eight
axioms are jointly unsatisfiable — an inconsistent base makes every statement and its
negation "proved". `fatiha_theory.consistency()` now asserts all eight together and returns
`sat`, so the eight results have a model and are non-vacuous. This is the whitelist's other
half: the Lean gate asks *what each proof rests on*, the Z3 gate asks *whether the base
exists at all*.

## 4. Where the analogy stops — and must stop

The tempting move is to say: *our model is kernel-checked too.* It is not, and the difference
is the whole point of the project.

- **RH is a proposition.** It has a formal statement in ℂ, a fixed axiom base, and a truth
  value. `الرب` has no Lean type. Nothing in our model can turn a tafsīr claim into a
  decidable proposition, because the claim is about what a text means, not about a number.
- **What is machine-checkable here is the arithmetic substrate only:** Σ₂₈ letter counting,
  Abjad sums, the deck kernel and its sizes, the parity/gap laws, the epistemic order's
  irreflexivity and transitivity, and *derivations from explicitly cited axioms* (the Z3
  theory of al-Fātiḥa, 8 axioms each naming a work, 8 theorems proved). All 53 declarations
  are of that kind. None of them is a statement about meaning.
- **Therefore the replay raises the trustworthiness of what we compute, not our completeness
  over meaning.** The meaning-weighted assessment is unchanged by today's work. Claiming
  otherwise would be the `numerical_miracle_score` error with better tooling.
- **A kernel-verified object can be invisible to understanding.** 175,187 modules that no
  human has read, with the author's own hedge about timing. Formalization can outrun
  comprehension. Our 53 declarations are few and each one is load-bearing; growing that
  number without a claim that needs it would be formalization theatre, and a loss.

## 5. The epistemic register: same discipline, different currency

The replay's whitelist has an exact analogue in `agent/epistemic.py`, and it is the part of
our model that the episode *validates* rather than merely informs.

A theorem that compiles but rests on an unlisted axiom is structurally identical to a
synthesis that reads well but leans on a ḍaʿīf report, or on a qatʿī conclusion derived from a
ẓannī premise. In both cases the artifact is intact and the *warrant* is not what it appears
to be. `Evidence.check_use()` and `Synthesis.check()` already refuse those uses (R1–R4 in
`STATE_OF_THE_ART.md`); the RH episode supplies the general form of the rule:

> A claim is only as strong as the weakest dependency you did not declare.

Applied to our own material, that means the three-stage gate generalizes as: **statement
faithful** (does the formal object say what the tradition says?), **warrant accounted** (is
every premise graded, and does the inference stay inside its grade?), **independent recheck**
(can a second path reach the same verse without reusing the first path's artefacts?). The
third is the weakest of the three in our system today — pinned snapshots exist for waqf
(`data/waqf_tiers_snapshot.json`) precisely because a live Turath query returned 903/347/6315
distinct verses on repeat, but most layers do not yet have a pinned, re-runnable receipt.

## 6. What we adopt, concretely

Adopted now:

- `research/math/formal/axiom_audit.py` — three-stage gate, whitelist classification,
  toolchain read from the repo pin, JSON record suitable for archiving.
- `research/cqrf/tests/test_axiom_audit.py` — the gate in the suite.
- `fatiha_theory.consistency()` — the base-existence check, with two tests in
  `test_fatiha_theory.py`.
- `research/cqrf/core/facts.py` — every headline figure with producer, artefact, render and
  the documents that quote it; `numbers.json` is the record and `--check` the gate.
- `research/cqrf/tools/release_receipt.py` — one JSON per release; `data/receipts/`.
- `Synthesis.receipt()` in `agent/epistemic.py` — warrant receipts on synthesis output.
- `research/cqrf/tests/_gates.py` — `requires_corpus`, so a missing download skips instead of
  failing and hiding real failures.
- `lean-toolchain` honored as the single pin; `BehrendLemma` added to `lakefile.lean` roots;
  the scaffold replaced by a proof.

Deliberately not adopted:

- No machine-proof state was added to `Thubut` (transmission) or `Dalalah` (indication).
  Machine verification is a property of our computations, not a grade of transmission;
  mixing the registers would be the exact error this document warns about.
- No claim of RH as established, in any document, until the replay issues a receipt.
- No expansion of the formal layer to "cover" tafsīr. The boundary Ω = Semantics_total \ ⋃L_i
  stays where it is; a kernel cannot shrink it.

## 7. Reproduce

```bash
cd /Users/mac/Desktop/QuranFrontier
lake build
python3 -m research.math.formal.axiom_audit --strict --fresh
python3 -m research.cqrf.tools.store_manifest --verify
python3 -m research.cqrf.core.facts --check
python3 -m research.cqrf.tools.release_receipt              # writes data/receipts/<date>.json
pytest research/cqrf/tests -q -m "not slow"
```

## 8. Operationalised: the corpus, not only the kernel

The Lean gate protects the smallest part of the model. The larger claim surface is the corpus
and the figures quoted about it, so the same three disciplines were applied there on
2026-11-20. What each stage became:

| Replay stage | Lean layer | Corpus layer |
|---|---|---|
| Source build | `lake build` under `lean-toolchain` | `store_manifest --verify`: every present store byte-identical to its recorded SHA-256, with **added** files counted as failures |
| Axiom audit | `collectAxioms` whitelist, 53/53 KERNEL_SAFE | `facts --check`: every documented figure recomputed from its artefact and required to appear verbatim in the documents that quote it |
| Fresh kernel | `leanchecker --fresh`, 8/8 modules | `facts`: spans counted twice (JSON parse vs raw-byte scan) and characters twice (`len(text)` vs the store's own `chars` field) — both agree: **49,870** and **235,331,240** |
| Statement restatement | theorem restated against Mathlib-only definitions | `render` field: the exact string each document must contain (`49,870`, `235.3M`, `eight`) |
| Receipt | `REPLAY_*_PASSED` lines | `release_receipt.py`: one JSON with commit, store verdicts, figure verdicts, axiom counts, and a digest over the body |

Measured on first run (receipt `data/receipts/receipt-2026-11-20.json`):

- 4 of 5 stores verified byte-for-byte with zero changed and zero added files;
  `tafsircenter_db` is **absent on this machine** and is recorded as absent, not as a failure —
  presence is a property of the machine, so the manifest schema no longer stores it.
- Every headline figure recomputed and quoted: 49,870 spans of 49,888 requested (8 works ×
  6,236 verse keys), 23,036 carrying the edition's printed page, 235.3M characters,
  6,315 waqf entries over 3,739 verses, 1,075 classical records, 466 naskh rows.
- 53/53 Lean declarations kernel-safe; the receipt digest is stable across runs because
  `generatedAt` is excluded from it (a first version included it, so the digest changed every
  second — the claim in the docstring was wrong until the code was fixed).

Two further consequences worth naming. First, a rebuild of the dataset is **not** byte-identical
without the corpus DB: the stored file records qirāʾāt verdicts derived from `qeraat_info`, and
a rebuild honestly reports those readings `unverified` instead. That test is now gated on the
corpus, while a separate test pins determinism of the code given its inputs. Second, a
synthesis now emits a **warrant receipt** (`Synthesis.receipt()`): each position with its
evidence, grade, thubūt, dalālah, the admissibility report, and a digest — and it runs R2/R4
first, so an inadmissible synthesis cannot produce one. The claim and its warrant travel
together or not at all.

## 9. Applied to the great open problems — what this framework can and cannot do

Asked to "solve" the Riemann hypothesis, P vs NP, Navier–Stokes, the Hodge conjecture, the
framework's own register already answers: `core/open_problems.py` lists them under
`NO_CONTACT`, with the reason — a Parikh vector over Σ₂₈ does not touch the zeta function, and
claiming otherwise is the fabrication this project exists to prevent. That entry is the
answer, not a gap to plug.

What the verification discipline *can* add is the part the 2026 record shows is hardest:
stating the problem faithfully, and checking only what a finite machine can check.

- `research/math/formal/OpenProblems.lean` carries **statements only** — `Collatz`,
  `Goldbach`, `TwinPrimes`, as `def … : Prop`, no theorem, no `sorry`, no axiom. They compile
  under the pinned toolchain because their objects are `Nat`. The Riemann hypothesis is
  recorded as **not statable here**, with the reason: core Lean has no ℂ and no zeta function,
  and writing a proxy and calling it RH would reproduce exactly the autoformalisation error of
  arXiv:2610.08144.
- `core/open_problem_ledger.py` gives every problem a status from a closed vocabulary
  (`OPEN`, `CLAIMED_UNVERIFIED`, `ACTIVE_AT_CLAY`, `INDEPENDENT_OF_ZFC`, `RESOLVED_LITERATURE`),
  a basis for that status, and — where a bounded search is meaningful — a probe that states
  both `establishes` and `doesNotEstablish`.
- **The contact matrix** makes the possibilities exhaustive rather than exemplary: 18 problems ×
  5 modes (`statement`, `refute_bounded`, `confirm_bounded`, `claim_audit`, `corpus_contact`) =
  90 cells, each either **done with a result** (11) or **refused with a reason** (79). The
  refusals carry the mathematics: RH and P vs NP have no enumerable counterexample; abc is
  asymptotic in ε, so no finite triple refutes it; Poincaré cannot be confirmed by instances;
  BB(6) is out of reach; and every problem's `corpus_contact` is refused, because a Parikh
  vector does not touch a zeta zero — the framework's real corpus contacts are combinatorial
  (sunflower, Frankl, Brouwer) and are recorded in `open_problems.py`.
- Measured at limit 10⁶: Collatz reaches 1 for every n ≤ 10⁶ (longest trajectory n = 837,799,
  524 steps); every even n ≤ 10⁶ is a sum of two primes (499,999 checks); 8,169 twin pairs
  below 10⁶; Erdős–Straus solved for every 2 ≤ n ≤ 5,000; no odd perfect number ≤ 200,000 with
  6, 28, 496 appearing as the positive control; abc's best observed quality below 300 is
  q = 1.4266 at (3, 125, 128); weak Goldbach re-checked for 24,997 odd instances. Each is
  recorded as *no counterexample in range* (or *instances confirmed*), never as the theorem.
- The ledger is part of the release receipt: `openProblems.ok` must hold, so a stale status or
  a probe whose numbers moved fails the release.

The distinction this preserves is the one both 2026 announcements blurred: **verification can
refute, never confirm** a universal statement, and a formal proof is only as good as the
fidelity of the statement it proves. RH's claimed proof is unverified; P vs NP, BSD, Hodge,
Yang–Mills and Navier–Stokes remain open by Clay's own listing. Nothing in this repository
changes that, and the ledger says so in the one form a stranger can diff.

Two domain folders now hold the per-problem work, one map per domain, with the map's own digest
inside each receipt so a drifted edge fails the gate:

- `problems/number_theory/` — problem #1, RH: 15 nodes, 15 typed edges (4 `implies`,
  2 `equivalent`, 5 `shares_methods`, 4 `no_known_relation`), four probes whose controls are
  published tables: first ten zeros on Re=1/2 with |ζ| ≤ 5×10⁻³⁰, M(10⁶)=212, π(10⁶)=78,498.
- `problems/complexity/` — problem #3, P vs NP: 12 nodes, 14 edges (9 `implies`, 1
  `equivalent` — Ladner — 2 `shares_methods`, 2 `no_known_relation` for BQP and AC⁰), four
  probes checking proved ingredients: DPLL against exhaustive search 40/40, the Cook–Levin
  reduction 15/15 on instances, graph-isomorphism witnesses accepted 10/10 and corrupted ones
  rejected 10/10, and the classical reduction in Shor factoring 8/8 semiprimes.

The receipts are `data/problem_RH.json` and `data/problem_PNP.json`; both are release gates.


## 10. Corpus reconciliation: a number is not an identity

The LK Hadith Corpus (Leeds/King Saud, six canonical books, isnād/matn split, bilingual) was
reconciled against our reference Bukhari edition on 2026-12-10. The measurement is worth recording
because the naive method produces a false alarm:

- Joining by hadith number, 2,148 of 7,164 pairs (30%) fall below 0.7 token containment.
- Joining by text — best match anywhere in the reference — **7,150 of 7,196 LK hadiths (99.4%)
  reach ≥ 0.9**, median containment 1.0.
- The cause is numbering drift between editions: offsets of 0 (4,709 cases), +5 (400), −1 (258),
  +1 (208), +4 (161), +7 (155). LK's 400 is the reference's 401.

Two consequences for the model. First, a pointer is not a citation: "Bukhari 400" names a
different narration in different editions, so every pointer must be resolved by text, not by
number. Second, LK is **not an independent witness** — it descends from sunnah.com, like our
reference — so agreement proves shared lineage, not authenticity. What LK adds is structure: the
isnād/matn split, chapter metadata, grades (all `Sahih-Authentic` in Bukhari), and a parallel
English column. It is now a recorded store (`lk_hadith_bukhari`, 97 files, digest `5ea6463b`), and
`core/lk_hadith.py` emits the reconciliation receipt `data/lk_bukhari_reconciliation.json`.
