# Agent 10 — independent cross-checks + parity angle (rank-3 BSD sprint)

Date: 2026-12-27. Tools: PARI/GP 2.19.1 (`/opt/homebrew/bin/gp`, `default(parisizemax,1000000000)`,
timeout 300 s/call, shared 8.6 GB machine); LMFDB via `webfetch` + code-mode `fetch` (LMFDB Release 1.2.1).
Every number below is from an actual run or a fetched page; nothing is recalled from memory except
theorem statements in §3, which are flagged. BSD remains OPEN; no #Sha claim is made anywhere here.

Curves: E1 = y²=x³−16x+1, E2 = y²=x³−13x+4, E3 = y²=x³+14x+1, E4 = y²=x³+19x+16,
E5 = y²−7xy+7y=x³ (a-invs [−7,0,7,0,0], minimal model [1,0,1,−75,242]).

## 1. LMFDB cross-check (task 1) — what was fetched, what came back

Access log (exact URLs):

- Search pages (all succeeded, first burst):
  - `https://www.lmfdb.org/EllipticCurve/Q/?conductor=65428` → 6 matches. 65428.a1 (Cremona 65428d1):
    y²=x³−16x+1, N=2²·11·1487=65428, rank 3, torsion trivial, Ш_an=1, Reg 0.930956925,
    MW gens [(0,1),(−2,5),(4,1)], "no rational isogenies" (class size 1). Page states LMFDB is
    complete for N ≤ 500000.
  - `?conductor=66848` → 10 matches. 66848.a1 (Cremona 66848j1): rank 3, trivial torsion, Ш_an=1,
    Reg 1.360700467, gens [(−1,4),(−3,4),(0,2)], no rational isogenies.
  - `?conductor=88024` → unique match. 88024.a1: rank 3, trivial torsion, Ш_an=1, Reg 1.981638427,
    gens [(0,1),(1,4),(4,11)], no rational isogenies.
  - `?conductor=274784` → 2 matches. 274784.a1: rank 3, trivial torsion, Ш_an=1, Reg 4.566550034,
    gens [(1,6),(3,10),(9/2,67/2)], no rational isogenies; 274784.b1: rank 2 (3-isogenous partner class).
  - `?conductor=1862` → 11 matches. 1862.a1 (Cremona 1862a1): y²+xy+y=x³−75x+242, rank 2, torsion Z/3,
    Ш_an=1, Reg 0.852269403, gens [(5,−4),(6,1)], mod-3 image 3B.1.1 / ℓ-adic 3.8.0.1, adelic level 114
    index 16; isogeny class 1862.a has degree 3 (1862.a1 ↔ 1862.a2, rank 2, trivial torsion).
- Curve pages (succeeded after reCAPTCHA cooldown; 65428.a1 via `webfetch`, the rest via code-mode
  `fetch` after the session restart): `/EllipticCurve/Q/65428.a1/`, `/66848.a1/`, `/88024.a1/`,
  `/274784.a1/`, `/1862.a1/`, `/1862.a2/`. Each returned the full BSD-invariants block and the local
  data table (Tamagawa numbers, Kodaira symbols, local root numbers) — see §2 table.
- Exact failures (no values invented):
  - `https://www.lmfdb.org/api/` → HTML index ("very basic API"); the table paths named in the task
    (ec_curvedata/ec_localdata/ec_mwbsd) are not endpoints there.
  - `https://www.lmfdb.org/api/elliptic_curves/?conductor=i65428&_format=json` (and i1862) → HTTP 200
    but body is a Google reCAPTCHA challenge page (bot protection; intermittent — the same URLs
    succeeded on retry after cooldown via the other egress path).
  - `https://api.lmfdb.org/` → DNS `ENOTFOUND`.
  - Direct `fetch` of curve pages initially returned a 21429-byte reCAPTCHA interstitial; the search
    pages and (later) the curve pages loaded once the burst cooled.
  - Local PARI elldata `/opt/homebrew/share/pari/elldata/`: 497 files covering conductors 18002–18500
    only — none of our N; not usable for these curves.

