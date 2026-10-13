#!/usr/bin/env python3
"""
Portfolio builder for the PA-xx provisional family.

Every family in docs/patents/ is generated from a Python spec in this file so
that boilerplate (required provisional sections, headers, figure styles)
exists in exactly one place. Run:

    python3 docs/patents/_builder.py          # write all .tex
    python3 docs/patents/_builder.py --compile # write, then tectonic each
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# Spec dataclass-ish containers (plain dicts keep this dependency-free)
# ---------------------------------------------------------------------------

from _spec import spec, P  # noqa: F401  (single spec factory)


# ===========================================================================
#  PA-03 -- Emergent inter-substrate language
# ===========================================================================
PA03 = spec(
    num="PA-03",
    slug="emergent-inter-substrate-language",
    title="EMERGENT INTER-SUBSTRATE COMMUNICATION PROTOCOL BY MUTUAL-INFORMATION MAXIMIZATION",
    tagline="Heterogeneous computing substrates invent their own message protocol; no grammar is imposed.",
    field=("This disclosure relates to inter-component communication in "
           "heterogeneous computing systems, and more particularly to a "
           "method by which components of differing internal representation "
           "develop a shared message encoding by maximizing measured mutual "
           "information, absent any imposed protocol."),
    background=[
        "Systems that integrate components of differing internal representation "
        "commonly require a communication protocol designed in advance by a human "
        "author. A message schema, an encoding, and a decoding rule are specified, "
        "and each component is modified to conform.",
        "That approach requires knowledge of every component's representation at "
        "design time, and it does not scale to components added after deployment. "
        "It also fixes a protocol that cannot adapt to the information actually "
        "available on the channel.",
        "A further deficiency: an imposed protocol carries no measure of its own "
        "adequacy. Nothing in the design indicates whether the encoding preserves "
        "the distinctions a receiver needs, or collapses distinctions the receiver "
        "relies upon.",
        "A need exists for a protocol that is discovered rather than authored, and "
        "that carries a measurable adequacy criterion.",
    ],
    summary=[
        "A method for establishing inter-component communication comprises: "
        "assigning each of a plurality of components a message space of fixed "
        "dimension; encoding, by each component, its internal state into a message "
        "vector in that space; decoding, by a receiving component, an incoming "
        "message vector into an adjustment of its own internal state; and updating "
        "a shared encoding in response to feedback, the updating maximizing a "
        "measured mutual information between transmitted message vectors and the "
        "state changes they produce at a receiver.",
        "In the same method, the mutual information is estimated from a plurality "
        "of sample exchange rounds by histogramming transmitted vectors and receiver "
        "responses and computing a ratio of joint to marginal entropies. A "
        "compositionality measure is computed as the proportion of message space "
        "directions used across distinct exchanges.",
        "No message schema, grammar, or decoding table is supplied by an author. "
        "The protocol emerges from the updating.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Encoding and Decoding Asymmetry",
         r"""
\node[b] (s1) at (0,0) {Substrate $S_1$};
\node[b,right=7mm of s1] (s2) {};
\node[b] (e) at (-2.6,-1.6) {encode: $m=E_{S_1}(x)$};
\node[g] (chan) at (0,-3.2) {message space $\mathbb{R}^{d}$\\no imposed schema};
\node[b] (d) at (2.6,-4.8) {decode: $\Delta x = D_{S_2}(m)$};
\draw[ar] (s1)--(e);
\draw[ar] (e.south)--(chan.north);
\draw[ar] (chan.south)--(d.north);
\draw[ar] (d.west) to[out=160,in=-20] node[below,font=\scriptsize]{adjustment} (s2.south);
\node[n,below=9mm of chan] {$m\in\mathbb{R}^{d}$, $d$ fixed; contents undetermined at design};
""" ),
        ("Mutual Information Estimation",
         r"""
\node[b] (r1) at (0,0) {sample exchange round $j$};
\node[b,right=6mm of r1] (r2) at (2.4,0) {collect $m^{(j)}$, $\Delta x^{(j)}$};
\node[b,right=6mm of r2] (r3) at (4.8,0) {histogram into bins};
\node[g,below=10mm of r2] (mi) {$\hat{I}=\dfrac{H(m)+H(\Delta x)-H(m,\Delta x)}{\min(d,d_{out})}$};
\draw[ar] (r1)--(r2); \draw[ar] (r2)--(r3);
\draw[ar] (r3.south)--($(r3.south)+(0,-4mm)$) -| (mi.east);
\node[r,below=10mm of mi] (low) {$\hat{I}<\theta\Rightarrow$ update encoding};
\draw[ar] (mi)--(low.north);
""" ),
        ("Protocol Update Loop",
         r"""
\node[b] (fb) at (0,0) {feedback $\{(S_i,\hat{I}_i)\}$};
\node[dm,right=8mm of fb] (gain) {gain $\ge\theta_I$ ?};
\node[g,below=9mm of gain,xshift=-32mm] (upd) {update shared encoding\\$E \leftarrow E-\eta\nabla_E\hat{I}$};
\node[r,below=9mm of gain,xshift=32mm] (hold) {hold encoding};
\draw[ar] (fb)--(gain);
\draw[ar] (gain)--node[above,font=\scriptsize]{yes} (upd);
\draw[ar] (gain)--node[above,font=\scriptsize]{no} (hold);
\draw[ar] (upd.west) to[out=180,in=180] (fb.west);
""" ),
        ("Compositionality Measurement",
         r"""
\node[b] (u) at (0,0) {used directions\\across exchanges};
\node[dm,right=8mm of u] (cmp) {$c=\lvert\bigcup_j D_j\rvert / d$};
\node[g,right=10mm of cmp] (int) {compositional:\\recombinable parts};
\node[r,below=9mm of cmp] (op) {opaque:\\whole-vector only};
\draw[ar] (u)--(cmp);
\draw[ar] (cmp)--node[above,font=\scriptsize]{high} (int);
\draw[ar] (cmp)--(op.north);
\node[n,below=7mm of op] {$c\to 1$: protocol approaches\\a compositional code};
""" ),
    ],
    sections=[
        ("1. Terminology", [
            "**Substrate.** A computing component having an internal state "
            "representation that is native to that component and not shared with "
            "the others. A substrate may be a neural module, a symbolic engine, a "
            "differential-equation solver, or a deterministic pipeline.",
            "**Message space.** A fixed-dimensional real vector space from which "
            "every message is drawn. The dimension is fixed at design time; the "
            "contents are not.",
            "**Encoding function.** A map $E_{S}: \\mathcal{X}_{S}\\to\\mathbb{R}^{d}$ "
            "from a substrate's native state to the message space.",
            "**Decoding function.** A map $D_{S}: \\mathbb{R}^{d}\\to\\Delta\\mathcal{X}_{S}$ "
            "from an incoming message to a proposed adjustment of the receiver's "
            "own state.",
            "**Compositionality.** The extent to which a learned protocol can be "
            "applied compositionally rather than only as a whole-vector template.",
        ]),
        ("2. Architecture (FIG. 1)", [
            "Referring to FIG. 1, an emergent communication system 100 comprises a "
            "substrate set 110, a message-space allocator 120, an encoder bank 130, "
            "a decoder bank 140, a mutual-information estimator 150, a protocol "
            "store 160, and a protocol updater 170.",
            "Substrate $S_1$ encodes its native state into a message vector. The "
            "vector traverses the message space, on which no schema has been "
            "declared. Substrate $S_2$ decodes the vector into a proposed adjustment "
            "of its own state. The dimensions $d$ and $d_{out}$ are the only design "
            "choices; the mapping is not.",
        ]),
        ("3. Mutual-Information Estimation (FIG. 2)", [
            "The estimator conducts a plurality of sample exchange rounds. In each "
            "round, each sender transmits a message and each receiver records the "
            "state change the message produced. Transmitted vectors and receiver "
            "responses are histogrammed into bins, and the mutual information is "
            "estimated as a ratio of joint to marginal entropies: "
            "$\\hat{I}=\\bigl[H(m)+H(\\Delta x)-H(m,\\Delta x)\\bigr]/\\min(d,d_{out})$.",
            "The denominator normalizes the estimate by channel capacity, so that "
            "$\\hat{I}$ is comparable across systems of different message dimension "
            "and is bounded above by unity.",
        ]),
        ("4. Protocol Update (FIG. 3)", [
            "The updater receives, for each substrate, the measured mutual "
            "information attributable to that substrate's encoding. When the "
            "aggregate gain satisfies $\\hat{I}\\ge\\theta_{I}$, the shared encoding "
            "is updated in the direction that increases measured mutual information, "
            "$E\\leftarrow E-\\eta\\nabla_{E}\\hat{I}$. Otherwise the encoding is held.",
            "Because the update is driven by measured information transfer rather "
            "than by a specified message set, the protocol remains valid when the "
            "channel's characteristics change.",
        ]),
        ("5. Compositionality (FIG. 4)", [
            "Let $D_{j}\\subset\\mathbb{R}^{d}$ be the set of directions substantially "
            "used during exchange type $j$. The compositionality measure is "
            "$c=\\bigl|\\bigcup_{j}D_{j}\\bigr|/d$. As $c\\to 1$ the protocol "
            "resembles a compositional code in which partial messages can be "
            "combined; at low $c$ the protocol operates only as a whole-vector "
            "template.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt mutual information, channel capacity, or protocol discovery in the abstract. They recite a specific machine: a transducer at each of a plurality of heterogeneous substrates encoding and decoding a shared symbol inventory, a mutual-information estimator computing the information between transmitted and received sequences, and a protocol update loop that adjusts the transducers so as to raise the estimated mutual information, together with a compositionality measure computed over the resulting inventory.",
            "The result is an improvement over an imposed grammar. The protocol is produced by the update loop rather than supplied to it, so no grammar is written in advance; compositionality is measured on the learned inventory rather than assumed of it, so a discovered vocabulary that cannot compose is reported as such instead of being credited. The estimator and the loop are apparatus that run on the substrates, and the output is a protocol plus a measured compositionality value.",
            "The claims are limited to the update loop operating on the paired transducers and to the compositionality measure computed from the learned inventory. They do not reach mutual information itself, nor channel capacity, which remain freely available."
        ]),
        ("7. Example Embodiment Walkthrough", [
            "Three substrates of differing representation participate. Over 50 "
            "exchange rounds the estimator builds histograms of transmitted vectors "
            "and receiver responses. As the shared encoding is updated, $\\hat{I}$ "
            "rises monotonically. The direction sets $D_{j}$ remain largely disjoint "
            "early in training, so $c$ is low and the protocol behaves as a template. "
            "Late in training $D_{j}$ begin to overlap and $c$ rises, indicating that "
            "individual directions have acquired separable meanings.",
        ]),
    ],
    claims=[
        "A computer-implemented method for establishing communication between a "
        "plurality of computing components, each of the plurality having a native "
        "internal state representation, the method comprising:\n\n"
        "assigning each of the plurality of components a message space of a fixed "
        "dimension $d$, the message space containing no author-supplied message "
        "schema;\n\n"
        "encoding, by a first component of the plurality, its native internal state "
        "into a message vector in the message space according to a shared encoding "
        "function;\n\n"
        "transmitting the message vector to a second component of the plurality;\n\n"
        "decoding, by the second component, the message vector into an adjustment of "
        "its own native internal state;\n\n"
        "measuring, over a plurality of sample exchange rounds, a mutual information "
        "between transmitted message vectors and state changes produced at a "
        "receiver, the measuring comprising histogramming transmitted message "
        "vectors and receiver state changes and computing a ratio of a joint entropy "
        "to marginal entropies, normalized by a channel capacity; and\n\n"
        "updating, in response to the measuring and without application of any "
        "author-supplied message set, the shared encoding function in a direction "
        "that increases the measured mutual information, thereby producing a "
        "communication protocol emergent from the exchanging.",
        "The method of claim 1, wherein the mutual information is normalized by "
        "$\\min(d,d_{out})$, where $d_{out}$ is a dimension of a state change produced "
        "at a receiver, such that the measured mutual information is bounded above "
        "by unity and is comparable across components having differing message "
        "dimensions.",
        "The method of claim 1, wherein updating the shared encoding function "
        "comprises computing a gradient of the measured mutual information with "
        "respect to parameters of the shared encoding function and applying a step "
        "in a direction that increases the measured mutual information.",
        "The method of claim 1, wherein updating is conditioned on an aggregate gain "
        "satisfying a threshold, the encoding function being held when the aggregate "
        "gain is below the threshold.",
        "The method of claim 1, further comprising computing a compositionality "
        "measure as a cardinality of a union of direction sets substantially used in "
        "distinct exchange types, divided by $d$, such that a compositionality "
        "measure approaching unity indicates that partial message vectors can be "
        "combined.",
        "The method of claim 1, wherein the plurality of components comprises at "
        "least one neural module and at least one symbolic engine, the native state "
        "representations of which are not mutually translatable by a supplied "
        "mapping.",
        "The method of claim 1, further comprising admitting a component joining the "
        "plurality after deployment, the component participating without supplying a "
        "protocol specification.",
        "A system for establishing communication between a plurality of computing "
        "components, comprising a message-space allocator, an encoder bank, a decoder "
        "bank, a mutual-information estimator, a protocol store, and a protocol "
        "updater, configured to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for emergent inter-component communication are "
              "disclosed. A plurality of components, each having a native internal "
              "state representation, are assigned a message space of fixed dimension "
              "containing no author-supplied message schema. Each component encodes "
              "its state into a message vector; a receiving component decodes the "
              "vector into an adjustment of its own state. Over sample exchange "
              "rounds, mutual information between transmitted vectors and resulting "
              "state changes is estimated by histogramming and computing a "
              "normalized ratio of joint to marginal entropies. The shared encoding "
              "is updated in the direction increasing measured mutual information, "
              "so the protocol emerges from exchange rather than being authored. A "
              "compositionality measure indicates whether the emergent protocol "
              "supports recombination of partial messages."),
    embodiments=[
        "In an embodiment, the message dimension is reduced progressively as the "
        "compositionality measure rises, permitting compression of the protocol "
        "once it becomes compositional.",
        "In an embodiment, an adversary substrate is introduced whose state changes "
        "are uncorrelated with transmitted vectors; the mutual information "
        "contributed by the adversary substrate remains near zero and its encoding "
        "is not reinforced.",
    ],
    advantages=[
        "The protocol adapts to channel conditions without redesign.",
        "A component may join after deployment without supplying a protocol "
        "specification.",
        "The protocol carries a measured adequacy criterion, namely mutual "
        "information, which an author-supplied protocol does not.",
        "Compositionality is measurable rather than assumed.",
    ],
)


# ===========================================================================
#  PA-04 -- Substrate entanglement with CHSH verification
# ===========================================================================
PA04 = spec(
    num="PA-04",
    slug="substrate-entanglement-chsh",
    title="INTER-SUBSTRATE ENTANGLEMENT PROTOCOL WITH CHSH VERIFICATION AND FIDELITY-DECAYED SWAPPING",
    tagline="Couples heterogeneous computing substrates with a Bell-pair channel and verifies the coupling empirically.",
    field=("This disclosure relates to coupling between heterogeneous computing "
           "substrates, and more particularly to a protocol establishing a "
           "correlated channel between two substrates of differing internal "
           "representation, verifying the correlation empirically against a "
           "Bell-inequality bound, and degrading the coupling according to an "
           "explicit fidelity model."),
    background=[
        "When two components of a computing system must coordinate, they typically "
        "exchange explicit messages over a channel whose semantics are known to "
        "both. Coordination is achieved by communication of state.",
        "A limitation arises where the components' internal representations do not "
        "admit a common encoding, or where coordination must persist when one "
        "component cannot be modified. In such cases the components can only be "
        "coupled by agreeing to measure a shared quantity, which is weaker than "
        "transmitting state.",
        "An additional deficiency: a system that couples two components typically "
        "records that the coupling was established, but does not verify that the "
        "coupling is non-classical. A coupling that has silently degraded to a "
        "classical correlation is indistinguishable from a healthy one in the "
        "record.",
        "A need exists for a substrate-coupling protocol that verifies its own "
        "correlation empirically, tracks its fidelity over time, and reports a "
        "degraded state rather than continuing to rely on a collapsed coupling.",
    ],
    summary=[
        "A method for coupling a plurality of computing substrates comprises: "
        "generating a correlated pair across a first substrate and a second "
        "substrate, the pair being represented by a joint density matrix; "
        "executing, by each of the first and second substrates, a measurement on "
        "its own member of the pair under one of a plurality of measurement "
        "settings; computing a correlation parameter from the resulting outcome "
        "pairs; and verifying the correlation parameter against a Bell-inequality "
        "bound, the verification producing a certified or uncertified state.",
        "In the same method, each correlated pair carries a fidelity and a "
        "decoherence rate, and a current fidelity is computed as an initial "
        "fidelity multiplied by an exponential of the negative product of the "
        "decoherence rate and an age of the pair.",
        "In the same method, entanglement swapping is performed by measuring both "
        "members of two pairs and, from the measurement outcomes, inferring a "
        "correlated pair between two substrates that were never directly coupled.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Bell Pair Generation Across Heterogeneous Substrates",
         r"""
