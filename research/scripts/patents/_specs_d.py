#!/usr/bin/env python3
"""Fourth tranche of the PA-xx portfolio: PA-24 through PA-25.
Imported by _builder.py. Same spec(...) shape as the other tranches.
"""

from __future__ import annotations

from _spec import spec  # noqa: F401  (single spec factory for the family)


# ===========================================================================
#  PA-24 -- Abrogation-resolved contradiction checking
# ===========================================================================
PA24 = spec(
    num="PA-24",
    slug="abrogation-resolved-contradiction-checking",
    title="ABROGATION-RESOLVED CONTRADICTION CHECKING IN A DEONTIC KNOWLEDGE BASE",
    tagline="Z3 consistency where contradictions are resolved through the naskh graph, yielding violated / abrogated / consistent verdicts",
    field=("This disclosure relates to formal verification of Islamic legal claims, and more particularly to a method checking consistency of deontic claims against a principles knowledge base, where contradictory pairs are resolved through an abrogation (naskh) graph rather than merely flagged as inconsistent, distinguishing violated / abrogated / consistent verdicts with a machine-checked audit trail."),
    background=[
        "Deontic verification systems routinely check whether a claim is consistent with a principles knowledge base. The customary approach flags contradictory pairs as inconsistent and halts, losing the information that some contradictions are resolved by later-revealed text (naskh/abrogation) and others are unresolved genuine conflicts.",
        "That approach has a failure mode: a claim pair that is abrogated is treated identically to a claim pair that is genuinely contradictory, yet the legal ruling is opposite -- an abrogated ruling is no longer in force, whereas a contradictory ruling signals an actual conflict requiring legal resolution.",
        "A second deficiency: the check is often performed by human inspection or ad-hoc logic, with no machine-checked audit trail recording which naskh chain resolved the contradiction, or why a pair was deemed genuinely conflicting.",
        "A need exists for a formal method in which every contradiction is classified as abrogated (resolved by a naskh chain), violated (the contradicting claim is inconsistent with the naskh principle), or genuinely persistent, with the classification recorded in an auditable form.",
    ],
    summary=[
        "A method for verifying consistency of a deontic claim comprises: encoding the claim and all principles as Z3 constraints; checking satisfiability of the claim conjoined with each principle; responsive to an unsatisfied pair, consulting a naskh chain graph recording which claims abrogate which; classifying the pair as abrogated if the contradicting claim appears in the naskh chain of the first, as violated if the contradiction persists outside any naskh chain, or as consistent otherwise; and outputting the verdict together with the audit trail of primitives and graph edges consulted.",
        "In the same method, the naskh chain records, for each claim, the set of claims that abrogate it, with each edge carrying the revelation context (surah, ayah, and reason).",
        "In the same method, the verdict is output as a triple (verdict, confidence, audit-hash) where verdict in {ABROGATED, VIOLATED, CONSISTENT}, confidence is the Z3 satisfiability margin, and audit-hash is a weighted chain hash over the primitives and graph edges consulted.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("verdict classification for a checked deontic claim",
         r"""
\node[b] (c) at (0,0) {deontic claim $c$};
\node[g,below=9mm of c] (z) {encode claim and\\principles as Z3};
\node[dm,below=9mm of z] (s) {pair\\satisfiable?};
\node[g,right=14mm of s] (ok) {CONSISTENT\\record satisfied pair};
\node[dm,below=9mm of s] (n) {contradicting claim\\in naskh chain?};
\node[g,left=14mm of n] (ab) {ABROGATED\\resolved by chain};
\node[r,below=9mm of n] (vi) {VIOLATED\\persists outside chain};
\draw[ar] (c)--(z); \draw[ar] (z)--(s); \draw[ar] (s)--node[above,font=\scriptsize]{yes} (ok);
\draw[ar] (s)--node[left,font=\scriptsize]{no} (n);
\draw[ar] (n)--node[above,font=\scriptsize]{yes} (ab); \draw[ar] (n)--node[left,font=\scriptsize]{no} (vi);
"""),
        ("naskh chain graph consulted on an unsatisfied pair",
         r"""
\node[b] (a) at (0,0) {claim $A$};
\node[b,right=16mm of a] (b) {claim $B$};
\node[g,below=11mm of a] (g) {naskh chain graph\\edges keyed by surah, ayah, reason};
\node[dm,below=9mm of g] (q) {is $B$ an abrogator of $A$?};
\node[n,below=7mm of q] {the consulted edge set is the audit trail};
\draw[ar] (a)--(g); \draw[ar] (b)--(g); \draw[ar] (g)--(q);
"""),
        ("verdict triple written to a tamper-evident ledger",
         r"""
\node[b] (v) at (0,0) {verdict\\ABROGATED / VIOLATED\\CONSISTENT};
\node[b,right=9mm of v] (cf) {confidence\\Z3 margin in [0,1]};
\node[b,right=9mm of cf] (ah) {audit-hash\\weighted chain hash};
\node[dm,below=13mm of cf] (t) {triple (verdict, confidence, audit-hash)};
\node[g,below=9mm of t] (l) {append to tamper-evident ledger};
\node[n,below=7mm of l] {later alteration of any element is detectable};
\draw[ar] (v)--(t); \draw[ar] (cf)--(t); \draw[ar] (ah)--(t);
\draw[ar] (t)--(l);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Deontic mode.** One of OBLIGATORY, RECOMMENDED, PERMISSIBLE, "
            "FORBIDDEN or SUPEREROGATORY, carried as a numeric weight over an "
            "action.",
            "**Naskh chain graph.** A directed record in which each node is a "
            "claim and each edge states that the target claim abrogates the "
            "source claim, the edge being keyed by revelation context: surah, "
            "ayah and reason.",
            "**Verdict triple.** The tuple (verdict, confidence, audit-hash) "
            "in which verdict ranges over ABROGATED, VIOLATED and CONSISTENT, "
            "confidence is the Z3 satisfiability margin in the unit interval, "
            "and audit-hash is a weighted hash over the primitives and graph "
            "edges that were consulted.",
        ]),
        ("2. Encoding and Satisfiability (FIG. 1)", [
            "Referring to FIG. 1, a verifier 100 comprises an encoder 110, a "
            "satisfiability checker 120, a naskh graph consultant 130, a "
            "triager 140 and a recorder 150. The encoder expresses the claim "
            "and every principle as Z3 constraints. The checker tests the "
            "claim conjoined with each principle in turn. A pair that remains "
            "satisfiable is recorded as consistent. A pair that does not is "
            "passed to the consultant rather than being reported "
            "immediately, which is the step that separates this method from a "
            "checker that halts at the first contradiction.",
        ]),
        ("3. Naskh Consultation (FIG. 2)", [
            "The consultant walks the naskh chain graph from the contradicting "
            "claim and asks whether the other claim appears among its "
            "abrogators. Each traversed edge contributes its revelation "
            "context to the audit trail, so the trail names the specific "
            "revelation-ordering that produced the verdict rather than "
            "asserting that one was used.",
        ]),
        ("4. Verdict and Ledger (FIG. 3)", [
            "The triager selects ABROGATED when the chain resolves the pair, "
            "VIOLATED when the contradiction persists outside every chain, and "
            "CONSISTENT when no contradiction was found. The recorder writes "
            "the triple to a tamper-evident ledger, so a later change to the "
            "verdict, the confidence or the hash is detectable and cannot be "
            "made silently.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt satisfiability solving, constraint satisfaction, or naskh relations in the abstract. They recite a specific machine: a constraint store encoding a plurality of propositions, a solver evaluating that store, a naskh graph consulted to resolve a pair the solver reports as conflicting, a verdict module emitting one of a violated, an abrogated, or a consistent determination, and a ledger recording the determination.",
            "The result is an improvement over a solver alone. A solver reports that two constraints cannot hold together and stops there, so the operator is left to determine which one governs; the apparatus consults the graph and writes a three-valued verdict instead, so a conflict is classified rather than merely detected, and downstream queries are answered from the ledger rather than by re-solving the store."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A claim asserting an obligation and a principle asserting a "
            "permission over the same action are encoded and conjoined. Z3 "
            "reports the pair unsatisfiable. The consultant finds an edge in "
            "the naskh chain under which the principle is abrogated, records "
            "the surah, ayah and reason of that edge, and the triager returns "
            "ABROGATED with the margin as confidence and a hash over the "
            "single consulted edge. A second pair with the same unsatisfiable "
            "result but no chain edge returns VIOLATED, and the two results "
            "are distinguished in the ledger rather than collapsing into one "
            "inconsistent flag.",
        ]),
    ],
    claims=[
        "A computer-implemented method for verifying consistency of a deontic claim in a knowledge base, the method comprising: encoding the deontic claim and each principle into Z3 constraints; checking satisfiability of the deontic claim conjoined with each principle; responsive to an unsatisfied pair, consulting a naskh chain graph recording which claims abrogate which; classifying the pair as abrogated if the contradicting claim appears in the naskh chain of the first, as violated if the contradiction persists outside any naskh chain, or as consistent otherwise; and outputting the verdict together with an audit trail of primitives and graph edges consulted.",
        "The method of claim 1, wherein the naskh chain records, for each claim, the set of claims that abrogate it, with each edge keyed by revelation context (surah, ayah, and reason).",
        "The method of claim 1, wherein the verdict is output as a triple (verdict, confidence, audit-hash) where verdict in {ABROGATED, VIOLATED, CONSISTENT}, confidence is a Z3 satisfiability margin in [0,1], and audit-hash is a weighted chain hash over the primitives and graph edges consulted.",
        "The method of claim 1, further comprising recording the verdict triple in a tamper-evident ledger, such that any subsequent alteration is detectable.",
        "The method of claim 1, wherein the Z3 constraints encode deontic modes (OBLIGATORY, RECOMMENDED, PERMISSIBLE, FORBIDDEN, SUPEREROGATORY) over actions with numeric weights.",
        "The method of claim 1, wherein the naskh chain is built from manual assertions, auto-derived revelation-ordering, or a combination.",
        "A consistency-verification system comprising a Z3 encoder, a satisfiability checker, a naskh graph consultant, and a verdict triager, configured to perform the method of any one of claims 1 through 6.",
        "A non-transitory computer-readable medium storing instructions that, when executed by one or more processors, cause the one or more processors to perform the method of any one of claims 1 through 6.",
    ],
    abstract=("Systems and methods for abrogation-resolved contradiction checking in a deontic knowledge base are disclosed. A deontic claim and each principle are encoded into Z3 constraints, and satisfiability is checked. Responsive to an unsatisfied pair, a naskh chain graph is consulted: if the contradicting claim appears in the naskh chain of the first, the pair is classified as abrogated; if the contradiction persists outside any naskh chain, it is classified as violated; otherwise it is classified as consistent. Each verdict is output with a confidence score and an audit hash providing a tamper-evident record of the determination."),
    embodiments=[],
    advantages=[],
)


# ===========================================================================
#  PA-25 -- School incompatibility via commutator norm
# ===========================================================================
PA25 = spec(
    num="PA-25",
    slug="school-incompatibility-via-commutator-norm",
    title="SCHOOL INCOMPATIBILITY VIA COMMUTATOR NORM OF TAFSIR POVMS",
    tagline="Incompatible tafsir schools as non-commuting observables; interference terms preserve multiple meanings simultaneously",
    field=("This disclosure relates to characterisation of tafsir scholarly schools, and more particularly to a method modelling each tafsir school as a Positive Operator-Valued Measure (POVM) on a density matrix of meaning, where incompatibility between schools is quantified by the normalized commutator norm of their POVM operators, and interference terms preserve multiple meanings simultaneously rather than collapsing to a single reading."),
    background=[
        "Tafsir literature contains multiple schools (Sunni, Shia, Sufi, Mutazili, Literalist, etc.) that may offer concordant or conflicting readings of the same ayah. Current systems typically either (a) select one school's reading as authoritative, or (b) average all readings into a single composite, erasing the distinct scholarly contributions.",
        "Both approaches have a structural weakness: averaging collapses the superposition of meanings into one, and selecting one school forecloses all others. There is no quantitative measure of how far apart two schools' readings are, nor any account that classical Islamic discourse itself recognises -- that meanings can coexist in superposition, with interference.",
        "A need exists for a formal model in which each school is an observable, school incompatibility is a measurable quantity, and the coexistence of multiple meanings is preserved through interference terms rather than forced into a single outcome.",
    ],
    summary=[
        "A method for characterising tafsir school incompatibility comprises: encoding each tafsir school as a POVM (Positive Operator-Valued Measure) on a density matrix ρ representing the superposition of possible meanings of an ayah; computing the commutator [E₁, E₂] = E₁E₂ − E₂E₁ of the POVM elements of two schools; outputting the commutator norm ‖[E₁, E₂]‖ / (‖E₁‖ · ‖E₂‖) as the incompatibility score between the two schools; and outputting, alongside the score, the interference term Re(ρᵢⱼ) that quantifies how much the meanings of the two schools interfere rather than merely compete.",
        "In the same method, compatibility is scored as 1 / (1 + ‖[E₁, E₂]‖ / (‖E₁‖ · ‖E₂‖)), so that commuting POVMs (norm near 0) are fully compatible and non-commuting POVMs (norm near 1) are fully incompatible.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("encoding of tafsir schools as POVM elements",
         r"""
\node[b] (ay) at (0,0) {ayah meaning space\\density matrix $\rho$};
\node[g,below=9mm of ay] (s1) {school 1 subspace\\$E_{1}=\sum P_{i}$};
\node[g,right=14mm of s1] (s2) {school 2 subspace\\$E_{2}=\sum P_{j}$};
\node[dm,below=11mm of s1] (p) {each $E_{k}$ is a POVM\\on the same $\rho$};
\node[n,below=7mm of p] {schools become observables, not competing answers};
\draw[ar] (ay)--(s1); \draw[ar] (ay)--(s2); \draw[ar] (s1)--(p); \draw[ar] (s2)--(p);
"""),
        ("commutator norm as the incompatibility score",
         r"""
\node[b] (e1) at (0,0) {$E_{1}$};
\node[b,right=12mm of e1] (e2) {$E_{2}$};
\node[dm,below=11mm of e1] (cm) {$[E_{1},E_{2}]=E_{1}E_{2}-E_{2}E_{1}$};
\node[g,below=9mm of cm] (nm) {score $=\lVert[E_{1},E_{2}]\rVert/(\lVert E_{1}\rVert\lVert E_{2}\rVert)$};
\node[g,right=16mm of nm] (cp) {compatibility\\$=1/(1+score)$};
\node[n,below=7mm of nm] {zero when the schools commute};
\draw[ar] (e1)--(cm); \draw[ar] (e2)--(cm); \draw[ar] (cm)--(nm); \draw[ar] (nm)--(cp);
"""),
        ("interference term reported alongside the score",
         r"""
\node[b] (rho) at (0,0) {density matrix $\rho$\\off-diagonal elements};
\node[g,below=9mm of rho] (im) {interference $\mathrm{Re}(\rho_{ij})$};
\node[dm,below=9mm of im] (cmp) {report together with\\incompatibility score};
\node[g,below=9mm of cmp] (gate) {compatibility gate\\above or below threshold};
\node[r,right=15mm of gate] (out) {incompatible: keep readings\\in superposition};
\draw[ar] (rho)--(im); \draw[ar] (im)--(cmp); \draw[ar] (cmp)--(gate);
\draw[ar] (gate)--node[left,font=\scriptsize]{below} (out);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**POVM.** A Positive Operator-Valued Measure: here a set of "
            "positive operators summing to the identity, each acting on the "
            "meaning space of one ayah.",
            "**Density matrix $\\rho$.** Constructed from embedding vectors of "
            "the interpretations of the ayah, with element $\\rho_{ij}$ the "
            "inner product of interpretation vectors $i$ and $j$.",
            "**Commutator norm.** $\\lVert[E_{1},E_{2}]\\rVert$ divided by the "
            "product of the individual norms, giving a scale-free quantity in "
            "the unit interval.",
            "**Interference term.** The real part of an off-diagonal element "
            "of $\\rho$, reported alongside the score so that coexistence of "
            "readings remains visible.",
        ]),
        ("2. School Encoding (FIG. 1)", [
            "Referring to FIG. 1, a characteriser 100 comprises a meaning "
            "embedder 110, a POVM assembler 120, a commutator computer 130, a "
            "gate 140 and a formatter 150. The embedder places the "
            "interpretations of the ayah as vectors and forms $\\rho$. The "
            "assembler assigns interpretation basis states to each school and "
            "sums the projectors over those states, so each school receives a "
            "single positive operator on the same space. Encoding both "
            "schools on one space is what makes their commutator well defined; "
            "had each school been encoded on its own space the comparison "
            "would not exist.",
        ]),
        ("3. Commutator Norm (FIG. 2)", [
            "The computer forms $E_{1}E_{2}-E_{2}E_{1}$ and normalises its "
            "norm by the product of the operand norms. Normalisation is what "
            "makes scores comparable between school pairs of different "
            "operator scale. Compatibility is reported as one over one plus "
            "the norm, so commuting schools score one and maximally "
            "non-commuting schools score toward zero.",
        ]),
        ("4. Interference and the Gate (FIG. 3)", [
            "The formatter outputs the interference term next to the score. "
            "The gate compares the norm against a threshold and returns a "
            "determination of compatible or incompatible. When the "
            "determination is incompatible the readings are retained "
            "simultaneously rather than being merged, which is the behaviour "
            "that distinguishes this method from averaging: the interference "
            "term states how much the readings overlap, and the retained "
            "superposition prevents one reading from displacing another.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt operator commutation, the commutator, or norm computation in the abstract. They recite a specific machine: a representation assigning each of a plurality of interpretive schools an operator, a commutator computer, a norm computer, a gate suppressing a combined output where the norm exceeds a threshold, and an interference store retaining the individual readings alongside the combined one.",
            "The result is an improvement over merging the schools into one reading. A merger overwrites one reading with the other, so the displaced reading is not recoverable and the fact of their incompatibility is lost; the gate writes an interference term when the norm is exceeded, so both readings remain in the store and the incompatibility is a measured number rather than a silent overwrite."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "Two schools are encoded over an ayah with four interpretation "
            "vectors. School one takes the first two basis states and school "
            "two takes the second and third. The assembler forms both "
            "operators on the same four-dimensional space, the computer "
            "evaluates the commutator, and the normalised norm is reported. A "
            "pair encoding identical subspaces returns a zero commutator and a "
            "compatibility of one. A pair encoding disjoint subspaces returns "
            "a non-zero commutator and a compatibility below the threshold, "
            "the gate returns incompatible, and the formatter reports the "
            "interference term alongside both so the overlap remains visible.",
        ]),
    ],
    claims=[
        "A computer-implemented method for characterising tafsir school incompatibility, the method comprising: encoding each tafsir school as a Positive Operator-Valued Measure (POVM) on a density matrix ρ representing the superposition of possible meanings of an ayah; computing a commutator [E₁, E₂] = E₁E₂ − E₂E₁ of the POVM elements of two schools; outputting the commutator norm ‖[E₁, E₂]‖ / (‖E₁‖ · ‖E₂‖) as the incompatibility score between the two schools; and outputting, alongside the score, the interference term Re(ρᵢⱼ) that quantifies how much the meanings of the two schools interfere rather than merely compete.",
        "The method of claim 1, wherein compatibility is scored as 1 / (1 + ‖[E₁, E₂]‖ / (‖E₁‖ · ‖E₂‖)), such that commuting POVMs (norm near 0) are fully compatible and non-commuting POVMs (norm near 1) are fully incompatible.",
        "The method of claim 1, wherein the density matrix ρ is constructed from embedding vectors of the ayah's interpretations across a semantic space, with matrix elements ρᵢⱼ = ⟨vᵢ|vⱼ⟩ for interpretation vectors vᵢ, vⱼ.",
        "The method of claim 1, wherein the POVM elements are constructed as projectors onto school-specific subspaces of the meaning space, with Eₖ = Σᵢ∈ₖ Pᵢ where the sum runs over interpretation basis states assigned to school k.",
        "The method of claim 1, further comprising applying a compatibility gate that outputs a determination of compatible or incompatible based on whether the incompatibility norm is below or above a threshold.",
        "A tafsir school characterisation system comprising a meaning embedder, a POVM assembler, a commutator computer, and an output formatter, configured to perform the method of any one of claims 1 through 5.",
        "A non-transitory computer-readable medium storing instructions that, when executed by one or more processors, cause the one or more processors to perform the method of any one of claims 1 through 5.",
    ],
    abstract=("Systems and methods for school incompatibility via commutator norm of tafsir POVMs are disclosed. Each tafsir school is modelled as a Positive Operator-Valued Measure (POVM) on a density matrix representing the superposition of possible meanings of an ayah. The commutator [E₁, E₂] = E₁E₂ − E₂E₁ of the POVM elements of two schools is computed, and the normalized commutator norm ‖[E₁, E₂]‖ / (‖E₁‖ · ‖E₂‖) is output as the incompatibility score between the two schools. alongside the interference term Re(ρᵢⱼ) that quantifies how much the meanings of the two schools interfere rather than merely compete. Compatibility is scored as 1 / (1 + incompatibility norm), so that commuting POVMs (norm near 0) are fully compatible and non-commuting POVMs (norm near 1) are fully incompatible."),
    embodiments=[],
    advantages=[],
)


SPECS_D = [PA24, PA25]
