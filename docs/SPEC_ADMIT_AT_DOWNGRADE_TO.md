# Specification & Verification Document — Grade-aware undercut admission + terminal shell

**Date:** 2026-12-25  
**Status:** DRAFT — awaiting approval  
**Scope:** `research/cqrf/ml/fatiha_cosmic.py` only  
**Standing rules:** spec first, approval second, build third; explicit paths only; never `git add -A`; evidence only; conflicts carried, never resolved silently; no generated fatwā or spiritual scores.

---

## 1. Deliverable, in one sentence

Extend `SchoolFiber` in `research/cqrf/ml/fatiha_cosmic.py` with grade-aware undercut admission (`admit_at` minimum grade, `downgrade_to` post-fire grade) and a terminal `shell()` post-processor that runs after the monotone kernel saturates, without altering the concurrent process's 40 modified files or touching `layers.py`/`AGENTIC_LAYER.md`/`agent/pipeline.py`.

---

## 2. What exists today (figures with sources)

| Element | Current state | Source |
|---|---|---|
| `SchoolFiber.undercutters` | `Dict[str, Tuple[str, Optional[str]]]` — `(status, provenance_anchor)` | `fatiha_cosmic.py:146` |
| `SchoolFiber.admitted_undercutters()` | Returns uid where status == `"admitted"` | `fatiha_cosmic.py:149-150` |
| `build_graph()` | Binary status: `"admitted"` for school-admitted undercutters, `"unmodeled"` otherwise; rebuts always `"admitted"` | `fatiha_cosmic.py:157-174` |
| `Attack.status` | `"admitted"` / `"unmodeled"` | `qmath/dispute.py:20` |
| `Grade` | Product poset `thubūt × dalālah × attribution`, `__le__` defined, `__float__` raises | `qmath/records.py:42-69` |
| `qmath/dispute.py` Graph | Inclusion-maximal preferred semantics; undercut preference-independent | `qmath/dispute.py:59-61` |
| `fatiha_cosmic.py` | Two-stage admission/defeat built; metamorphic invariance tested; no `admit_at`, no `downgrade_to`, no `shell()` | Verified 2026-12-24 |

No `admit_at`, no `downgrade_to`, no `shell()` exists anywhere in the repo.

---

## 3. Known conflicts and constraints (must not be silently resolved)

1. **Binary vs grade-aware status.** `build_graph()` currently decides undercutter status solely on `fiber.admitted_undercutters()`. Adding `admit_at` means a rule can be `"admitted"` in the fiber but still blocked by grade. Both sides must be carried: `admit_at` blocks at grade level; `status` blocks at fiber level. No averaging, no silent preference.

2. **`downgrade_to` direction.** The repo's `Grade` poset has `zanni <= qati` (zanni weaker). A downgrade moves grade *down* the poset (`new_grade <= current_grade`). The `m_quran_master.py` reference uses `max()` which would upgrade; that is **not** adopted. Downgrade in this spec means `downgrade_to <= current` in `Grade.__le__` order, or the rule does not fire.

3. **No existing tests pin `admit_at`/`downgrade_to`.** No test references these fields. Success criteria below define the new behavior.

4. **`shell()` is terminal.** It runs after saturation and may annotate (e.g., mark exhausted scope, suggest NASHK escalation), but it never feeds back into `admit()` — that would break the monotone kernel / non-monotone shell separation from `m_quran_master.py`.

5. **Concurrent process.** 40 files are modified by another process (verified 2026-12-24, 19:24–19:42). None overlap `fatiha_cosmic.py`. Edits are by explicit path only.

---

## 4. Design decisions

### 4.1 `undercutters` becomes a `RuleSpec` dataclass

Current:
```python
undercutters: Dict[str, Tuple[str, Optional[str]]]  # (status, anchor)
```

New:
```python
@dataclass(frozen=True)
class RuleSpec:
    status: str            # "admitted" / "rejected" / "unmodeled"
    anchor: Optional[str]  # provenance
    admit_at: Grade        # minimum grade for rule to fire
    downgrade_to: Grade    # grade after firing (downgrade_to <= current)
```