Reliability: LMFDB search + curve pages = HIGH (release 1.2.1, completeness asserted for N ≤ 500000,
all five conductors below that bound; two independent fetch paths agreed).

## 2. PARI/GP 2.19.1 independent verification (task 2)

All values below are from actual GP runs (scripts /tmp/bsd10_check.gp, bsd10_sat.gp, bsd10_tam.gp,
bsd10_tam2.gp, bsd10_omega.gp, bsd10_omega4.gp, bsd10_e5.gp, bsd10_e5b.gp, bsd10_final.gp).
Tamagawa numbers from `ellglobalred(E)` (`gr[5][i][4]`); note `elllocalred`'s second component is NOT
the Tamagawa number (first-pass misread corrected — see bsd10_tam.gp vs bsd10_check.gp).

| invariant | E1 (−16,1) | E2 (−13,4) | E3 (14,1) | E4 (19,16) | E5 [−7,0,7,0,0] |
|---|---|---|---|---|---|
| LMFDB / Cremona | 65428.a1 / 65428d1 | 66848.a1 / 66848j1 | 88024.a1 / 88024a1 | 274784.a1 / 274784a1 | 1862.a1 / 1862a1 |
| N = ellglobalred | 65428 | 66848 | 88024 | 274784 | 1862 |
| elltors | trivial | trivial | trivial | trivial | Z/3 = ⟨(0,0)⟩ |
| ellrank | [3,3,0,…] | [3,3,0,…] | [3,3,0,…] | [3,3,0,…] | [2,2,0,…] |
| ellrootno | −1 | −1 | −1 | −1 | +1 |
| ellanalyticrank | [3, 44.1788617425813] | [3, 46.5958270250345] | [3, 45.8761364394768] | [3, 101.753891034275] | [2, 3.6536157048690] |
| Tamagawa c_p (bad primes) | 3,1,1 (2,11,1487) | 2,1 (2,2089) | 2,1 (2,11003) | 2,1,1 (2,31,277) | 2,3,1 (2,7,19) |
| ∏ c_p | 3 | 2 | 2 | 2 | 6 |
| ellsaturation(E,L,100) | same lattice | same lattice | same lattice | same lattice | same group (basis change: (−14,−56) = −(−14,−49)) |
| ellisomat(E,3,1) | 1 class, Mat(1) | 1 class, Mat(1) | 1 class, Mat(1) | 1 class, Mat(1) | 2 classes, degree [1,3;3,1] |
| Reg = matdet(ellheightmatrix) | 0.930956925911069060655… | 1.36070046706514704212… | 1.98163842702494908245… | 4.56655003492058511722… | 0.852269403355797170597… |
| Ω numeric (peak-split, §2.1) | 2.63640684075606798… | 2.85366668080494811… | 1.92921741818255064… | 1.85687025318455674… | 3.21519435974375704… |
| BSD ratio L^(r)(1)/r! ÷ (Ω·Reg·∏c·1/tors²) | 1.000…0 (40 dp) | 1.000…0 (47 dp) | 1.000…0 (47 dp) | 1.000…040 (47 dp) | 1.000…00288 (31 dp) |