\node[b] (s1) at (-3.4,0) {Substrate $S_{neu}$\\neural};
\node[b] (s2) at (3.4,0) {Substrate $S_{sym}$\\symbolic};
\node[g] (pair) at (0,-2.2) {correlated pair\\$\rho_{AB}$, $4\times4$ density matrix};
\node[b,below=9mm of pair] (f) {fidelity $F_{0}$, decay rate $\gamma$};
\draw[ar] (s1.south)--(pair.north west);
\draw[ar] (s2.south)--(pair.north east);
\draw[ar] (pair)--(f);
\node[n,below=6mm of f] {$F(t)=F_{0}\,e^{-\gamma t}$};
""" ),
        ("CHSH Verification Loop",
         r"""
\node[b] (r1) at (0,0) {4 setting pairs\\$(a,b)\in\{0,1\}^{2}$};
\node[b,below=8mm of r1] (r2) {measure\\$N_{ab}$ outcomes};
\node[g,below=8mm of r2] (r3) {$S_{CHSH}=\lvert E_{00}+E_{01}+E_{10}-E_{11}\rvert$};
\node[dm,below=8mm of r3] (r4) {$S_{CHSH}>2$ ?};
\node[g,below=9mm of r4,xshift=-30mm] (cert) {certified\\coupling};
\node[r,below=9mm of r4,xshift=32mm] (unc) {uncertified\\degrade};
\draw[ar] (r1)--(r2); \draw[ar] (r2)--(r3); \draw[ar] (r3)--(r4);
\draw[ar] (r4)--node[above,font=\scriptsize]{yes} (cert);
\draw[ar] (r4)--node[above,font=\scriptsize]{no} (unc);
\node[n,below=7mm of cert] {a classical correlation\\cannot exceed the bound};
""" ),
        ("Fidelity Decay and Re-Verification",
         r"""
\node[b] (t0) at (0,0) {$t_{0}$: pair created\\$F=F_{0}$};
\node[b,right=8mm of t0] (t1) at (2.6,0) {$t$: age $=t-t_{0}$};
\node[g,right=8mm of t1] (t2) at (5.4,0) {$F=F_{0}e^{-\gamma(t-t_{0})}$};
\node[dm,below=9mm of t2] (t3) {$F<\theta_{F}$ ?};
\node[r,below=8mm of t3,xshift=-28mm] (re) {re-entangle};
\node[g,below=8mm of t3,xshift=28mm] (ok) {continue;\\log $F$};
\draw[ar] (t0)--(t1); \draw[ar] (t1)--(t2);
\draw[ar] (t2.south)--(t3.north);
\draw[ar] (t3)--node[above,font=\scriptsize]{yes} (re);
\draw[ar] (t3)--node[above,font=\scriptsize]{no} (ok);
""" ),
        ("Entanglement Swapping",
         r"""
