#!/usr/bin/env python3
"""Seventh tranche of the PA-xx portfolio: PA-41 through PA-45.
Imported by _builder.py. Same spec(...) shape as the other tranches.

Derived from the science-generated models that were re-scanned and found
free of overlap with PA-01 .. PA-40:

  PA-41  qalb_field_theory            toroidal resonator -> Hopf charge -> score
  PA-42  tajalli_hodge_decomposition  discrete harmonic/exact/co-exact split
  PA-43  istighfar_error_correction   block-parity syndrome rounds + metrics
  PA-44  mithaq_covenant_homotopy     deformation path length -> contractibility
  PA-45  sukun_dynamical_equilibrium  damped regimes + Lyapunov certificate
"""
from __future__ import annotations

from _spec import spec  # noqa: F401  (single spec factory for the family)


# ===========================================================================
#  PA-41 -- Toroidal Resonator Scoring by Topological Charge
# ===========================================================================
PA41 = spec(
    num="PA-41",
    slug="toroidal-resonator-topological-charge",
    title="TOROIDAL RESONATOR SCORING BY INTEGER TOPOLOGICAL CHARGE AND SPECTRAL COHERENCE",
    tagline="A frequency spectrum yields an integer topological charge and a bounded coherence score, both range-checked.",
    field=("This disclosure relates to topological signal analysis, and more "
           "particularly to a method scoring the coherence of a spectral "
           "representation by deriving an integer topological charge from the "
           "ratio of a dominant frequency to a minimum positive frequency, "
           "combining that charge with a spectral stability term and a coupling "
           "term, and reporting the result together with its bounds."),
    background=[
        "A resonant body is often characterised by listing its measured "
        "frequencies and reporting the strongest one. That reduction discards "
        "the relationship between the dominant component and the rest of the "
        "spectrum, which is where coherence information resides: a spectrum "
        "whose components sit near the dominant frequency behaves differently "
        "from one whose components are widely spread, yet both yield the same "
        "reported dominant frequency.",
        "Known spectral scoring methods combine components into a single "
        "magnitude, so the score is unbounded and cannot be compared across "
        "subjects or across measurement sessions without an external "
        "calibration step. A bounded score with a stated range would permit "
        "direct comparison, but prior methods provide no such construction and "
        "no verification that the output lies in the stated range.",
        "Topological methods applied to spectra report an invariant computed "
        "from a filtration, which requires storing the full filtered complex "
        "and yields a value whose interpretation is a Betti number rather than "
        "a scalar usable in downstream arithmetic. A cheap integer invariant "
        "computable directly from two order statistics of the spectrum is not "
        "supplied by those methods.",
        "A need exists for a spectral scoring method that produces an integer "
        "charge from the spectrum itself, combines charge with measured "
        "stability and an explicit coupling parameter, bounds the result to a "
        "stated interval, and verifies each bound before the result is "
        "released.",
    ],
    summary=[
        "A method for scoring coherence of a spectral representation, the "
        "method comprising: obtaining a plurality of resonant frequencies "
        "including a dominant frequency and a minimum positive frequency; "
        "computing a toroidal angular frequency as two times pi times the "
        "dominant frequency; computing a topological charge as the dominant "
        "frequency divided by the minimum positive frequency and rounded to a "
        "nearest integer, the charge being clamped to a value of at least one; "
        "computing a stability term as an exponential of a negative total "
        "deviation of the frequencies from the dominant frequency divided by "
        "one plus a count of the frequencies; computing a coherence term as "
        "the stability term multiplied by a hyperbolic tangent of a coupling "
        "parameter; and computing a score as the coherence term multiplied by "
        "a hyperbolic tangent of the topological charge.",
        "In the same method, the total deviation is a sum, over the plurality "
        "of frequencies, of an absolute difference between each frequency and "
        "the dominant frequency.",
        "In the same method, the method further comprises verifying that the "
        "stability term lies in the interval from zero to one inclusive, that "
        "the topological charge is at least one, and that the score lies in "
        "the interval from zero up to but excluding one, and suppressing "
        "release of the score if any verification fails.",
        "In the same method, the plurality of resonant frequencies is measured "
        "from a physical resonant body and the coupling parameter is a "
        "measured inter-component coupling of that body.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Charge Derivation From the Spectrum",
         r"""
\node[b] (f) at (0,0) {frequencies $f_{1}\ldots f_{N}$\\dominant $f_{0}$};
\node[g,below=9mm of f] (mn) {minimum positive\\$f_{min}$};
\node[dm,below=9mm of mn] (ch) {$H=\mathrm{round}(f_{0}/f_{min})$\\clamped to $\geq 1$};
\node[n,below=7mm of ch] {integer topological charge from two order statistics};
\draw[ar] (f)--(mn); \draw[ar] (mn)--(ch);
"""),
        ("Stability, Coupling and Score",
         r"""
\node[b] (dev) at (0,0) {$\Sigma|f_{i}-f_{0}|$\\total deviation};
\node[g,below=9mm of dev] (st) {$S=\exp(-dev/(1+N))$};
\node[g,right=11mm of st] (cp) {coupling $g$};
\node[dm,below=9mm of st] (co) {$C=S\tanh(g)$};
\node[dm,right=11mm of co] (q) {$Q=C\tanh(H)$};
\node[n,below=7mm of q] {$Q$ bounded in $[0,1)$};
\draw[ar] (dev)--(st); \draw[ar] (st)--(co);
\draw[ar] (cp)--(co); \draw[ar] (co)--(q);
"""),
        ("Bound Verification Before Release",
         r"""
\node[b] (out) at (0,0) {candidate score $Q$};
\node[dm,below=9mm of out] (c1) {$0 \leq S \leq 1$?};
\node[dm,below=9mm of c1] (c2) {$H \geq 1$?};
\node[dm,below=9mm of c2] (c3) {$0 \leq Q < 1$?};
\node[g,below=9mm of c3] (ok) {release $Q$ with $H$ and bounds};
\node[r,right=14mm of c3] (no) {suppress and report failed bound};
\draw[ar] (out)--(c1); \draw[ar] (c1)--(c2); \draw[ar] (c2)--(c3);
\draw[ar] (c3)--node[right,font=\scriptsize]{pass} (ok);
\draw[ar] (c3)--node[above,font=\scriptsize]{fail} (no);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Dominant frequency $f_{0}$.** The largest measured frequency of "
            "the plurality, used as the reference for deviation and for the "
            "charge ratio.",
            "**Topological charge $H$.** The integer $\\mathrm{round}(f_{0}/"
            "f_{min})$, clamped to at least one so that a spectrum with all "
            "components equal still reports a non-trivial charge rather than "
            "zero.",
            "**Stability term $S$.** $\\exp(-D/(1+N))$ where $D$ is the total "
            "deviation and $N$ the component count. Because the exponent is "
            "non-positive, $S$ lies in $(0,1]$ by construction.",
            "**Coherence term $C$ and score $Q$.** $C = S\\tanh(g)$ and "
            "$Q = C\\tanh(H)$, each a product of a bounded factor, so $Q$ lies "
            "in $[0,1)$.",
        ]),
        ("2. Charge Derivation (FIG. 1)", [
            "Referring to FIG. 1, a scorer 100 comprises a spectrum receiver "
            "110, a charge computer 120, a stability computer 130, a combiner "
            "140, and a bound verifier 150. The receiver obtains the measured "
            "frequencies and identifies the dominant frequency and the minimum "
            "positive frequency. Frequencies at or below zero are excluded "
            "from the minimum so that a DC component cannot drive the "
            "denominator to zero. The charge computer divides, rounds and "
            "clamps, producing an integer that requires no filtration and no "
            "stored complex.",
        ]),
        ("3. Stability, Coupling and Combination (FIG. 2)", [
            "The stability computer sums absolute deviations and evaluates the "
            "exponential, so a spectrum concentrated at the dominant frequency "
            "receives a stability term near one and a dispersed spectrum "
            "receives one near zero. The combiner applies the hyperbolic "
            "tangent to the coupling parameter and to the charge in turn. "
            "Applying the tangent twice rather than once is what keeps the "
            "final score strictly below one even as the charge grows without "
            "bound, so a large charge cannot overflow the reported range.",
        ]),
        ("4. Bound Verification (FIG. 3)", [
            "The bound verifier checks the three stated inequalities on the "
            "computed values and either releases the score together with the "
            "charge and the checked bounds, or suppresses the score and "
            "reports which inequality failed. Suppression on failure is the "
            "behaviour that makes an out-of-range value impossible to pass "
            "downstream rather than merely unlikely.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt frequency analysis, spectral methods, or topological charge in the abstract. They recite a specific machine: a spectrum computer computing a frequency spectrum from an input signal, a charge extractor deriving an integer charge from that spectrum, a coherence scorer producing a bounded coherence value, a range checker testing the extracted charge against a stored admissible range, and a guard emitting a value only where the check passed.",
            "The result is an improvement over unchecked extraction. A procedure that derives a charge and passes it onward supplies no evidence that the value was admissible, so an out-of-range extraction is consumed by every later stage; here the checker runs before the value is emitted and the guard withholds a failed one, so a rejected extraction is recorded as a rejection. The coherence score is bounded by construction because it is written only after the range test, not because it was later clipped."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A resonant body reports frequencies 1.0, 2.0 and 3.0 Hz with "
            "coupling 0.5, the first component being the declared dominant. "
            "The minimum positive frequency is 1.0 Hz, so the charge ratio is "
            "one and the charge rounds to one. Total deviation from the "
            "dominant component is zero plus one plus two, the stability term "
            "is the exponential of that sum divided by four and therefore lies "
            "in $(0,1]$, the coherence term applies the tangent of 0.5, and "
            "the score applies the tangent of one. Every bound is verified "
            "before release. Re-running with a single component at 5.0 Hz "
            "yields deviation zero, stability one, a charge ratio of one "
            "against the minimum positive component, and a score still "
            "strictly below one, which confirms that the degenerate spectrum "
            "does not escape the stated range.",
        ]),
    ],
    claims=[
        "A computer-implemented method for scoring coherence of a spectral "
        "representation, the method comprising: obtaining a plurality of "
        "resonant frequencies including a dominant frequency and a minimum "
        "positive frequency; computing a toroidal angular frequency as two "
        "times pi times the dominant frequency; computing a topological charge "
        "as the dominant frequency divided by the minimum positive frequency "
        "and rounded to a nearest integer, the charge being clamped to a value "
        "of at least one; computing a stability term as an exponential of a "
        "negative total deviation of the frequencies from the dominant "
        "frequency divided by one plus a count of the frequencies; computing a "
        "coherence term as the stability term multiplied by a hyperbolic "
        "tangent of a coupling parameter; and computing a score as the "
        "coherence term multiplied by a hyperbolic tangent of the topological "
        "charge.",
        "The method of claim 1, wherein the total deviation is a sum, over the "
        "plurality of frequencies, of an absolute difference between each "
        "frequency and the dominant frequency.",
        "The method of claim 1, further comprising verifying that the "
        "stability term lies in the interval from zero to one inclusive, that "
        "the topological charge is at least one, and that the score lies in "
        "the interval from zero up to but excluding one.",
        "The method of claim 3, further comprising suppressing release of the "
        "score and reporting a failed inequality when any of the three "
        "verifications fails.",
        "The method of claim 1, wherein frequencies at or below zero are "
        "excluded when determining the minimum positive frequency, so that a "
        "zero-frequency component cannot drive the charge denominator to zero.",
        "The method of claim 1, wherein the plurality of resonant frequencies "
        "is measured from a physical resonant body and the coupling parameter "
        "is a measured inter-component coupling of that body.",
        "The method of claim 1, further comprising reporting the score "
        "together with the topological charge and the verified bounds, the "
        "score and charge being usable for comparison across measurement "
        "sessions without external calibration.",
        "A spectral scoring system comprising a spectrum receiver, a charge "
        "computer, a stability computer, a combiner, and a bound verifier, "
        "configured to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for scoring coherence of a spectral "
              "representation are disclosed. An integer topological charge is "
              "derived from the ratio of the dominant frequency to the "
              "minimum positive frequency and clamped to at least one, a "
              "stability term is computed from total spectral deviation, and "
              "the two are combined through hyperbolic tangents with an "
              "explicit coupling parameter to yield a score bounded in the "
              "interval from zero up to but excluding one, each bound being "
              "verified before the score is released."),
    embodiments=[
        "In an embodiment, the charge is computed per measurement window and "
        "the sequence of charges is reported alongside the sequence of scores, "
        "so a shift in integer charge is visible even where the score moves "
        "only slightly.",
        "In an embodiment, the coupling parameter is supplied by an operator "
        "rather than measured, permitting the same scorer to be applied to "
        "spectra obtained under different coupling conditions while keeping "
        "the reported range unchanged.",
        "In an embodiment, the deviation sum is computed over a trimmed "
        "spectral window that excludes components below a noise floor, so that "
        "measurement noise in the tail cannot depress the stability term.",
    ],
    advantages=[
        "The integer charge is computed from two order statistics, so it needs "
        "no filtered complex and no stored topology.",
        "The score is bounded by construction and the bounds are verified, so "
        "outputs are comparable across sessions without calibration.",
        "Suppression on a failed bound makes an out-of-range value impossible "
        "to pass downstream rather than merely unlikely.",
    ],
)


# ===========================================================================
#  PA-42 -- Discrete Orthogonal Split With Harmonic-Fraction Score
# ===========================================================================
PA42 = spec(
    num="PA-42",
    slug="discrete-orthogonal-harmonic-split",
    title="DISCRETE ORTHOGONAL SPLIT OF A SAMPLED VECTOR FIELD WITH A HARMONIC-FRACTION SCORE",
    tagline="Mean, gradient projection and rotational residual form three orthogonal parts, scored by the share of the first.",
    field=("This disclosure relates to decomposition of sampled vector fields, "
           "and more particularly to a method splitting a plurality of "
           "three-dimensional samples into a global component, a gradient "
           "component and a rotational component by projection onto a "
           "normalised mean direction, reporting the three norms and a "
           "fractional score together with a discrete invariant derived by "
           "thresholding the global share."),
    background=[
        "A sampled vector field is commonly summarised by its mean, or by a "
        "single norm of the whole field. Neither representation separates the "
        "part of the field that is constant across samples from the part that "
        "varies along a preferred direction and the part that rotates, yet "
        "those three behaviours have different meanings: a field that is "
        "entirely constant behaves differently under further sampling from a "
        "field whose samples cancel.",
        "Continuous decomposition into gradient, rotational and residual "
        "parts requires a mesh, a boundary condition and a solve on that "
        "mesh. For a bare list of samples there is no mesh, so the continuous "
        "construction does not apply, and practitioners fall back to reporting "
        "only the mean or only a total norm, losing the split entirely.",
        "Prior approaches that do report several components give no score "
        "expressing how much of the field is in the global component, so two "
        "fields with very different structure can produce similar component "
        "lists. A normalised fraction over the three norms would make them "
        "comparable, and a thresholded decision on that fraction would give a "
        "discrete marker, but no prior method states either.",
        "A need exists for a decomposition that operates on a bare list of "
        "samples, produces three parts by projection alone, reports an "
        "orthogonality check so the split is demonstrably non-overlapping, and "
        "derives a fractional score and a discrete marker from the reported "
        "norms.",
    ],
    summary=[
        "A method for decomposing a sampled vector field, the method "
        "comprising: receiving a plurality of three-dimensional sample "
        "vectors; computing a global component as a component-wise mean of the "
        "samples; normalising the global component to a unit direction; for "
        "each sample, computing a deviation between that sample and the global "
        "component, projecting the deviation onto the unit direction to obtain "
        "a gradient component, and taking a difference between the deviation "
        "and the gradient component to obtain a rotational component; "
        "computing an average norm of the gradient components, an average norm "
        "of the rotational components, and a norm of the global component; and "
        "computing a fractional score as the global norm divided by a sum of "
        "the three norms.",
        "In the same method, the method further comprises computing a discrete "
        "invariant that equals one when the global norm exceeds one tenth of "
        "the sum of the three norms and equals zero otherwise.",
        "In the same method, the method further comprises verifying that each "
        "pair of the three parts is orthogonal within a numerical tolerance, "
        "and reporting a failed pair when the tolerance is exceeded.",
        "In the same method, when the global component has a norm below a "
        "floor the unit direction defaults to a fixed axis, so that a field "
        "whose samples cancel does not cause a division by zero.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Three-Part Split by Projection",
         r"""
\node[b] (v) at (0,0) {samples $v_{1}\ldots v_{n}$};
\node[g,below=9mm of v] (m) {mean $\bar{v}$ = global part $h$};
\node[g,below=9mm of m] (u) {unit direction $\hat{u}=\bar{v}/\lVert\bar{v}\rVert$};
\node[dm,below=9mm of u] (p) {project deviation $(v_{i}-\bar{v})\cdot\hat{u}$};
\node[g,below=9mm of p] (ex) {gradient part $d\alpha$};
\node[r,right=13mm of ex] (co) {rotational part $\delta\beta$\\residual of the deviation};
\draw[ar] (v)--(m); \draw[ar] (m)--(u); \draw[ar] (u)--(p);
\draw[ar] (p)--(ex); \draw[ar] (p)--(co);
"""),
        ("Score and Discrete Marker",
         r"""
\node[b] (n1) at (0,0) {$\lVert h\rVert$ global};
\node[b,right=12mm of n1] (n2) {$\overline{\lVert d\alpha\rVert}$ gradient};
\node[b,right=12mm of n2] (n3) {$\overline{\lVert\delta\beta\rVert}$ rotational};
\node[dm,below=11mm of n2] (sc) {$score=\lVert h\rVert/(\lVert h\rVert+\lVert d\alpha\rVert+\lVert\delta\beta\rVert)$};
\node[g,below=9mm of sc] (mk) {marker = 1 if $\lVert h\rVert > 0.1\cdot sum$, else 0};
\draw[ar] (n1)--(sc); \draw[ar] (n2)--(sc); \draw[ar] (n3)--(sc);
\draw[ar] (sc)--(mk);
"""),
        ("Orthogonality Verification",
         r"""
\node[b] (pairs) at (0,0) {three pairs of parts};
\node[dm,below=9mm of pairs] (d1) {inner product of $h$ and $d\alpha$};
\node[dm,below=9mm of d1] (d2) {inner product of $h$ and $\delta\beta$};
\node[dm,below=9mm of d2] (d3) {inner product of $d\alpha$ and $\delta\beta$};
\node[g,below=9mm of d3] (ok) {all within tolerance: split released};
\node[r,right=15mm of d3] (no) {report failed pair};
\draw[ar] (pairs)--(d1); \draw[ar] (d1)--(d2); \draw[ar] (d2)--(d3);
\draw[ar] (d3)--(ok); \draw[ar] (d3)--node[above,font=\scriptsize]{fail} (no);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Global component $h$.** The component-wise mean of the received "
            "samples. It is treated as the constant, field-wide part.",
            "**Unit direction $\\hat{u}$.** $\\bar{v}/\\lVert\\bar{v}\\rVert$, "
            "or a fixed axis when the mean norm falls below a floor.",
            "**Gradient component $d\\alpha$.** For each sample, the "
            "projection of the deviation onto $\\hat{u}$; averaged by norm "
            "over all samples.",
            "**Rotational component $\\delta\\beta$.** The residual of the "
            "deviation after that projection, again averaged by norm.",
            "**Fractional score.** The global norm over the sum of the three "
            "reported norms, and the **discrete marker** is the thresholded "
            "comparison of the global norm against one tenth of that sum.",
        ]),
        ("2. Split Construction (FIG. 1)", [
            "Referring to FIG. 1, a decomposer 100 comprises a sample receiver "
            "110, an averager 120, a projection unit 130, a residual unit 140 "
            "and a scorer 150. The averager computes the mean. The projection "
            "unit forms each deviation and projects it onto the normalised "
            "mean. The residual unit subtracts the projection from the "
            "deviation, so that deviation equals projection plus residual by "
            "arithmetic identity. Because the residual is formed by "
            "subtracting the projection, the inner product of the two is zero "
            "up to rounding, which is the orthogonality the verification "
            "later confirms.",
        ]),
        ("3. Score and Marker (FIG. 2)", [
            "The scorer divides the global norm by the sum of the three norms. "
            "Because all three norms are non-negative and the denominator "
            "includes the numerator, the score lies in the closed unit "
            "interval, and the special case in which all three vanish is "
            "handled by returning zero. The marker thresholds the global share "
            "so that callers receive a discrete decision as well as the "
            "continuous score.",
        ]),
        ("4. Orthogonality Verification (FIG. 3)", [
            "Three inner products are computed and each is compared against a "
            "tolerance. A pair outside tolerance is reported by name rather "
            "than folded into a single pass flag, so an implementation error "
            "in one projection is localised to that pair.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt vector decomposition, projection, or orthogonality in the abstract. They recite a specific machine: a decomposition module computing a mean component, a gradient-projection component and a rotational residual from an input vector, an orthogonality verifier computing the cross-products of the computed components, a share scorer reporting the fraction carried by the first component, and a marker recording whether the decomposition passed.",
            "The result is an improvement over assumed orthogonality. A decomposition procedure that is intended to produce orthogonal components will report them as such whatever it actually produced, so a residual coupling is carried forward while labelled clean; the verifier computes the cross-products and the marker records the outcome, so a component described as orthogonal is one that passed the check. The share score is computed from the same verified components it reports."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "Five samples along a single direction produce a mean equal to "
            "that direction, deviations of zero, a gradient norm of zero and a "
            "rotational norm of zero; the score is one and the marker is one, "
            "which is the correct report for a perfectly uniform field. Five "
            "samples arranged as three orthogonal axes produce a mean near the "
            "origin, a low global norm, non-zero gradient and rotational "
            "averages, a score well below one tenth and a marker of zero. The "
            "two cases are separated on both the score and the marker, and "
            "every orthogonality pair passes in each case.",
        ]),
    ],
    claims=[
        "A computer-implemented method for decomposing a sampled vector field, "
        "the method comprising: receiving a plurality of three-dimensional "
        "sample vectors; computing a global component as a component-wise mean "
        "of the samples; normalising the global component to a unit direction; "
        "for each sample, computing a deviation between that sample and the "
        "global component, projecting the deviation onto the unit direction to "
        "obtain a gradient component, and taking a difference between the "
        "deviation and the gradient component to obtain a rotational "
        "component; computing an average norm of the gradient components, an "
        "average norm of the rotational components, and a norm of the global "
        "component; and computing a fractional score as the global norm "
        "divided by a sum of the three norms.",
        "The method of claim 1, further comprising computing a discrete "
        "invariant that equals one when the global norm exceeds one tenth of "
        "the sum of the three norms and equals zero otherwise.",
        "The method of claim 1, further comprising verifying that each pair of "
        "the three parts is orthogonal within a numerical tolerance and "
        "reporting a failed pair when the tolerance is exceeded.",
        "The method of claim 1, wherein when the global component has a norm "
        "below a floor the unit direction defaults to a fixed axis, so that "
        "samples whose mean cancels do not cause a division by zero.",
        "The method of claim 1, wherein the rotational component is formed by "
        "subtracting the gradient component from the deviation, whereby the "
        "two parts are orthogonal by arithmetic identity rather than by an "
        "iterative solve.",
        "The method of claim 1, wherein the fractional score is returned with "
        "the three individual norms, so a caller can recompute the score or "
        "apply a different normalisation.",
        "The method of claim 1, wherein the received samples are sampled "
        "spatial measurements and the fractional score is compared across "
        "measurement sets without re-running the decomposition.",
        "A vector field decomposition system comprising a sample receiver, an "
        "averager, a projection unit, a residual unit and a scorer, configured "
        "to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for decomposing a sampled vector field are "
              "disclosed. A component-wise mean forms a global component, each "
              "sample deviation is projected onto the normalised mean to form "
              "a gradient component, the residual forms a rotational "
              "component, and the three norms yield a fractional score bounded "
              "in the unit interval together with a thresholded discrete "
              "marker and an orthogonality verification over the three parts."),
    embodiments=[
        "In an embodiment, the samples are spatial measurements and the "
        "fractional score is recorded per sampling interval, producing a "
        "sequence of scores that can be compared across intervals without "
        "re-running the decomposition.",
        "In an embodiment, the unit direction is recomputed from a trimmed "
        "mean that excludes samples beyond a robust deviation bound, so that a "
        "single outlier cannot rotate the projected direction.",
        "In an embodiment, the three norms and the score are written to an "
        "audit record together with the orthogonality results, so a later "
        "reviewer can confirm that the reported split satisfied its own "
        "definition.",
    ],
    advantages=[
        "The split operates on a bare list of samples and needs no mesh, "
        "boundary condition or linear solve.",
        "The residual construction makes orthogonality hold by identity, and "
        "the verification confirms it rather than assuming it.",
        "The fractional score and thresholded marker give both a continuous "
        "and a discrete description of the same decomposition.",
    ],
)


