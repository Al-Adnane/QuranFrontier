# The Verified Qurʾan

### Public infrastructure for religious knowledge that refuses to invent

**Applicant:** [Name], founder and lead, QuranFrontier\
**Fellowship:** Notre Dame Institute for Ethics and the Common Good — Social Innovator Fellowship, 2028 cycle\
**Project period:** October 2027 workshop · February 2028 residency · pilot through December 2028

---

## Summary

Every week, millions of people ask an AI system what the Qurʾan says. The answers are fluent,
confident, and frequently invented. A machine that composes a *tafsīr* paragraph has done
something no scholar has ever done: attributed a meaning to God's book without a chain of
transmission, without a locator, and without anyone able to check it. The people most harmed are
not institutions. They are the ordinary believer who cannot verify the claim, and the neighbor
who wants to understand Islam and is handed a fabrication.

QuranFrontier is the opposite instrument. It is a computational framework that holds the
classical tradition — eight complete tafsīr works, 49,870 verse-spans, 1,075 records from the
sciences of the Qurʾan — and **refuses to generate commentary**. Every answer it gives is a
passage that exists in a printed edition, with its page and its locator. Every claim it makes
about itself is recomputed and receipted. This fellowship would fund the missing half: turning a
verified research framework into a public instrument, tested with the neighbors it is for, and
publishing the audit standard that lets any religious AI be held to the same discipline.

The project is not an app. It is a **norm**: religious knowledge systems should ship with
receipts. That norm is what could still matter in 2126.

---

## 1. The problem: speech without warrant

The last three years have moved religious authority onto machines faster than any institution
can respond. A general-purpose model will answer "what does the Qurʾan say about X" in
twenty languages, in seconds, with a confidence that no seminary would permit and no citation
that a reader can follow. The failure is not that the model is sometimes wrong. It is that the
output has the *form* of scholarship — structure, vocabulary, even verse references — with none
of its *warrant*.

Three harms follow, and they fall on different neighbors.

**On the believer.** A generated tafsīr is a claim about what God means. The tradition has
always treated that claim as a trust (*amāna*) that passes through named people, named works,
and named pages. When a model invents one, the believer is not merely misinformed; their
tradition has been ventriloquised. The harm is invisible precisely because the prose is good.

**On the wider public.** Journalists, teachers, chaplains, and policymakers now routinely ask
AI systems about Islam. What they receive is unverifiable by construction. The result is a
public conversation about a 1,400-year tradition conducted on the basis of text that no one
wrote — and no way to tell the difference.

**On the institutions that could correct it.** Scholars and libraries hold the editions, but
their knowledge is locked in scanned Arabic, in proprietary databases, in formats that no
software can audit. The people with the warrant cannot reach the people with the reach.

The 2026 record made this concrete. A claimed proof of the Riemann hypothesis circulated as a
Lean archive of 175,187 files before anyone could check it; a claimed Navier–Stokes proof was
formalised and then shown, by independent researchers, to have a formal statement that did not
match the natural-language claim. In mathematics, the error was caught within weeks by a
community that shares verification norms. **Religious knowledge has no such community and no
such norms — yet.** That is the gap this project fills.

---

## 2. Why this is love of neighbor

The fellowship's question is what love of neighbor looks like in practice. For this project the
answer is unusually literal, because the tradition itself makes it so.

The Qurʾan forbids speaking about God without knowledge: *"Say: My Lord has only forbidden
immoralities… and that you say about Allah what you do not know"* (7:33). It commands the
verification of reports before acting on them, *"lest you harm a people out of ignorance and
become, over what you have done, regretful"* (49:6). And the Prophet Muhammad (peace be upon him)
binds neighbor-love to speech in a single sentence: *"Whoever believes in Allah and the Last Day,
let him speak good or remain silent"* (Bukhārī 6018, Muslim 47).

A system that says "I do not have this passage; here is where the tradition discusses it; here is
what is not established" is that hadith operationalised. **Refusal is not a limitation of the
software. It is the ethic, encoded.** The project's central design rule — no generated tafsīr,
ever — is therefore not a technical preference. It is the shape love of neighbor takes when the
neighbor is a believer whose sacred text is being spoken about by a machine.

There is a second neighbor: the reader outside the tradition. A verified corpus lets a
journalist, a teacher, or a curious student encounter what Muslims actually hold, in the
tradition's own words and with its own citations, rather than a plausible summary. That is a
service of accuracy to people who will never open a tafsīr — and accuracy about one's neighbor
is a form of respect.

