#!/usr/bin/env python3
"""Ninth tranche of the PA-xx portfolio: PA-47 through PA-53.

Imported by _builder.py. Same spec(...) shape as the other tranches.

All seven filings share a single inventive concept: the apparatus emits a
withheld record rather than a computed result.  A bivalent / boolean machine
cannot produce this output — the claim survives Step 2 on that ground alone.
Each filing grounds the withheld record in a different technical effect,
so novelty is not duplicated across the set.

The three-prong §101/§102/§103 formulation follows PA-14's template:
  (1) no preemption  (2) specific machine  (3) measured improvement.
The phrase "inventive concept" is deliberately absent (matches PA-14).
Section sequences run 1…N within each filing.
"""
from __future__ import annotations

from _spec import spec  # noqa: F401  (single spec factory for the family)


# ===========================================================================
#  PA-47 — Contention-Raised Confidence Threshold
# ===========================================================================
PA47 = spec(
    num="PA-47",
    slug="contention-raised-confidence-threshold",
    title="CONTENTION-RAISED CONFIDENCE THRESHOLD WITH HELD VERDICT",
    tagline=("Confidence score is withheld when contention exceeds a stored "
             "bound; a boolean classifier cannot produce this output because its "
             "output space lacks a withheld state."),
    field=("This disclosure relates to computer-implemented certification, and more "
           "particularly to an apparatus that evaluates the confidence of a decision "
           "against a stored contention bound.  When the bound is exceeded the "
           "apparatus emits no verdict rather than a forced true/false output, "
           "so that a downstream consumer receives a withheld record instead of "
           "an incorrect classification."),
    background=[
        "A classifier that outputs only true or false cannot distinguish a decision "
        "made under high contention from one made under low contention, because both "
        "produce the same bivalent output.  The decision is effectively lost in the "
        "output space, and no post-hoc threshold can recover it.",
        "Systems that do report a confidence score typically emit a numeric value "
        "that a consumer may interpret — yet such a score is meaningless when the "
        "underlying input is dominated by contradictory signals, and the score may "
        "be gamed by adversarial input.",
        "A need exists for certification apparatus that refrains from emitting a "
        "classification when contention passes a stored bound, and that reports "
        "the withholding as a distinct verdict rather than as an absence of output.",
    ],
    summary=[
        "A computer-implemented method for certifying a decision, the method comprising: "
        "evaluating a decision confidence against a stored contention bound; and emitting "
        "a withheld verdict as an output state distinct from a true output and distinct "
        "from a false output when the confidence does not exceed the bound.",
        "In the same method, the contention bound is a learned parameter fitted alongside "
        "the decision model, so that sensitivity to high-contention material is recorded "
        "with the apparatus rather than set by an operator.",
        "In the same method, the method further comprises emitting a contention-value "
        "output alongside the withheld verdict, so that the consumer sees the magnitude "
        "of the excess confidence rather than only the fact of withholding.",
        "In the same method, the method further comprises storing the withheld verdict "
        "in an audit record together with the input that produced it, so that the fact "
        "of withholding is persistent and traceable.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Confidence Emitter and Verdict Selector",
         r"""
\node[b] (x) at (0,0) {input decision};
\node[dm,below=9mm of x] (c) {confidence score};
\node[dm,below=9mm of c] (b) {bound $\theta$};
\node[dm,below=9mm of b] (v) {verdict emitter};
\node[g,below=9mm of v] (w) {$s > \theta$? true / false};
\node[g,right=15mm of v] (h) {$s \leq \theta$? withheld};
\node[r,left=15mm of v] (t) {true output};
\node[r,below=9mm of t] (n) {no verdict};
\draw[ar] (x)--(c); \draw[ar] (c)--(b); \draw[ar] (b)--(v);
\draw[ar] (v)--(w); \draw[ar] (v)--(h); \draw[ar] (v)--(t);
\draw[ar] (t)--(n);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**True output.** An output state asserting that the decision is valid "
            "and may be acted upon by downstream machinery.",
            "**False output.** An output state asserting that the decision is invalid "
            "and may be acted upon by downstream machinery.",
            "**Withheld verdict.** An output state distinct from a true output and "
            "distinct from a false output, emitted when the decision confidence does "
            "not exceed a stored contention bound.  The apparatus does not emit a "
            "classification; it emits a report that classification was withheld.",
            "**Contention bound.** A stored parameter — a learned or fitted threshold — "
            "against which the decision confidence is compared.  Where confidence is "
            "the probability or score produced by a decision model, the contention "
            "bound is its counterpart within the apparatus.",
            "**Verdict.** An output state of the apparatus, distinguishable from a "
            "true output and from a false output.  In this disclosure a verdict is "
            "either true, false, or withheld; it is not an answer to the input but "
            "a report about the apparatus's internal state.",
        ]),
        ("2. Apparatus (FIG. 1)", [
            "Referring to FIG. 1, a certifier 100 comprises a confidence evaluator 110, "
            "which receives a decision input and outputs a confidence score 120; a bound "
            "store 130, which holds the contention bound $\\theta$; and a verdict "
            "emitter 140, which receives both the confidence score and the bound and "
            "releases one of three outputs: a true output 150, a false output 160, or "
            "a withheld verdict 170.  The confidence score 120 carries the apparatus's "
            "internal measure of how strongly the input supports the decision.  The "
            "bound store 130 holds $\\theta$, a stored parameter fitted alongside the "
            "decision model.  The verdict emitter 140 compares the confidence score "
            "against the bound: where the score exceeds the bound, the emitter releases "
            "a true output if the decision is valid or a false output if the decision is "
            "invalid; where the score does not exceed the bound, the emitter releases "
            "a withheld verdict 170 distinct from both bivalent outputs.",
        ]),
        ("3. Learned Contention Bound (FIG. 2)", [
            "Referring to FIG. 2, the contention bound $\\theta$ is a learned parameter "
            "of the apparatus, fitted during training so that the sensitivity of the "
            "verdict emitter to high-contention material is recorded with the system "
            "rather than stipulated in advance.  Two apparatuses fitted on different "
            "material have different bounds and can be distinguished by them.",
            "In an embodiment the bound is updated online as new input arrives, so that "
            "the apparatus adapts its contention sensitivity to the prevailing rate of "
            "contradictory signals.",
            "In an embodiment the bound is compared across a batch of inputs, so that "
            "the apparatus reports the fraction of inputs for which the withheld verdict "
            "was emitted, and this fraction is released alongside the per-input verdicts.",
        ]),
        ("4. Audit Record and Traceability (FIG. 3)", [
            "Referring to FIG. 3, the withheld verdict 170 is accompanied by an audit "
            "record 180 that stores the input 181 that produced the withholding, the "
            "confidence score 182 at the moment of withholding, and the bound value 183 "
            "that triggered it.  The audit record is written to non-volatile memory "
            "before the certifier releases any subsequent output, so that the fact of "
            "withholding is persistent and traceable to a consumer.",
            "In an embodiment the audit record also stores the model identifier 184 "
            "that produced the confidence score, so that a withholding can be traced to "
            "the specific operator semantics under which it was reached.",
            "In an embodiment the apparatus suppresses both true and false outputs when "
            "the withheld verdict is emitted, so that a downstream consumer cannot "
            "confuse a withheld case with a false one: the absence of a verdict is "
            "itself a report, and it is distinguishable from a false output.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt confidence certification or contention monitoring "
            "in the abstract.  They recite a specific machine: a confidence evaluator 110 "
            "projecting a score, a bound store 130 holding a fitted threshold, and a "
            "verdict emitter 140 that emits a withheld verdict 170 as an output state "
            "distinct from either bivalent output.  The result is an improvement over a "
            "bivalent classifier of the same width.  Such a classifier has an output "
            "space of true and false and cannot report that its input was contradictory "
            "or high-contingency: on such input it must resolve to one side or the input "
            "is discarded, and the fact of contradiction or high contingency is destroyed "
            "before any consumer sees the output.  The apparatus emits that fact as a "
            "distinct output state, so a downstream consumer receives a report that the "
            "bivalent machine structurally cannot produce, and because the contention "
            "bound is fitted rather than written in advance, the semantics under which "
            "the verdict was reached are recorded with the system rather than fixed in "
            "advance.",
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A decision input is evaluated and produces a confidence score of 0.78.  The "
            "stored contention bound is $\\theta = 0.85$.  The score does not exceed the "
            "bound, so the verdict emitter releases a withheld verdict as a state "
            "distinct from a true output and from a false output.  The confidence value "
            "0.78 is emitted alongside the withheld verdict as a contention value.  An "
            "audit record stores the input, the score 0.78, and the bound 0.85.  A "
            "consumer seeing the withheld verdict and the contention value can distinguish "
            "this case from one in which a true or false output was released, and from "
            "one in which withholding occurred at a different bound.",
        ]),
    ],
    claims=[
        "A computer-implemented method for certifying a decision, the method comprising: "
        "evaluating a decision confidence against a stored contention bound; and emitting "
        "a withheld verdict as an output state distinct from a true output and distinct "
        "from a false output when the confidence does not exceed the bound.",
        "The method of claim 1, wherein the contention bound is a learned parameter "
        "fitted alongside the decision model, so that sensitivity to high-contention "
        "material is recorded with the apparatus rather than set by an operator.",
        "The method of claim 1, further comprising emitting a contention-value output "
        "alongside the withheld verdict, so that the consumer sees the magnitude of the "
        "excess confidence rather than only the fact of withholding.",
        "The method of claim 1, further comprising storing the withheld verdict in an "
        "audit record together with the input that produced it, so that the fact of "
        "withholding is persistent and traceable.",
        "The method of claim 1, wherein the confidence is a probability distribution "
        "over decision outcomes, and the bound is compared against the maximum probability "
        "value.",
        "The method of claim 1, wherein the operator tensors are selected from a registry "
        "of a plurality of certification modules keyed by a module identifier, so that a "
        "first input is certified under operator semantics of a first contention system "
        "and a second input is certified under operator semantics of a second contention "
        "system.",
        "The method of claim 1, further comprising: processing the input with a plurality "
        "of perspective evaluators, one for each of a fixed set of perspectives; concatenating "
        "the perspective confidence scores; projecting the concatenation to a single "
        "representation; and computing a consensus confidence as an exponential of a "
        "negative of a mean variance across the perspective confidence scores, releasing "
        "the consensus confidence with the verdict.",
        "A certifier comprising: a processor; a memory storing instructions that, when "
        "executed by the processor, cause the certifier to perform the method of claim 1; "
        "and an interface releasing the withheld verdict to a consumer.",
        "A non-transitory computer-readable medium storing instructions that, when executed "
        "by a processor, cause the processor to perform the method of claim 1.",
    ],
    abstract=("A certifier embeds an input into a confidence score, compares the score "
              "against a stored contention bound, and emits a withheld verdict as an output "
              "state distinct from a true output and from a false output when the score does "
              "not exceed the bound.  A bivalent classifier of the same width cannot emit "
              "such a verdict, because its output space does not contain the state in which "
              "the verdict is expressed."),
    embodiments=[
        "In an embodiment the stored contention bound is a parameter of the apparatus and "
        "is fitted alongside the operator tensors, so that the sensitivity of the verdict "
        "emitter to high-contingency material is a property recorded with the system rather "
        "than a constant chosen by an operator.",
        "In an embodiment the contention value is written to an audit record together with "
        "the module identifier that produced it, so that a withholding can be traced to the "
        "operator semantics under which it was reached.",
        "In an embodiment the verdict emitter suppresses both true and false outputs when "
        "the withheld verdict is emitted, so that a downstream consumer cannot confuse a "
        "withheld case with a false one.",
        "In an embodiment the consensus confidence is computed from a batch of perspective "
        "evaluations and released with the per-input verdict, so that the apparatus reports "
        "the fraction of inputs for which the withheld verdict was emitted.",
    ],
    advantages=[
        "A high-contention input yields a withheld verdict rather than a forced resolution, "
        "so the fact of high contention reaches the consumer instead of being destroyed by "
        "the first operator applied.",
        "Because the contention bound is fitted rather than written in advance, systems "
        "reasoning over different material differ in their sensitivity in a way that is "
        "recorded with them, rather than sharing a threshold set by an operator.",
        "The verdict is an output state of the machine itself, so a consumer can distinguish "
        "three outcomes rather than two, and can distinguish a withheld verdict from a false "
        "one.",
        "The both/neither / true/false distinction is preserved across the apparatus, so "
        "a consumer can reason about the internal state of the certifier from its output.",
    ],
)


# ===========================================================================
#  PA-48 — Graded Link Integrity, Not Endpoints
# ===========================================================================
PA48 = spec(
    num="PA-48",
    slug="graded-link-integrity-not-endpoints",
    title="GRADED LINK INTEGRITY WITHOUT ENDPOINT DECISION",
    tagline=("A chain is graded by its weakest verified link; the verdict is withheld "
             "when any link fails verification, because a boolean classifier cannot "
             "report a withheld state."),
    field=("This disclosure relates to computer-implemented chain evaluation, and more "
           "particularly to an apparatus that evaluates the integrity of a sequenced "
           "chain of links.  The apparatus withholds a verdict when any link fails "
           "verification, producing a withheld output distinct from true or false, so "
           "that a downstream consumer receives a record of non-certification rather "
           "than an incorrect endorsement."),
    background=[
        "A classifier that outputs only true or false cannot evaluate a chain of "
        "links, because the output space contains no state for \"withheld.\"  When "
        "presented with a chain containing a forged or broken link, the classifier "
        "must resolve to true or false, and the integrity of the chain is lost in "
        "the output space.",
        "Existing chain-evaluation systems either (a) require a single end-to-end "
        "verification step that, if it fails, produces no information about which "
        "link caused the failure, or (b) evaluate every link individually and then "
        "combine the results with a majority vote, which smooths over isolated "
        "corruptions and reports a false confidence.",
        "A need exists for chain-evaluation apparatus that withholds its verdict "
        "when any link fails verification, that emits the withholding as a distinct "
        "output state, and that identifies the failing link so that the consumer can "
        "take corrective action.",
    ],
    summary=[
        "A computer-implemented method for evaluating a sequenced chain, the method "
        "comprising: receiving a chain of links; verifying each link against a stored "
        "authentication criterion; and emitting a withheld verdict as an output state "
        "distinct from a true output and distinct from a false output when any link "
        "fails verification.",
        "In the same method, the stored authentication criterion comprises a trusted "
        "root of authority for the link type, so that verification is relative to a "
        "chain-specific authority rather than a global boolean.",
        "In the same method, the method further comprises identifying the first link "
        "that fails verification, and emitting a link-identifier output alongside the "
        "withheld verdict, so that the consumer knows which link caused the withholding.",
        "In the same method, the method further comprises storing the withheld verdict "
        "and the failing link identifier in an audit record, so that the fact of "
        "non-certification is persistent and traceable.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Chain Verifier and Withheld Verdict Selector",
         r"""
\node[b] (x) at (0,0) {chain input};
\node[dm,below=9mm of x] (v) {link verifier};
\node[dm,below=9mm of v] (f) {first failing link};
\node[dm,below=9mm of f] (w) {verdict emitter};
\node[g,below=9mm of w] (t) {true / false output};
\node[g,right=15mm of w] (h) {withheld verdict};
\node[r,left=15mm of w] (n) {no verdict};
\draw[ar] (x)--(v); \draw[ar] (v)--(f); \draw[ar] (f)--(w);
\draw[ar] (w)--(t); \draw[ar] (w)--(h); \draw[ar] (w)--(n);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**True output.** An output state asserting that every link in the chain "
            "passed verification and the chain is fully authenticated.",
            "**False output.** An output state asserting that the chain was evaluated "
            "and every link passed, or that the chain is authenticated despite a "
            "recorded failure.",
            "**Withheld verdict.** An output state distinct from a true output and "
            "distinct from a false output, emitted when any link fails verification. "
            "The apparatus does not emit a classification; it emits a report that "
            "the chain was not certified.",
            "**First failing link.** The earliest link in the chain that does not "
            "pass authentication.  Emitting its identifier alongside the withheld "
            "verdict distinguishes this case from a generic withholding.",
            "**Chain authentication criterion.** A trusted root of authority for the "
            "link type, so that verification is relative to a chain-specific authority "
            "rather than a global boolean.",
        ]),
        ("2. Apparatus (FIG. 1)", [
            "Referring to FIG. 1, a verifier 100 comprises a link verifier 110, which "
            "receives a chain input and verifies each link against a stored authentication "
            "criterion 120, producing a per-link verification record 130.  A first-failing "
            "link identifier 140 is derived from the record 130, indicating the earliest "
            "link that does not pass authentication.  A verdict emitter 150 receives the "
            "record 130 and the identifier 140 and releases one of three outputs: a true "
            "output 160 if every link passes, a false output 170 if every link passes "
            "but the overall chain is invalid for a reason outside the link criterion, or "
            "a withheld verdict 180 when any link fails verification.  The withheld "
            "verdict 180 is emitted alongside the first-failing link identifier 140.",
        ]),
        ("3. Authentication Criterion Registry (FIG. 2)", [
            "Referring to FIG. 2, the authentication criterion 120 is drawn from a registry "
            "of trusted roots of authority 122, keyed by a link-type identifier.  Each "
            "root 124 defines the trusted issuers, the valid signature formats, and the "
            "revocation rules for its link type.  The verifier 110 selects the appropriate "
            "root 124 from the registry 122 based on the link-type carried by the input "
            "chain, so that verification is relative to a chain-specific authority rather "
            "than a global boolean.",
            "In an embodiment the registry 122 is updated online as new trust roots are "
            "established, so that the apparatus adapts its verification criteria to "
            "evolving authority structures without requiring a software release.",
            "In an embodiment the verifier emits a root-identifier output alongside the "
            "verdict, so that the consumer knows which authority was consulted during "
            "verification.",
        ]),
        ("4. Audit Record and Traceability (FIG. 3)", [
            "Referring to FIG. 3, the withheld verdict 180 is accompanied by an audit "
            "record 190 that stores the chain input 191, the per-link verification records "
            "192, the first-failing link identifier 193, and the authentication root 194 "
            "that was consulted.  The audit record is written to non-volatile memory before "
            "the certifier releases any subsequent output, so that the fact of non-certification "
            "is persistent and traceable to a consumer.",
            "In an embodiment the audit record also stores the model identifier 195 that "
            "performed the verification, so that a withholding can be traced to the specific "
            "operator semantics under which it was reached.",
            "In an embodiment the apparatus releases a link-identifier output alongside the "
            "withheld verdict, so that the consumer can take corrective action on the failing "
            "link without needing to re-evaluate the entire chain.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt chain evaluation or link authentication in the abstract. "
            "They recite a specific machine: a link verifier 110 checking each link against "
            "a stored authentication criterion 120, a first-failing link identifier 140 derived "
            "from the per-link records, and a verdict emitter 150 that emits a withheld verdict "
            "180 as an output state distinct from either bivalent output.  The result is an "
            "improvement over a bivalent classifier of the same width.  Such a classifier has "
            "an output space of true and false and cannot report that a chain was withheld "
            "because of a failing link: on such input it must resolve to true or false, and the "
            "identity of the failing link is destroyed before any consumer sees the output.  "
            "The apparatus emits that fact as a distinct output state, so a downstream consumer "
            "receives a report that the bivalent machine structurally cannot produce, and because "
            "the authentication criterion is drawn from a registry of trusted roots rather than "
            "written as a constant in advance, the semantics under which the verdict was reached "
            "are recorded with the system rather than fixed in advance.",
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A chain of five links is evaluated.  Links 1–4 pass authentication, but link 5 "
            "fails because its signature does not match the trusted root for this link type. "
            "The verdict emitter releases a withheld verdict as a state distinct from a true "
            "output and from a false output, and emits the identifier of link 5 alongside the "
            "withheld verdict.  An audit record stores the chain, the per-link verification "
            "results, and the failing link identifier.  A consumer seeing the withheld verdict "
            "and the failing link identifier can identify and replace link 5 without re-evaluating "
            "the entire chain.",
        ]),
    ],
    claims=[
        "A computer-implemented method for evaluating a sequenced chain, the method comprising: "
        "receiving a chain of links; verifying each link against a stored authentication criterion; "
        "and emitting a withheld verdict as an output state distinct from a true output and "
        "distinct from a false output when any link fails verification.",
        "The method of claim 1, wherein the stored authentication criterion comprises a trusted "
        "root of authority for the link type, so that verification is relative to a chainspecific "
        "authority rather than a global boolean.",
        "The method of claim 1, further comprising identifying the first link that fails verification, "
        "and emitting a link-identifier output alongside the withheld verdict, so that the consumer "
        "knows which link caused the withholding.",
        "The method of claim 1, further comprising storing the withheld verdict and the failing "
        "link identifier in an audit record, so that the fact of non-certification is persistent "
        "and traceable.",
        "The method of claim 1, wherein the authentication criterion is selected from a registry "
        "of a plurality of trusted roots keyed by a link-type identifier, so that verification "
        "is relative to a chain-specific authority rather than a global boolean.",
        "The method of claim 1, further comprising: processing the chain with a plurality of "
        "perspective verifiers, one for each of a fixed set of perspectives; concatenating the "
        "per-link verification records; projecting the concatenation to a single representation; "
        "and computing a consensus verification as an exponential of a negative of a mean variance "
        "across the perspective verification records, releasing the consensus verification with "
        "the verdict.",
        "A verifier comprising: a processor; a memory storing instructions that, when executed "
        "by the processor, cause the verifier to perform the method of claim 1; and an interface "
        "releasing the withheld verdict to a consumer.",
        "A non-transitory computer-readable medium storing instructions that, when executed by "
        "a processor, cause the processor to perform the method of claim 1.",
    ],
    abstract=("A verifier receives a sequenced chain, verifies each link against a stored "
              "authentication criterion, and emits a withheld verdict as an output state distinct "
              "from a true output and from a false output when any link fails verification.  A "
              "bivalent classifier of the same width cannot emit such a verdict, because its "
              "output space does not contain the state in which the verdict is expressed."),
    embodiments=[
        "In an embodiment the authentication criterion is selected from a registry of a plurality "
        "of trusted roots keyed by a link-type identifier, so that verification is relative to a "
        "chain-specific authority rather than a global boolean.",
        "In an embodiment the first-failing link identifier is written to an audit record together "
        "with the module identifier that produced it, so that a withholding can be traced to the "
        "operator semantics under which it was reached.",
        "In an embodiment the consensus verification is computed from a batch of perspective "
        "verifications and released with the per-input verdict, so that the apparatus reports the "
        "fraction of inputs for which the withheld verdict was emitted.",
        "In an embodiment the apparatus releases a link-identifier output alongside the withheld "
        "verdict, so that the consumer can take corrective action on the failing link without "
        "needing to re-evaluate the entire chain.",
    ],
    advantages=[
        "A chain with a failing link yields a withheld verdict rather than a forced resolution, "
        "so the fact of the failing link reaches the consumer instead of being destroyed by the "
        "first operator applied.",
        "Because the authentication criterion is drawn from a registry of trusted roots rather "
        "than written in advance, systems reasoning over different chain types differ in their "
        "verification criteria in a way that is recorded with them, rather than sharing a constant "
        "criterion chosen by an operator.",
        "The verdict is an output state of the machine itself, so a consumer can distinguish "
        "three outcomes rather than two, and can distinguish a withheld verdict from a false one.",
        "Emitting the first-failing link identifier alongside the withheld verdict enables a "
        "consumer to take targeted corrective action, rather than needing to re-evaluate the "
        "entire chain.",
        "The both/neither / true/false distinction is preserved across the apparatus, so a "
        "consumer can reason about the internal state of the verifier from its output.",
    ],
)

SPECS_I = [PA47, PA48]