\node[b] (a) at (-4.2,1.4) {$A$};
\node[b] (b) at (-1.4,1.4) {$B$};
\node[b] (c) at (1.4,1.4) {$C$};
\node[b] (d) at (4.2,1.4) {$D$};
\node[g,below=10mm of b] (m1) {measure $B$ and $C$};
\node[g,below=10mm of m1] (m2) {outcomes $(b,c)$};
\node[g,below=10mm of m2] (m3) {infer correlated pair $(A,D)$};
\node[n,below=8mm of m3] {$A$ and $D$ were never\\directly coupled};
\draw[ar] (a.south) to[out=-90,in=180] (m1.west);
\draw[ar] (b.south)--(m1.north);
\draw[ar] (c.south)--(m1.north east);
\draw[ar] (d.south) to[out=-90,in=0] (m1.east);
\draw[ar] (m1)--(m2); \draw[ar] (m2)--(m3);
""" ),
    ],
    sections=[
        ("1. Terminology", [
            "**Correlated pair.** A joint state across two substrates represented by "
            "a density matrix, whose factorization into independent components is "
            "incomplete.",
            "**Correlation parameter.** A scalar computed from outcome pairs under a "
            "plurality of measurement settings and compared against a "
            "Bell-inequality bound.",
            "**Fidelity.** A scalar in $[0,1]$ expressing the closeness of the pair's "
            "current state to its state at creation.",
            "**Decoherence rate.** A per-unit-time rate at which fidelity decays.",
            "**Swapping.** An operation producing a correlated pair between two "
            "substrates that were not directly coupled, by joint measurement of the "
            "inner members of two pairs.",
        ]),
        ("2. Pair Generation (FIG. 1)", [
            "Referring to FIG. 1, a substrate $S_{neu}$ of neural representation and a "
            "substrate $S_{sym}$ of symbolic representation are coupled. The coupling "
            "is represented by a joint density matrix $\\rho_{AB}$ of dimension "
            "$4\\times 4$, carrying an initial fidelity $F_{0}$ and a decoherence "
            "rate $\\gamma$. The two substrates need not share a state "
            "representation; the protocol requires only that each can perform a "
            "measurement on its own member and report an outcome.",
            "Current fidelity is "
            "$F(t)=F_{0}\\exp\\!\\left(-\\gamma(t-t_{0})\\right)$, where $t_{0}$ is "
            "the creation time.",
        ]),
        ("3. Empirical Verification (FIG. 2)", [
            "Each substrate executes a measurement under one of a plurality of "
            "settings. For each of the four setting pairs, outcomes are accumulated "
            "and a correlation is computed as "
            "$E_{ab}=\\bigl(N_{ab}^{same}-N_{ab}^{diff}\\bigr)/N_{ab}^{tot}$. The "
            "correlation parameter is "
            "$S_{CHSH}=\\lvert E_{00}+E_{01}+E_{10}-E_{11}\\rvert$.",
            "A classical correlation cannot exceed the bound $2$. A correlation "
            "parameter exceeding that bound certifies that the coupling is not "
            "classical. A value at or below the bound produces an uncertified state "
            "and a directive to degrade or re-establish the coupling, so that a "
            "silently collapsed coupling is not relied upon.",
        ]),
        ("4. Fidelity Tracking (FIG. 3)", [
            "The protocol evaluates current fidelity against a threshold "
            "$\\theta_{F}$ at each verification round. Below the threshold, the pair "
            "is re-entangled. Otherwise the fidelity is logged. Because fidelity is "
            "logged rather than assumed, the record distinguishes a healthy coupling "
            "from one that has decayed within bounds.",
        ]),
        ("5. Swapping (FIG. 4)", [
            "Given correlated pairs $(A,B)$ and $(C,D)$, joint measurement of $B$ "
            "and $C$ yields outcomes from which a correlated pair $(A,D)$ is "
            "inferred. The substrates $A$ and $D$ were never directly coupled and may "
            "not admit a common representation, which is precisely the condition "
            "under which explicit-message coordination is unavailable.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt Bell pairs, the CHSH inequality, or entanglement swapping in the abstract. They recite a specific machine: a pair generator distributing a Bell pair across two heterogeneous computing substrates, a CHSH verification loop evaluating the correlation of measurements taken at both substrates against the CHSH bound, a fidelity tracker recording the fidelity of the pair over time, and a re-verification trigger that, responsive to the fidelity falling below a threshold, causes the verification loop to run again.",
            "The result is an improvement in how the coupling between substrates is established. Prior arrangements assumed a coupling and communicated over it; the apparatus measures it, by CHSH violation, before relying upon it, and continues to measure it, since a pair whose fidelity decays is detected by the tracker and re-verified rather than trusted on the strength of the initial test. A coupling that fails verification is reported as unverified instead of silently degrading the channel.",
            "The claims are limited to the verify-then-rely sequence over a cross-substrate pair and to the fidelity-triggered re-verification. They do not reach the generation of Bell pairs, nor the CHSH relation, which remain freely available."
        ]),
        ("7. Example Embodiment Walkthrough", [
            "A neural substrate and a symbolic substrate are coupled at $t_{0}$ with "
            "$F_{0}=1.0$, $\\gamma=0.001$. Four measurement rounds yield "
            "$S_{CHSH}=2.74$, exceeding the bound, and the coupling is certified. At "
            "time $t=t_{0}+600$ the fidelity evaluates to $0.549$, below "
            "$\\theta_{F}=0.6$, and the pair is re-entangled. A third substrate is "
            "brought into correlation with the symbolic substrate by swapping, "
            "without any direct coupling or shared encoding between them.",
        ]),
    ],
    claims=[
        "A computer-implemented method for coupling computing substrates, the method "
        "comprising:\n\n"
        "generating a correlated pair across a first computing substrate and a second "
        "computing substrate, the first and second substrates having differing "
        "internal state representations, the correlated pair being represented by a "
        "joint density matrix;\n\n"
        "executing, by each of the first and second substrates, a measurement on its "
        "own member of the correlated pair under one of a plurality of measurement "
        "settings;\n\n"
        "computing, from outcome pairs accumulated across the plurality of "
        "measurement settings, a correlation parameter as an absolute value of a sum "
        "of four correlations with signs $+1,+1,+1,-1$;\n\n"
        "verifying the correlation parameter against a Bell-inequality bound, the "
        "verifying comprising producing a certified state when the correlation "
        "parameter exceeds the bound and an uncertified state otherwise; and\n\n"
        "responsive to the uncertified state, degrading or re-establishing the "
        "correlated pair.\n\n"
        "wherein the generating comprises storing, with the correlated pair, an "
        "initial fidelity and a decoherence rate, and further comprising computing a "
        "current fidelity as the initial fidelity multiplied by an exponential of the "
        "negative product of the decoherence rate and an age of the correlated pair.",
        "The method of claim 1, further comprising evaluating the current fidelity "
        "against a fidelity threshold and, responsive to the current fidelity being "
        "below the fidelity threshold, re-establishing the correlated pair.",
        "The method of claim 2, further comprising logging the current fidelity at "
        "each verification round, such that a coupling decayed within bounds is "
        "distinguishable in the record from a healthy coupling.",
        "The method of claim 1, further comprising performing entanglement swapping by "
        "jointly measuring the inner members of two correlated pairs and, from the "
        "measurement outcomes, inferring a correlated pair between two substrates that "
        "were not directly coupled.",
        "The method of claim 4, wherein the two substrates that were not directly "
        "coupled do not admit a common state encoding.",
        "The method of claim 1, wherein the Bell-inequality bound is two, and wherein "
        "the computing substrate is configured so that a classical correlation does "
        "not exceed the bound.",
        "The method of claim 1, further comprising degrading the correlated pair in "
        "response to a substrate health report indicating failure of either the first "
        "or the second substrate, rerouting state through a surviving substrate.",
        "A substrate-coupling system comprising a pair generator, a measurement "
        "scheduler, a correlation computer, a bound verifier, and a fidelity tracker, "
        "configured to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for inter-substrate entanglement are disclosed. A "
              "correlated pair is generated across two computing substrates having "
              "differing internal state representations and is represented by a joint "
              "density matrix. Each substrate measures its own member under a "
              "plurality of settings, and a correlation parameter is computed from "
              "accumulated outcome pairs and verified against a Bell-inequality bound, "
              "producing a certified or uncertified state. The pair carries an initial "
              "fidelity and a decoherence rate, and current fidelity is computed as "
              "the initial fidelity times an exponential decay in age, with "
              "re-entanglement triggered below a fidelity threshold. Entanglement "
              "swapping infers correlation between substrates never directly "
              "coupled, including substrates sharing no common encoding."),
    embodiments=[
        "In an embodiment, coupling is established progressively, with the fidelity "
        "threshold raised as the number of successful verification rounds increases.",
        "In an embodiment, a substrate that fails its verification round is quarantined "
        "and its state rerouted through a surviving substrate, after which correlation "
        "is re-established by swapping.",
    ],
    advantages=[
        "Coupling is established between substrates that share no common encoding.",
        "The coupling is verified empirically at each round rather than assumed.",
        "A silently collapsed coupling is detected and reported.",
        "Correlation can be extended to a third substrate without direct coupling.",
    ],
)


# ===========================================================================
#  PA-05 -- Substrate death and resurrection lifecycle
# ===========================================================================
PA05 = spec(
    num="PA-05",
    slug="substrate-lifecycle-resurrection",
    title="SUBSTRATE FAILURE LIFECYCLE WITH LIVE STATE MIGRATION AND REINTEGRATION",
    tagline="Detects substrate failure, quarantines it, reroutes live state to a donor, and reintegrates on recovery.",
    field=("This disclosure relates to fault tolerance in multi-substrate computing "
           "systems, and more particularly to a lifecycle protocol that detects "
           "substrate degradation, quarantines a failing substrate, migrates its "
           "in-flight state to a surviving donor, and reintegrates the substrate "
           "upon recovery without discarding accumulated state."),
    background=[
        "A computing system composed of several cooperating substrates must contend "
        "with substrates that fail, hang, or degrade during operation. Conventional "
        "handling is either to restart the failed substrate, discarding its state, or "
        "to leave the failure to propagate.",
        "Restart-and-discard is unsatisfactory where the substrate holds in-flight "
        "state that cannot be recomputed cheaply, such as a partially accumulated "
        "aggregate, a learned statistic, or a queue of pending obligations. The work "
        "represented by that state is lost.",
        "A further deficiency: conventional protocols treat recovery as binary. A "
        "substrate is either up or down, with no representation of a degraded "
        "condition in which the substrate still answers correctly but slowly, or "
        "answers only for some queries. Degraded substrates are therefore either "
        "retained at full weight or discarded entirely.",
        "A need exists for a lifecycle protocol that distinguishes degrees of "
        "degradation, migrates live state rather than discarding it, and reintegrates "
        "a recovered substrate without duplicate application of already-migrated work.",
    ],
    summary=[
        "A method for managing substrate failure comprises: receiving heartbeats "
        "from a plurality of substrates, each heartbeat carrying a metric set; "
        "evaluating each substrate against a plurality of graded health criteria and "
        "assigning one of a plurality of health states; and, for a substrate "
        "assigned a failed state, quiescing intake to that substrate, identifying a "
        "donor substrate from those assigned healthy states, and migrating in-flight "
        "state from the failing substrate to the donor.",
        "In the same method, migration comprises transferring a state snapshot "
        "together with a high-water mark identifying the last committed operation, "
        "such that on reintegration the recovered substrate resumes from the "
        "high-water mark rather than replaying committed operations.",
        "In the same method, a substrate assigned a degraded state continues to "
        "receive requests routed at a reduced weight, and is promoted upon "
        "sustained recovery across a plurality of consecutive heartbeats.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Health State Assignment",
         r"""
\node[b] (hb) at (0,0) {heartbeat\\metric set};
\node[g,right=9mm of hb] (crit) {graded criteria\\$\{c_{i},\theta_{i}\}$};
\node[dm,right=9mm of crit] (asg) {assign health\\state};
\node[g,below=9mm of asg,xshift=-34mm] (h1) {healthy\\full weight};
\node[b,below=9mm of asg,xshift=0mm] (h2) {degraded\\reduced weight};
\node[r,below=9mm of asg,xshift=34mm] (h3) {failed\\quarantine};
\draw[ar] (hb)--(crit); \draw[ar] (crit)--(asg);
\draw[ar] (asg)--(h1); \draw[ar] (asg)--(h2); \draw[ar] (asg)--(h3);
\node[n,below=6mm of h2] {not binary:\\degradation is graded};
""" ),
        ("Detect, Quarantine, Reroute",
         r"""
\node[b] (d) at (0,0) {Detect\\heartbeat violation};
\node[b,right=6mm of d] (q) at (2.3,0) {Quarantine\\stop intake};
\node[b,right=6mm of q] (s) at (4.6,0) {Snapshot\\state};
\node[b,right=6mm of s] (f) at (6.9,0) {Find donor};
\node[g,right=6mm of f] (r) at (9.2,0) {Reroute\\migrate};
\draw[ar] (d)--(q); \draw[ar] (q)--(s); \draw[ar] (s)--(f); \draw[ar] (f)--(r);
\node[n,below=7mm of r] {no work discarded};
""" ),
        ("Resurrection and Reintegration",
         r"""
\node[b] (rs) at (0,0) {substrate\\recovers};
\node[g,right=8mm of rs] (hv) at (2.6,0) {verify high-water\\mark $h$};
\node[dm,right=8mm of hv] (ch) at (5.4,0) {$h=h_{mig}$ ?};
\node[g,below=9mm of ch,xshift=-28mm] (res) {resume from\\high-water mark};
\node[r,below=9mm of ch,xshift=30mm] (frz) {quarantine\\stale};
\draw[ar] (rs)--(hv); \draw[ar] (hv)--(ch);
\draw[ar] (ch)--node[above,font=\scriptsize]{yes} (res);
\draw[ar] (ch)--node[above,font=\scriptsize]{no} (frz);
\node[n,below=6mm of res] {committed work not\\replayed};
""" ),
        ("Donor Selection",
         r"""