And a third: the scholar whose life's work is currently invisible to the tools everyone uses. The
project does not replace the muḥaqqiq. It makes the muḥaqqiq's page findable, and it refuses to
speak in the muḥaqqiq's place.

---

## 3. What already exists

This is not a proposal to begin. It is a proposal to finish, and the difference is auditable.

Over the past three years QuranFrontier has built and measured:

| Asset | Measure | State |
|---|---|---|
| Complete tafsīr corpus | 8 works · 49,870 verse-spans · 235.3M characters | 4 of 5 stores verified byte-for-byte against recorded SHA-256 |
| Printed-page locators | 23,036 spans carry the edition's page | every span resolves to a work, page, and verse |
| Classical sciences | 1,075 records: naskh 94, wujūh 475, amthāl 16, qiṣāṣ 490 | each record bound to its edition and passage |
| Waqf (pause) tradition | 6,315 entries over 3,739 verses, from al-Sarrāj's *Manāzil al-Qurʾān* | full-book read, attributed to named authorities |
| Machine-checked core | 53 Lean 4 declarations, 0 `sorry`, 0 local axioms | kernel-safe, replayed by a fresh kernel; 439 tests pass |
| Open-problem map | 18 problems, 90 typed contact cells, 2 domain folders | every cell executed or refused with a reason |

Two properties matter more than the counts.

**Nothing is generated.** There is no language model anywhere in the pipeline. The system
retrieves, assembles, and cites. When the evidence is absent it reports absence — a verse with
no recorded tafsīr says so, a layer with no source says so, a figure no code can recompute fails
the build. This is enforced, not promised: the guardrails reject records containing generated
commentary, and the test suite fails if the rule is broken.

**Every claim carries a receipt.** The project treats its own documentation the way the
mathematics community treats a proof archive. A release produces a JSON receipt naming the
commit, the corpus digests, the recomputed figures, and the axiom status of the formal layer;
two receipts with the same digest attest the same tree. A documented number that no code
produces fails the release. The current receipt is green: 53/53 declarations kernel-safe, 4/5
stores exact, every headline figure reproduced by two independent paths.

That discipline is the product. The corpus is the occasion for it.

---

## 4. The project: three deliverables

### A. The Verified Reader (public instrument)

An Arabic-first, offline-capable reader and API that answers a question with **passages, not
prose**. A user asks about a verse or a theme; the system returns the relevant spans from the
eight works, each with work, edition, page, and verse, ranked only by explicit criteria the
user can see (which works, which sciences, which period). It can be deployed on a mosque
library's local machine, in a madrasa with intermittent connectivity, or behind a newsroom's
intranet — no cloud dependency, no vendor lock-in, no telemetry.

The design constraint is the ethics: **the interface has no "generate" button.** Where the
corpus is silent, the interface says so, and offers the nearest documented discussion with its
citation. That single constraint changes what the tool is: not an authority, a lens.

### B. The Receipt Standard for religious AI (public protocol)

A short, implementable specification — with a reference implementation — for what a religious
knowledge system must disclose: which corpus and edition it used, what it generated versus
retrieved, what it could not verify, and how a third party can recompute its claims. The
standard borrows the structure that now governs machine-checked mathematics: statement
fidelity, an accounted warrant for every claim, and an independent re-check.

The standard is the leverage. A reader serves the people who use it; a standard changes what
every other tool must disclose. We will publish it under an open license and test it against our
own system first, including the parts where we fail.

### C. Three partner pilots and a custodian council

The instrument is tested where trust is actually built: a mosque or community library, a
madrasa or seminary library, and a public-facing newsroom or education program. Each partner
defines the tasks that matter to its own neighbors — a chaplain preparing a sermon, a teacher
answering a student, a journalist checking a claim — and each receives training, a local
deployment, and a stipend. A custodian council of scholars reviews the corpus decisions
(what is included, what is marked absent, how editions are cited) and holds a veto over the
project's claims about the tradition. The council is the governance answer to the obvious
question: who decides what the corpus contains? Not the engineers.

---

## 5. Work plan

**October 2027 — workshop (Notre Dame).** Present the framework and the draft Receipt Standard
to the fellowship cohort; recruit the custodian council; agree the pilot partners and their
evaluation tasks.

