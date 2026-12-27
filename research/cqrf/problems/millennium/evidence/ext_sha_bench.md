# B1 — external-frontier bench: nontrivial Sha[2] and multi-prime Tamagawa splits

Status: curve-level computation, recorded; BSD remains `OPEN`. Rule applied: a bench counts as progress only if it measures a curve outside cycle 1's two batch-local comfort zones (`prod c_p = c_2` and `Sha[2] = 0`) with every field tagged by provenance. This receipt is about the instrument's reach, never about the BSD conjecture; the ledger status is unchanged.

Provenance tags used in every table header: `rec` = independently recomputed in this run (PARI/GP 2.19.1 from the Cremona elldata minimal model, or Arb python-flint 0.9.0); `cat` = cataloged (LMFDB, retrieved as recorded under Inputs). Fields LMFDB does not store are written `absent`, never guessed.

## Inputs

| input | value |
|---|---|
| git commit | 0b4535eb5d3233eef5f6d39163057dc47c7f791c |
| PARI/GP | 2.19.1 (realprecision 80, parisize 512000000) |
| Arb working precision | 192 bits |
| python-flint | 0.9.0 |
| python | 3.14.8 |
| digest algorithm | sha256 |
| elldata source path | `/opt/homebrew/share/pari/elldata` |
| elldata files read (conductor-ranged, in order) | ell0.gz (a7bffddd29b02b85...) |
| full elldata digests | ell0.gz = a7bffddd29b02b85d00812dc0aa3aff11b8f8432bebf326193a7813da5f1f110 |
| LMFDB source | LMFDB https://www.lmfdb.org/api/ — ec_curvedata, ec_localdata, ec_mwbsd (REST API, _format=json) |
| LMFDB queries | per curve: ec_curvedata/?Clabel=s<Cremona>, ec_localdata/?lmfdb_label=s<LMFDB>, ec_mwbsd/?lmfdb_label=s<LMFDB> |
| LMFDB retrieved | 2026-12-27 (first ec_curvedata response timestamp 2026-12-27T00:46:53.780545) |
| LMFDB snapshot sha256 (canonical json) | bc0549b003600a7d9d33da9787157abfc81ba1cc96f12d25ced883ce505f9b51 |
| tool sha256 (`tooling/ext_sha_bench.py`) | b2131392f2b1f33db1877a82b2a342627d674d4fb483bc3e3503a0e77c79d75e |
| decimal tolerance (rec vs cat) | relative <= 1e-28 (LMFDB RealLiterals are 97-bit, ~29 decimal digits) |
| ball checks | rigorous Arb enclosure overlap, no tolerance |
| `evidence/bsd_elldata_crosscheck.json` sha256 | 17ec6f1008b21842fbd167c93bf48649057eb8c724d4ca17e72884e67f2877c5 |
| `specs/BSD_PHASE1_SPEC_2026-12-26.md` sha256 | beebbc200d507b1087e601cb7b1564dfccd5d74f794e457f49b2ef69a8615fbb |

## Selection — conductor-bounded scan, not the box survey

Effort-0 PARI `ellrank` over every Cremona model with N <= 700 (`/opt/homebrew/share/pari/elldata/ell0.gz`, N in [11, 999]): **3306 models**, of which **45 carry s > 0** (all s = 2) and **3 have r1 < r2** (rank not pinned at effort 0: 210e7, 210e8, 582d3). 45 of the s = 2 curves are rank 0 with root number +1 in this run. The s = 2 labels: 66b3, 102b5, 114c3, 120a5, 130b3, 195a7, 210c5, 210e5, 240d3, 258d3, 294c3, 312c3, 330b6, 330c6, 330d3, 336d3, 390b5, 410b3, 435d3, 438e2, 442a2, 442d2, 462f3, 480b2, 480h2, 504c3, 504g3, 510e4, 510e7, 525b5, 558c3, 570g3, 570i4, 570m4, 571a1, 582b2, 582d2, 582d4, 600d5, 630j3, 646b2, 646e2, 646e4, 690k4, 690k5.

Three of them are bench targets (571a1, 102b5, 114c3); the other seven targets extend the Tamagawa axis. This scan is conductor-bounded over the Cremona database — it is not the R = 10/14/20 short-model box survey, and the four cycle-1 R = 20 curves (N = 65428, 66848, 88024, 274784) lie outside N <= 700 and are not touched.