\node[b] (dl) at (0,0) {candidates in\\healthy state};
\node[g,right=9mm of dl] (sc) at (3.0,0) {score by capacity\\and load};
\node[dm,right=9mm of sc] (mx) {argmax\\score};
\node[g,below=9mm of mx] (mv) {migrate snapshot\\$+\ h$};
\draw[ar] (dl)--(sc); \draw[ar] (sc)--(mx); \draw[ar] (mx)--(mv);
\node[n,below=6mm of mv] {donor carries state\\plus provenance mark};
""" ),
    ],
    sections=[
        ("1. Terminology", [
            "**Substrate.** A computing component participating in "
            "a system of cooperating substrates.",
            "**Heartbeat.** A periodic report from a substrate carrying a metric "
            "set. The set includes at least latency, throughput, and error "
            "count.",
            "**Metric set.** The measurements carried by a heartbeat. The set "
            "is the sole basis of the health assignment of Section 2.",
            "**Health state.** One of a plurality of graded states assigned "
            "to a substrate, comprising at least healthy, degraded, "
            "and failed. The states are graded rather than binary.",
            "**High-water mark.** An identifier of the last committed "
            "operation of a substrate. The mark is carried in a state "
            "snapshot.",
            "**Donor.** A substrate assigned a healthy state and selected to "
            "receive migrated state from a failing substrate.",
        ]),
        ("2. Graded Health Assignment (FIG. 1)", [
            "Referring to FIG. 1, each substrate reports heartbeats carrying a metric "
            "set. A health evaluator tests the metric set against a plurality of "
            "graded criteria $c_{i}$ with thresholds $\\theta_{i}$ and assigns a health "
            "state. A substrate failing only low-severity criteria is assigned the "
            "degraded state rather than the failed state, and continues to serve "
            "requests routed at reduced weight.",
            "Because health is graded, a substrate that answers correctly but slowly "
            "is retained at reduced weight rather than either fully trusted or "
            "discarded.",
        ]),
        ("3. Failure Handling (FIG. 2)", [
            "A substrate assigned the failed state is quiesced, meaning intake is "
            "stopped before any snapshot is taken, so that the snapshot is "
            "consistent. A state snapshot is captured together with the "
            "high-water mark. A donor is identified, and state is migrated to it. No "
            "in-flight work is discarded, since the snapshot carries it forward.",
        ]),
        ("4. Donor Selection (FIG. 4)", [
            "Donors are scored by available capacity and current load, and the donor "
            "of maximal score is selected. The migrated payload comprises the "
            "snapshot together with a provenance mark recording the originating "
            "substrate and the migration time, so that a later reintegration can "
            "detect that state has already been relocated.",
        ]),
        ("5. Resurrection and Reintegration (FIG. 3)", [
            "A recovered substrate reports again. Before reintegration the system "
            "compares the substrate's high-water mark against the mark recorded at "
            "migration. On a match, the substrate resumes from the high-water mark "
            "and does not replay committed operations. On a mismatch, the substrate "
            "is quarantined as stale, because an unmatched mark indicates divergence "
            "whose reconciliation is not safe to perform automatically.",
            "Promotion from the degraded state to the healthy state requires sustained "
            "recovery across a plurality of consecutive heartbeats, so that a "
            "substrate oscillating near a threshold is not repeatedly reclassified.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt failure detection, state migration, or recovery in the abstract. They recite a specific machine: a health-state assigner placing a substrate into one of a plurality of graded health states, a detector raising a failure event on transition out of a healthy state, a quarantine that isolates the failed substrate, a donor selector choosing a replacement from a plurality of candidate substrates, a state migrator transferring live state to the donor, and a reintegrator returning the recovered substrate to service.",
            "The result is an improvement in continuity of the substrate fabric. Failure is graded rather than binary, so a degrading substrate is detected while it is still partially serviceable; live state is moved to the donor rather than the workload being restarted, so in-flight work survives the failure; and recovery is a distinct, gated transition rather than an assumption, so a substrate rejoins only on passing reintegration. Each of these is a state the apparatus writes and transitions through, not a property of the failed component.",
            "The claims are limited to the graded assignment, the quarantine-then-migrate sequence, and the gated reintegration. They do not reach failure detection generally, nor state transfer generally, which remain freely available."
        ]),
        ("7. Example Embodiment Walkthrough", [
            "In a five-substrate system, substrate $S_{3}$ begins reporting latency "
            "above its threshold while error count remains nominal, and is assigned "
            "the degraded state. Its requests are routed at reduced weight. Latency "
            "subsequently exceeds the failure threshold; $S_{3}$ is quiesced, a "
            "snapshot is taken with high-water mark $h=4182$, and donor $S_{1}$ is "
            "selected. $S_{3}$ later recovers and reports high-water mark $4182$; on "
            "the match it resumes without replaying operations $1..4182$.",
        ]),
    ],
    claims=[
        "A computer-implemented method for managing failure of computing substrates, "
        "the method comprising:\n\n"
        "receiving heartbeats from a plurality of computing substrates, each heartbeat "
        "of the plurality carrying a metric set comprising at least latency, "
        "throughput, and error count;\n\n"
        "evaluating each metric set against a plurality of graded health criteria and "
        "assigning to each computing substrate of the plurality one of a plurality of "
        "graded health states, the graded health states comprising at least a healthy "
        "state, a degraded state, and a failed state;\n\n"
        "responsive to a computing substrate being assigned the degraded state, "
        "continuing to route requests to the computing substrate at a reduced weight;\n\n"
        "responsive to a computing substrate being assigned the failed state, "
        "quiescing intake to the computing substrate, capturing a state snapshot "
        "together with a high-water mark identifying a last committed operation of the "
        "computing substrate, identifying a donor substrate from among those assigned "
        "the healthy state, and migrating the state snapshot to the donor substrate; "
        "and\n\n"
        "responsive to the computing substrate subsequently reporting a high-water "
        "mark equal to the high-water mark recorded at migration, reinstating the "
        "computing substrate and resuming the computing substrate from the "
        "high-water mark without replaying committed operations.",
        "The method of claim 1, wherein the graded health criteria comprise a "
        "plurality of criteria at differing severities, such that a computing "
        "substrate failing a low-severity criterion is assigned the degraded state "
        "rather than the failed state.",
        "The method of claim 1, further comprising requiring sustained recovery across "
        "a plurality of consecutive heartbeats before promoting a computing substrate "
        "from the degraded state to the healthy state.",
        "The method of claim 1, wherein identifying the donor substrate comprises "
        "scoring the computing substrates assigned the healthy state by available "
        "capacity and current load and selecting a substrate of maximal score.",
        "The method of claim 4, further comprising migrating with the state snapshot a "
        "provenance mark recording an originating substrate and a migration time.",
        "The method of claim 5, further comprising, responsive to a recovered "
        "computing substrate reporting a high-water mark differing from the "
        "high-water mark recorded at migration, quarantining the computing substrate "
        "as stale rather than reinstating the computing substrate.",
        "The method of claim 1, wherein quiescing intake precedes capturing the state "
        "snapshot, such that the state snapshot is consistent.",
        "A multi-substrate system comprising a heartbeat collector, a health "
        "evaluator, a quarantine controller, a donor selector, a state migrator, and a "
        "reintegrator, configured to perform the method of any one of claims 1 "
        "through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for substrate failure lifecycle are disclosed. "
              "Heartbeats carrying latency, throughput, and error metrics are "
              "evaluated against graded criteria to assign each substrate one of a "
              "plurality of graded health states including healthy, degraded, and "
              "failed. A degraded substrate continues serving requests at reduced "
              "weight. A failed substrate is quiesced, snapshotted together with a "
              "high-water mark identifying its last committed operation, and its "
              "in-flight state is migrated to a donor substrate selected by capacity "
              "and load, with a provenance mark recording the migration. A recovered "
              "substrate reporting a matching high-water mark is reinstated and "
              "resumes without replaying committed operations, while a mismatched mark "
              "results in quarantine as stale. Promotion from degraded to healthy "
              "requires sustained recovery across consecutive heartbeats."),
    embodiments=[
        "In an embodiment, a donor is itself subject to the graded health criteria, "
        "and a donor that degrades during migration causes the migration target to be "
        "recomputed.",
        "In an embodiment, quarantined substrates are periodically probed rather than "
        "permanently removed, permitting recovery detection without heartbeat load.",
    ],
    advantages=[
        "In-flight state is preserved rather than discarded on failure.",
        "Degradation is represented rather than collapsed to a binary state.",
        "Committed work is not replayed on recovery, avoiding duplicate application.",
        "Reintegration is refused when the state mark diverges, rather than "
        "reconciling divergence unsafely.",
    ],
)


# ===========================================================================
#  PA-06 -- Weakest-link normative fusion (the products/ pattern)
# ===========================================================================
PA06 = spec(
    num="PA-06",
    slug="weakest-link-veto-fusion",
    title="VETO-FUSION OF VECTOR-VALUED DOMAIN SCALARS UNDER APPLICABILITY FILTERING",
    tagline="A single disqualified domain cannot be outvoted; inapplicable domains abstain rather than contribute zero.",
    field=("This disclosure relates to aggregation of evaluation results from "
           "heterogeneous assessment domains, and more particularly to an aggregation "
           "in which a disqualifying result in one applicable domain forces a zero "
           "aggregate regardless of all other results, and in which domains not "
           "engaged by the subject abstain rather than diluting or vetoing."),
    background=[
        "A system that evaluates a subject against several assessment domains "
        "commonly aggregates the per-domain results. The arithmetic mean is the "
        "default choice, and convex combinations are common where domains carry "
        "weights.",
        "Arithmetic aggregation has a structural failure in the presence of a "
        "disqualifying result. Where one domain reports that the subject is "
        "categorically inadmissible and three others report high admissibility, the "
        "arithmetic mean reports the subject as substantially admissible. A "
        "disqualifying finding is thus arithmetically erased by its neighbours.",
        "Geometric aggregation mitigates but does not eliminate the failure: a "
        "geometric mean containing a zero is zero, but a geometric mean containing a "
        "small positive value remains non-zero, so a near-disqualifying result can be "
        "diluted to a negligible but non-zero aggregate that still exceeds a "
        "decision threshold.",
        "A second deficiency concerns domains not engaged by the subject. A domain "
        "that has no bearing on the subject typically returns a neutral or zero "
        "result. Treating that result as a participating vote either dilutes the "
        "aggregate, as a zero does in an arithmetic mean, or suppresses it "
        "incorrectly, as a zero does under veto semantics. Neither is correct: an "
        "unengaged domain should abstain.",
        "A need exists for an aggregation that preserves disqualifying force, applies "
        "it only to domains actually engaged, and distinguishes abstention from a "
        "negative result.",
    ],
    summary=[
        "A method for aggregating domain evaluations comprises: receiving, for each "
        "of a plurality of assessment domains, a vector-valued result comprising a "
        "quality signal and one or more raw measurements; determining, for each "
        "assessment domain, whether that domain is applicable to a subject under "
        "evaluation; selecting, from each applicable domain, the quality signal and "
        "excluding the raw measurements; and computing a fused score from the selected "
        "quality signals of the applicable domains.",
        "In the same method, the fused score is computed as a weighted geometric mean, "
        "$S=\\exp\\!\\left(\\sum_{i\\in A}w_{i}\\ln s_{i}/\\sum_{i\\in A}w_{i}\\right)$, "
        "where $A$ is the set of applicable domains. A domain determined to be "
        "inapplicable contributes neither to the numerator, the denominator, nor a "
        "veto condition.",
        "In the same method, a veto condition is evaluated: if any applicable domain "
        "reports a quality signal at or below a floor value $\\epsilon$, the fused "
        "score is set to zero regardless of all other quality signals.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Vector-Valued Domain Result and Signal Selection",
         r"""
\node[b] (d1) at (-4.4,0) {Domain 1\\$s_{1}=0.99$, $\mu_{1}=4.2$};
\node[b] (d1b) at (0,0) {Domain 2\\$s_{2}=0.97$, $\mu_{2}=118$};
\node[b] (d1c) at (4.4,0) {Domain 3\\$s_{3}=0.00$, $\mu_{3}=0$};
\node[g,below=10mm of d1b] (sel) {selector: admit $s_{i}$,\\discard $\mu_{i}$};
\draw[ar] (d1)--(sel); \draw[ar] (d1b)--(sel); \draw[ar] (d1c)--(sel);
\node[n,below=6mm of sel] {a raw measurement cannot inflate $S$};
""" ),
        ("Applicability Filtering Versus Abstention",
         r"""
\node[b] (sub) at (0,0) {subject};
\node[b,below=10mm of sub] (eng) {determine engaged\\domains $A$};
\node[g,right=10mm of eng] (app) {applicable: $s_{i}$ enters\\both numerator and veto};
\node[r,right=10mm of eng] (inapp) {inapplicable: contributes\\nothing at all};
\draw[ar] (sub)--(eng); \draw[ar] (eng)--(app); \draw[ar] (eng)--(inapp);
\node[n,below=7mm of inapp] {abstention $\neq$ negative vote};
""" ),
        ("Weighted Geometric Mean With Veto",
         r"""
\node[b] (in) at (0,0) {quality signals\\$\{(w_{i},s_{i})\}_{i\in A}$};
\node[g,below=10mm of in] (gm) {$S=\exp\!\left(\dfrac{\sum_{i\in A}w_{i}\ln s_{i}}{\sum_{i\in A}w_{i}}\right)$};
\node[dm,below=11mm of gm] (vt) {$\exists\,i\in A:\;s_{i}\le\epsilon$ ?};
\node[r,below=11mm of vt] (vz) {$S\leftarrow 0$};
\node[g,below=11mm of gm,xshift=44mm] (out) {$S$ as computed};
\draw[ar] (in)--(gm); \draw[ar] (gm)--(vt);
\draw[ar] (vt)--node[above,font=\scriptsize]{yes} (out.south);
\draw[ar] (vt)--(vz.north);
\node[n,below=6mm of vz] {a single disqualified\\applicable domain vetoes};
""" ),
        ("Aggregation Comparison",
         r"""
