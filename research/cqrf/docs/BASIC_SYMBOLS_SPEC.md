# Building the symbols from basic ones: Specification & Verification Document

2026-12-27. **Status: Adnane Addioui asked for al-Fātiḥa only. Built for al-Fātiḥa; results in §11. The rest of the pilot (103, 99, 112) is not built.**

## 1. The problem

A whole sentence is packed into one symbol. In 99:7 the model holds `∀u: λ₁₅₆(u) → λ₁₅₈(u)`, and only the English
note says what λ₁₅₆ and λ₁₅₈ are. Measured on the stored data:

| | |
|---|---|
| Predicate symbols in the table | 686 |
| Used in formulas | 677, of which 658 in one sura only |
| Used by al-Fātiḥa and 16 short suras (93, 94, 95, 97, 99, 103, 105–114) | 172 |
| Used by the pilot (1, 112, 103, 99) | at most 61 |

## 2. Goal and its limit

Each symbol becomes either a **basic** symbol or a **defined** one, written out in basic symbols.

This does not make the basic symbols explain themselves. Mathematics can show a reader equality, "only one",
order, amount and "part of". It cannot show that a symbol means "worships", "good" or God (already stated in
`MATH_FRAMEWORK_SPEC.md` §1). The result is a short list of unexplained symbols in place of hundreds.

## 3. Proposed basic list for the pilot

Given by logic and mathematics, so not counted: ∀ ∃ ¬ ∧ ∨ → ↔ = ≠, the sorts, order (<), amount, part of.

| Group | Basic symbols |
|---|---|
| Knowing and speaking | knows, sees, says, commands |
| Acting | does (a deed), makes, gives, needs, owns, begets |
| Toward someone | worships, relies on, guides, has mercy on, is angry with, praises |
| Place and time | in, on (a path), before, equal to |
| Qualities | good, true |
| Kinds | human, deed, path, the next life |
| One named being | b₁ |

23 relations and qualities, 4 kinds, 1 name. Concrete things (the earth, the Hour, an atom's weight) stay as
names; they are listed and counted separately. **Limit: 40 basic symbols for the pilot.** Past that, I stop and show why.

"Forbids" is "commands not to". "Creates", "governs" and "is Lord of" are left separate until their argument types and
quotations show they can be joined.

## 4. Rules for a definition

1. One definition per symbol, no circles, expanding fully to basic symbols.
2. Each definition rests on the quotation already stored with the claim, or on a stored word meaning. A split with no
   such support is not made: the symbol stays basic and is marked.
3. Where commentators differ on a word (al-Ṣamad, aḥad, al-Raḥmān), the explanation stays a claim under that
   commentator. It does not become a shared definition.
4. Similar English is not enough to merge two symbols.

## 5. Worked example, 99:7

Before:

    ∀u: λ₁₅₆(u) → λ₁₅₈(u)

After:

    ∀u ∀d: (human(u) ∧ does(u,d) ∧ good(d) ∧ a ≤ amount(d))
           → ∃t (now < t ∧ sees(u,d,t)) ∧ ∃x ∃r (gives(x,u,r) ∧ good(r) ∧ for(r,d))

`a` names the atom's weight. The giver `x` is left unnamed because the verse does not name it. "for" (this reward is
for this deed) is not in the list above; the pilot will show whether it needs to be.

## 6. Scope of the pilot

- Al-Fātiḥa, al-Ikhlāṣ (112), al-ʿAṣr (103), al-Zalzalah (99).
- Formulas of the verses' **own wording** for 103 and 99 (11 verses), which today carry commentary formulas only.
  Without this the new symbols would mostly restate commentary.
- Then the other 13 suras. One of them is held back and done last, to test whether the list holds without growing.

## 7. What is reused

`qmath/data/signature.json` gains a definition field; `qmath/formula.py` and the Z3 kernel expand it. The method of
teaching a sign by example comes from `ml/fatiha_page.py`. No new model file.

## 8. Success criteria and checklist

- [ ] Every symbol in the pilot is basic or expands to basic symbols; both counts are reported, at most 40 basic.
- [ ] Every definition names its supporting quotation or word meaning.
- [ ] Every theorem is proved again; every changed verdict is listed and read, including claims that become trivially true.
- [ ] No new contradiction among sources.
- [ ] Reader test without English: symbols are renamed at random and we count which can still be told apart by structure.
      Measured before and after. Expected limit: in 99:7–8, "good" and "evil" mirror each other and may stay swappable.
- [ ] Solver time and Lean file size measured on one sura first (Lean already runs out of memory on this Mac).
- [ ] The math-only output prints the basic list and every definition.
- [ ] No person reviews the formulas in this work; the output keeps saying so.

## 9. Order

The pending changes are committed first, because the symbol table feeds every sura.

## 10. Source conflicts

None found in preparing this document. Any met during the work is shown, not resolved.

## 11. Result for al-Fātiḥa (2026-12-27)

- 27 predicates and 8 constants before; 30 predicates and 9 constants after. **For al-Fātiḥa alone the number of
  unexplained symbols went up.** The new basic symbols only pay off if other suras reuse them.
- Defined (5): ρ₃, θ₁, κ₁, κ₂, α. The other 22 predicates have no split that a stored quotation supports.
- New basic (8 predicates, 1 constant): gives, good, anger, knows, keeps, does, for, on_day; the truth.
- Every definition names its quotation, and the page's example world satisfies each one in both directions.
- All al-Fātiḥa theorems keep their verdict under both readings and three commentators; no new contradiction.
- α is true by default of anyone who does no deed.
- Not run: the random-renaming reader test, and the measurement of solver time and Lean file size.
- No person has reviewed the definitions.