LMFDB cross-check of every row (from the fetched curve pages): conductors ✓; ranks (3,3,3,3,2) ✓;
torsions (triv×4, Z/3) ✓; analytic ranks (3,3,3,3,2) ✓; Tamagawa products 3,2,2,2,6 ✓ (local tables:
65428.a1 c=(3,1,1) Kodaira IV@2, I₁@11, I₁@1487; 66848.a1 c=(2,1) III@2, I₁@2089; 88024.a1 c=(2,1)
III@2, I₁@11003; 274784.a1 c=(2,1,1) III@2, I₁@31, I₁@277; 1862.a1 c=(2,3,1) I₂@2, IV@7, I₁@19);
regulators ✓ (20+ digits); real periods ✓ (2.636407, 2.853667, 1.929217, 1.856870, 3.215194);
special values L^(r)(1)/r! ✓ (7.363143624, 7.765971171, 7.646022740, 16.958981839, 1.826807852 —
PARI's ellanalyticrank returns the raw L^(r)(1); dividing by r! matches LMFDB to ≥10 digits);
Ш_an = 1 for all five ✓; "no rational isogenies" for E1–E4 ✓ (= ellisomat Mat(1)); 1862.a class
degree 3 ✓ (= ellisomat [1,3;3,1]).

Local root numbers (LMFDB tables) vs PARI ellrootno: finite products are E1 (−1)(+1)(−1)=+1,
E2 (−1)(−1)=+1, E3 (+1)(+1)=+1, E4 (+1)(+1)(+1)=+1, E5 (+1)(+1)(−1)=−1. With the archimedean factor
w_∞=−1 (i.e. w = −∏_{p<∞} w_p) the global root numbers are −1,−1,−1,−1,+1 — matching ellrootno and
the parity of r_an (3,3,3,3 odd → −1; 2 even → +1). All five consistent.

**No disagreement between PARI and LMFDB on any checkable invariant.**

### 2.1 Non-obvious numerical trap: 1862.a1 period (flagged)

Naive `intnum` of the disc<0 period integral Ω = ∫_e^∞ dx/√f (f from completing the square on the
minimal model; E5: e = −10.055144512568810…, Q(x)=x²+(e+p)x+(e²+pe+q), p=1/4, q=−149/2) returned
2.9222151284826346 — a −9.1% error — because the integrand 2/√Q(e+s²) has a sharp peak: Q attains
Qmin = 0.056930312410890… at x* = 4.902572256284405…, s₀ = 3.867520752220111…, peak height ≈ 8.4,
which adaptive quadrature undersampled (a second unsplit run at realprecision 60 gave 3.1637959864…,
−1.6% — the unsplit value is not reproducible). Splitting at s₀:
part1 = 1.605535136530533…, part2 = 1.609659223213223…, Ω = 3.215194359743757043071803909773970…
which matches LMFDB's 3.215194 to 32 digits and restores the BSD ratio to
1.000000000000000000000000000000002881… (31 digits). Lesson: for these period integrals, always
split at the minimum of Q; an unsplit `intnum` can silently produce a false BSD "failure".
(E1/E2 disc>0 oval integrals ∫₀^π dt/√(A−B cos t) and E3/E4 have Qmin ≥ 14 — no peak, unsplit safe;
their ratios were 1.000… to 40–47 digits.)

### 2.2 Disagreement with existing grid data (flagged for agents 2/3)

`00_direct_session_progress.md` §3/§6 calls E′ := y² = x³ − (3577/48)x + 214669/864 the rational
3-isogenous partner of E5. It is not: that curve is **E5 itself** in short Weierstrass form.
Evidence (all computed): completing the square+cube on E5's minimal model [1,0,1,−75,242] (or on the
original [−7,0,7,0,0]) gives A = −3577/48, B = 214669/864; c₄ = −48A = 3577 and c₆ = −864B = −214669
are exactly E5's invariants (j = −19061833/76 = LMFDB 1862.a1's j ✓); the grid's "rational 3-torsion
generator (49/12, 7/2)" is the image of E5's (0,0) under x ↦ x+49/12, y ↦ y+(−7x+7)/2; and
`ellisomat(E5,3,1)` lists this curve FIRST (= E5). The true partner is LMFDB 1862.a2 =
y²+xy+y=x³+170x+1320 ≅ y² = x³ + (8183/48)x + 1128421/864 (c₄ = −8183 ✓), which has **trivial**
torsion (LMFDB; fetched), tam product 18 (I₆@2, IV@7, I₃@19), Ω = 1.071731, Reg = 0.094697,
Ш_an = 1, and the same leading term 1.826807852 (isogenous ⇒ same L-function ✓ — independent
confirmation of the 3-isogeny). Consequence: grid §6's "subtle point" (E′ has rational 3-torsion not
in ker φ̂) rests on the misidentified curve and must be redone with 1862.a2; the φ̂-descent obstruction
analysis in §6 needs the corrected partner. (Grid §2 saturation claims and §3 invariants for E5 itself
— N=1862, root number +1, torsion Z/3=⟨(0,0)⟩, rank 2 saturated <100, rational 3-isogeny — all agree
with my runs; §4's negative 3-isogeny check for the four rank-3 curves agrees with ellisomat and the
LMFDB "no rational isogenies" statements.)