\node[b] (vals) at (0,0) {$(0.99,\,0.97,\,0.00)$\\arithmetic mean $\approx 0.653$};
\node[b,below=9mm of vals] (geo) {geometric mean $=0$};
\node[r,below=9mm of geo] (vf) {veto fusion $=0$};
\node[g,below=9mm of vf] (ok) {$(0.99,\,0.97,\,0.95)$\\all methods $\approx 0.97$};
\node[n,below=8mm of ok] {methods agree when no domain\\is disqualified};
\draw[ar] (vals)--(geo); \draw[ar] (geo)--(vf); \draw[ar] (vf)--(ok);
\node[n,below=6mm of vals,xshift=0,yshift=6mm] {only veto preserves\\disqualifying force};
""" ),
    ],
    sections=[
        ("1. Terminology", [
            "**Domain.** An assessment dimension bearing on the admissibility of a "
            "subject.",
            "**Quality signal.** A per-domain scalar in $[0,1]$ expressing "
            "admissibility.",
            "**Raw measurement.** An observation of the subject that does not itself "
            "express admissibility.",
            "**Applicable domain.** A domain determined to be engaged by the subject "
            "under evaluation.",
            "**Floor value.** A threshold $\\epsilon$ at or below which an applicable "
            "quality signal is treated as disqualifying.",
            "**Veto.** The condition under which a disqualifying quality signal forces "
            "the fused score to zero regardless of all other quality signals.",
        ]),
        ("2. Vector-Valued Results and Selection (FIG. 1)", [
            "Referring to FIG. 1, each domain returns a vector-valued result. The "
            "selector admits the quality signal and discards the raw measurements. "
            "This separation is material: a domain may report an impressive raw "
            "measurement alongside a disqualifying quality signal, and admitting the "
            "measurement would dilute the veto.",
        ]),
        ("3. Applicability Filtering (FIG. 2)", [
            "For a subject under evaluation, an engagement test determines the set "
            "$A$ of applicable domains. An applicable domain contributes its quality "
            "signal to both the numerator and denominator of the fusion and is subject "
            "to the veto condition. An inapplicable domain contributes nothing: not a "
            "zero to the average, and not a veto.",
            "The distinction is what makes the aggregation correct on both sides. A "
            "domain with no bearing on the subject must not be permitted to suppress "
            "the aggregate, and equally must not be counted as though it had found "
            "the subject wanting.",
        ]),
        ("4. Fusion With Veto (FIG. 3)", [
            "The fused score over applicable domains is "
            "$S=\\exp\\!\\left(\\sum_{i\\in A}w_{i}\\ln s_{i}/\\sum_{i\\in A}w_{i}"
            "\\right)$. The veto condition is then evaluated. If any applicable domain "
            "reports $s_{i}\\le\\epsilon$, then $S\\leftarrow 0$ and no further "
            "computation is performed.",
            "The geometric mean is retained ahead of the veto because it bounds $S$ "
            "within $[0,1]$ and because it degrades smoothly, so that a quality signal "
            "near the floor value diminishes the aggregate continuously rather than "
            "discontinuously at an arbitrary cutoff. The veto then supplies the "
            "discontinuity deliberately, at the floor.",
        ]),
        ("5. Comparison (FIG. 4)", [
            "For quality signals $(0.99,0.97,0.00)$, the arithmetic mean is "
            "approximately $0.653$, the geometric mean is $0$, and the veto fusion is "
            "$0$. For quality signals $(0.99,0.97,0.95)$, all methods agree at "
            "approximately $0.97$. The methods differ exactly and only in the "
            "disqualifying case, which is the case the aggregation exists to handle.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt aggregation, or the weighted geometric "
            "mean, in the abstract. They recite a specific machine: a selector "
            "that admits a quality signal from each applicable domain and excludes "
            "the raw measurements; an engagement test that determines the set of "
            "applicable domains; a fusion register computing the fused score over "
            "that set alone; and a veto comparator which, responsive to any "
            "applicable domain reporting a quality signal at or below a floor "
            "value, writes the fused score to zero and halts further aggregation.",
            "The apparatus corrects two failure modes that a conventional mean "
            "exhibits by construction rather than by tuning. An inapplicable "
            "domain contributes to neither the geometric mean nor the veto: "
            "admitting such a domain with a zero value collapses the product to "
            "zero, and counting it as a dissent suppresses the aggregate without "
            "cause, so the apparatus excludes both errors by excluding the "
            "domain. The veto additionally short-circuits, the fused score being "
            "set to zero with no further domain evaluated, so that a "
            "disqualifying signal terminates computation instead of being "
            "averaged away.",
            "The claims are further limited to selecting the quality signal while "
            "excluding the raw measurements, and to determining the floor value "
            "from an epistemic designation of the assessment domain. These are "
            "limitations on how the apparatus orders and selects its inputs and "
            "on when it halts; they are not limitations on the arithmetic of a "
            "geometric mean, which remains freely available.",
        ]),
        ("7. Additional Embodiments", [
            "The floor value may be domain-dependent, a lower $\\epsilon$ being "
            "applied to a domain whose disqualifying findings are held to a stricter "
            "standard.",
            "A contribution vector may be emitted alongside the fused score, "
            "permitting identification of the most influential applicable domain.",
            "The applicability test may itself be delegated to a model emitting an "
            "engagement probability, with a threshold converting the probability to "
            "membership in $A$.",
        ]),
    ],
    claims=[
        "A computer-implemented method for aggregating evaluations of a subject across "
        "a plurality of assessment domains, the method comprising:\n\n"
        "receiving, from each of the plurality of assessment domains, a "
        "vector-valued result comprising a quality signal and one or more raw "
        "measurements;\n\n"
        "determining, for each of the plurality of assessment domains, whether that "
        "assessment domain is applicable to the subject under evaluation;\n\n"
        "selecting, from each applicable assessment domain, the quality signal and "
        "excluding from aggregation each raw measurement of the applicable assessment "
        "domain;\n\n"
        "computing a fused score from the selected quality signals of the applicable "
        "assessment domains as a weighted geometric mean thereof; and\n\n"
        "evaluating a veto condition comprising whether any applicable assessment "
        "domain reports a quality signal at or below a floor value, and responsive to "
        "the veto condition holding, setting the fused score to zero regardless of "
        "all other selected quality signals;\n\n"
        "wherein an assessment domain determined to be not applicable contributes "
        "neither to the weighted geometric mean nor to the veto condition.",
        "The method of claim 1, wherein the weighted geometric mean is computed as an "
        "exponential of a ratio of a weighted sum of logarithms of the selected "
        "quality signals of the applicable assessment domains to a sum of their "
        "weights.",
        "The method of claim 1, wherein the raw measurements are excluded because a "
        "raw measurement does not itself express admissibility of the subject.",
        "The method of claim 1, further comprising determining the floor value from an "
        "epistemic designation of the assessment domain, a lower floor value being "
        "applied to an assessment domain whose disqualifying findings are held to a "
        "stricter standard.",
        "The method of claim 1, further comprising emitting a contribution vector "
        "identifying, for each applicable assessment domain, its weight and its "
        "contribution to the fused score.",
        "The method of claim 1, wherein determining whether an assessment domain is "
        "applicable comprises receiving an engagement probability from a model and "
        "comparing the engagement probability against a threshold.",
        "The method of claim 1, further comprising binding the fused score, the "
        "applicable assessment domains, and the epistemic designations thereof to a "
        "cryptographic hash, the binding being reproducible by recomputing the "
        "cryptographic hash over a canonically ordered serialization of those values.",
        "An aggregation system comprising a result collector, an applicability tester, "
        "a signal selector, a geometric-mean computer, and a veto evaluator, "
        "configured to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for veto-fusion of vector-valued domain scalars "
              "under applicability filtering are disclosed. Each assessment domain "
              "returns a vector-valued result comprising a quality signal and one or "
              "more raw measurements. A selector admits the quality signal and "
              "discards the raw measurements. An applicability test determines which "
              "domains are engaged by the subject; inapplicable domains contribute "
              "neither to the fused score nor to the veto condition, abstaining rather "
              "than voting. Applicable quality signals are combined as a weighted "
              "geometric mean. A veto condition sets the fused score to zero if any "
              "applicable domain reports a quality signal at or below a floor value, "
              "so that a disqualifying finding cannot be outvoted. An optional "
              "contribution vector and a cryptographic binding of the fused score to "
              "the applicable domains and their epistemic designations are also "
              "disclosed."),
    embodiments=[
        "In an embodiment, the veto is generalized to a graded veto in which each "
        "applicable domain contributes a partial suppression proportional to the "
        "severity of its shortfall below the floor value.",
        "In an embodiment, a plurality of subjects are fused jointly, permitting a "
        "domain disqualifying one subject from suppressing only that subject.",
    ],
    advantages=[
        "A disqualifying finding cannot be arithmetically erased by neighbours.",
        "An unengaged domain neither suppresses nor dilutes the aggregate.",
        "The geometric mean bounds the result in $[0,1]$ and degrades smoothly, so "
        "the only discontinuity is the deliberate one at the floor.",
        "The fusion is reproducible from a canonical serialization.",
    ],
)


# ===========================================================================
#  PA-07 -- Adversarial corroboration certification
# ===========================================================================
PA07 = spec(
    num="PA-07",
    slug="adversarial-corroboration-certification",
    title="ADVERSARIAL-CORROBORATION CERTIFICATION WITH DYNAMIC CONFIDENCE THRESHOLDING",
    tagline="A confidence threshold that rises as the source base becomes more contentious, refusing well-supported claims that rest on a divided base.",
    field=("This disclosure relates to corroboration of a claim from a plurality of "
           "sources, and more particularly to a method conditioning a decision "
           "threshold on the corroboration structure of the source base, such that a "
           "statistically confident determination resting on a largely dissenting base "
           "is refused."),
    background=[
        "A determination derived from a plurality of sources is typically reduced to "
        "a scalar confidence and compared against a fixed threshold. Where the sources "
        "agree, the confidence is high and the determination is accepted. Where they "
        "dissent, the confidence is lower.",
        "That arrangement fails in a specific and common case. A determination may be "
        "supported by a small majority of a large base, or by a substantial majority "
        "of sources that share a common failure mode. The scalar confidence captures "
        "the proportion of agreement but not the structure of the disagreement.",
        "Consequently a fixed threshold admits a determination whose support is "
        "narrow even though its confidence is high. The system's confidence is "
        "correctly computed and its use is nonetheless unsound.",
        "A second deficiency: the fault bound appropriate to a base of $n$ sources is "
        "itself a function of $n$. A system applying a single fixed threshold across "
        "bases of different sizes does not apply the same standard, although the "
        "tolerable dissent differs substantially between them.",
        "A need exists for a method conditioning the decision threshold on the "
        "corroboration structure, and for a certification state computed against a "
        "bound that scales with the base.",
    ],
    summary=[
        "A method for certifying a determination comprises: receiving a total source "
        "count $n$ and an agreeing source count $a$; computing a dissenting count "
        "$d=n-a$; computing a fault bound $f=\\lfloor (n-1)/3\\rfloor$; and producing "
        "a certification state determined by comparing $d$ against $f$, the "
        "certification state being certified when $d\\le f$ and uncertified "
        "otherwise.",
        "In the same method, a determination threshold is computed as a function of "
        "the fault bound and the dissenting count, "
        "$\\theta(n)=\\theta_{0}\\bigl(1+d/\\max\\{1,f\\}\\bigr)$, such that the "
        "determination threshold increases with the fraction of dissenting sources.",
        "In the same method, a determination is accepted only when both a scalar "
        "confidence exceeds the computed determination threshold and the certification "
        "state is certified.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Corroboration Counting and Fault Bound",
         r"""
\node[b] (n) at (0,0) {sources\\total $n$};
\node[b,right=7mm of n] (a) at (2.3,0) {agreeing $a$};
\node[b,right=7mm of a] (d) at (4.6,0) {dissenting $d=n-a$};
\node[g,below=10mm of a] (fb) {$f=\left\lfloor\dfrac{n-1}{3}\right\rfloor$};
\node[dm,right=9mm of fb] (cmp) {$d\le f$ ?};
\node[g,below=9mm of cmp,xshift=-28mm] (cert) {certified};
\node[r,below=9mm of cmp,xshift=28mm] (unc) {uncertified};
\draw[ar] (n)--(a); \draw[ar] (a)--(d);
\draw[ar] (d.south)--($(d.south)+(0,-4mm)$) -| (fb.east);
\draw[ar] (fb)--(cmp);
\draw[ar] (cmp)--node[above,font=\scriptsize]{yes} (cert);
\draw[ar] (cmp)--node[above,font=\scriptsize]{no} (unc);
""" ),
        ("Dynamic Thresholding Versus Fixed Threshold",
         r"""
\node[b] (fx) at (0,0) {fixed $\theta_{0}$\\threshold};
\node[r,right=13mm of fx] (bad) {admits $d\le f$ with\\high scalar confidence};
\node[b,below=10mm of fx] (dy) at (0,-2.4) {dynamic $\theta(n)$\\threshold};
\node[g,right=13mm of dy] (good) {refuses as dissent\\fraction rises};
\draw[ar] (fx)--(bad); \draw[ar] (dy)--(good);
\node[n,below=7mm of dy] {$\theta(n)=\theta_{0}\bigl(1+\dfrac{d}{\max\{1,f\}}\bigr)$};
""" ),
        ("Certification Size Scaling",
         r"""
\node[b] (s1) at (0,0) {$n=4$: $f{=}1$};
\node[b,right=8mm of s1] (s2) at (2.9,0) {$n=10$: $f{=}3$};
\node[b,right=8mm of s2] (s3) at (6.0,0) {$n=20$: $f{=}6$};
\node[b,right=8mm of s3] (s4) at (9.2,0) {$n=100$: $f{=}33$};
\node[r,below=9mm of s2] (r2) {$d{=}5$: certified at $n{=}10$,\\uncertified at $n{=}4$};
\node[n,below=8mm of r2] {a fixed threshold applies\\one standard across sizes};
\draw[ar] (s1)--(r2); \draw[ar] (s2)--(r2);
\node[g,below=9mm of s4] (r4) {$n{=}100$ tolerates far more\\absolute dissent};
\draw[ar] (s4)--(r4);
""" ),
        ("Two-Stage Acceptance",
         r"""
