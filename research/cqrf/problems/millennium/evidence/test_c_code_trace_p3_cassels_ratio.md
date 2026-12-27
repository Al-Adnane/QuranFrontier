# Test C code-trace: local p=3 data flow into cassels_ratio_exp

**Spec:** `specs/BSD_MULTIVERSE_FAILURE_MODE_AUDIT.md` Test C — "Verify the descent code *uses* local p=3 data correctly in the Cassels ratio computation. Requires tracing `cassels_ratio_exp` computation in `sha3_isogeny_descent.py`."

**Scope:** Read-only trace of `tooling/sha3_isogeny_descent.py`, lines 350–420. No edits to any file.

---

## Data provenance: how local p=3 values enter the pipeline

### 1. PARI computes local reduction data (GP script, `setup()`, lines 146–157)

```
for(i=1,#P, p=P[i]; a1=elllocalred(E,p); b1=elllocalred(Ep,p);
    print("LOC",p,"\t",[a1[2],a1[4],b1[2],b1[4]]));
a1=elllocalred(E,3); b1=elllocalred(Ep,3);
print("LOC3\t",[a1[2],a1[4],b1[2],b1[4]]);
```

`elllocalred(E,p)` returns a vector; index `[2]` is the Kodaira type code, index `[4]` is the Tamagawa number `c_p`. So each `LOC` line stores `[kodaira_E, c_E, kodaira_Ep, c_Ep]`; `LOC3` does the same specifically for p=3.

### 2. Python parses local data (lines 344–350)

```python
for p in bad:
    k = d[f"LOC{p}"]
    loc[p] = [int(x) for x in ivec(k)]
if 3 not in loc:
    loc[3] = [int(x) for x in ivec(d["LOC3"])]
for p in S:
    loc.setdefault(p, [1, 1, 1, 1])  # good primes from A3: c = 1 on both sides
```

So `loc[p] = [kodaira_E, c_E, kodaira_Ep, c_Ep]` where `c_E = loc[p][1]` and `c_Ep = loc[p][3]`. The p=3 entry always exists (explicit `LOC3` line or defaulted).

### 3. Local image size from Schaefer's lemma (lines 352–366)

```python
for p in S:
    cE, cP = loc[p][1], loc[p][3]          # Tamagawa numbers c_E, c_Ep
    mu = 3 if (p != 3 and p % 3 == 1) else 1
    ratio = Fraction(mu * cE, cP)
    if p == 3:
        ratio *= Fraction(3) ** (1 + v3(uE) - v3(uP))   # scaling at p=3
    size_hat = ratio
    ...
    dim_hat = {1: 0, 3: 1, 9: 2}[size_hat]
    local[p] = {"kodaira_E": loc[p][0], "c_E": cE, "kodaira_Ep": loc[p][2], "c_Ep": cP,
                "mu3_in_Qp": mu == 3, "h": hdim(p), "dim_alpha_formula": dim_hat,
                "dim_phi_side": hdim(p) - dim_hat}
```

For p=3, `dim_hat` (local phihat image dimension) depends on:
- `c_E`, `c_Ep` from `elllocalred(E,3)` / `elllocalred(Ep,3)` (via `ratio`)
- `v3(uE) - v3(uP)` — the minimal-model scaling difference (via the `if p == 3` branch)

### 4. Cassels ratio (lines 409–412)

```python
sum_c = sum(v3(Fraction(local[p]["c_Ep"], local[p]["c_E"])) for p in S)
ratio_exp = 1 - 1 + sum_c + (v3(uP) - v3(uE))
local_cassels_exp = ratio_exp - 1
dim_phi = dim_hat + ratio_exp
```

`ratio_exp` (which equals dim Sel^φ − dim Sel^phihat by Cassels' formula) includes:
- `sum_c`: sum over all p ∈ S of `v3(c_p(E')/c_p(E))` — **includes p=3's Tamagawa ratio** from `elllocalred(E,3)`/`elllocalred(Ep,3)`
- `v3(uP) − v3(uE)` — the minimal-model scaling difference at p=3

### 5. Cross-check identity (D-M2, lines 414–419)

```python
ratio_from_local = sum(local[p]["dim_phi_side"] - 1 for p in S) - 1 + 1
```

where `dim_phi_side = hdim(p) − dim_hat`. Since `dim_hat` at p=3 already incorporates the p=3 Tamagawa ratio and scaling (step 3), and `sum_c`/`v3(uP)−v3(uE)` in step 4 use the same values, `ratio_from_local == ratio_exp` by algebra (noted in comment D-M2). This is a consistency identity, not an independent check.

---

## Finding: local p=3 data flows correctly into cassels_ratio_exp

| p=3 datum | Source | Used in |
|-----------|--------|---------|
| `c_E` (Tamagawa E) | `elllocalred(E,3)[4]` → `loc[3][1]` | `size_hat` (line 357), `dim_hat` (line 363), `sum_c` (line 410) |
| `c_Ep` (Tamagawa E') | `elllocalred(Ep,3)[4]` → `loc[3][3]` | `size_hat` (line 357), `dim_hat` (line 363), `sum_c` (line 410) |
| `uE`, `uP` (minimal scalings) | `ellglobalred(E)[2][1]`, `ellglobalred(Ep)[2][1]` | `size_hat` p=3 branch (line 359), `ratio_exp` (line 411) |

**Verdict:** No defect found. The local p=3 Tamagawa numbers from PARI's `elllocalred` are correctly read and used in both `dim_hat` (local phihat image dimension) and `cassels_ratio_exp` (global Selmer ratio). The p=3 scaling factor `3^(1 + v3(uE) − v3(uP))` is applied exactly once in `dim_hat` and the corresponding `v3(uP) − v3(uE)` appears in `ratio_exp`, matching Schaefer's lemma and Cassels' formula.

**Limitation noted:** `ratio_from_local_dims` is a consistency identity equal to `cassels_ratio_exp` by algebra (D-M2), so it cannot catch an error in the underlying local data values themselves — only that the code uses them consistently. The local data values (Kodaira types, Tamagawa numbers) come from PARI's `elllocalred` and are trusted as machine output.

---

**Files:** No new files required for this trace (read-only). This memo documents the finding.
**Status:** Complete — local p=3 data correctly flows into `cassels_ratio_exp`.