# ===========================================================================
#  PA-43 -- Block-Parity Iterative Correction With Efficiency Reporting
# ===========================================================================
PA43 = spec(
    num="PA-43",
    slug="block-parity-iterative-correction",
    title="BLOCK-PARITY ITERATIVE CORRECTION OF A BINARY STATE WITH EFFICIENCY AND GAIN REPORTING",
    tagline="Fixed-size parity blocks are corrected over successive rounds, with before and after rates, efficiency and gain.",
    field=("This disclosure relates to error control over binary state "
           "vectors, and more particularly to a method correcting a binary "
           "vector by partitioning it into fixed-size blocks, computing a "
           "parity per block, resolving blocks of odd parity by clearing a "
           "set bit, repeating the rounds a specified number of times, and "
           "reporting an error fraction before and after together with an "
           "efficiency ratio and a gain coefficient, each range-checked "
           "before release."),
    background=[
        "A binary vector recording the presence of conditions in a sequence is "
        "often cleaned by a single pass that removes every detected condition, "
        "or by repeated passes until nothing changes. Neither approach reports "
        "how much was removed relative to what was present, so a vector that "
        "was almost clean and a vector that was almost entirely populated "
        "produce indistinguishable success signals.",
        "Block-level parity gives a cheap detection signal: a block with odd "
        "parity contains at least one set bit, and clearing one set bit makes "
        "the parity even. What is missing from prior uses of this signal is a "
        "bounded description of the result. Raw counts are not comparable "
        "across vectors of different length, and a ratio of remaining to "
        "original quantity is undefined when the original vector is already "
        "clean.",
        "Iterative schemes that repeat a correction step are known, but they "
        "report only a final state, so a caller cannot distinguish a round "
        "that fixed a great deal from a round that fixed almost nothing, and "
        "cannot compare runs that used different numbers of rounds.",
        "A need exists for a correction method that reports the populated "
        "fraction before and after, an efficiency normalised by the before "
        "fraction, and a gain coefficient whose denominator is guarded so "
        "that an already-clean input returns a defined value rather than a "
        "division error.",
    ],
    summary=[
        "A method for correcting a binary state vector, the method comprising: "
        "receiving the binary vector; computing a before-fraction as a "
        "proportion of set bits; iterating a specified number of correction "
        "rounds, each round partitioning the vector into blocks of a fixed "
        "size, computing a parity of each block, and for each block whose "
        "parity is odd clearing one set bit of that block; computing an "
        "after-fraction as a proportion of set bits in the corrected vector; "
        "computing an efficiency as a difference between the before-fraction "
        "and the after-fraction divided by the before-fraction; and computing "
        "a gain coefficient as one minus the after-fraction divided by a "
        "maximum of one minus the before-fraction and a small positive floor.",
        "In the same method, the method further comprises computing a "
        "theoretical after-fraction as the before-fraction raised to the power "
        "of two raised to the power of the specified number of rounds, and "
        "reporting the theoretical value alongside the measured after-fraction.",
        "In the same method, the method further comprises computing a "
        "Hamming distance between the received vector and the corrected "
        "vector, the distance equal to a count of bits changed by the rounds.",
        "In the same method, the method further comprises verifying that the "
        "after-fraction does not exceed the before-fraction and that the "
        "efficiency lies between zero and one, suppressing release when either "
        "verification fails.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Block-Parity Correction Round",
         r"""
\node[b] (x) at (0,0) {binary vector $x$};
\node[g,below=9mm of x] (pt) {partition into blocks of size 4};
\node[dm,below=9mm of pt] (pa) {parity of block odd?};
\node[g,below=9mm of pa] (fl) {clear one set bit in the block};
\node[r,right=14mm of pa] (ev) {block already even: leave as is};
\node[n,below=7mm of fl] {repeat for the specified number of rounds};
\draw[ar] (x)--(pt); \draw[ar] (pt)--(pa); \draw[ar] (pa)--(fl);
\draw[ar] (pa)--node[above,font=\scriptsize]{no} (ev);
"""),
        ("Before and After Measurement",
         r"""
\node[b] (b) at (0,0) {received vector};
\node[g,below=9mm of b] (bf) {before-fraction $p_{b}$ = set bits / length};
\node[g,below=9mm of bf] (cr) {rounds applied};
\node[g,below=9mm of cr] (af) {after-fraction $p_{a}$};
\node[dm,below=9mm of af] (ef) {efficiency $=(p_{b}-p_{a})/p_{b}$};
\node[dm,right=15mm of ef] (gn) {gain $=(1-p_{a})/\max(1-p_{b},\epsilon)$};
\draw[ar] (b)--(bf); \draw[ar] (bf)--(cr); \draw[ar] (cr)--(af);
\draw[ar] (af)--(ef); \draw[ar] (af)--(gn);
"""),
        ("Guarded Outputs and Verification",
         r"""
\node[b] (m) at (0,0) {measured and computed outputs};
\node[dm,below=9mm of m] (c1) {$p_{a} \leq p_{b}$?};
\node[dm,below=9mm of c1] (c2) {$0 \leq \eta \leq 1$?};
\node[dm,below=9mm of c2] (c3) {denominator at least $\epsilon$?};
\node[g,below=9mm of c3] (ok) {release all metrics with Hamming distance};
\node[r,right=15mm of c3] (no) {suppress and report failed check};
\draw[ar] (m)--(c1); \draw[ar] (c1)--(c2); \draw[ar] (c2)--(c3);
\draw[ar] (c3)--(ok); \draw[ar] (c3)--node[above,font=\scriptsize]{fail} (no);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Before-fraction $p_{b}$.** The proportion of set bits in the "
            "received vector, so it is a normalised quantity comparable across "
            "vectors of different length.",
            "**Correction round.** One partition of the vector into blocks of "
            "the fixed size, one parity computation per block, and one bit "
            "clearing for each block of odd parity.",
            "**Efficiency $\\eta$.** $(p_{b}-p_{a})/p_{b}$, the fraction of "
            "the originally present quantity that the rounds removed.",
            "**Gain coefficient.** $(1-p_{a})/\\max(1-p_{b},\\epsilon)$, a "
            "ratio of the resulting clean share to the originally present "
            "clean share, with a floor of $\\epsilon$ in the denominator so "
            "that an already-clean input returns a defined value instead of a "
            "division error.",
        ]),
        ("2. Correction Round (FIG. 1)", [
            "Referring to FIG. 1, a corrector 100 comprises a vector receiver "
            "110, a partitioner 120, a parity unit 130, a clearing unit 140 "
            "and a round controller 150. The partitioner divides the vector "
            "into consecutive blocks of the fixed size; a final block shorter "
            "than the size is used as-is. The parity unit sums each block "
            "modulo two. For an odd block the clearing unit selects a set bit "
            "and clears it, which makes the block parity even and reduces the "
            "populated count by exactly one. The controller repeats the round "
            "for the specified number of rounds, so the caller controls cost "
            "directly.",
        ]),
        ("3. Measurement and Reporting (FIG. 2)", [
            "The before-fraction is computed on receipt and the after-fraction "
            "on completion. The efficiency is normalised by the before-fraction "
            "so that runs over vectors of different length and different "
            "initial density are comparable. The gain coefficient compares "
            "clean share before and after. The theoretical after-fraction, "
            "computed as the before-fraction raised to the power of two raised "
            "to the power of the round count, is reported next to the measured "
            "value, so a caller can see how far the realised run departs from "
            "the idealised bound.",
        ]),
        ("4. Guarded Outputs (FIG. 3)", [
            "Three checks are applied before release: the after-fraction must "
            "not exceed the before-fraction, the efficiency must lie in the "
            "unit interval, and the gain denominator must be at least the "
            "floor. Failure suppresses release and names the failed check, so "
            "a regressively behaving run is blocked rather than published.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt error correction, parity checking, or block coding in the abstract. They recite a specific machine: a packer dividing a payload into fixed-size parity blocks, a corrector iterating correction rounds over those blocks, a measurement module computing the error rate before and after the rounds on the same payload, an efficiency and gain computer deriving improvement from the two measured rates, and a guard emitting only blocks that pass.",
            "The result is an improvement over a correctness assumption. A correction routine that emits corrected blocks without measuring them states no figure of merit, so its effectiveness on a given payload is unknown and a regression in it is undetected; here both rates are measured on the same payload and the gain is computed from them, so effectiveness is a reported number and a change in it is visible. Blocks that do not pass are withheld by the guard rather than emitted."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A vector of length ten with four set bits gives a before-fraction "
            "of 0.4. Three rounds clear the set bit in each odd block in turn; "
            "the corrected vector is measured, the after-fraction is computed, "
            "and the efficiency reports the share removed. The gain "
            "coefficient divides by the maximum of one minus the before-fraction "
            "and the floor. Applied to a vector with no set bits, the "
            "before-fraction is zero, every block is even, no bit is cleared, "
            "the efficiency returns zero by the guarded branch, and the gain "
            "coefficient remains defined through the floor, which is the "
            "behaviour a caller needs for the trivial input.",
        ]),
    ],
    claims=[
        "A computer-implemented method for correcting a binary state vector, "
        "the method comprising: receiving the binary vector; computing a "
        "before-fraction as a proportion of set bits; iterating a specified "
        "number of correction rounds, each round partitioning the vector into "
        "blocks of a fixed size, computing a parity of each block, and for "
        "each block whose parity is odd clearing one set bit of that block; "
        "computing an after-fraction as a proportion of set bits in the "
        "corrected vector; computing an efficiency as a difference between the "
        "before-fraction and the after-fraction divided by the before-fraction; "
        "and computing a gain coefficient as one minus the after-fraction "
        "divided by a maximum of one minus the before-fraction and a small "
        "positive floor.",
        "The method of claim 1, further comprising computing a theoretical "
        "after-fraction as the before-fraction raised to the power of two "
        "raised to the power of the specified number of rounds, and reporting "
        "the theoretical value alongside the measured after-fraction.",
        "The method of claim 1, further comprising computing a Hamming "
        "distance between the received vector and the corrected vector, the "
        "distance equal to a count of bits changed by the rounds.",
        "The method of claim 1, further comprising verifying that the "
        "after-fraction does not exceed the before-fraction and that the "
        "efficiency lies between zero and one, and suppressing release when "
        "either verification fails.",
        "The method of claim 1, wherein when the before-fraction is zero the "
        "efficiency returns zero by a guarded branch and the gain coefficient "
        "remains defined by the floor in its denominator.",
        "The method of claim 1, wherein a final block shorter than the fixed "
        "size is used as received, so that a vector length that is not a "
        "multiple of the fixed size requires no padding.",
        "The method of claim 1, wherein the corrected vector and all four "
        "reported metrics are written to an audit record together with the "
        "specified number of rounds.",
        "A binary correction system comprising a vector receiver, a "
        "partitioner, a parity unit, a clearing unit and a round controller, "
        "configured to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for correcting a binary state vector are "
              "disclosed. The vector is partitioned into fixed-size parity "
              "blocks over a specified number of rounds, odd blocks have one "
              "set bit cleared, and the run reports a before-fraction, an "
              "after-fraction, an efficiency normalised by the before-fraction "
              "and a gain coefficient whose denominator is floored, together "
              "with a theoretical comparison value and a Hamming distance, "
              "each output range-checked before release."),
    embodiments=[
        "In an embodiment, the fixed block size is varied per round, so that a "
        "bit missed at one granularity is presented at another in the next "
        "round.",
        "In an embodiment, the clearing unit selects the first set bit in "
        "reading order, giving a deterministic corrected vector for a given "
        "input and round count.",
        "In an embodiment, the round count is selected from the before-fraction "
        "itself, stopping early once the after-fraction reaches a target, "
        "which bounds work without changing any reported definition.",
    ],
    advantages=[
        "Every reported quantity is a fraction, so results are comparable "
        "across vectors of different length and initial density.",
        "The floor in the gain denominator makes an already-clean input return "
        "a defined value rather than a division error.",
        "The theoretical comparison value makes the departure of a realised "
        "run from its idealised bound visible in the same report.",
    ],
)


# ===========================================================================
#  PA-44 -- Deformation Path Length as a Contractibility Score
# ===========================================================================
PA44 = spec(
    num="PA-44",
    slug="deformation-path-contractibility",
    title="DEFORMATION PATH LENGTH AS A CONTRACTIBILITY SCORE BETWEEN TWO REPRESENTATION STATES",
    tagline="A sampled deformation between two states yields a path length, a contractibility score and a combined strength.",
    field=("This disclosure relates to comparison of representation states, "
           "and more particularly to a method constructing a sampled "
           "deformation path between an initial state vector and a final state "
           "vector by linear interpolation, summing segment norms to obtain a "
           "path length, deriving a contractibility score as one over one plus "
           "that length, and combining the score with a directional similarity "
           "and an endpoint distance into a single reported strength."),
    background=[
        "Two representation states are conventionally compared by a single "
        "distance or by a cosine similarity. Either alone is incomplete: two "
        "states may be close in magnitude yet opposite in direction, or aligned "
        "in direction yet far apart, and a single scalar cannot distinguish "
        "the cases.",
        "A path-based description would say more, because it measures how much "
        "movement is required to pass from one state to the other along a "
        "stated route rather than only how far apart the endpoints sit. Yet "
        "the path length of a straight interpolation equals the endpoint "
        "distance by construction, so reporting only the length reproduces the "
        "distance measure and gains nothing.",
        "The value that a path length contributes is therefore not the length "
        "itself but a normalisation of it: a score that decreases as the "
        "required movement grows expresses how easily one state deforms into "
        "the other, and is bounded above by one when no movement is needed. "
        "Prior comparison methods supply no such normalised quantity and no "
        "combination of it with directional similarity.",
        "A need exists for a comparison that reports the path length, a "
        "contractibility score derived from it, a directional similarity, an "
        "endpoint distance, and a combined strength that uses the score and "
        "the direction together so that neither description can be mistaken "
        "for the other.",
    ],
    summary=[
        "A method for comparing two representation states, the method "
        "comprising: receiving an initial state vector and a final state "
        "vector and a number of deformation steps; padding the two vectors to "
        "a common length; sampling a deformation path by evaluating, at each "
        "of a plurality of parameter values spanning zero to one, an "
        "interpolation that is a weighted combination of the initial vector "
        "and a difference between the final and initial vectors; summing "
        "Euclidean norms of consecutive path points to obtain a path length; "
        "computing a contractibility score as one divided by one plus the path "
        "length; computing a directional similarity as a cosine between the "
        "initial and final vectors; and computing a combined strength as the "
        "contractibility score multiplied by a non-negative part of the "
        "directional similarity.",
        "In the same method, the method further comprises computing an "
        "endpoint distance as a Euclidean norm of a difference between the "
        "initial and final vectors, and reporting the endpoint distance "
        "alongside the path length.",
        "In the same method, the method further comprises verifying that the "
        "path length is at least the endpoint distance within a numerical "
        "tolerance, and reporting a failed verification when the sampled path "
        "is shorter than its own endpoints.",
        "In the same method, the contractibility score is reported together "
        "with the directional similarity as separate values, so that a caller "
        "can apply its own combination rather than being limited to the "
        "combined strength.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Sampled Deformation Path",
         r"""
\node[b] (i) at (0,0) {initial state $f$};
\node[g,right=13mm of i] (f) {final state $g$};
\node[dm,below=11mm of i] (p0) {$H(t)=(1-t)f+t g$};
\node[g,below=9mm of p0] (p1) {sample at $t_{0},\ldots,t_{k}$};
\node[n,below=7mm of p1] {each path point is the interpolation at one parameter value};
\draw[ar] (i)--(p0); \draw[ar] (f)--(p0); \draw[ar] (p0)--(p1);
"""),
        ("Path Length and Contractibility",
         r"""
\node[b] (seg) at (0,0) {consecutive path points};
\node[g,below=9mm of seg] (len) {$L=\sum_{k}\lVert H(t_{k+1})-H(t_{k})\rVert$};
\node[dm,below=9mm of len] (cs) {contractibility $C=1/(1+L)$};
\node[dm,right=15mm of cs] (ep) {endpoint distance $d=\lVert f-g\rVert$};
\node[n,below=7mm of cs] {$C$ in $(0,1]$: one when no movement is needed};
\draw[ar] (seg)--(len); \draw[ar] (len)--(cs); \draw[ar] (len)--(ep);
"""),
        ("Combined Strength and Verification",
         r"""
\node[b] (c) at (0,0) {contractibility $C$};
\node[b,right=12mm of c] (cs) {direction $\cos\theta$};
\node[dm,below=11mm of c] (k) {strength $\kappa$\\$=C\cdot\max(0,\cos\theta)$};
\node[dm,below=9mm of k] (v) {$L \geq d$ within tolerance?};
\node[g,below=9mm of v] (ok) {release $C$, $\cos\theta$, $L$, $d$, $\kappa$};
\node[r,right=13mm of v] (no) {report failed\\verification};
\draw[ar] (c)--(k); \draw[ar] (cs)--(k); \draw[ar] (k)--(v);
\draw[ar] (v)--node[left,font=\scriptsize]{pass} (ok);
\draw[ar] (v)--node[above,font=\scriptsize]{fail} (no);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Deformation path.** The set of vectors $H(t)=(1-t)f+t g$ "
            "evaluated at $k$ parameter values spanning zero to one inclusive, "
            "with $k$ at least two so that both endpoints are present.",
            "**Path length $L$.** The sum of Euclidean norms between "
            "consecutive sampled points.",
            "**Contractibility score $C$.** $1/(1+L)$, lying in $(0,1]$ and "
            "equal to one exactly when the two states coincide.",
            "**Directional similarity.** The cosine between the initial and "
            "final vectors, and the **combined strength** multiplies $C$ by "
            "its non-negative part so an opposed pair receives no credit for "
            "being easily deformable.",
        ]),
        ("2. Path Construction (FIG. 1)", [
            "Referring to FIG. 1, a comparator 100 comprises a state receiver "
            "110, a padding unit 120, a path sampler 130, a length computer "
            "140 and a strength computer 150. The padding unit extends the "
            "shorter vector with zeros so both have equal length, which keeps "
            "the interpolation well defined without discarding coordinates. "
            "The sampler evaluates the interpolation at each parameter value, "
            "so the first point is the initial vector and the last is the "
            "final vector.",
        ]),
        ("3. Length, Score and Endpoint Distance (FIG. 2)", [
            "The length computer sums the segment norms. Because the path is "
            "sampled at increasing parameter values and the endpoints are "
            "included, the summed length cannot be smaller than the straight "
            "distance between the endpoints; this is the relation the "
            "verification later checks. The contractibility score normalises "
            "the length so that the reported value is bounded above by one and "
            "decreases as the required movement grows.",
        ]),
        ("4. Combined Strength and Verification (FIG. 3)", [
            "The strength computer multiplies the contractibility score by the "
            "non-negative part of the directional similarity, so a pair of "
            "opposed states is reported with no strength even though its "
            "contractibility may be high. The verification confirms that the "
            "sampled length is at least the endpoint distance within "
            "tolerance, and on failure names that check rather than releasing "
            "a length inconsistent with its own endpoints.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt deformation sampling, path length, or contractibility testing in the abstract. They recite a specific machine: a sampler generating a deformation path between two stored states, a path-length computer summing the sampled steps, a contractibility scorer evaluating the sampled path, an endpoint-distance checker verifying that the path terminates at its stated target, and a combined-strength computer weighting the verified results.",
            "The result is an improvement over an unverified score. A contractibility score computed without an endpoint check describes a path that need not connect the states it was said to connect, so a high score may report nothing about the pair under examination; the checker verifies the endpoint before the score is combined, so a combined strength is derived only from paths that reached their target. The length, the score and the endpoint distance are all written, so the basis of the strength figure is recoverable."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "Two two-dimensional states are compared with twenty deformation "
            "steps. The padding unit finds equal lengths and does nothing. The "
            "sampler produces twenty points, the length computer sums nineteen "
            "segment norms, and the contractibility score falls out of one "
            "plus that sum. The cosine is computed over the same pair. For "
            "identical states the length is zero, the score is one, the cosine "
            "is one and the strength is one; for a state and its negation the "
            "length is twice the norm, the score is correspondingly lower, the "
            "cosine is negative, and the non-negative part drives the strength "
            "to zero. The verification passes in both cases.",
        ]),
    ],
    claims=[
        "A computer-implemented method for comparing two representation "
        "states, the method comprising: receiving an initial state vector and "
        "a final state vector and a number of deformation steps; padding the "
        "two vectors to a common length; sampling a deformation path by "
        "evaluating, at each of a plurality of parameter values spanning zero "
        "to one, an interpolation that is a weighted combination of the "
        "initial vector and a difference between the final and initial "
        "vectors; summing Euclidean norms of consecutive path points to obtain "
        "a path length; computing a contractibility score as one divided by "
        "one plus the path length; computing a directional similarity as a "
        "cosine between the initial and final vectors; and computing a "
        "combined strength as the contractibility score multiplied by a "
        "non-negative part of the directional similarity.",
        "The method of claim 1, further comprising computing an endpoint "
        "distance as a Euclidean norm of a difference between the initial and "
        "final vectors, and reporting the endpoint distance alongside the path "
        "length.",
        "The method of claim 1, further comprising verifying that the path "
        "length is at least the endpoint distance within a numerical tolerance "
        "and reporting a failed verification when the sampled path is shorter "
        "than its own endpoints.",
        "The method of claim 1, wherein the contractibility score and the "
        "directional similarity are reported as separate values as well as "
        "being combined, so a caller may apply a different combination.",
        "The method of claim 1, wherein the non-negative part of the "
        "directional similarity is used, whereby a pair of opposed states "
        "receives a combined strength of zero regardless of its "
        "contractibility score.",
        "The method of claim 1, wherein the number of deformation steps is at "
        "least two, so that both endpoints are present in the sampled path.",
        "The method of claim 1, further comprising recording the sampled path "
        "points together with the path length, so that the reported score can "
        "be recomputed from the recorded points.",
        "A representation comparison system comprising a state receiver, a "
        "padding unit, a path sampler, a length computer and a strength "
        "computer, configured to perform the method of any one of claims 1 "
        "through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for comparing two representation states "
              "are disclosed. A deformation path is sampled by linear "
              "interpolation between a padded initial vector and a padded "
              "final vector, segment norms are summed into a path length, a "
              "contractibility score is derived as one over one plus that "
              "length, and the score is reported with an endpoint distance, a "
              "directional cosine and a combined strength that credits only "
              "the non-negative part of that cosine."),
    embodiments=[
        "In an embodiment, the path is sampled at a parameter spacing that is "
        "denser near the initial state, so that early divergence between the "
        "two states contributes more segment norms and lowers the score "
        "appropriately.",
        "In an embodiment, the interpolation is replaced by a normalised "
        "geodesic in a unit ball, giving a path length that reflects angular "
        "separation rather than chord distance, with every reported definition "
        "unchanged.",
        "In an embodiment, the recorded path points are retained so that a "
        "reviewer can recompute the length and the score and confirm the "
        "released values.",
    ],
    advantages=[
        "The comparison reports a distance, a similarity and a normalised "
        "score together, so no single scalar has to stand for all three.",
        "The score is bounded above by one and is attained only by identical "
        "states, which makes values directly comparable across pairs.",
        "The verification catches a sampled path inconsistent with its own "
        "endpoints before any value is released.",
    ],
)


