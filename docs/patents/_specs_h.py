#!/usr/bin/env python3
"""Eighth tranche of the PA-xx portfolio: PA-46.

Imported by _builder.py. Same spec(...) shape as the other tranches.

Derived from the tradition-reasoning ensemble, which the coverage audit
found to be wholly unclaimed (islamic/traditions/ 0 of 273 files) and which this
portfolio does not otherwise cover:

    PA-46  learned k-valued logic with a first-class contradiction verdict
           traditions/analysis/catuskoti_network.py        (canonical)
           traditions/analysis/jain_seven_valued_network.py
           traditions/analysis/models/unified_api.py
           products/interfaith/tradition_loader.py

Grounding note: catuskoti_network.py exists in three locations. The copy at
islamic/traditions/analysis/ is treated as canonical (byte-identical to
islamic/quran_core/models/spiritual_traditions/, distinct from
islamic/traditions/analysis/models/frontier/).
"""
from __future__ import annotations

from _spec import spec  # noqa: F401  (single spec factory for the family)


# ===========================================================================
#  PA-46 -- Learned Multi-Valued Logic With a First-Class Contradiction Verdict
# ===========================================================================
PA46 = spec(
    num="PA-46",
    slug="learned-multivalued-contradiction-verdict",
    title="LEARNED MULTI-VALUED LOGIC APPARATUS WITH A FIRST-CLASS CONTRADICTION VERDICT",
    tagline=("Operator semantics are stored as trainable tensors, contracted by outer product, "
             "and a contradiction is emitted as a distinct output state."),
    field=("This disclosure relates to computer-implemented reasoning, and more particularly "
           "to an apparatus that embeds an input into a distribution over k truth values, k "
           "being at least four, stores the logical operator semantics of that k-valued system "
           "as trainable tensors of size k by k and k by k by k, combines two distributions by "
           "an outer product and contracts the product against the operator tensor over two "
           "indices, normalises the result back onto the k truth values, and emits a "
           "contradiction verdict as an output state distinct from both a true output and a "
           "false output when the probability mass carried by a both state exceeds a stored "
           "threshold."),
    background=[
        "A classifier whose output space is true and false cannot report that its input is "
        "both true and false. Presented with jointly true and jointly false material, such a "
        "classifier must resolve to one side, or the input is discarded, and in either case "
        "the fact that the input was contradictory is destroyed before any consumer of the "
        "output can act on it. The information that would distinguish a contradiction from a "
        "genuine answer is not representable in the output space, so no threshold applied "
        "after the fact can recover it.",
        "Systems that do carry more than two truth values ordinarily obtain them by "
        "stipulation. The truth table is written down as constants by whoever builds the "
        "system, so the meaning of conjunction and of negation is fixed before any data is "
        "seen and cannot be fitted to the material the system is asked to reason about. Two "
        "domains that use the same connective word differently are served by one fixed table, "
        "and the difference between them is not modelled.",
        "A further deficiency concerns negation. Under stipulated four-valued semantics "
        "negation leaves a contradiction fixed: negating both yields both, and negating "
        "neither yields neither. Systems built on classical negation instead assume that "
        "negation exchanges truth and falsity, so a contradictory input is driven to a single "
        "value rather than preserved, and the record that the input was contradictory is lost "
        "in the first application of the operator.",
        "A need exists for reasoning apparatus that stores operator semantics as trainable "
        "tensors rather than as written constants, that applies them by a defined "
        "contraction over the outer product of two distributions, and that emits "
        "contradiction and indeterminacy as distinct output states of the machine itself, "
        "so that a contradictory input produces a report rather than a resolution.",
    ],
    summary=[
        "A computer-implemented method for reasoning over statements that may be jointly true "
        "and jointly false, the method comprising: embedding an input into a distribution over "
        "k truth values, k being at least four, the truth values comprising a true state, a "
        "false state, a both state and a neither state; storing logical operator semantics as "
        "a plurality of trainable tensors, the tensors comprising a negation tensor of size k "
        "by k and at least one of a conjunction tensor of size k by k by k and a disjunction "
        "tensor of size k by k by k; computing a combination of a first distribution and a "
        "second distribution as an outer product; contracting the combination against the "
        "conjunction tensor over two indices to obtain a k-valued result; normalising the "
        "k-valued result to a distribution over the k truth values; and emitting a "
        "contradiction verdict as an output state distinct from a true output and distinct "
        "from a false output when probability mass carried by the both state exceeds a stored "
        "threshold.",
        "In the same method, the negation is computed by applying a linear transform with the "
        "negation tensor to the distribution and normalising, so that the both state and the "
        "neither state are fixed points of the negation, a contradictory input remaining "
        "contradictory after negation rather than resolving to a single value.",
        "In the same method, the method further comprises emitting an indeterminacy verdict as "
        "a further output state distinct from the contradiction verdict, from the true output "
        "and from the false output, when probability mass carried by the neither state exceeds "
        "a stored threshold.",
        "In the same method, the method further comprises suppressing both verdicts when the "
        "corresponding mass does not reach its threshold, so that the absence of a verdict is "
        "reported as such rather than as a true output.",
        "In the same method, the operator tensors are selected from a registry of a plurality "
        "of logic modules keyed by a module identifier, so that a first input is reasoned over "
        "with operator semantics of a first k-valued system and a second input with operator "
        "semantics of a second k-valued system.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Embedding onto k Truth Values and the Verdict Emitter",
         r"""
\node[b] (x) at (0,0) {input statement};
\node[dm,below=9mm of x] (e) {truth projection + normalise};
\node[g,below=9mm of e] (d) {$p$ over $k$ values: T, F, Both, Neither};
\node[dm,below=9mm of d] (v) {verdict emitter};
\node[g,below=9mm of v] (o) {$p_{both}>\theta$? contradiction};
\node[g,right=17mm of v] (n) {$p_{neither}>\theta$? indeterminacy};
\node[r,left=17mm of v] (t) {true / false output};
\node[r,below=9mm of t] (s) {no verdict emitted};
\draw[ar] (x)--(e); \draw[ar] (e)--(d); \draw[ar] (d)--(v);
\draw[ar] (v)--(o); \draw[ar] (v)--(n); \draw[ar] (v)--(t);
\draw[ar] (t)--(s);
"""),
        ("Learned Operator Semantics Applied by Contraction",
         r"""
\node[b] (p) at (0,0) {$p$ and $q$ over $k$ values};
\node[dm,below=9mm of p] (o) {outer product $p\otimes q$ on $k\times k$};
\node[g,below=9mm of o] (tb) {stored tensor $C$ on $k\times k\times k$};
\node[dm,below=9mm of tb] (c) {contract two indices: $r_{b}=\sum_{ij}(p\otimes q)_{ij}C_{ijb}$};
\node[dm,below=9mm of c] (nz) {normalise over $k$ values};
\node[g,below=9mm of nz] (out) {$r$, a distribution over the $k$ truth values};
\node[r,right=16mm of c] (no) {tables are trainable: $C$ is a parameter};
\draw[ar] (p)--(o); \draw[ar] (o)--(tb); \draw[ar] (tb)--(c);
\draw[ar] (c)--(nz); \draw[ar] (nz)--(out);
"""),
        ("Negation Fixed Points and Verdict Suppression",
         r"""
\node[b] (v) at (0,0) {distribution over $k$ values};
\node[dm,below=9mm of v] (ng) {linear transform with negation tensor};
\node[dm,below=9mm of ng] (nz) {normalise};
\node[g,below=9mm of nz] (f) {Both $\to$ Neither? no: Both $\to$ Both};
\node[dm,below=9mm of f] (th) {$p_{both}>\theta$ and $p_{neither}>\theta$?};
\node[g,below=9mm of th] (emit) {emit verdict(s)};
\node[r,right=16mm of th] (sup) {suppress both};
\draw[ar] (v)--(ng); \draw[ar] (ng)--(nz); \draw[ar] (nz)--(f);
\draw[ar] (f)--(th); \draw[ar] (th)--(emit);
\draw[ar] (th)--node[above,font=\scriptsize]{below $\theta$} (sup);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Bivalent output.** An output drawn from a two-element space, true and false. "
            "Such an output cannot distinguish a statement that is jointly true and jointly "
            "false from one that is only true, because the representation of joint truth and "
            "joint falsity is absent from the space.",
            "**$k$-valued distribution.** A normalised non-negative vector over $k$ states, "
            "$k$ at least four, whose states comprise a true state, a false state, a both "
            "state and a neither state. The both state carries probability mass for material "
            "that is supported and refuted at once; the neither state carries mass for "
            "material supported on neither side.",
            "**Operator tensor.** A trainable tensor holding the semantics of a connective "
            "for the $k$-valued system: a negation tensor of size $k$ by $k$, and a "
            "conjunction or disjunction tensor of size $k$ by $k$ by $k$. The tensor is a "
            "parameter of the apparatus and is fitted rather than written down.",
            "**Contraction.** The reduction of the outer product of two $k$-valued "
            "distributions against an operator tensor over two indices, yielding one value "
            "per target state, followed by normalisation onto the $k$ truth values.",
            "**Verdict.** An output state of the apparatus, distinct from a true output and "
            "distinct from a false output, emitted when the mass carried by the both state, "
            "or by the neither state, reaches its stored threshold. A verdict is a report "
            "about the input, not an answer to it.",
            "**Fixed point of negation.** A state that negation maps to itself. Under the "
            "semantics recited here the both state and the neither state are fixed points, "
            "so a contradictory input remains contradictory after negation.",
        ]),
        ("2. Apparatus (FIG. 1)", [
            "Referring to FIG. 1, a reasoner 100 comprises a truth embedder 110, which "
            "projects an input statement onto a distribution over the $k$ truth values and "
            "normalises it, a verdict emitter 120 which receives that distribution, and a "
            "suppressor 130 which holds the stored thresholds. The distribution 140 carries "
            "mass across the true, false, both and neither states.",
            "The verdict emitter 120 compares the mass carried by the both state against "
            "threshold $\\theta$, and separately the mass carried by the neither state "
            "against its threshold. Where the both mass reaches its threshold, a "
            "contradiction verdict 150 is emitted; where the neither mass reaches its "
            "threshold, an indeterminacy verdict 160 is emitted. Each verdict is an output "
            "state of the apparatus distinct from a true output 170 and from a false output.",
            "Where neither mass reaches its threshold, the suppressor 130 suppresses both "
            "verdicts and a conventional true or false output 170 is released. The absence "
            "of a verdict is thereby reported as an absence rather than being collapsed into "
            "a true output: a statement whose both mass falls below its threshold produces "
            "no contradiction verdict, and the consumer of the output can distinguish that "
            "case from one in which a contradiction verdict was withheld by the suppressor.",
        ]),
        ("3. Learned Operator Semantics (FIG. 2)", [
            "Referring to FIG. 2, the operator semantics are stored as tensors rather than "
            "as written constants. A conjunction tensor $C$ of size $k$ by $k$ by $k$ is a "
            "trainable parameter of the apparatus, as are a disjunction tensor of the same "
            "size and a negation tensor of size $k$ by $k$.",
            "To apply conjunction to a first distribution $p$ and a second distribution $q$, "
            "the combiner 115 forms the outer product $p \\otimes q$ on the $k$ by $k$ "
            "grid, giving the joint mass $p_{i}q_{j}$ for each ordered pair of states. The "
            "contractor 116 then reduces this product against $C$ over the two input "
            "indices, so that the value carried by target state $b$ is the sum over $i$ and "
            "$j$ of $p_{i}q_{j}C_{ijb}$. The normaliser 117 normalises the resulting "
            "vector onto the $k$ truth values.",
            "Because $C$ is a parameter, the semantics that conjunction bears in the system "
            "are fitted to the material the system reasons over, and are recorded with the "
            "system rather than stipulated in advance. Two systems fitted on different "
            "material differ in their tables and can be distinguished by them.",
            "Disjunction is applied in the same way against the disjunction tensor. "
            "Implication is applied as a negation of the first distribution followed by a "
            "disjunction with the second, so it is composed from the two stored tensors "
            "rather than stored as a third.",
        ]),
        ("4. Negation Fixed Points and Perspective Agreement (FIG. 3)", [
            "Referring to FIG. 3, negation is computed by applying a linear transform with "
            "the negation tensor to the incoming distribution and normalising the result. "
            "Under the fitted semantics the both state and the neither state are fixed "
            "points: negating material that is jointly true and jointly false yields material "
            "that is jointly true and jointly false, and negating material supported on "
            "neither side again yields neither.",
            "The consequence is that contradiction survives the first application of an "
            "operator. Apparatus built on classical negation, under which negation exchanges "
            "truth and falsity, drives a contradictory input to a single value at this step; "
            "here the mass on the both state is preserved and remains available to the "
            "verdict emitter 120 downstream.",
            "In an embodiment the apparatus reasons from a plurality of perspectives, a "
            "separate processor being provided for each of a fixed set of named perspectives, "
            "the outputs of the processors being concatenated and projected to a single "
            "representation. An agreement value is computed as the exponential of the negative "
            "of the mean variance across the perspective outputs, so that agreement falls as "
            "the perspectives diverge and approaches unity as they coincide, and the agreement "
            "value is released with the verdict.",
            "In an embodiment a context encoding modifies the truth values before the verdict "
            "is emitted, so that the same statement presented under a different context is "
            "reasoned over under a different distribution.",
            "In an embodiment the operator tensors are selected from a registry of logic "
            "modules keyed by a module identifier, the registry holding a plurality of "
            "entries, so that a first input is reasoned over under the operator semantics of "
            "a first $k$-valued system and a second input under a second system, without "
            "reloading the apparatus.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt four-valued or seven-valued logic in the abstract, "
            "nor the mathematical notion of a truth table. They recite a specific machine: a "
            "truth embedder 110 projecting an input onto a distribution over $k$ states, "
            "operator tensors stored as trainable parameters of size $k$ by $k$ and $k$ by "
            "$k$ by $k$, a combiner 115 forming the outer product of two distributions, a "
            "contractor 116 reducing that product against a tensor over two indices, a "
            "normaliser 117, a verdict emitter 120 emitting a state distinguishable from "
            "either bivalent output, and a suppressor 130 withholding a verdict that does "
            "not reach its stored threshold.",
            "The result is an improvement over a bivalent classifier of the same width. Such "
            "a classifier has an output space of true and false and cannot represent material "
            "that is jointly true and jointly false: on contradictory input it must resolve "
            "to one side or the input is discarded, and the fact of contradiction is "
            "destroyed before any consumer sees the output. The apparatus emits that fact as "
            "a distinct output state, so a downstream consumer receives a report that the "
            "bivalent machine structurally cannot produce, and because the operator semantics "
            "are stored as trainable tensors rather than written constants, the semantics "
            "under which the verdict was reached are fitted to the material and recorded "
            "with the system rather than fixed in advance.",
        ]),
        ("6. Example Embodiment Walkthrough", [
            "An input statement is embedded onto a distribution over four truth values "
            "carrying most of its mass on the both state, since the statement is supported "
            "and refuted at once. The verdict emitter compares that mass against its stored "
            "threshold, finds it in excess, and emits a contradiction verdict as a state "
            "distinct from a true output and from a false output.",
            "Negation is then applied to the same distribution. The both state is a fixed "
            "point, so the distribution again carries most of its mass on the both state and "
            "the contradiction verdict would be emitted again rather than having been lost at "
            "the negation step. Had the input instead been ordinary material, the both mass "
            "would have fallen below the threshold, the suppressor would have suppressed the "
            "contradiction verdict, and a true or false output would have been released with "
            "no verdict attached.",
            "An input whose mass falls chiefly on the neither state produces an indeterminacy "
            "verdict instead, and where both masses reach their thresholds both verdicts are "
            "emitted together. A consumer distinguishing four cases: a true output, a false "
            "output, a contradiction verdict, and an indeterminacy verdict.",
        ]),
    ],
    claims=[
        "A computer-implemented method for reasoning over statements that may be jointly true "
        "and jointly false, the method comprising: embedding an input into a distribution over "
        "k truth values, k being at least four, the truth values comprising a true state, a "
        "false state, a both state and a neither state; storing logical operator semantics as "
        "a plurality of trainable tensors, the tensors comprising a negation tensor of size k "
        "by k and at least one of a conjunction tensor of size k by k by k and a disjunction "
        "tensor of size k by k by k; computing a combination of a first distribution and a "
        "second distribution as an outer product; contracting the combination against the "
        "conjunction tensor over two indices to obtain a k-valued result; normalising the "
        "k-valued result to a distribution over the k truth values; and emitting a "
        "contradiction verdict as an output state distinct from a true output and distinct "
        "from a false output when probability mass carried by the both state exceeds a stored "
        "threshold.",
        "The method of claim 1, wherein the negation is computed by applying a linear "
        "transform with the negation tensor to the distribution and normalising the result, so "
        "that the both state and the neither state are fixed points of the negation and a "
        "contradictory input remains contradictory after negation rather than resolving to a "
        "single value.",
        "The method of claim 1, further comprising emitting an indeterminacy verdict as a "
        "further output state distinct from the contradiction verdict, from the true output "
        "and from the false output, when probability mass carried by the neither state exceeds "
        "a stored threshold.",
        "The method of claim 1, further comprising suppressing the contradiction verdict when "
        "the probability mass carried by the both state does not reach the stored threshold, "
        "so that the absence of a verdict is reported as an absence rather than as a true "
        "output.",
        "The method of claim 1, wherein the contraction reduces the combination against the "
        "conjunction tensor over the two indices such that a value carried by a target state "
        "b is a sum, over each ordered pair of states i and j, of the product of the mass at i "
        "and the mass at j multiplied by the tensor entry at i, j and b.",
        "The method of claim 1, wherein the operator tensors are selected from a registry of "
        "a plurality of logic modules keyed by a module identifier, so that a first input is "
        "reasoned over under operator semantics of a first k-valued system and a second input "
        "is reasoned over under operator semantics of a second k-valued system.",
        "The method of claim 1, further comprising: processing the input with a plurality of "
        "perspective processors, one for each of a fixed set of perspectives; concatenating "
        "the perspective outputs; projecting the concatenation to a single representation; "
        "and computing an agreement value as an exponential of a negative of a mean variance "
        "across the perspective outputs, releasing the agreement value with the verdict.",
        "The method of claim 1, wherein the input is embedded over seven truth values, the "
        "seven truth values comprising the true state, the false state, the both state and "
        "the neither state together with three further states.",
        "The method of claim 1, further comprising modifying the distribution by a context "
        "encoding before the verdict is emitted, so that the same input presented under a "
        "different context yields a different verdict.",
        "A reasoner comprising: a processor; a memory storing instructions that, when "
        "executed by the processor, cause the reasoner to perform the method of claim 1; and "
        "an interface releasing the contradiction verdict to a consumer.",
        "A non-transitory computer-readable medium storing instructions that, when executed by "
        "a processor, cause the processor to perform the method of claim 1.",
    ],
    abstract=("A reasoner embeds an input into a distribution over k truth values, k being at "
              "least four, stores the operator semantics of that system as trainable tensors, "
              "applies them by contracting the outer product of two distributions against a "
              "stored tensor over two indices, and normalises the result. A contradiction "
              "verdict, and separately an indeterminacy verdict, is emitted as an output state "
              "distinct from a true output and from a false output when the mass carried by "
              "the both state, or by the neither state, reaches its stored threshold. The both "
              "and neither states are fixed points of negation, so contradiction survives the "
              "first application of an operator. A bivalent classifier of the same width "
              "cannot emit such a verdict, because its output space does not contain the state "
              "in which the verdict is expressed."),
    embodiments=[
        "In an embodiment the stored thresholds are parameters of the apparatus and are fitted "
        "alongside the operator tensors, so that the sensitivity of the verdict emitter to "
        "contradictory material is a property recorded with the system rather than a constant "
        "chosen by an operator.",
        "In an embodiment the contradiction verdict and the indeterminacy verdict are emitted "
        "together where both masses reach their thresholds, so that material that is neither "
        "supported nor refuted and at the same time jointly supported and jointly refuted is "
        "reported as both.",
        "In an embodiment the registry of logic modules is enumerated at load time and the "
        "operator tensors for a selected module are read from storage on selection, so that "
        "reasoning under a first system and then a second system does not require rebuilding "
        "the apparatus.",
        "In an embodiment the distribution, the verdict and the agreement value are written to "
        "an audit record together with the module identifier that produced them, so that a "
        "verdict can be traced to the operator semantics under which it was reached.",
        "In an embodiment the contraction is evaluated for a batch of inputs at once, the "
        "outer product being formed per input of the batch and each product being reduced "
        "against the same stored tensor, so that the operator semantics are shared across the "
        "batch while the verdicts are computed per input.",
    ],
    advantages=[
        "A contradictory input yields a contradiction verdict rather than a resolution, so "
        "the fact of contradiction reaches the consumer instead of being destroyed by the "
        "first operator applied.",
        "Because both state and neither state are fixed points of negation, the mass that "
        "supports the verdict is still present after negation, and a chain of operations does "
        "not lose the contradiction before the verdict is emitted.",
        "Operator semantics are stored as tensors and fitted, so systems reasoning over "
        "different material differ in their semantics in a way that is recorded with them, "
        "rather than sharing a table written down in advance.",
        "The verdict is an output state of the machine itself, so a consumer can distinguish "
        "four outcomes rather than two, and can distinguish a suppressed verdict from an "
        "absent one.",
    ],
)


SPECS_H = [PA46]