## The ten curves

| curve | N (cat/rec) | role |
|---|---:|---|
| 11a1 | 11 / 11 | odd conductor; prod c = 5 entirely from one odd prime (I5 split at 11); no p = 2 factor |
| 15a1 | 15 / 15 | odd conductor; prod c = 8 = I4 at 3 (c = 2, non-split) x I4 at 5 (c = 4, split) |
| 27a1 | 27 / 27 | odd conductor; additive IV* at 3, c = 3 |
| 27a3 | 27 / 27 | odd conductor; additive II at 3, c = 1 (same conductor as 27a1) |
| 36a3 | 36 / 36 | even N; c_2 = 1 (IV at 2) yet prod c = 2 via odd III* at 3 |
| 49a1 | 49 / 49 | odd conductor; additive III at 7, c = 2 |
| 102b5 | 102 / 102 | s = 2 witness; even N with prod c = 4 != c_2 = 1 (odd I2, c = 2, at 3 and 17) |
| 114c3 | 114 / 114 | s = 2 witness; prod c = c_2 = 5 although odd I3 at 3 (c = 1) is non-I1 |
| 571a1 | 571 / 571 | s = 2 witness; rank 0, semistable, cataloged #Sha = 4 |
| 571b1 | 571 / 571 | rank 2 anchor; label provenance for the plan's #Sha = 4 claim |

## Global invariants — cataloged vs recomputed

| curve | N cat | N rec | u rec | \|D\| cat | \|D\| rec | rank cat | r1 = r2 rec | an cat | an rec |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| 11a1 | 11 | 11 | 1 | 161051 | 161051 | 0 | 0 = 0 | 0 | 0 |
| 15a1 | 15 | 15 | 1 | 50625 | 50625 | 0 | 0 = 0 | 0 | 0 |
| 27a1 | 27 | 27 | 1 | 19683 | 19683 | 0 | 0 = 0 | 0 | 0 |
| 27a3 | 27 | 27 | 1 | 27 | 27 | 0 | 0 = 0 | 0 | 0 |
| 36a3 | 36 | 36 | 1 | 314928 | 314928 | 0 | 0 = 0 | 0 | 0 |
| 49a1 | 49 | 49 | 1 | 343 | 343 | 0 | 0 = 0 | 0 | 0 |
| 102b5 | 102 | 102 | 1 | 5202 | 5202 | 0 | 0 = 0 | 0 | 0 |
| 114c3 | 114 | 114 | 1 | 16416 | 16416 | 0 | 0 = 0 | 0 | 0 |
| 571a1 | 571 | 571 | 1 | 571 | 571 | 0 | 0 = 0 | 0 | 0 |
| 571b1 | 571 | 571 | 1 | 571 | 571 | 2 | 2 = 2 | 2 | 2 |