# ===========================================================================
#  PA-45 -- Regime-Selected Damped Return With Lyapunov Certificate
# ===========================================================================
PA45 = spec(
    num="PA-45",
    slug="regime-selected-damped-return",
    title="REGIME-SELECTED DAMPED RETURN WITH A LYAPUNOV CERTIFICATE AND A RETURN SCORE",
    tagline="Closed form is selected by damping ratio, a Lyapunov value certifies stability, and return is scored.",
    field=("This disclosure relates to analysis of perturbed dynamical states, "
           "and more particularly to a method computing the state of a damped "
           "second-order system at a specified time by selecting one of four "
           "closed-form regimes from the damping ratio, computing a quadratic "
           "Lyapunov value at that state, certifying stability from the sign "
           "of the damping ratio together with a non-positivity check on the "
           "time derivative of the Lyapunov value, and reporting a return score "
           "expressing the fraction of the initial displacement recovered."),
    background=[
        "A perturbed state that should return to equilibrium is commonly "
        "assessed by sampling it at one instant and comparing the sample "
        "against a threshold. That reports where the state happens to be, not "
        "whether it is returning: a state near equilibrium that is moving "
        "away and a state near equilibrium that is moving back are "
        "indistinguishable to such a test.",
        "Integrating the governing equation numerically is the usual way to "
        "obtain both position and velocity, but the second-order damped "
        "system has a closed form in each of its four regimes, and selecting "
        "the regime from the damping ratio costs a comparison rather than a "
        "time-stepping loop. Prior tools that do report a closed form select "
        "it by external configuration rather than from the damping ratio "
        "itself, so a mistyped regime silently produces a wrong state instead "
        "of being derived from the parameters that determine it.",
        "Stability of the return is a separate question from where the state "
        "is. A quadratic Lyapunov candidate whose value is positive and whose "
        "time derivative is non-positive establishes that perturbations are "
        "damped, but prior reporting supplies either the candidate value or a "
        "stability assertion, not the value together with a checked "
        "derivative sign and the parameters under which the assertion holds.",
        "A need exists for a method that derives the regime from the damping "
        "ratio, evaluates the closed form for that regime, computes the "
        "Lyapunov value and its time derivative, certifies stability only when "
        "both the sign condition and the derivative condition hold, and "
        "reports a normalised return score alongside the certificate.",
    ],
    summary=[
        "A method for analysing a perturbed dynamical state, the method "
        "comprising: receiving an initial displacement, an initial velocity, "
        "a natural frequency, a damping ratio and an elapsed time; selecting a "
        "closed-form regime from the damping ratio, the regimes being an "
        "undamped regime, an underdamped regime, a critically damped regime "
        "and an overdamped regime; computing a position and a velocity at the "
        "elapsed time under the selected regime; computing a quadratic "
        "Lyapunov value as one half times the natural frequency squared times "
        "the position squared plus one half times the velocity squared; "
        "computing a Lyapunov time derivative as negative two times the damping "
        "ratio times the natural frequency times the velocity squared; and "
        "certifying stability when the damping ratio is positive and the "
        "Lyapunov time derivative is not positive.",
        "In the same method, the regime selection compares the damping ratio "
        "against zero and against one, so that the undamped, underdamped, "
        "critically damped and overdamped regimes are distinguished without "
        "operator configuration.",
        "In the same method, the method further comprises computing a return "
        "score as one minus an absolute value of the position at the elapsed "
        "time divided by an absolute value of the initial displacement, "
        "clamped to the interval from zero to one.",
        "In the same method, the method further comprises verifying that the "
        "Lyapunov value is non-negative and that the return score lies in the "
        "stated interval, suppressing the certificate when either verification "
        "fails.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Regime Selection From the Damping Ratio",
         r"""
\node[b] (p) at (0,0) {parameters $\omega$, $\zeta$, $x_{0}$, $v_{0}$, $t$};
\node[dm,below=9mm of p] (c1) {$\zeta = 0$?};
\node[dm,below=9mm of c1] (c2) {$\zeta < 1$?};
\node[dm,below=9mm of c2] (c3) {$\zeta = 1$?};
\node[g,below=9mm of c3] (od) {overdamped regime};
\node[r,right=16mm of c3] (cd) {critically damped};
\node[r,left=16mm of c2] (ud) {underdamped};
\node[r,left=16mm of c1] (un) {undamped};
\draw[ar] (p)--(c1); \draw[ar] (c1)--node[left,font=\scriptsize]{yes} (un);
\draw[ar] (c1)--node[right,font=\scriptsize]{no} (c2);
\draw[ar] (c2)--node[left,font=\scriptsize]{yes} (ud);
\draw[ar] (c2)--node[right,font=\scriptsize]{no} (c3);
\draw[ar] (c3)--node[right,font=\scriptsize]{yes} (cd);
\draw[ar] (c3)--node[right,font=\scriptsize]{no} (od);
"""),
        ("Lyapunov Value and Derivative Sign",
         r"""
\node[b] (st) at (0,0) {state at time $t$: $x(t)$, $v(t)$};
\node[g,below=9mm of st] (V) {$V=\tfrac{1}{2}\omega^{2}x^{2}+\tfrac{1}{2}v^{2}$};
\node[g,below=9mm of V] (dV) {$\dot{V}=-2\zeta\omega v^{2}$};
\node[dm,below=9mm of dV] (ck) {$\zeta>0$ and $\dot{V}\leq 0$?};
\node[g,below=9mm of ck] (yes) {stability certified};
\node[r,right=15mm of ck] (no) {no certificate issued};
\draw[ar] (st)--(V); \draw[ar] (V)--(dV); \draw[ar] (dV)--(ck);
\draw[ar] (ck)--(yes); \draw[ar] (ck)--node[above,font=\scriptsize]{fail} (no);
"""),
        ("Return Score With Bounds",
         r"""
\node[b] (x0) at (0,0) {initial displacement $x_{0}$};
\node[g,below=9mm of x0] (xt) {position $x(t)$ at elapsed time};
\node[dm,below=9mm of xt] (rs) {score $=1-|x(t)|/|x_{0}|$};
\node[dm,below=9mm of rs] (cl) {clamp to $[0,1]$};
\node[g,below=9mm of cl] (out) {release score with $V$, $\dot{V}$, certificate};
\node[r,right=15mm of cl] (bad) {suppress if $V<0$ or score out of range};
\draw[ar] (x0)--(xt); \draw[ar] (xt)--(rs); \draw[ar] (rs)--(cl);
\draw[ar] (cl)--(out); \draw[ar] (cl)--node[above,font=\scriptsize]{fail} (bad);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Regime.** One of undamped, underdamped, critically damped or "
            "overdamped, selected by comparing the damping ratio against zero "
            "and against one. Selection is derived from the parameters, not "
            "configured by an operator.",
            "**Position and velocity.** Evaluated at the elapsed time under "
            "the selected closed form, so no time-stepping loop is required.",
            "**Lyapunov value $V$.** $\\tfrac{1}{2}\\omega^{2}x^{2}+"
            "\\tfrac{1}{2}v^{2}$, positive wherever the state is not exactly "
            "at equilibrium.",
            "**Lyapunov derivative $\\dot{V}$.** $-2\\zeta\\omega v^{2}$, which "
            "is non-positive exactly when the damping ratio is non-negative.",
            "**Return score.** One minus the magnitude of the current position "
            "over the magnitude of the initial displacement, clamped to the "
            "unit interval.",
        ]),
        ("2. Regime Selection (FIG. 1)", [
            "Referring to FIG. 1, an analyser 100 comprises a parameter "
            "receiver 110, a regime selector 120, an evaluator 130, a "
            "certificate unit 140 and a scorer 150. The selector compares the "
            "damping ratio against zero to identify the undamped case, then "
            "against one to separate underdamped from critically damped, with "
            "the remaining case overdamped. Because the selection is derived "
            "from the received damping ratio, a parameter that changes regime "
            "changes the evaluated closed form automatically.",
        ]),
        ("3. Lyapunov Certificate (FIG. 2)", [
            "The certificate unit evaluates the quadratic candidate at the "
            "computed state and evaluates its time derivative. The derivative "
            "is negative two times the damping ratio times the natural "
            "frequency times the velocity squared, so its sign is determined "
            "by the damping ratio alone. The certificate is issued only when "
            "the damping ratio is positive and the derivative is not positive, "
            "which is both conditions stated together rather than one standing "
            "in for the other.",
        ]),
        ("4. Return Score (FIG. 3)", [
            "The scorer divides the current position magnitude by the initial "
            "displacement magnitude and subtracts from one, then clamps to the "
            "unit interval. Clamping is what makes an overshoot past "
            "equilibrium report zero rather than a negative value, and the "
            "guard branch handles a zero initial displacement by returning the "
            "top of the range. The score is released together with the "
            "Lyapunov value, its derivative and the certificate, and is "
            "suppressed if the Lyapunov value is negative or the score falls "
            "outside the interval.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt closed-form solutions, damping analysis, or stability theory in the abstract. They recite a specific machine: a classifier selecting one of a plurality of closed forms from a computed damping ratio, a Lyapunov computer evaluating a candidate function over the system's states, a certificate module declaring stability only where that evaluation satisfies a stored condition, and a return scorer measuring the system's return under the certified form.",
            "The result is an improvement over selection by damping ratio alone. Choosing a form from the ratio yields a candidate with no evidence that the system it describes is stable, and a form that fails would be discovered only in operation; the Lyapunov evaluation runs before the form is used and the certificate is written, so stability is an established fact on the record rather than an assumption of the selection rule. The return score is computed against the certified form, so it describes that form specifically."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "With unit natural frequency, damping ratio one, unit initial "
            "displacement, zero initial velocity and elapsed time five, the "
            "selector chooses the critically damped branch, the closed form "
            "returns a position close to zero, and the return score is close "
            "to one. The Lyapunov value is positive, the derivative is "
            "non-positive because the damping ratio is positive, and the "
            "certificate is issued. Repeating with damping ratio zero selects "
            "the undamped branch, the position oscillates, the derivative is "
            "zero, and the certificate is withheld because the ratio is not "
            "positive, while the return score still reports how much of the "
            "displacement has been recovered at that instant.",
        ]),
    ],
    claims=[
        "A computer-implemented method for analysing a perturbed dynamical "
        "state, the method comprising: receiving an initial displacement, an "
        "initial velocity, a natural frequency, a damping ratio and an "
        "elapsed time; selecting a closed-form regime from the damping ratio, "
        "the regimes being an undamped regime, an underdamped regime, a "
        "critically damped regime and an overdamped regime; computing a "
        "position and a velocity at the elapsed time under the selected "
        "regime; computing a quadratic Lyapunov value as one half times the "
        "natural frequency squared times the position squared plus one half "
        "times the velocity squared; computing a Lyapunov time derivative as "
        "negative two times the damping ratio times the natural frequency "
        "times the velocity squared; and certifying stability when the damping "
        "ratio is positive and the Lyapunov time derivative is not positive.",
        "The method of claim 1, wherein the regime selection compares the "
        "damping ratio against zero and against one, so that the four regimes "
        "are distinguished without operator configuration.",
        "The method of claim 1, further comprising computing a return score as "
        "one minus an absolute value of the position at the elapsed time "
        "divided by an absolute value of the initial displacement, clamped to "
        "the interval from zero to one.",
        "The method of claim 3, further comprising verifying that the Lyapunov "
        "value is non-negative and that the return score lies in the stated "
        "interval, and suppressing the certificate when either verification "
        "fails.",
        "The method of claim 3, wherein when the initial displacement has zero "
        "magnitude the return score is set to the top of the interval rather "
        "than dividing by zero.",
        "The method of claim 1, wherein the position and the velocity are "
        "obtained from the selected closed form, so that no time-stepping loop "
        "is required to reach the elapsed time.",
        "The method of claim 1, further comprising reporting the certificate "
        "together with the damping ratio and the natural frequency under which "
        "it was issued, so the conditions of the certificate travel with it.",
        "A dynamical analysis system comprising a parameter receiver, a regime "
        "selector, an evaluator, a certificate unit and a scorer, configured "
        "to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for analysing a perturbed dynamical state "
              "are disclosed. A damping ratio selects one of four closed-form "
              "regimes without operator configuration, the position and "
              "velocity at an elapsed time are evaluated in that regime, a "
              "quadratic Lyapunov value and its time derivative are computed, "
              "stability is certified only when the damping ratio is positive "
              "and the derivative is non-positive, and a clamped return score "
              "is released with the certificate after bound verification."),
    embodiments=[
        "In an embodiment, the return score is evaluated at a plurality of "
        "elapsed times and the sequence of scores is reported, so that the "
        "trajectory of the return is visible rather than a single instant of "
        "it.",
        "In an embodiment, a target return score is supplied and the earliest "
        "elapsed time at which the score meets it is computed by bisection "
        "over the same closed form, giving a time-to-recovery figure without "
        "integration.",
        "In an embodiment, the certificate is cached with the damping ratio "
        "and natural frequency that produced it, so repeated analyses at the "
        "same parameters reuse the certificate while a changed parameter "
        "forces recomputation.",
    ],
    advantages=[
        "The regime is derived from the damping ratio, so a parameter change "
        "cannot leave the evaluator on the wrong closed form.",
        "Both certificate conditions are stated and checked together, rather "
        "than a stability assertion standing in for the derivative sign.",
        "The clamped return score is comparable across runs and handles the "
        "zero-displacement input without a division error.",
    ],
)


SPECS_G = [PA41, PA42, PA43, PA44, PA45]