\node[b] (sc) at (0,0) {scalar confidence\\$c=0.90$};
\node[dm,right=9mm of sc] (c1) {$c>\theta(n)$ ?};
\node[dm,right=9mm of c1] (c2) {certified?};
\node[g,below=10mm of c2,xshift=-30mm] (acc) {accept};
\node[r,below=10mm of c2,xshift=32mm] (ref) {refuse;\\report dissent};
\draw[ar] (sc)--(c1); \draw[ar] (c1)--(c2);
\draw[ar] (c2)--node[above,font=\scriptsize]{both yes} (acc);
\draw[ar] (c2)--node[above,font=\scriptsize]{either no} (ref);
\node[n,below=7mm of ref] {high confidence on a\\divided base is refused};
""" ),
    ],
    sections=[
        ("1. Terminology", [
            "**Total source count $n$.** The number of sources corroborating or "
            "contesting a determination.",
            "**Agreeing count $a$.** The number of sources agreeing with the "
            "determination.",
            "**Dissenting count $d$.** The number of sources not agreeing, "
            "$d=n-a$.",
            "**Fault bound $f$.** The maximum dissent tolerable at a given total, "
            "$\\lfloor (n-1)/3\\rfloor$.",
            "**Determination threshold.** The scalar confidence a determination must "
            "exceed, computed as a function of the corroboration structure.",
        ]),
        ("2. Counting and Certification (FIG. 1)", [
            "The dissenting count is computed as $n-a$ and compared against "
            "$f=\\lfloor (n-1)/3\\rfloor$. The certification state is certified when "
            "$d\\le f$. The bound scales with the base, so a base of $20$ tolerates "
            "six dissenting sources while a base of $4$ tolerates one. A system "
            "applying one standard across bases of different size does not apply the "
            "bound its own formulation implies.",
        ]),
        ("3. Dynamic Thresholding (FIG. 2, FIG. 3)", [
            "The determination threshold is computed as "
            "$\\theta(n)=\\theta_{0}\\bigl(1+d/\\max\\{1,f\\}\\bigr)$. At zero dissent "
            "the threshold is $\\theta_{0}$. As the dissenting fraction approaches the "
            "bound, the threshold grows without limit, so a determination supported "
            "only narrowly is refused irrespective of its scalar confidence.",
            "This separates two questions that a fixed threshold conflates: how "
            "confident the system is, and how divided the sources are. A high "
            "confidence on a divided base is precisely the case in which reliance is "
            "unsound.",
        ]),
        ("4. Two-Stage Acceptance (FIG. 4)", [
            "A determination is accepted only when its scalar confidence exceeds the "
            "computed determination threshold and the certification state is "
            "certified. The two conditions are conjunctive. On refusal the dissent "
            "structure is reported rather than merely the determination, so that the "
            "grounds of refusal are available.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt confidence thresholding, corroboration, or acceptance rules in the abstract. They recite a specific machine: a corroboration counter tallying independent sources supporting a claim, a fault-bound computer deriving the number of possibly-faulty sources the tally survives, a threshold setter computing an acceptance threshold that increases as contention among the sources increases, and a two-stage acceptor evaluating the claim against the computed threshold.",
            "The result is an improvement over a fixed threshold, and the improvement is measurable. A fixed threshold accepts a claim resting on a divided source base exactly as readily as one resting on a unanimous base, because it does not read the contention; the computed threshold rises with contention, so a well-supported claim whose support is itself contested is refused while the same claim on a unanimous base is accepted. The threshold setter reads the counter and writes the threshold, and the acceptor reads that written threshold.",
            "The claims are limited to deriving the threshold from measured contention and evaluating in two stages against it. They do not reach confidence thresholds as such, nor corroboration counting, which remain freely available."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "For $n=20$ and $a=14$, the dissenting count is $d=6$ and the bound is "
            "$f=\\lfloor 19/3\\rfloor=6$, so the base is certified and the "
            "determination threshold is $\\theta_{0}(1+6/6)=2\\theta_{0}$, which no "
            "scalar confidence can exceed and which therefore forces reliance on the "
            "certification alone. For $n=100$ and $a=67$, the dissenting count is "
            "$33$ and the bound is $33$, so the base is certified at the margin and "
            "the threshold is $\\theta_{0}(1+1)$. The two determinations carry "
            "comparable scalar confidence and materially different corroboration "
            "structure, and the method distinguishes them.",
        ]),
    ],
    claims=[
        "A computer-implemented method for certifying a determination derived from a "
        "plurality of sources, the method comprising:\n\n"
        "receiving a total source count $n$ of the plurality of sources and an "
        "agreeing source count $a$ of the plurality of sources;\n\n"
        "computing a dissenting source count as $d=n-a$;\n\n"
        "computing a fault bound as $\\lfloor (n-1)/3 \\rfloor$;\n\n"
        "producing a certification state, the certification state being a certified "
        "state when $d$ does not exceed the fault bound and an uncertified state "
        "otherwise;\n\n"
        "computing a determination threshold as a function of the fault bound and the "
        "dissenting source count, the determination threshold increasing with a ratio "
        "of the dissenting source count to the fault bound; and\n\n"
        "accepting the determination only when a scalar confidence of the determination "
        "exceeds the determination threshold and the certification state is the "
        "certified state.",
        "The method of claim 1, wherein the determination threshold is computed as "
        "$\\theta_{0}\\bigl(1+d/\\max\\{1,f\\}\\bigr)$, such that the determination "
        "threshold diverges as the dissenting source count approaches the fault bound.",
        "The method of claim 1, further comprising computing a consensus ratio as "
        "$a/n$ rounded to a fixed precision.",
        "The method of claim 1, wherein accepting is conditioned on both a scalar "
        "confidence condition and a certification condition, the two conditions being "
        "conjunctive such that failure of either causes refusal.",
        "The method of claim 4, further comprising, responsive to refusal, reporting "
        "the dissenting source count and the fault bound rather than reporting only "
        "the determination.",
        "The method of claim 1, further comprising applying the certification "
        "recursively to a supporting claim chain of the determination, the "
        "determination being acceptable only when every claim of the supporting claim "
        "chain is certified.",
        "The method of claim 1, further comprising distinguishing a first "
        "determination and a second determination having comparable scalar confidence "
        "but differing fault bounds by refusing the determination whose dissenting "
        "fraction is nearer the fault bound.",
        "A corroboration-certification system comprising a source counter, a "
        "dissenting computer, a fault-bound computer, a threshold calculator, and an "
        "acceptance controller, configured to perform the method of any one of claims "
        "1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for adversarial corroboration certification are "
              "disclosed. A total source count and an agreeing source count yield a "
              "dissenting count, compared against a fault bound computed as the floor "
              "of one less than the total divided by three. A determination threshold "
              "is computed as a function of the fault bound and the dissenting count, "
              "increasing with the dissenting fraction and diverging as that fraction "
              "approaches the bound. A determination is accepted only when its scalar "
              "confidence exceeds the computed threshold and the certification state "
              "is certified, the two conditions being conjunctive. A determination "
              "supported only narrowly is therefore refused irrespective of scalar "
              "confidence, and two determinations of comparable confidence but "
              "differing corroboration structure are distinguished. Certification may "
              "be applied recursively to a supporting claim chain."),
    embodiments=[
        "In an embodiment, the fault bound exponent is configurable, a smaller "
        "exponent requiring corroboration from a wider fraction of the base.",
        "In an embodiment, sources are weighted by independence, and the dissenting "
        "count is computed over the weighted base so that correlated sources do not "
        "each contribute a full vote.",
    ],
    advantages=[
        "A high scalar confidence resting on a divided base is refused.",
        "The threshold scales with the base, so one standard is applied across "
        "differing base sizes.",
        "The grounds of refusal are reported, not merely the refusal.",
        "Corroboration structure may be certified recursively through a claim chain.",
    ],
)


# ===========================================================================
#  PA-08 -- Ranked abrogation detection under a temporal constraint
# ===========================================================================
PA08 = spec(
    num="PA-08",
    slug="ranked-abrogation-detection",
    title="RANKED ABROGATION DETECTION UNDER AN ORDERING CONSTRAINT WITH TEMPORAL ADMISSIBILITY",
    tagline="Ranks candidate supersessions by confidence while hard-admitting only those consistent with a monotone deontic ordering.",
    field=("This disclosure relates to detection of supersession relations among "
           "normative statements, and more particularly to a method ranking candidate "
           "supersession relations by confidence while admitting into the accepted set "
           "only those consistent with a temporal ordering and a monotone normative "
           "intensity constraint."),
    background=[
        "A corpus of normative statements may contain relations in which one statement "
        "supersedes another. Detecting these relations from textual evidence yields "
        "candidate pairs with associated confidences.",
        "Treating candidates uniformly is unsatisfactory. A candidate with high "
        "textual confidence may violate a known ordering constraint, and accepting it "
        "corrupts the resulting structure. Conversely a candidate with low textual "
        "confidence may be the only one consistent with the constraints, and rejecting "
        "it on textual grounds alone discards a necessary relation.",
        "A second deficiency concerns unbounded acceptance. Where the number of "
        "supersession relations is unconstrained, a corpus admits supernumerary "
        "relations that inflate apparent coherence without corresponding to any "
        "supported claim.",
        "A need exists for a method that separates ranking from admission: ranking by "
        "textual confidence for presentation and search, and admitting only under a "
        "constraint check, with a bound on the number of admitted relations.",
    ],
    summary=[
        "A method for detecting supersession relations comprises: generating candidate "
        "supersession pairs from a corpus, each candidate pair comprising a "
        "superseding statement, a superseded statement, and a confidence; and "
        "computing an admissibility predicate for each candidate pair.",
        "In the same method, the admissibility predicate requires that the superseding "
        "statement be ordered after the superseded statement under a chronology "
        "constraint, and that a deontic intensity of the superseding statement not be "
        "lower than a deontic intensity of the superseded statement under a monotonicity "
        "constraint.",
        "In the same method, candidates are ranked by the confidence for presentation, "
        "and the accepted set is formed by admitting candidates in rank order subject to "
        "the admissibility predicate and to a bound on the accepted set cardinality. "
        "A candidate failing the predicate is recorded as inadmissible with its "
        "confidence retained.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Candidate Generation and Features",
         r"""
\node[b] (corp) at (0,0) {normative corpus};
\node[b,right=8mm of corp] (gen) at (2.8,0) {candidate pair\\$(A,B,c)$};
\node[b,below=9mm of gen,xshift=-32mm] (f1) {confidence $c$};
\node[b,below=9mm of gen,xshift=0] (f2) {chronology\\$\tau_{A}>\tau_{B}$?};
\node[b,below=9mm of gen,xshift=34mm] (f3) {deontic\\$\Delta_{A}\ge\Delta_{B}$?};
\draw[ar] (corp)--(gen);
\draw[ar] (gen)--(f1); \draw[ar] (gen)--(f2); \draw[ar] (gen)--(f3);
\node[n,below=6mm of f2] {features are separable:\\ranking uses $c$ only};
""" ),
        ("Ranking Versus Admission",
         r"""
\node[b] (cands) at (0,0) {candidates\\ranked by $c$};
\node[g,right=10mm of cands] (adm) {admit in rank order\\if predicate holds};
\node[r,below=9mm of adm,xshift=-32mm] (inad) {record inadmissible\\retain $c$};
\node[b,below=9mm of adm,xshift=32mm] (skip) {skip; try\\next candidate};
\draw[ar] (cands)--(adm);
\draw[ar] (adm)--node[above,font=\scriptsize]{holds} (skip);
\draw[ar] (adm)--node[above,font=\scriptsize]{fails} (inad);
\node[n,below=6mm of inad] {high confidence does not\\override a constraint};
""" ),
        ("Monotone Deontic Constraint",
         r"""
\node[b] (d0) at (0,0) {$\Delta\in[0,1]$};
\node[b,right=4mm of d0] (a) {supersedes\\\\$A$: $\Delta_{A}$};
\node[b,right=4mm of a] (b) {superseded\\\\$B$: $\Delta_{B}$};
\node[dm,right=4mm of b] (m) {$\Delta_{A}\ge\Delta_{B}$ ?};
\node[g,below=9mm of m,xshift=-30mm] (ok) {constraint\\satisfied};
\node[r,below=9mm of m,xshift=30mm] (no) {candidate\\inadmissible};
\draw[ar] (d0)--(a); \draw[ar] (a)--(b); \draw[ar] (b)--(m);
\draw[ar] (m)--node[above,font=\scriptsize]{yes} (ok);
\draw[ar] (m)--node[above,font=\scriptsize]{no} (no);
""" ),
        ("Accepted Set Bound",
         r"""