| curve | tors cat | tors rec | root no rec | parity check | reg cat | reg rec |
|---|---|---|---:|---|---|---|
| 11a1 | 5 ([5]) | 5 ([5]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 15a1 | 8 ([2, 4]) | 8 ([4, 2]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 27a1 | 3 ([3]) | 3 ([3]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 27a3 | 3 ([3]) | 3 ([3]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 36a3 | 2 ([2]) | 2 ([2]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 49a1 | 2 ([2]) | 2 ([2]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 102b5 | 2 ([2]) | 2 ([2]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 114c3 | 2 ([2]) | 2 ([2]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 571a1 | 1 ([]) | 1 ([]) | 1 | ok | 1 | 1.00000000000000000000000000000000000000000000000000000000 |
| 571b1 | 1 ([]) | 1 ([]) | 1 | ok | 0.17725314026200493174409109973 | [0.177253140262004931744091099725954374009088919514882655914 +/- 2.36e-59] |

## Local data per bad prime

| curve | p | f cat | f rec | kod cat | kod rec | v cat | v rec | c cat | c rec | red cat | W cat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 11a1 | 11 | 1 | 1 | 9 (I5) | 9 (I5) | 5 | 5 | 5 | 5 | 1 | -1 |
| 15a1 | 3 | 1 | 1 | 8 (I4) | 8 (I4) | 4 | 4 | 2 | 2 | -1 | 1 |
| 15a1 | 5 | 1 | 1 | 8 (I4) | 8 (I4) | 4 | 4 | 4 | 4 | 1 | -1 |
| 27a1 | 3 | 3 | 3 | -4 (IV*) | -4 (IV*) | 9 | 9 | 3 | 3 | 0 | -1 |
| 27a3 | 3 | 3 | 3 | 2 (II) | 2 (II) | 3 | 3 | 1 | 1 | 0 | -1 |
| 36a3 | 2 | 2 | 2 | 4 (IV) | 4 (IV) | 4 | 4 | 1 | 1 | 0 | -1 |
| 36a3 | 3 | 2 | 2 | -3 (III*) | -3 (III*) | 9 | 9 | 2 | 2 | 0 | 1 |
| 49a1 | 7 | 2 | 2 | 3 (III) | 3 (III) | 3 | 3 | 2 | 2 | 0 | -1 |
| 102b5 | 2 | 1 | 1 | 5 (I1) | 5 (I1) | 1 | 1 | 1 | 1 | 1 | -1 |
| 102b5 | 3 | 1 | 1 | 6 (I2) | 6 (I2) | 2 | 2 | 2 | 2 | 1 | -1 |
| 102b5 | 17 | 1 | 1 | 6 (I2) | 6 (I2) | 2 | 2 | 2 | 2 | 1 | -1 |
| 114c3 | 2 | 1 | 1 | 9 (I5) | 9 (I5) | 5 | 5 | 5 | 5 | 1 | -1 |
| 114c3 | 3 | 1 | 1 | 7 (I3) | 7 (I3) | 3 | 3 | 1 | 1 | -1 | 1 |
| 114c3 | 19 | 1 | 1 | 5 (I1) | 5 (I1) | 1 | 1 | 1 | 1 | -1 | 1 |
| 571a1 | 571 | 1 | 1 | 5 (I1) | 5 (I1) | 1 | 1 | 1 | 1 | 1 | -1 |
| 571b1 | 571 | 1 | 1 | 5 (I1) | 5 (I1) | 1 | 1 | 1 | 1 | 1 | -1 |

Kodaira codes use the shared PARI/LMFDB integer encoding (2/3/4 = II/III/IV, 4 + nu = I_nu, negatives = stars). `red` (reduction type: 1 split, -1 non-split, 0 additive) and `W` (local root number) are cataloged-only context from `ec_localdata`: `elllocalred` does not return them, so they are not compared.

## Tamagawa split — the prod c_p vs c_2 axis

| curve | 2 \| N | c_2 rec | odd primes (p : c_p rec) | prod c rec | prod c cat | prod c = c_2? |
|---|---|---:|---|---:|---:|---|
| 11a1 | no | n/a | 11:5 | 5 | 5 | n/a (odd conductor) |
| 15a1 | no | n/a | 3:2 5:4 | 8 | 8 | n/a (odd conductor) |
| 27a1 | no | n/a | 3:3 | 3 | 3 | n/a (odd conductor) |
| 27a3 | no | n/a | 3:1 | 1 | 1 | n/a (odd conductor) |
| 36a3 | yes | 1 | 3:2 | 2 | 2 | **no** |
| 49a1 | no | n/a | 7:2 | 2 | 2 | n/a (odd conductor) |
| 102b5 | yes | 1 | 3:2 17:2 | 4 | 4 | **no** |
| 114c3 | yes | 5 | 3:1 19:1 | 5 | 5 | yes |
| 571a1 | no | n/a | 571:1 | 1 | 1 | n/a (odd conductor) |
| 571b1 | no | n/a | 571:1 | 1 | 1 | n/a (odd conductor) |

Every `prod c = c_2` **no** row or odd-conductor row is a re-split of the cycle-1 collapse: the product carries odd-prime factors (102b5, 36a3) or has no p = 2 factor at all (11a1, 15a1, 27a1, 27a3, 49a1). 114c3 keeps prod c = c_2 = 5 while an odd non-I_1 reduction (I3 at 3) is present, so the equality there does not rest on all odd primes being I1.

## Nontrivial Sha[2] — the s axis

| curve | r1 = r2 rec | s rec | s cat | #Sha cat | note |
|---|---|---:|---|---:|---|
| 11a1 | 0 = 0 | 0 | absent | 1 | s = 0 (cycle-1 comfort zone) |
| 15a1 | 0 = 0 | 0 | absent | 1 | s = 0 (cycle-1 comfort zone) |
| 27a1 | 0 = 0 | 0 | absent | 1 | s = 0 (cycle-1 comfort zone) |
| 27a3 | 0 = 0 | 0 | absent | 1 | s = 0 (cycle-1 comfort zone) |
| 36a3 | 0 = 0 | 0 | absent | 1 | s = 0 (cycle-1 comfort zone) |
| 49a1 | 0 = 0 | 0 | absent | 1 | s = 0 (cycle-1 comfort zone) |
| 102b5 | 0 = 0 | 2 | absent | 4 | unconditional 2-descent witness (s = 2) |
| 114c3 | 0 = 0 | 2 | absent | 4 | unconditional 2-descent witness (s = 2) |
| 571a1 | 0 = 0 | 2 | absent | 4 | unconditional 2-descent witness (s = 2) |
| 571b1 | 2 = 2 | 0 | absent | 1 | s = 0 (cycle-1 comfort zone) |

`s` is PARI `ellrank`'s unconditional output rank Sha[2]/2Sha[4] (machine-bounded, same provenance note as cycle 1); LMFDB stores no counterpart field in the queried collections, so the `s cat` column is `absent` rather than guessed. `#Sha cat` is the cataloged order — a BSD-side quantity on the LMFDB side, shown here only as the catalog's own value.

## Periods and L-values — cross-tool and cross-catalog

| curve | Omega rec (Arb) | Omega rec (PARI ellbsd) | overlap | Omega cat (LMFDB) | rel check | ref overlap |
|---|---|---|---|---|---|---|
| 11a1 | [1.26920930427955342168879461675454730521949224183061 +/- 2.31e-51] | [1.26920930427955342168879461675454730521949224183060866797 +/- 3.36e-57] | ok | 1.2692093042795534216887946168 | 3.58e-29 <= 1e-28: ok | ok |
| 15a1 | [2.80120608466520404636036167361943720922793465746688 +/- 5.24e-51] | [2.80120608466520404636036167361943720922793465746688228264 +/- 2.78e-57] | ok | 2.8012060846652040463603616736 | 6.94e-30 <= 1e-28: ok | ok |
| 27a1 | [1.76663875028544995731368949964843870257186853820256 +/- 3.57e-51] | [1.76663875028544995731368949964843870257186853820255753013 +/- 4.49e-57] | ok | 1.7666387502854499573136894996 | 2.74e-29 <= 1e-28: ok | ok |
| 27a3 | [5.2999162508563498719410684989453161077156056146077 +/- 4.02e-50] | [5.29991625085634987194106849894531610771560561460767259038 +/- 1.87e-57] | ok | 5.2999162508563498719410684990 | 1.03e-29 <= 1e-28: ok | ok |
| 36a3 | [1.40218210532545426117501907905029413546302220542399 +/- 7.60e-51] | [1.40218210532545426117501907905029413546302220542398609618 +/- 2.00e-57] | ok | 1.4021821053254542611750190790 | 3.59e-29 <= 1e-28: ok | ok |
| 49a1 | [1.9333117056168115467330768390298137310501416668021 +/- 6.17e-50] | [1.93331170561681154673307683902981373105014166680214958255 +/- 4.90e-57] | ok | 1.9333117056168115467330768390 | 1.54e-29 <= 1e-28: ok | ok |
| 102b5 | [0.3699194819486195528952431359596266496087 +/- 4.48e-41] | [0.369919481948619552895243135959626649608662476782124725193 +/- 1.95e-58] | ok | 0.36991948194861955289524313596 | 1.01e-30 <= 1e-28: ok | skipped |
| 114c3 | [0.2775447463652534928328584559753168067948 +/- 7.34e-41] | [0.277544746365253492832858455975316806794767562469578949585 +/- 1.30e-58] | ok | 0.27754474636525349283285845597 | 1.92e-29 <= 1e-28: ok | skipped |
| 571a1 | [0.432341256271860970235317601104296714503491350886961 +/- 6.88e-52] | [0.432341256271860970235317601104296714503491350886960730234 +/- 1.15e-58] | ok | 0.43234125627186097023531760110 | 9.94e-30 <= 1e-28: ok | ok |
| 571b1 | [5.095314619739130775182477273204610430607039496988 +/- 3.53e-49] | [5.09531461973913077518247727320461043060703949698825998236 +/- 1.83e-57] | ok | 5.0953146197391307751824772732 | 9.05e-31 <= 1e-28: ok | ok |

| curve | L^(r)/r! rec (PARI) | special_value cat (LMFDB) | rel check |
|---|---|---|---|
| 11a1 | [0.253841860855910684337758923350909461043898448366121733593 +/- 4.97e-58] | 0.25384186085591068433775892335043887465 | 1.85e-30 <= 1e-28: ok |
| 15a1 | [0.350150760583150505795045209202429651153491832183360285330 +/- 3.47e-58] | 0.35015076058315050579504520920239987269 | 8.50e-32 <= 1e-28: ok |
| 27a1 | [0.588879583428483319104563166549479567523956179400852510042 +/- 3.02e-58] | 0.58887958342848331910456316654932546833 | 2.62e-31 <= 1e-28: ok |
| 27a3 | [0.588879583428483319104563166549479567523956179400852510042 +/- 3.02e-58] | 0.58887958342848331910456316654932546833 | 2.62e-31 <= 1e-28: ok |
| 36a3 | [0.701091052662727130587509539525147067731511102711993048091 +/- 8.69e-59] | 0.70109105266272713058750953952426833642 | 1.25e-30 <= 1e-28: ok |
| 49a1 | [0.966655852808405773366538419514906865525070833401074791277 +/- 4.49e-58] | 0.96665585280840577336653841951483552682 | 7.38e-32 <= 1e-28: ok |
| 102b5 | [1.47967792779447821158097254383850659843464990712849890077 +/- 1.40e-57] | 1.4796779277944782115809725438385371926 | 2.07e-32 <= 1e-28: ok |
| 114c3 | [1.38772373182626746416429227987658403397383781234789474792 +/- 5.08e-57] | 1.3877237318262674641642922798757304864 | 6.15e-31 <= 1e-28: ok |
| 571a1 | [1.72936502508744388094127040441718685801396540354784292094 +/- 3.77e-57] | 1.7293650250874438809412704044174030293 | 1.25e-31 <= 1e-28: ok |
| 571b1 | [0.903160516971664469931148625257239378639223031143153033223 +/- 7.84e-59] | 0.90316051697166446993114862525735366713 | 1.27e-31 <= 1e-28: ok |

`ref overlap` compares this tool's tight-bound Arb period against `bsd_leading_coefficient.real_period` (rigorous enclosure overlap) on every curve whose reference grid scan stays under the 2000000-point cap; 102b5 and 114c3 have short models with |B| ~ 1.8e6 and ~1.0e7, where the reference bound M + 1 would mean ~1.4e7 and ~8.0e7 grid points per pass, so those two are skipped by cap and rely on the PARI ellbsd and LMFDB comparisons instead.

## BSD-side quotient vs cataloged sha

Recomputed column: `#Sha_pred = L^(r)(E,1)/r! * t^2 / (Omega * Reg * prod c)` with the Arb period, the PARI L-value, the ellheight regulator and the recomputed Tamagawa product — the BSD formula evaluated on this side. Cataloged column: LMFDB `ec_curvedata.sha`. Both columns are BSD-side quantities; their agreement is measured agreement between two implementations of the same formula, both sources named, and is not evidence for the formula.

| curve | t rec | prod c rec | Reg rec | #Sha_pred rec | sha cat | rel check |
|---|---:|---:|---|---|---:|---|
| 11a1 | 5 | 5 | 1.00000000000000000000000000000000000000000000000000000000 | [1.000000000000000000000000000000000000000000000000000 +/- 7.65e-52] | 1 | 2.55e-57 <= 1e-28: ok |
| 15a1 | 8 | 8 | 1.00000000000000000000000000000000000000000000000000000000 | [1.00000000000000000000000000000000000000000000000000 +/- 1.06e-51] | 1 | 2.87e-57 <= 1e-28: ok |
| 27a1 | 3 | 3 | 1.00000000000000000000000000000000000000000000000000000000 | [1.000000000000000000000000000000000000000000000000000 +/- 6.19e-52] | 1 | 2.87e-57 <= 1e-28: ok |
| 27a3 | 3 | 1 | 1.00000000000000000000000000000000000000000000000000000000 | [1.00000000000000000000000000000000000000000000000000 +/- 2.40e-51] | 1 | 3.19e-57 <= 1e-28: ok |
| 36a3 | 2 | 2 | 1.00000000000000000000000000000000000000000000000000000000 | [1.00000000000000000000000000000000000000000000000000 +/- 2.64e-51] | 1 | 2.87e-57 <= 1e-28: ok |
| 49a1 | 2 | 2 | 1.00000000000000000000000000000000000000000000000000000000 | [1.00000000000000000000000000000000000000000000000000 +/- 6.23e-51] | 1 | 2.87e-57 <= 1e-28: ok |
| 102b5 | 2 | 4 | 1.00000000000000000000000000000000000000000000000000000000 | [4.0000000000000000000000000000000000000000 +/- 7.86e-41] | 4 | 2.14e-50 <= 1e-28: ok |
| 114c3 | 2 | 5 | 1.00000000000000000000000000000000000000000000000000000000 | [4.000000000000000000000000000000000000000 +/- 5.90e-40] | 4 | 0.00e+00 <= 1e-28: ok |
| 571a1 | 1 | 1 | 1.00000000000000000000000000000000000000000000000000000000 | [4.00000000000000000000000000000000000000000000000000 +/- 3.87e-51] | 4 | 2.87e-57 <= 1e-28: ok |
| 571b1 | 1 | 1 | [0.177253140262004931744091099725954374009088919514882655914 +/- 2.36e-59] | [1.0000000000000000000000000000000000000000000000000 +/- 1.81e-50] | 1 | 3.50e-57 <= 1e-28: ok |

## Box status (R = 10)

| curve | short A rec | short B rec | integral | in R = 10 box |
|---|---|---|---|---|
| 11a1 | -31/3 | -2501/108 | no | outside |
| 15a1 | -481/48 | -4879/864 | no | outside |
| 27a1 | 0 | -27/4 | no | IN BOX |
| 27a3 | 0 | 1/4 | no | IN BOX |
| 36a3 | 0 | -27 | yes | outside |
| 49a1 | -35/16 | -49/32 | no | IN BOX |
| 102b5 | -1331713/48 | -1536795071/864 | no | outside |
| 114c3 | -4202497/48 | -8615115775/864 | no | outside |
| 571a1 | -2788/3 | -1177685/108 | no | outside |
| 571b1 | -13/3 | 395/108 | no | IN BOX |

The short model is (A, B) = (-c4/48, -c6/864) of the minimal model. The R = 10 box is the integral short-model survey family of cycle 0/1; none of these ten curves is in it (nine have non-integral short models, 36a3 has |B| = 27).

## Label provenance — the plan's #Sha = 4 claim

`specs/BSD_PHASE1_SPEC_2026-12-26.md` (M3 line) records the plan claim `571b1 (Sha=4)`. Cataloged sources, both named: LMFDB `ec_curvedata` gives Cremona `571b1` (= LMFDB `571.a1`, rank 2) `sha = 1` and Cremona `571a1` (= LMFDB `571.b1`, rank 0) `sha = 4`; `evidence/bsd_elldata_crosscheck.json` records that the local Cremona elldata record for `571b1` stores no Sha order at all (name, minimal model and free-part basis only). The value 4 is cataloged for `571a1`, not for `571b1`. Recorded as a label-provenance discrepancy between the plan text and the LMFDB catalog; no ledger change and no adjudication beyond quoting both sources.

## Checks

| id | check | result | detail |
|---|---|---|---|
| M1 | elldata minimal model == LMFDB ainvs (exact) | ok | 10/10 |
| M2 | conductor: elldata == PARI ellglobalred == LMFDB (exact) | ok | 10/10 |
| M3 | PARI ellglobalred scaling u == 1 (input model is minimal) | ok | 10/10 |
| L1 | bad-prime sets: PARI factor(N) == LMFDB bad_primes (exact) | ok | 10/10 |
| L2 | per prime (f_p, Kodaira code, c_p): PARI elllocalred == LMFDB ec_localdata (exact) | ok | 16/16 |
| L3 | per prime v_p(discriminant): valuation of the recomputed discriminant == LMFDB ec_localdata (exact) | ok | 16/16 |
| T1 | PARI ellglobalred prod c == product of the recomputed per-prime c_p (exact) | ok | 10/10 |
| T2 | prod c_p: PARI recomputed == LMFDB mwbsd.tamagawa_product == product of LMFDB per-prime c (exact) | ok | 10/10 |
| R1 | PARI ellrank bounds pin the rank (r1 == r2) | ok | 10/10 |
| R2 | rank: PARI ellrank == LMFDB ec_curvedata.rank (exact) | ok | 10/10 |
| R3 | analytic rank: PARI ellanalyticrank == LMFDB ec_curvedata.analytic_rank (exact) | ok | 10/10 |
| R4 | root number: PARI ellrootno == (-1)^(LMFDB analytic rank) (parity identity) | ok | 10/10 |
| G1 | torsion order and structure: PARI eltors == LMFDB (exact) | ok | 10/10 |
| D1 | |discriminant|: PARI ellinit == LMFDB ec_curvedata.absD (exact) | ok | 10/10 |
| S1 | s = rank Sha[2]/2Sha[4] == 2 on the three named witnesses (PARI ellrank, unconditional) | ok | 3 - 0/3 |
| S2 | the three witnesses also carry s = 2 in the independent N <= 700 scan run | ok | 3 - 0/3 |
| S3 | s agrees between the target batch and the scan batch (effort-0, deterministic) | ok | 10/10 |
| P1 | Arb real period overlaps PARI ellbsd-derived period (rigorous ball overlap, both tools named) | ok | 10/10 |
| P2 | Arb real period vs LMFDB mwbsd.real_period, relative <= 1e-28 | ok | 10/10 |
| P3 | Arb real period overlaps bsd_leading_coefficient.real_period on every curve whose reference scan stays under the cap (rigorous ball overlap) | ok | 8/8 checked, 2 skipped by cap |
| P4 | L^(r)(E,1)/r! vs LMFDB mwbsd.special_value, relative <= 1e-28 | ok | 10/10 |
| P5 | regulator: PARI ellheight determinant vs LMFDB ec_curvedata.regulator, relative <= 1e-28 | ok | 10/10 |
| Q1 | #Sha_pred (BSD-formula quotient, recomputed) vs LMFDB ec_curvedata.sha, relative <= 1e-28 | ok | 10/10 |
| Q2 | LMFDB internal consistency: ec_curvedata.sha == round(ec_mwbsd.sha_an) (exact) | ok | 10/10 |
| B1 | curves inside the R = 10 short-model box (integral |A|, |B| <= R) | ok | 6/10 outside; inside ['27a1', '27a3', '49a1', '571b1'] |
| X1 | selection scan executed over all Cremona models with N <= 700 | ok | 3306/3306 rows |

## Reproduce

```bash
python3.14 research/cqrf/problems/millennium/tooling/ext_sha_bench.py          # compute + write
python3.14 research/cqrf/problems/millennium/tooling/ext_sha_bench.py --check   # never writes
```

Inputs to rerun: `gp` (PARI/GP) on PATH, python-flint, the local Cremona `elldata` at `/opt/homebrew/share/pari/elldata`, and network access only if the embedded LMFDB snapshot is ever refreshed (the run itself is offline).

## Does not establish

- No proof of BSD and no computation of any #Sha: the quotient column and the LMFDB `sha` column both evaluate the BSD formula; their measured agreement is consistency between two implementations of that formula, with both sources named. The ledger status is unchanged (BSD OPEN).
- `s = 2` bounds Sha[2] from PARI/GP 2.19.1's 2-descent (machine-bounded, identical provenance to the cycle-1 `ellrank` note). It says nothing about Sha[3] or odd primary parts, and PARI's `ellrank` is 2-descent only.
- Regulators rest on `ellsaturation(E, L, 100)`: an index divisible only by primes >= 100 remains possible in principle, which would rescale Reg and the quotient together.
- L-values, periods and regulators are numerical enclosures (GP realprecision 80, Arb 192 bits), not exact arithmetic.
- The bench covers ten named curves plus an N <= 700 selection scan; no statement extends to curves outside that set.
- LMFDB is an external catalog: agreement here is measured agreement with cataloged values, both sources named; a disagreement would be recorded in the checks table, not adjudicated away.
