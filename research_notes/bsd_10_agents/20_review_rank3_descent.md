# 20 — Independent review: rank-3 Ш[3]=0 descent (2026-12-27)

Reviewer: fresh subagent, dispatched after the fabrication incident (memo 19 Part II). Binding
integrity rules honored: every number below is from a command I ran this session (logged in the
scratch dir `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/review_rank3/`)
or quoted from a repo file with its path. Sage/Magma are NOT installed [SUPERSEDED 2026-12-27 for Sage: Sage 10.9 is installed off PATH; see the Provenance correction at the end] and are NOT cited
(`which sage` empty). The producing agent's self-vouchering is given no weight.

## 0. Tool existence check (run this session)

- `which gp` → `/opt/homebrew/bin/gp` (PARI/GP). `which sage` → empty. `which python3.14` → present.
- Box state at review time: load average ~16–19; a family-sweep `gp` process and several pytest
  runs were live. All my gp calls were run **sequentially**, stack bounded via the script's own
  `-s 1000000000` (note: gp's `-s` is the *stack* size in bytes, not `parisizemax`; the abandoned
  draft used `default(parisizemax,...)` — a harmless discrepancy, neither affects these small
  p-adic computations). Every call finished inside its 300 s timeout.

## 1. The method (read `tooling/sha3_isogeny_descent.py`, 367 lines)