## 3. Non-obvious parity check (task 3): w = −1, rank 3 ⇒ parity of dim_F3 Ш[3]

Setup (all verified above): for E1–E4, w(E) = −1 (ellrootno; LMFDB local root numbers), algebraic
rank 3 with trivial torsion and generators saturated below 100 (ellsaturation), r_an = 3
(ellanalyticrank; LMFDB), Ш_an = 1 (LMFDB). Question: under "3-Selmer finite and Ш[3] finite", is
dim_F3 Ш(E)[3] forced even (|Ш[3]| a square)? Theorem statements below are from memory and flagged;
the linear algebra and the exact sequence are exact.

**Theorem A (functional equation; unconditional).** For E/Q, Λ(E,s) = (√N/2π)^s Γ(s) L(E,s) satisfies
Λ(E,2−s) = w(E)·Λ(E,s) with w(E) = ∏_v w_v ∈ {±1} (local root numbers, incl. w_∞ = −1 for E/Q).
Hence ord_{s=1} L(E,s) ≡ (1−w(E))/2 (mod 2): w = −1 forces the analytic rank odd. Verified here:
w = −1, r_an = 3 for E1–E4. [No finiteness hypothesis.]

**Theorem B (Cassels–Tate pairing is alternating for p odd).** For E an elliptic curve over a number
field K and p an odd prime (p = 3 here), the Cassels–Tate pairing ⟨−,−⟩: Ш(E/K) × Ш(E/K) → Q/Z
restricts to an F_p-bilinear alternating pairing on Ш(E/K)[p] (for D ∈ Ш[p], ⟨D,D'⟩ ∈ (1/p)Z/Z ≅ F_p
since p⟨D,D'⟩ = ⟨pD,D'⟩ = 0), and ⟨D,D⟩ = 0 for all D ∈ Ш(E/K)[p]. Hypotheses: E/K, p odd only;
no finiteness needed for the statement (Ш[3] is an F_3-space regardless; the task assumes it finite).
For p = 2 the pairing need not be alternating on all of Ш[2] — the oddness of 3 is essential.
[Ref: Cassels (1962); see also Tate's thesis and Milne, *Arithmetic Duality Theorems*; exposition in
Cremona, *Algorithms for Modular Elliptic Curves* §11 and Connell's survey — reference details from
memory, verify before citing.]

**Proposition C (linear algebra; exact).** Let V be a finite-dimensional F_3-space and β: V×V→F_3
alternating. Then rad(β) = {x : β(x,·)=0} satisfies dim_F3(V/rad β) even (a non-degenerate alternating
form forces even dimension: for odd n every alternating matrix has det = −det, hence det = 0 in
char ≠ 2), so **dim_F3 V ≡ dim_F3 rad(β) (mod 2)**. In particular if β is non-degenerate (rad = 0),
dim_F3 V is even and |V| = 3^{dim V} is a perfect square. Alternation alone gives only the congruence
modulo the radical — it does NOT by itself force evenness.