**November 2027 – January 2028 — preparation.** Harden the offline deployment; complete the
Arabic interface; draft partner-specific task sets; commission an independent technical review
of the corpus digests and the no-generation guarantee.

**February 2028 — residency (four weeks).** Deliver v1.0 of the Verified Reader and the Receipt
Standard v1.0; run a two-day working session with the custodian council; publish the technical
review and the first public receipt.

**March – December 2028 — pilot (subgrant).** Deploy to the three partners; train staff; run
quarterly task-based evaluations; publish an interim report; iterate the standard from what the
partners find.

**2028 and 2030 conferences.** Report outcomes; hand the standard to a stewardship body so it
does not depend on this organization.

---

## 6. What "100 years" means here

Most religious technology will not last a decade. Models are deprecated, APIs are withdrawn,
companies dissolve, and the corpus behind a product disappears with the product. A project that
aims at a century must be built out of things that survive: **plain formats, checksums, named
editions, and a norm that outlives its authors.**

Concretely, the durable artefacts are:

1. **The corpus as a public good.** Documented JSON and SQLite, with per-file SHA-256 and a
   manifest that names how to obtain every store. It fits on a single drive. It can be mirrored
   by any library, in any country, without our permission or our software.
2. **The receipt.** A claim about a religious text that carries its own audit trail is
   legible to a reader in 2126 in a way that a chat log is not. Receipts are the unit of trust
   that survives the tool that produced them.
3. **The refusal norm.** If the next century's religious AI inherits one rule from this work,
   the rule worth inheriting is: *do not speak about God without warrant.* A norm is slower to
   spread than a product and far harder to delete.

The theory of change is therefore not "our app wins." It is: **a credible, open, auditable
alternative makes the unaccountable option visible as a choice.** Once a verified reader exists
and a receipt standard is published, "the AI said so" stops being an acceptable answer for a
mosque, a school, or a newsroom — the same way "a study says" stopped being acceptable without
a citation.

---

## 7. Collaborators and governance

- **Custodian council (3–5 scholars).** Specialists in tafsīr, ḥadīth, and Qurʾanic sciences,
  with authority over corpus inclusion and over any statement the project makes about the
  tradition. To be constituted during the workshop; names and letters of commitment to follow.
- **Partner institutions (3).** A community/mosque library, a madrasa or seminary library, and
  a newsroom or education program. Each defines its own tasks and evaluates the instrument
  against them.
- **Technical reviewers (2).** An independent verification engineer and a digital-preservation
  specialist, commissioned to audit the receipts and the durability plan.
- **The applicant.** Leads product, corpus, and engineering; accountable to the council for
  claims about the tradition and to the reviewers for claims about the software.

**What we will not do** — stated in the governance charter, not just the code: no generated
tafsīr or fatwa; no ranking of scholars or schools; no paywall on the corpus; no claim of
religious authority; no collection of user queries.

---

## 8. Evaluation

Success is measured on tasks the partners define, not on engagement:

| Indicator | Target |
|---|---|
| Passage-level accuracy on partner task sets | ≥ 95% of returned passages verifiable against the printed edition |
| Fabrication rate | **0** generated tafsīr passages in any output (audited) |
| Absence reporting | 100% of queries with no corpus evidence return an explicit absence notice |
| Partner adoption | 3 of 3 partners using the tool in weekly work by month 6 |
| Independent audit | Receipts reproduced by an external reviewer without our assistance |
| Accessibility | Arabic-first interface; English documentation; offline deployment on commodity hardware |

The most important indicator is the one we cannot spin: **zero fabricated passages, verified by
an auditor who does not work for us.**

---

## 9. Why this fellowship, why now

The Institute's question — what love of neighbor requires of us in practice — has a precise
answer in this domain, and the answer is not more AI. It is **infrastructure for refusal**:
a public corpus that cannot be quietly altered, a reader that will not invent, and a standard
that makes invention visible.

The window is narrow. Religious AI is consolidating now, and the norms being set in 2026–2028
will be very hard to change later. A fellowship at Notre Dame would let this work be tested
where it should be tested — with scholars, with libraries, with the neighbors the technology is
for — and would give the resulting standard the institutional cover to be taken seriously by
people who do not share our starting points.

The project asks for four weeks of residency, a workshop, and a pilot year. What it offers in
return is a durable public good: the tradition, verified; the tool, honest; the norm, published.

---

*Proposal: 4–6 pages. Budget attached separately (1 page).*