Default `admit_at` = `Grade(thubut=QATI, dalalah=QATI, ...)` — rule fires at any grade.  
Default `downgrade_to` = current grade — no downgrade unless specified.

### 4.2 Admission logic

`admit(rule: RuleSpec, state: ARSState) -> bool`:
1. `rule.status != "admitted"` → False
2. `rule.rid in state.active_rules` → False
3. `state.grade >= rule.admit_at` (Grade `__le__`: `rule.admit_at <= state.grade`) → True, else False

This is the H3 mechanical gate: reads status, active, grade only. Never reads scope.

### 4.3 `shell()` function

```python
def shell(initial: ARSState, final: ARSState, fiber: SchoolFiber) -> Dict[str, Any]
```

Terminal annotation only:
- `"exhausted": final.scope == frozenset() and initial.scope != frozenset()`
- `"escalation": "NASH" if exhausted else None`
- Returns a dict; never mutates state; never re-enters `admit()`.

---

## 5. Success criteria (checkable)

| # | Criterion | How checked |
|---|---|---|
| C1 | `RuleSpec` dataclass exists with `status`, `anchor`, `admit_at`, `downgrade_to` | Import and inspect |
| C2 | `SchoolFiber.undercutters` is `Dict[str, RuleSpec]` | Type check / runtime |
| C3 | `admit(rule, state)` returns False when `state.grade < rule.admit_at` | Unit test with constructed Grade |
| C4 | `admit(rule, state)` returns True when `state.grade >= rule.admit_at` and status admitted | Unit test |
| C5 | `shell()` returns `{"exhausted": True, "escalation": "NASH"}` when final scope empty and initial non-empty | Unit test |
| C6 | `shell()` returns `{"exhausted": False, "escalation": None}` otherwise | Unit test |
| C7 | `build_graph()` still produces `Attack.status == "admitted"` for fiber-admitted undercutters | Existing dispute tests still pass |
| C8 | `Grade.__float__` still raises (no scalar coercion) | Existing guardrail |
| C9 | No new keys in `FORBIDDEN_KEYS` triggered | `guardrails.scan_for_violations` on output |
| C10 | `python3 -m pytest research/cqrf/qmath/tests/test_qmath.py -q` — same pass/fail as baseline | Test run |

---

## 6. Work plan (executed only after approval)

1. Edit `research/cqrf/ml/fatiha_cosmic.py`:
   - Add `RuleSpec` dataclass
   - Change `SchoolFiber.undercutters` type to `Dict[str, RuleSpec]`
   - Update `admitted_undercutters()` and `is_admitted()` if needed
   - Add `admit(rule, state)` function
   - Add `shell(initial, final, fiber)` function
   - Update `build_graph()` to pass `admit_at` through (grade check happens at evaluation time, not graph build)
2. Add tests to `research/cqrf/qmath/tests/test_qmath.py` (or new test file) covering C3–C6.
3. Run full `research/cqrf/qmath/tests/test_qmath.py` suite; confirm baseline unchanged.
4. Commit only: `docs/SPEC_ADMIT_AT_DOWNGRADE_TO.md`, `research/cqrf/ml/fatiha_cosmic.py`, test file(s) — explicit paths.

---

## 7. Explicitly out of scope

- Changing `opp()` deontic pairs (Mubāḥ contrary status) — that is `m_quran_master.py`'s `MUBAH_MODE`, not this spec
- Menger min-cut gate — separate frontier idea, not built yet
- Loss witnesses / institution morphisms / pushout — separate frontier idea
- Lean/Coq confluence proof — discussed as unsound in `QURANMATH_IDEAS_NOTE.md:100`
- Any change to `layers.py`, `AGENTIC_LAYER.md`, `agent/pipeline.py`
- Any change to the 40 files modified by the concurrent process

---

## 8. Approval model

Approve → edit `fatiha_cosmic.py` + add tests → run suite → commit explicit paths.  
Do not approve → spec remains DRAFT, no code changes.

Say the word and I'll execute the edit and tests.