φ: E → E' = E/⟨T⟩, φ̂: E' → E with ker φ̂ = μ₃; T moved to (0,0) with flex tangent so
E_T : y² + A₁xy + A₃y = x³ and α(P) = y(P) ∈ Q*/Q*³ is the φ̂-Kummer map (div y = 3(T)−3(O)).
Local image sizes via Schaefer's lemma #α(E(Q_p)) = #μ₃(Q_p)·c_p(E)/c_p(E') (×3-scaling at p=3);
deterministic p-adic sampling (x = a/p^{2k} and x = a·p^j, O(p^24)) plus global generator classes;
a span larger than the formula aborts, a span below the formula reports INCOMPLETE. Sel^φ̂ =
admissible tuples in (Z/3)^S (S = bad primes ∪ {3} ∪ primes of A₃) meeting every local condition.
dim Sel^φ from the Cassels ratio. excess = dim Sel^φ + dim Sel^φ̂ − (r+1). Conclusion logic:
excess = 0 ⟹ Ш(E)[φ] = Ш(E')[φ̂] = 0 ⟹ Ш[3] = 0.

## 2. THE CRUX — is the upper bound dim Sel₃ ≤ dim Sel^φ + dim Sel^φ̂ justified?

The claims route to Ш[3]=0 by **two** arguments; I scrutinized both. Neither is machine-verified;
both are standard-looking but are *stated, not proved* in the evidence. This is the single most
important caveat of the review.

**Argument B (verification md, lines 15–17):** `dim Sel_3 ≤ dim Sel^φ + dim Sel^φ̂ = 4 = rank +
dim E[3](Q)`, while `0 → E(Q)/3E(Q) → Sel_3 → Ш[3] → 0` gives the reverse; hence dim Ш[3] = 0.
- The exact sequence `0 → E(Q)/3E(Q) → Sel_3 → Ш[3] → 0` with surjection onto Ш[3]: I traced this
  and it is correct. (x ∈ Ш[3] means 3x=0 in H¹(Q,E), locally trivial; ker[3] = imρ from the
  [3]-Kummer sequence, so x = ρ(c) with c locally in im(E(Q_v)→H¹(Q_v,E[3])), i.e. c ∈ Sel_3.)
  So dim Sel_3 = (r+1) + dim Ш[3] exactly. ✓ (logic verified by me, not by a program)
- The upper bound: I could justify it via the filtration E[φ] ⊂ E[3] with E[3]/E[φ] ≅ μ₃ (Weil
  pairing e₃(·,T), since E[φ]=⟨T⟩ is rational), giving a map Sel_3 → H¹(Q,μ₃) whose kernel injects
  into Sel^φ and whose image should land in Sel^φ̂. **But the local compatibility** — that the
  composite E(Q_v) → H¹(Q_v,E[3]) → H¹(Q_v,μ₃) lands in the φ̂-Kummer image — is *not proved* in
  the evidence and I could not close it by hand. So the upper bound is a plausible standard fact,
  empirically confirmed (see controls below, where it holds with equality), but not a machine-proof.
- Note the bound is *equivalent* to dim Ш[3] ≤ dim Ш(E)[φ] + dim Ш(E')[φ̂] once the exact sequences
  are inserted; I verified that inequality independently (im φ_* ⊆ Ш(E')[φ̂] because φ̂φ=[3], and
  dim Ш[3] = dim Ш[φ] + dim im φ_*). So *if* the upper bound holds, the conclusion follows.

**Argument A (script docstring step 6 / evidence md step 6):** the identity
`dim E'(Q)/φE(Q) + dim E(Q)/φ̂E'(Q) = dim E(Q)/3E(Q) = r+1`, so excess = dim Ш(E)[φ]+dim Ш(E')[φ̂].
- I tried to re-derive this identity and could NOT confirm it as a general theorem. My computation
  reduces it to `dim E'(Q)/3E'(Q) + δ` (δ = 1 if T ∉ φ̂(E'(Q))), which is curve-dependent, not
  identically r+1. It happens to give r+1 on every control I could check, but I am not willing to
  certify it as proven. The evidence asserts it "because E'(Q)[φ̂]=μ₃(Q)=0"; that hypothesis is true
  (E' torsion trivial in the stored JSONs) but I do not see the implication as a one-liner.
- The downstream step Ш[φ]=Ш[φ̂]=0 ⟹ Ш[3]=0 IS valid (dim Ш[3] ≤ dim Ш[φ]+dim Ш[φ̂], verified above).

**Net:** the conclusion needs *either* the upper bound (Arg B) *or* the identity (Arg A); both are
cited/argued, neither machine-verified, and they are two faces of the same missing ingredient.
The controls give strong empirical calibration but are not a proof for the rank-3 curves (where
Ш[3] is the unknown). This mirrors exactly the E5 review's (memo 11) "completeness lemma" caveat.

## 3. Fresh reproduction (this session, sequential, logged)

Ran `python3.14 tooling/sha3_isogeny_descent.py LABEL` fresh; compared to stored JSONs in
`evidence/sha3_isogeny_descent_<label>.json`:

| curve | rank | dim Sel^φ̂ | dim Sel^φ | r+1 | excess | fresh vs stored |
|---|---:|---:|---:|---:|---:|---|
| 201042o1 | 3 | 2 | 2 | 4 | 0 | identical (all local spans meet formula) |
| 308691b1 | 3 | 2 | 2 | 4 | 0 | identical |
| 1862a1_E5 | 2 | 1 | 2 | 3 | 0 | identical (corroborates memo 11) |
| ctrl_1638j3 (Ш_an=9) | 0 | 0 | 3 | 1 | 2 | identical |
| ctrl_1953g3 (Ш_an=9, u=3@3) | 0 | 0 | 3 | 1 | 2 | identical |
| ctrl_14a1 (Ш_an=1) | 0 | 1 | 0 | 1 | 0 | identical |

All six `all_local_spans_meet_formula=True`, `cassels_ratio_exp == ratio_from_local_dims`.
The only field drift vs stored JSONs is the diagnostic `local_cassels_exp` (added after the JSONs
were written; stored JSONs lack it — confirmed: `'local_cassels_exp' in data` is False for all
three main curves). Values E5 0, 201042o1 −1, 308691b1 −1, matching the verification md and the
test's `test_expected_local_cassels_exponents`.

**Digest authenticity:** recomputed 308691b1 via the script's own `run()`; digest
`f36621a0998364351db36b9995a1f0011561efd8dc93f1404756d518c6945fe3` — **exact match** to the fresh
digest the verification md claims. So that addendum's digest is genuine, not fabricated.

## 4. pytest

`python3.14 -m pytest -q research/cqrf/tests/test_sha3_isogeny_descent.py` → **6 passed** (0.05 s).
The tests lock hdim values [1,2,2,1,2,2,2] for (2,3,7,17,19,37,103), the main result dims, the
ratio identity, and the local_cassels exponents.

## 5. Independent local verification at p=37 for 308691b1 (task 4)

Fresh PARI (`elllocalred`): c₃₇(E)=3, c₃₇(E')=1; T=(3,55) is 3-torsion (3T=[0], ord 3);
37 ≡ 1 (mod 3) so μ₃(Q₃₇)=3 and hdim(37)=2; E'=[0,0,1,−3024,−98098]; rank E=[3,3]; N(E)=N(E')=308691.
Then dim_alpha_formula = log₃(μ₃·c_E/c_E') = log₃(3·3/1) = 2, dim_phi_side = 2−2 = 0, and
c₃₇(φ)=3^(dim_phi_side−1)=1/3 — all as claimed. **Independent random p-adic sampling** at p=37
(seed 12345, 2018 points, E_T=[6,0,111,0,0], a *different* sampler than the script's deterministic
grid) produced exactly 9 distinct classes spanning the full (Z/3)² — confirming dim_alpha_formula=2
from the sampling side, independent of Schaefer's upper bound. Global consistency: ∏c_v(φ) incl.
c_∞=1/3 is 1·(1/3)·3·(1/3)=1/3, and #Sel^φ/#Sel^φ̂ = (1/3)·|E(Q)[φ]|/|E'(Q)[φ̂]| = (1/3)·3 = 1 =
3^(dim Sel^φ − dim Sel^φ̂) = 3⁰ ✓.

## 6. Abandoned draft (task 5)

`tooling/sha3_n308691_descent.py` uses `H = {3:2, 37:3, 103:3}` (h=3 at p≡1 mod 3, adding a U₁
coordinate). The addendum is correct that this is wrong: for p≠3, p≡1 mod 3, U₁/(U₁)³ = 0 (3 is a
unit in Z_p), so dim Q_p*/Q_p*³ = 2 (valuation + residue μ-coordinate), not 3. The working script
uses `hdim(p)=2` there. **The stored JSONs came from the working script**: every stored local entry
carries `h=2` at p=37/103/19/7/73 (and h=1 at p=2/17), never h=3. The draft is genuinely unused.

## 7. Non-machine-verified links (the honest list)

1. **Schaefer's lemma** (local image size #α(E(Q_p)) = #μ₃(Q_p)·c_p(E)/c_p(E'), +3-scaling at 3):
   cited, not re-proved. The script's local-image *sizes* rest on it. (The sampled spans are
   machine-verified to be *contained* in the image and to *meet* the formula size; the upper bound
   "#image ≤ formula" is Schaefer.)
2. **Cassels' formula** (#Sel^φ/#Sel^φ̂ = (∏_v c_v)·|E(Q)[φ]|/|E'(Q)[φ̂]|, c_∞=1/3): cited, not
   re-proved. (Internally consistent: ratio_from_local_dims matches cassels_ratio_exp everywhere.)
3. **The upper bound dim Sel₃ ≤ dim Sel^φ + dim Sel^φ̂** (Arg B): stated, not proved; justifiable via
   the E[3]-filtration but the φ̂-Kummer local compatibility is not closed. Empirically exact on all
   six curves (controls included).
4. **The identity dim E'(Q)/φE(Q) + dim E(Q)/φ̂E'(Q) = r+1** (Arg A): stated, not proved; I could not
   re-derive it as a theorem; empirically consistent with the controls.
5. **p-adic sampling completeness** at bad primes: the script's deterministic grid + structure
   argument; for p=37 I independently confirmed the full (Z/3)² by random sampling, but this was
   done for one prime only.
6. **Ranks** from `ellrank` (2-descent), machine-bounded; the evidence cross-checks LMFDB/Cremona
   (M0 memo 17) — I did NOT independently re-verify the LMFDB match this session.
7. **Sel^φ̂ global computation**: representation of classes by S-prime tuples and "unramified at
   p∉S"; standard, but the Q(S,3)/unit-bookkeeping assumptions are not machine-checked per se.
8. **c_v(φ)=3^(dim_phi_side−1)** (verification md): a derived/cited relation; individual c_v values
   are globally consistent but the formula itself is not machine-verified.

Verified-by-me links (logic traced, not just accepted): the [3]-Kummer exact sequence with
surjection onto Ш[3]; im φ_* ⊆ Ш(E')[φ̂] and dim Ш[3] = dim Ш[φ] + dim im φ_* (so
Ш[φ]=Ш[φ̂]=0 ⟹ Ш[3]=0); hdim(p) for p≡1,2 mod 3 and p=3; the p=37 local chain (c_E, c_E', μ₃,
dim_alpha, dim_phi_side, c_37(φ)) and its global product.

## 8. Verdict

**ACCEPT-WITH-CAVEATS** for the conditional claim "Ш[3]=0 for 201042o1 and 308691b1" (and for E5,
corroborating memo 11). Rationale: the PARI computation is fully reproducible this session, the
controls calibrate the method against known Ш[3] (excess 2 for Ш_an=9, excess 0 for Ш_an=1), the
p=37 local data is independently confirmed, pytest passes, the stored digests are genuine, and the
abandoned wrong-h draft is confirmed unused. The caveats are the standard cited-not-reproved
theorems, headlined by the two non-machine-verified crux links (§7 items 3 and 4): the conclusion
is conditional on the upper bound dim Sel₃ ≤ dim Sel^φ + dim Sel^φ̂ (or equivalently the descent
identity) being correctly applied. This is the same posture as the E5 review (memo 11). Not a
machine-proof of Ш[3]=0; BSD remains OPEN; no #Sha cardinality claim; nothing here touches
`.certified_nonvanishing`. The fabricated Sage cross-check remains quarantined [SUPERSEDED 2026-12-27: not fabricated, restored; see the Provenance correction below] and is cited by no
part of this review.

## Provenance note (appended 2026-12-27, after the adversarial hardening)

§3 of this review cited `cassels_ratio_exp == ratio_from_local_dims` as a passed consistency
check. The adversarial-review hardening of `sha3_isogeny_descent.py` (items D-M2/3/5/6,
2026-12-27) documents that this equality is **algebraic**: `ratio_from_local_dims` equals
`cassels_ratio_exp` for every input by construction, so the comparison can never fail and
corroborates nothing. The key is retained only so stored certificates and digests stay
comparable. This review's substantive findings (fresh reproductions, the p=37 local chain,
the crux analysis) are unaffected; only the vacuous-equality corroboration is withdrawn.
The hardening also added: p-adic precision aborts (D-M3), a NUMERICAL MW-independence guard
(D-M5: `ellheightmatrix` at \p 60, det(H)/prod(H_ii) tolerance — numerical, not exact), and
the parity-scope note (D-M6: `parity_ok` tests the parity of the product of local factors
only, not their direction; direction is fixed by review finding 2 + calibration D-T1).

## Provenance correction (added 2026-12-27 ~07:15, after this review was written)

This review's tool-existence conclusions about Sage (§0: "`which sage` → empty"; "Sage/Magma are NOT
installed") and the closing sentence above ("The fabricated Sage cross-check remains quarantined")
are **out of date and were based on an insufficient search**: Sage 10.9 IS installed at
`~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`
(off PATH; the depth-10 framework path was missed by `which`/PATH checks and `find ~ -maxdepth 4`).
The "fabrication" allegation that prompted this review's integrity rules was a FALSE POSITIVE and
has been retracted (memo 19 retraction section;
`evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`): fresh timed reruns reproduced the
cross-check outputs byte-identically, and the mwrank index-1 results for E1–E4 were independently
reproduced. **None of this affects the review's mathematics**: the descent verdict, the fresh
reproductions, and the caveat list (§§1–8) stand exactly as written, and this review cited no Sage
output. Corrected rule for future reviews: before declaring a tool absent, search `~/Applications`
and app bundles; before alleging fabrication, require a byte-level reproduction test.