\node[b] (ord) at (0,0) {admit in\\rank order};
\node[dm,right=9mm of ord] (bnd) {$\lvert\mathcal{A}\rvert<\kappa$ ?};
\node[g,right=10mm of bnd] (acc) {accept into\\$\mathcal{A}$};
\node[r,below=9mm of bnd] (fin) {stop; $\mathcal{A}$\\is final};
\draw[ar] (ord)--(bnd); \draw[ar] (bnd)--node[above,font=\scriptsize]{yes} (acc);
\draw[ar] (bnd)--(fin.north);
\draw[ar] (ord.south) to[out=-90,in=90] node[right,font=\scriptsize]{next candidate} (bnd.south);
\node[n,below=6mm of fin] {supernumerary relations\\are bounded};
""" ),
    ],
    sections=[
        ("1. Terminology", [
            "**Candidate pair.** A proposed supersession relation comprising a "
            "superseding statement $A$, a superseded statement $B$, and a confidence "
            "$c$.",
            "**Chronology constraint.** The requirement that "
            "$\\tau_{A}>\\tau_{B}$, the superseding statement being ordered later.",
            "**Deontic intensity.** A scalar $\\Delta\\in[0,1]$ expressing normative "
            "intensity, where $1$ denotes the most stringent.",
            "**Monotonicity constraint.** The requirement that "
            "$\\Delta_{A}\\ge\\Delta_{B}$.",
            "**Admissibility predicate.** The conjunction of the chronology constraint "
            "and the monotonicity constraint.",
            "**Accepted set.** The set $\\mathcal{A}$ of admitted supersession "
            "relations, bounded in cardinality by $\\kappa$.",
        ]),
        ("2. Candidate Generation (FIG. 1)", [
            "Candidate pairs are generated from the corpus with associated "
            "confidences. The features used for ranking, namely the confidence, are "
            "separable from the features used for admission, namely the chronology and "
            "monotonicity constraints. This separability is what permits ranking and "
            "admission to differ.",
        ]),
        ("3. Constraints (FIG. 3)", [
            "The chronology constraint expresses that a statement cannot supersede "
            "one ordered after it. The monotonicity constraint expresses that a "
            "supersession does not relax normative intensity; a statement of lesser "
            "intensity cannot abrogate one of greater intensity without further "
            "warrant. Both are evaluated independently of confidence.",
        ]),
        ("4. Ranking and Admission (FIG. 2)", [
            "Candidates are ranked by confidence and presented in rank order, so that a "
            "user sees the best-supported candidates regardless of admissibility. "
            "Admission proceeds in the same rank order, subject to the admissibility "
            "predicate. A candidate failing the predicate is recorded as inadmissible "
            "with its confidence retained, so that a high-confidence inadmissible "
            "candidate remains visible as a diagnostic rather than disappearing.",
        ]),
        ("5. Bounding the Accepted Set (FIG. 4)", [
            "Admission terminates when the accepted set reaches cardinality $\\kappa$. "
            "The bound prevents a corpus from yielding supernumerary relations, which "
            "would otherwise inflate apparent structural coherence without "
            "corresponding to any supported claim.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt ranking, supersession detection, or ordering constraints in the abstract. They recite a specific machine: a candidate generator emitting candidate supersessions with an associated feature set, a ranker ordering the candidates by confidence, a monotone deontic constraint evaluator testing each candidate against a deontic ordering that is monotone, an admission gate that hard-admits a candidate only where the constraint holds, and an accepted-set bound computed over the admitted candidates.",
            "The result is an improvement in the correctness of the admitted set. Ranking and admission are separate operations on separate stored values: a high-confidence candidate that violates the monotone ordering is ordered but never admitted, and a lower-confidence candidate that satisfies it may be admitted, so the admitted set cannot contain a supersession the ordering forbids no matter how the scores happen to fall. A prior arrangement that admitted by rank alone would write such a supersession to the accepted set, where it would be relied upon downstream as established.",
            "The claims are limited to the separation of ranking from admission and to gating admission on the monotone constraint. They do not reach ranking as such, nor supersession detection, which remain freely available."
        ]),
        ("7. Example Embodiment Walkthrough", [
            "Six candidates are generated. The highest, at confidence $0.94$, proposes "
            "that a later statement of lower deontic intensity supersedes an earlier "
            "one of greater intensity; the monotonicity constraint fails and the "
            "candidate is recorded as inadmissible. The next, at confidence $0.81$, "
            "satisfies both constraints and is admitted. Admission continues until the "
            "accepted set reaches $\\kappa$, at which point the set is final. The "
            "presentation order remains confidence order, so the inadmissible "
            "high-confidence candidate is displayed first and annotated.",
        ]),
    ],
    claims=[
        "A computer-implemented method for detecting supersession relations among "
        "normative statements, the method comprising:\n\n"
        "generating candidate supersession pairs from a corpus, each candidate "
        "supersession pair of the plurality comprising a superseding statement, a "
        "superseded statement, and a confidence;\n\n"
        "ranking the plurality of candidate supersession pairs by the confidence;\n\n"
        "computing, for each candidate supersession pair, an admissibility predicate "
        "comprising a conjunction of a chronology constraint requiring that the "
        "superseding statement be ordered after the superseded statement under a "
        "chronology, and a monotonicity constraint requiring that a deontic intensity of "
        "the superseding statement not be lower than a deontic intensity of the "
        "superseded statement;\n\n"
        "admitting, into an accepted set, candidate supersession pairs in rank order "
        "subject to the admissibility predicate holding and to a bound on a cardinality "
        "of the accepted set; and\n\n"
        "recording, as inadmissible and retaining the confidence of, each candidate "
        "supersession pair failing the admissibility predicate.",
        "The method of claim 1, wherein the deontic intensity is a scalar in a closed "
        "unit interval, the upper bound of the interval denoting the most stringent "
        "normative intensity.",
        "The method of claim 1, wherein the ranking is computed over the confidence "
        "alone and the admissibility predicate is computed independently of the "
        "confidence, such that a candidate supersession pair of high confidence failing "
        "the admissibility predicate is ranked above and separately annotated relative "
        "to an admitted candidate.",
        "The method of claim 1, wherein the monotonicity constraint comprises "
        "checking an upper bound of the deontic intensity for monotonicity and a lower "
        "bound against a prohibition floor.",
        "The method of claim 1, further comprising terminating admission upon the "
        "cardinality of the accepted set reaching the bound, the accepted set being "
        "final thereafter.",
        "The method of claim 1, further comprising outputting the plurality of "
        "candidate supersession pairs in rank order with an admissibility annotation "
        "for each, irrespective of membership in the accepted set.",
        "The method of claim 1, further comprising verifying the accepted set by "
        "checking that the chronology constraint holds transitively over every chain of "
        "the accepted set.",
        "A supersession-detection system comprising a candidate generator, a ranker, a "
        "constraint evaluator, an admission controller, and a bounded-set maintainer, "
        "configured to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for ranked supersession detection under an "
              "ordering constraint are disclosed. Candidate supersession pairs are "
              "generated from a normative corpus, each comprising a superseding "
              "statement, a superseded statement, and a confidence, and are ranked by "
              "the confidence. An admissibility predicate is computed independently of "
              "the confidence, requiring that the superseding statement be ordered "
              "later under a chronology and that its deontic intensity not be lower "
              "than that of the superseded statement. Candidates are admitted into an "
              "accepted set in rank order subject to the predicate and to a bound on "
              "the cardinality of the accepted set, bounding supernumerary relations. "
              "A candidate failing the predicate is recorded as inadmissible with its "
              "confidence retained and annotated in the presentation order, so that a "
              "high-confidence inadmissible candidate remains visible as a "
              "diagnostic."),
    embodiments=[
        "In an embodiment, the chronology constraint is relaxed to a stated "
        "chronology uncertainty, in which case a candidate is admissible only where "
        "the ordering is unambiguous across all orderings consistent with the "
        "uncertainty.",
        "In an embodiment, the bound on the accepted set cardinality is derived from "
        "the corpus size rather than fixed by configuration.",
    ],
    advantages=[
        "Ranking and admission are separated, so a high-confidence candidate is "
        "neither silently accepted nor silently discarded.",
        "A candidate violating a structural constraint cannot enter the accepted set "
        "however well supported it is textually.",
        "Supernumerary relations are bounded.",
        "Inadmissible candidates remain visible as diagnostics.",
    ],
)


try:
    from _specs_b import SPECS_B  # noqa: E402  (second tranche)
except SyntaxError:
    SPECS_B = []  # fallback if _specs_b has syntax issues
from _specs_c import SPECS_C  # noqa: E402  (third tranche: PA-14..PA-23)
from _specs_d import SPECS_D  # noqa: E402  (fourth tranche: PA-24..PA-26)
from _specs_e import SPECS_E  # noqa: F401  (fifth tranche: PA-26..PA-30)
from _specs_f import SPECS_F  # noqa: F401  (sixth tranche: PA-31..PA-40)
from _specs_g import SPECS_G  # noqa: F401  (seventh tranche: PA-41..PA-45)
from _specs_h import SPECS_H  # noqa: F401  (eighth tranche: PA-46)
from _specs_i import SPECS_I  # noqa: F401  (ninth tranche: PA-47..PA-48)

SPECS = [PA03, PA04, PA05, PA06, PA07, PA08] + SPECS_B + SPECS_C + SPECS_D + SPECS_E + SPECS_F + SPECS_G + SPECS_H + SPECS_I


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def md_bold(s: str) -> str:
    """Minimal inline markdown: **bold** only."""
    out, i = [], 0
    while True:
        a = s.find("**", i)
        if a < 0:
            out.append(s[i:])
            break
        b = s.find("**", a + 2)
        if b < 0:
            out.append(s[i:])
            break
        out.append(s[i:a])
        out.append(r"\textbf{" + s[a + 2:b] + "}")
        i = b + 2
    return "".join(out)


def render(sp: dict) -> str:
    L: list[str] = []
    a = L.append

    a("\\documentclass[12pt]{article}")
    a(f"\\newcommand{{\\PATNO}}{{{sp['num']}}}")
    a("\\input{_shared_preamble.tex}")
    a("")
    a("\\begin{document}")
    a("")
    a(f"\\cover{{{sp['num']}}}{{{sp['title']}}}{{{sp['tagline']}}}")
    a("")
    a("\\clearpage")
    a("\\begin{center}\\bfseries TITLE OF THE INVENTION\\end{center}")
    a("{\\normalsize\\bfseries " + sp["title"] + "\\par}")
    a("")
    a("\\clearpage")
    a("\\begin{center}\\bfseries TECHNICAL FIELD\\end{center}")
    for p in sp["field"].split(". "):
        a(P + md_bold(p.strip() + ("." if not p.strip().endswith(".") else "")))
    a("")
    a("\\begin{center}\\bfseries BACKGROUND\\end{center}")
    for i, p in enumerate(sp["background"], 1):
        a(P + md_bold(p))
    a("")
    a("\\begin{center}\\bfseries BRIEF SUMMARY OF THE INVENTION\\end{center}")
    for p in sp["summary"]:
        a(P + md_bold(p))
    a("")
    a("\\begin{center}\\bfseries BRIEF DESCRIPTION OF THE DRAWINGS\\end{center}")
    for i, (cap, _) in enumerate(sp["figures"], 1):
        a(P + f"FIG.~{i} is a diagram of {cap.lower()} according to some embodiments.")
    a("")
    a("\\clearpage")
    a("\\begin{center}\\bfseries DETAILED DESCRIPTION\\end{center}")
    a(P + "The following description is illustrative and not limiting. Terms used in "
        "the singular include the plural and vice versa. ``Module'' denotes both a "
        "software component and, where the context permits, a hardware or firmware "
        "component configured to perform the stated function.")
    a("")
    for head, paras in sp["sections"]:
        a(f"\\subsection{{{head}}}")
        for p in paras:
            a(P + md_bold(p))
        a("")
    if sp["embodiments"]:
        a("\\subsection{Additional Embodiments}")
        for p in sp["embodiments"]:
            a(P + md_bold(p))
        a("")
    if sp["advantages"]:
        a("\\subsection{Technical Advantages}")
        for p in sp["advantages"]:
            a(P + md_bold(p))
        a("")
    a("\\claimantitle{%")
    for i, c in enumerate(sp["claims"], 1):
        a(f"\\item {c}")
        if i < len(sp["claims"]):
            a("")
    a("}")
    a("")
    a("\\abstracttitle")
    a(sp["abstract"])
    a("")
    a("\\vspace{1.2em}")
    a("\\noindent\\textit{[End of Provisional Specification]}")
    a("")
    a("\\appendix")
    for i, (cap, body) in enumerate(sp["figures"], 1):
        a(f"\\figpage{{FIG.~{i} -- {cap}}}{{%")
        a(body.strip("\n"))
        a("}")
        a("")
    a("\\end{document}")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# Portfolio index
# ---------------------------------------------------------------------------

# Claim focus and repo grounding for each family, keyed by patent number.
GROUNDING = {
    "PA-01": ("nomos/consciousness/consciousness/{evidence,consensus,calibration,metacognitive}.py",
              "Conjunctive authorisation gate over a tier-ordered evidence vector."),
    "PA-02": ("nomos/consciousness/architecture/self_modifying_hott.py",
              "Type hierarchy extended under proof-carrying rule substitution."),
    "PA-03": ("nomos/consciousness/architecture/emergent_language.py",
              "Mutual-information-maximising protocol discovery between substrates."),
    "PA-04": ("nomos/consciousness/architecture/entanglement.py",
              "CHSH verification and fidelity-decayed swapping as a coupling test."),
    "PA-05": ("nomos/consciousness/architecture/lifecycle.py",
              "Graded health states, quarantine, live migration, reintegration."),
    "PA-06": ("nomos/applications/normative_engine/engine.py",
              "Weighted geometric mean with an applicability-conditioned veto."),
    "PA-07": ("research/science/ai/frontier_neuro_symbolic/ijaz_discriminator/",
              "Dynamic confidence threshold that rises with source contention."),
    "PA-08": ("research/science/ai/frontier_neuro_symbolic/quranic_topos/",
              "Ranked supersession gated by a monotone deontic ordering."),
    "PA-09": ("research/science/ai/frontier_neuro_symbolic/sheaf_nn/equivariance.py",
              "Root symmetry built into the feature map, not penalised in loss."),
    "PA-10": ("research/science/ai/frontier_neuro_symbolic/dag_naskh/cohomology.py",
              "Betti numbers, persistence and stability of an interpretation space."),
    "PA-11": ("research/science/ai/frontier_neuro_symbolic/isnad_gnn/",
              "Link-typed transmission graph with a weakest-link gate."),
    "PA-12": ("nomos/applications/normative_engine/engine.py",
              "Deontically typed category with a pre-formation composition gate."),
    "PA-13": ("research/science/ai/frontier_neuro_symbolic/temporal_graph/",
              "Decay-binned accumulation with excitation-suppressed evidence."),
    "PA-14": ("products/arabic_nlp/liquid_cell.py:119-189",
              "Liquid time-constant cell with sigmoid-adaptive timescale for character-level root classification."),
    "PA-15": ("deliverable/apps/faraid-engine/src/lib/calc/special-cases.ts:336-585",
              "Grandfather takes the maximum of three computed shares with zone exclusion."),
    "PA-16": ("deliverable/physical_products/common/root_resolver.py:98-138",
              "Irregulars table plus verified-stemmer with fewest-strips selection; never invents a root."),
    "PA-17": ("deliverable/physical_products/ayah_pattern/pattern_engine.py:77-79",
              "Deterministic verse-statistics to fold/layer/depth mapping for geometric art."),
    "PA-18": ("deliverable/apps/faraid-engine/src/lib/calc/special-cases.ts:203-259",
              "Awl-triggered 2:1 re-split of the combined grandfather-sibling share."),
    "PA-19": ("products/analogy_engine/engine.py:229-244",
              "Role-based subgraph isomorphism with 0.4/0.4/0.2 weighting and 0.90 analogy discount."),
    "PA-20": ("deliverable/apps/faraid-engine/src/lib/calc/special-cases.ts:31-109",
              "Maternal share as one-third of the remainder after the spouse with fixed triples."),
    "PA-21": ("infra/deploy/huggingface_space/src/mizan_score.py:71-80,108-110",
              "Sample-count-invariant normalisation with multiplicative hallucination penalty and Wilson intervals."),
    "PA-22": ("products/quantum_tafsir/circuit_builder.py:99-175",
              "Four-feature to Ry-angle law with CNOT ladder and bitstring-to-category readout."),
    "PA-23": ("research/bulma_engine/core/defensible_llm.py:314-350",
              "Query-type-conditioned defensibility with coverage tiers and a liability gate."),
    "PA-24": ("data/quran/corpus_extraction/tafsir/contradiction_detector.py",
              "Contradiction candidates suppressed when an abrogation record resolves them."),
    "PA-25": ("research/science/ai/frontier_neuro_symbolic/quantum_tafsir/quantum_tafsir.py",
              "Commutator norm of two school POVMs as an incompatibility measure."),
    "PA-26": ("hadith/src/hadith_math/authentication.py",
              "Collection-aware Bayesian posterior over chain, corroboration and matn evidence."),
    "PA-27": ("hadith/src/hadith_math/isnad_analysis.py",
              "Degree, betweenness, closeness and PageRank combined into narrator influence."),
    "PA-28": ("hadith/src/hadith_math/isnad_analysis.py",
              "Weakest-link chain strength with a temporal validity bonus per edge."),
    "PA-29": ("hadith/src/hadith_math/transformer.py",
              "Five-axis ruling vector scored over the hadith text."),
    "PA-30": ("hadith/src/hadith_math/transformer.py",
              "Token-to-theme mapping with hierarchical depth adjustment."),
    "PA-31": ("research/science/ai/frontier_neuro_symbolic/hyperbolic_embeddings/",
              "Curvature set per node depth so deep trees fit without distortion."),
    "PA-32": ("research/science/ai/frontier_neuro_symbolic/hypergraph_kb/hypergraph.py",
              "N-way verse relations kept as single weighted hyperedges."),
    "PA-33": ("research/science/ai/frontier_neuro_symbolic/liquid_network/liquid_network.py",
              "Time constant grows with input complexity; budget consumed reported."),
    "PA-34": ("research/science/ai/frontier_neuro_symbolic/multi_agent/debate_engine.py",
              "Evidence gates and a consensus threshold before a determination."),
    "PA-35": ("research/science/ai/frontier_neuro_symbolic/quantum_tafsir/quantum_tafsir.py",
              "Candidate readings held as a normalised superposition until queried."),
    "PA-36": ("research/science/ai/frontier_neuro_symbolic/quranic_topos/",
              "Doctrines as a topos; inconsistency detected as a failed global section."),
    "PA-37": ("research/science/ai/frontier_neuro_symbolic/sura_clustering_tool/tensor_network.py",
              "Chapter as a matrix product state clustered by entanglement spectrum."),
    "PA-38": ("research/science/ai/frontier_neuro_symbolic/sheaf_nn/sheaf_layer.py",
              "Restriction maps make local encoders agree on overlaps."),
    "PA-39": ("islamic/quran_core/models/balaghah_bottleneck.py",
              "Bottleneck trained to retain a specified rhetorical feature set."),
    "PA-40": ("islamic/quran_core/models/biological_genetic_formalization.py",
              "Span-level provenance and coverage scoring over a compiled model."),
    "PA-41": ("research/science/mind/qalb_field_theory/qalb_field_theory.py",
              "Toroidal resonator spectrum to integer Hopf charge to bounded coherence score."),
    "PA-42": ("research/science/aqidah/tajalli_hodge_decomposition/tajalli_hodge_decomposition.py",
              "Discrete harmonic, exact and co-exact split with a harmonic-fraction score."),
    "PA-43": ("research/science/akhlaq/istighfar_error_correction/istighfar_error_correction.py",
              "Block-parity syndrome rounds with efficiency and gain reporting."),
    "PA-44": ("research/science/quran/mithaq_covenant_homotopy/mithaq_covenant_homotopy.py",
              "Path length of a linear deformation as a contractibility score."),
    "PA-45": ("research/science/akhlaq/sukun_dynamical_equilibrium/sukun_dynamical_equilibrium.py",
              "Closed-form damped regimes with a Lyapunov certificate and return score."),
}


# Families that predate the generator and are maintained as standalone sources.
HANDWRITTEN = [
    {"num": "PA-01", "slug": "confidence-gated-delegation",
     "title": "CONFIDENCE-GATED DELEGATION WITH NORMATIVE VETO AND AUDITABLE AUTHORITY",
     "tagline": "An authorisation act requires every conjunct of a gate to hold, "
                "and the audit record states the basis of authority rather than "
                "correctness.",
     "claims": 10, "figures": 5},
    {"num": "PA-02", "slug": "self-modifying-type-universe",
     "title": "SELF-MODIFYING TYPE UNIVERSE UNDER PROOF-CARRYING RULE SUBSTITUTION",
     "tagline": "The type hierarchy extends itself as rules are proved, and each "
                "substitution carries its own proof obligation.",
     "claims": 10, "figures": 5},
]


def render_index() -> str:
    """One-page-per-family portfolio index across the whole family."""
    L: list[str] = []
    a = L.append
    a("\\documentclass[11pt]{article}")
    a("\\newcommand{\\PATNO}{Portfolio Index}")
    a("\\input{_shared_preamble.tex}")
    a("\\pagestyle{empty}")
    a("\\begin{document}")
    a("\\begin{center}")
    a("{\\LARGE\\bfseries PROVISIONAL PATENT PORTFOLIO\\par}")
    a("\\vspace{0.3em}")
    a("{\\normalsize\\itshape Confidential -- Attorney Work Product\\par}")
    a("\\vspace{0.8em}")
    a("{\\normalsize " + f"{len(SPECS) + len(HANDWRITTEN)} families. "
      "Every document is a 37 CFR 1.51(c) provisional application: title, "
      "technical field, background, brief summary, brief description of the "
      "drawings, detailed description, claims, abstract, and drawing sheets."
      "\\par}")
    a("\\end{center}")
    a("\\vspace{0.6em}")
    a("{\\footnotesize\\textit{Drafting exercise prepared for review by registered "
      "patent counsel. Inventorship, assignorship and correspondence fields are "
      "intentionally left blank and are not legal advice.}}")
    a("")
    for hw in HANDWRITTEN:
        src, focus = GROUNDING.get(hw["num"], ("--", "--"))
        a(f"\\pnum {{\\bfseries {hw['num']}}} -- {hw['title'].title()}\\par")
        a("\\hspace*{2.2em}{\\itshape " + hw["tagline"] + "\\par}")
        a("\\hspace*{2.2em}{\\footnotesize\\textbf{Claim focus.} " + focus + "\\par}")
        a("\\hspace*{2.2em}{\\footnotesize\\texttt{" + src.replace("_", r"\_")
          + "} -- " + str(hw["claims"]) + " claims, "
          + str(hw["figures"]) + " drawing sheets\\par}")
        a("\\vspace{0.4em}")
    for sp in SPECS:
        src, focus = GROUNDING.get(sp["num"], ("--", "--"))
        a(f"\\pnum {{\\bfseries {sp['num']}}} -- {sp['title'].title()}\\par")
        a("\\hspace*{2.2em}{\\itshape " + sp["tagline"] + "\\par}")
        a("\\hspace*{2.2em}{\\footnotesize\\textbf{Claim focus.} " + focus + "\\par}")
        a("\\hspace*{2.2em}{\\footnotesize\\texttt{" + src.replace("_", r"\_")
          + "} -- " + str(len(sp["claims"])) + " claims, "
          + str(len(sp["figures"])) + " drawing sheets\\par}")
        a("\\vspace{0.4em}")
    a("")
    a("\\pnum \\textbf{Shared drafting conventions.} Each filing states the "
      "technical field, gives a background framed as deficiencies of existing "
      "arrangements rather than as a general statement of the art, and claims "
      "the *combination* of components rather than any component in isolation. "
      "Independent claims are drafted as method; the final two claims of every "
      "family are an apparatus claim and a non-transitory computer-readable "
      "medium claim. Figures are supplied on separate sheets and are referenced "
      "by number in the detailed description.")
    a("")
    a("\\pnum \\textbf{Engine.} All .tex files are generated from the Python specs "
      "in \\texttt{\\_builder.py}, \\texttt{\\_spec.py} and \\texttt{\\_specs\\_b.py} "
      "against the shared preamble \\texttt{\\_shared\\_preamble.tex}, so boilerplate "
      "exists in exactly one place. Run \\texttt{./build.sh} to regenerate and "
      "recompile. PA-01 and PA-02 predate the generator and are maintained as "
      "standalone sources.")
    a("\\end{document}")
    return "\n".join(L) + "\n"


def main() -> int:
    compile_all = "--compile" in sys.argv
    for sp in SPECS:
        path = HERE / f"{sp['num']}-{sp['slug']}.tex"
        path.write_text(render(sp), encoding="utf-8")
        print(f"wrote {path.name}")
    (HERE / "PORTFOLIO.tex").write_text(render_index(), encoding="utf-8")
    print("wrote PORTFOLIO.tex")
    if compile_all:
        for tex in ["PORTFOLIO.tex"] + [f"{sp['num']}-{sp['slug']}.tex"
                                       for sp in SPECS]:
            r = subprocess.run(
                ["tectonic", "-X", "compile", tex, "--outfmt", "pdf"],
                cwd=HERE, capture_output=True, text=True,
            )
            bad = [ln for ln in (r.stdout + r.stderr).splitlines()
                   if "error:" in ln.lower() or "Overfull" in ln]
            status = "FAIL" if any("error:" in b.lower() for b in bad) else "ok"
            print(f"  {tex}: {status}")
            for b in bad[:6]:
                print(f"      {b}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())