**Exact sequence D (standard).** 0 → E(Q)/3E(Q) → Sel_3(E) → Ш(E)[3] → 0 (Sel_3 = the 3-Selmer group
via H¹(Q,E[3])). Since E(Q) ≅ Z³ (rank 3, torsion trivial — verified), E(Q)/3E(Q) ≅ (Z/3)³ and
**dim_F3 Ш[3] = dim_F3 Sel_3 − 3**; hence dim_F3 Ш[3] even ⟺ dim_F3 Sel_3 odd. (Sel_3 finite ⟺ Ш[3]
finite here, since E(Q)/3 is finite — the task's two finiteness assumptions are equivalent.)

**Duality E (Tate / Artin–Mazur–Milne).** The Cassels–Tate pairing Ш(E/K)[3^∞] × Ш(Ê/K)[3^∞] → Q/Z
is perfect; for an elliptic curve Ê ≅ E (via the origin), and E[3] is self-dual via the Weil pairing.
So for E/Q the CT pairing on Ш[3]×Ш[3] is induced by a perfect duality pairing. *Flagged subtlety:*
whether the restriction of the perfect p-primary pairing to Ш[3]×Ш[3] is itself perfect is the point
on which an unconditional "dim even" would rest; I do not settle it from memory. (If it is perfect,
Proposition C gives dim_F3 Ш[3] even with NO parity hypothesis at all — alternation + non-degeneracy.)

**Conclusion (precise, with hypotheses).** Under the task's assumptions (Sel_3 finite, Ш[3] finite):
- From B + C: dim_F3 Ш[3] ≡ dim_F3 rad(⟨,⟩_3) (mod 2). Evenness is forced iff the radical is even-
  dimensional; non-degeneracy of the CT pairing on Ш[3] is sufficient (and then |Ш[3]| is a square).
- From D + the 3-parity statement "dim_F3 Sel_3(E) ≡ r_an(E) (mod 2)": dim_F3 Ш[3] ≡ r_an − rank =
  3 − 3 = 0 (mod 2), i.e. **even**, so |Ш[3]| = 3^{2k} is a square. The root number enters here via
  Theorem A (w = −1 ⟹ r_an odd). Status of the 3-parity statement: for p = 2 over Q it is a theorem
  (the 2-parity theorem); for odd p I am NOT asserting it as an unconditional theorem from memory —
  it is the p-parity statement, with unconditional results in the literature (e.g. via Euler-characteristic
  / local-invariant formulas for H¹(G_S,E[p]), Nekovář Selmer complexes) whose exact scope I cannot cite
  reliably here. This is the one link that is conditional, and it is flagged as such.
- Consistency with the data: LMFDB Ш_an = 1 for all five curves (fetched) ⟹ Ш[3] conjecturally
  trivial, dim 0 — even ✓, consistent with every route above. **No #Sha claim is made; BSD remains
  OPEN.** For E5 (w = +1, r_an = 2): the same sequence gives dim Ш[3] ≡ 2 − 2 = 0 (mod 2) — also even.

## 4. Bottom line

- All five curves: PARI/GP 2.19.1 and LMFDB 1.2.1 agree on every checkable invariant (N, torsion,
  rank, root number, analytic rank, Tamagawa numbers/products, regulator, real period, special value,
  Ш_an, isogeny structure). Numerical BSD ratios = 1.000… (31–47 digits) with Ш_an = 1.
- Two non-obvious findings: (i) the unsplit-`intnum` period trap for 1862.a1 (−9.1% silent error;
  peak-splitting required — §2.1); (ii) the grid's "E′" is E5's own short Weierstrass model, not the
  3-isogenous partner; the true partner is 1862.a2 with trivial torsion (§2.2 — flag for agents 2/3).
- Parity (§3): w=−1 + rank 3 forces dim_F3 Ш[3] even (|Ш[3]| square) under alternation + non-degeneracy
  of the CT pairing, or via the exact sequence + the 3-parity Selmer statement (flagged as the one
  conditional link). Data consistent (Ш_an=1). No #Sha claim; BSD OPEN.

Output: this file only (`research_notes/bsd_10_agents/10_crosscheck.md`); no existing file modified.