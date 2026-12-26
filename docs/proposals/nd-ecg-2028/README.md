# Notre Dame ECG Social Innovator Fellowship — 2028 cycle

**Deadline: 11 December 2026.** Current application: **The Dignity Clause** — a portable,
enforceable practice of attention in care.

## Read the QA first

`CONCEPT_QA.md` is the audit that precedes the proposal: what was wrong with the two earlier
drafts, the assumptions the concept rests on, the ways it could fail, the alternatives rejected,
and the kill criteria written before the pilot. If a reviewer asks "why this instrument?", the
answer is there.

## History in this folder

| Draft | Direction | Status |
|---|---|---|
| `v1-infrastructure/` | Verified corpus and receipt standard | Rejected — the subject was the technology; love was asserted, not enacted |
| `v2-neighbors-desk/` | Human answer desk, curriculum, three sites | Superseded — kind, but an information service; no power shift; funder-dependent |
| **current** | **The Dignity Clause** | Submitted draft |

The pattern in the two rejected drafts, recorded so it is not repeated: designing *for* the
neighbor instead of *with* them, and mistaking a deliverable for a change in power.

## Files

| File | Purpose | Limit | Built |
|---|---|---|---|
| `CONCEPT_QA.md` | Concept audit before the proposal | — | — |
| `proposal.md` | Project proposal | 4–6 pages | **5 pages** (`proposal.pdf`) |
| `budget.md` | $15k organizational funding + $50k subgrant | 1 page | **1 page** (`budget.pdf`) |
| `cover-letter.md` | Cover letter | 1 page | **1 page** (`cover-letter.pdf`) |

## The concept in one paragraph

A one-page instrument any care recipient can require in a care agreement: a named responsible
human; disclosure of AI used in decisions about them; no simulated empathy or replacement of
human conscience; and the right to attest, in their own words, whether the commitments were
kept. Attestations travel in a record the person holds — paper first, institution-independent.
Three settings, thirty care relationships, six stewards, one open standard, one member-owned
commons. The grant is seed capital; the instrument is built to run without it.

## Why it fits this institute

- **Sullivan — love and strangers:** attention to the particular person, made claimable rather
  than merely admired.
- **Gustine — labor and the common good:** the caregiver's skilled work becomes visible,
  portable, and negotiable; formation, not onboarding.
- **Kronk — DELTA:** dignity (right to attest), embodiment (no simulated presence), love
  (attention as practice), transcendence (care as meaning), agency (human conscience).
- **Scripture:** 49:13 (*taʿāruf*, mutual knowing across difference) as the anthropology; 18:28
  ("do not let your eyes pass beyond them") as the method.

## Before submitting — fill these in

- `[Name]`, `[Email]`, `[Phone]`, `[Website]`.
- **Cover letter, bracketed paragraph** — your background, your relationship to the community
  where the first pilot would run, and who would vouch for the work.
- **Sites, stewards, legal counsel, evaluator** — named only if they have agreed. Otherwise the
  proposal's language ("to be confirmed during the workshop") stands.
- **Letter of support** from your direct supervisor or board; **resume** (2 pages).
- **Eligibility check:** the fellowship is for leaders of organizations outside academia. If
  QuranFrontier is an independent research project, the application needs an institutional home
  that can sign the support letter, or a partner organization through which it is held.

## Rebuild after edits

```bash
pandoc proposal.md -o proposal.docx
pandoc budget.md -o budget.docx
pandoc cover-letter.md -o cover-letter.docx
python3.14 tighten_docx.py proposal.docx budget.docx cover-letter.docx
soffice --headless --convert-to pdf proposal.docx budget.docx cover-letter.docx
pdfinfo proposal.pdf | grep Pages        # 4–6
pdfinfo budget.pdf   | grep Pages        # 1
```

## Three things not to do

- Do not lead with the applicant's prior technology. The bridge is one sentence ("sourced or
  silent" carried into care); the proposal is about the person in the room.
- Do not name partners who have not agreed, or claim endorsements from the Institute's faculty.
- Do not promise scale. The promise is an instrument, a proof, and a commons — not a platform.
