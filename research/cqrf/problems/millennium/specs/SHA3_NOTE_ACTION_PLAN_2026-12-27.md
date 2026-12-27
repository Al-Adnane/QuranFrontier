# Sha[3] family note: action plan and work split (2026-12-27)

Source: the owner's pasted six-week plan ("Track A"), adopted and expanded. BSD remains OPEN in every document. Nothing is sent, posted or submitted without the owner's explicit approval. Nothing is committed without the owner's approval.

## The one claim (frozen)
For all 3,827 Cremona curves of conductor < 500,000 with rank >= 2 and a rational point of order 3 (3,811 rank 2, 16 rank 3; 3,563 isogeny classes), the 3-isogeny descent gives excess 0, hence Sha(E)[3] = Sha(E/<T>)[3] = 0. This is conditional on the cited local formula (Schaefer), Cassels' Selmer ratio, ranks from two independent 2-descents (mwrank and PARI), and machine computation (PARI and Sage). The method is calibrated against 5 rank-0 and 28 rank-1 curves with analytic Sha = 9; it detected all 33. The 3,827 curves span 3,563 isogeny classes; the 264 same-class curves are dependent verifications — the effective independent content is counted by classes (isogeny invariance on 3-primary parts; each descent proves both sides of its 3-isogeny pair).
Not claimed: BSD, finiteness of Sha, #Sha = 1, or novelty of the method.

## Success measures (owner's definition)
- Minimum: arXiv preprint within about 6 weeks, with external technical feedback already received.
- Good: accepted at a refereed venue; one independent reproduction or technical email within 3 months.
- Very good: cited or extended within 12 to 18 months.
- Not counted: downloads, likes, polite replies.

## Weeks 1 to 3, done now by five agents in parallel (files do not overlap)

| agent | owns | delivers |
|---|---|---|
| A. Freeze and clean | active docs, manifest, reproduction | stale-claim sweep (mark, don't delete); `evidence/SHA3_NOTE_MANIFEST.json` (sha256 of every cited artifact); `tooling/reproduce_sha3_note.sh` (one command reruns the 3 curves, controls and a family sample and compares hashes); `evidence/SHA3_NOTE_README.md` (proved, conditional, open) |
| B. Literature and outreach | Miller paragraph, reviewers, venues | final Miller 2011 paragraph from Theorem 7.2, Definition 1.1 and Section 7; draft email to Miller (not sent); 4 to 6 candidate reviewers with public reasons; venue comparison; arXiv checklist (endorsement, category) |
| C. Write the note | `paper/` | 8 to 12 page LaTeX note (statement, method, p = 3 formula, family, controls, allbigsha consistency, limitations, reproducibility, appendix with the proof); PDF via tectonic |
| D. Adversarial proof review | review file only | tries to break `specs/SHA3_P3_PROOF_2026-12-27.md` and the code it describes (orientation of phi/phihat, Cassels' formula, the real place, the p = 3 scaling, Selmer construction over S, torsion cases); a findings file with a severity for each |
| E. Independent reproduction | `evidence/sha3_repro_2026-12-27/` | reruns a random sample of the family plus all controls from scratch in a clean copy; an independent check of Sel^phi built directly (not through Cassels' ratio) on a sample; reports any mismatch |

After these: merge B's Miller paragraph into C's note, run a number audit (every number in the prose matched to a JSON field and hash), and fix any findings from D and E.

## Weeks 4 to 6, the owner's decisions
- Week 4: choose 2 or 3 reviewers from B's list and approve the email; ask one question: "Is there a fatal gap in the local-image formula, the exact-sequence step, or the novelty statement?"
- Week 5: arXiv math.NT (needs an endorser or an existing account), a venue (Experimental Mathematics recommended, Research in Number Theory as fallback; LMS J. Comput. Math. ceased publication in 2017), and a tagged repository snapshot.
- Week 6: a few targeted emails with a reproduction link.

## Additions to the owner's plan
1. Independent Sel^phi check: the code builds Sel^phihat directly and gets Sel^phi from Cassels' ratio. Building Sel^phi directly on a sample removes the dependence on that formula for those curves.
2. Rank-2 detection beyond the tables stays a separate, unspecified search. Not part of the note unless the owner approves a spec.
3. One-command reproduction as the referee's entry point.
4. Freeze: after the manifest is written, any change to a cited artifact needs a new manifest entry and a note in its changelog.
