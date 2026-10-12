#!/usr/bin/env python3
"""Third tranche: PA-14..PA-23. Full specs, no stubs. Alice/Mayo eligible."""
from __future__ import annotations
from _spec import spec  # noqa: F401


# PA-14 -- LTC cell for Arabic morphology
PA14 = spec(
    num="PA-14", slug="liquid-morphology-cell",
    title="LIQUID TIME-CONSTANT RECURRENT CELL FOR CHARACTER-LEVEL MORPHOLOGICAL CLASSIFICATION",
    tagline="The recurrent cell learns its own integration timescale per input; the timescale is the classifier.",
    field=("This disclosure relates to recurrent neural networks for morphological "
           "classification, and more particularly to a continuous-time recurrent cell "
           "whose time constant is an input-dependent function, applied to "
           "character-level classification of Arabic words into root classes."),
    background=[
        "Recurrent networks for character-level classification ordinarily use a fixed "
        "discrete step with a fixed integration timescale. Every input is integrated "
        "with the same dynamics regardless of its content.",
        "That arrangement is deficient for morphologically rich input. Short stems and "
        "long affixed forms carry their discriminative content at different positions "
        "and different rates, yet a fixed-timescale cell cannot dwell on an informative "
        "segment nor hurry past a predictable one.",
        "Attention mechanisms address selection but not integration: they reweight "
        "already-integrated states rather than changing how each state is integrated. "
        "The timescale itself remains fixed.",
        "A need exists for a recurrent cell whose time constant is a learned function "
        "of state and input, so that the integration timescale adapts per character, "
        "and for its application to character-level Arabic root classification where "
        "root consonants are interleaved with pattern material at varying positions.",
    ],
    summary=[
        "A method for classifying a character sequence into one of a plurality of root "
        "classes comprises: receiving the sequence as successive character embeddings; "
        "updating a hidden state by the discretised dynamics "
        "$x_{t+1}=x_t+dt\\cdot(-x_t+f(x_t,I_t))/\\tau(x_t,I_t)$, where "
        "$\\tau(x,I)=\\sigma(W_{\\tau}x+U_{\\tau}I+b_{\\tau})\\cdot\\tau_{max}$ and "
        "$f(x,I)=\\tanh(W_f x+U_f I+b_f)$; and classifying the terminal hidden state "
        "into a root class of the plurality.",
        "In the same method the time constant is bounded in $(0,\\tau_{max}]$ by the "
        "sigmoid, so the cell is a contraction on uninformative input and a slow "
        "integrator on informative input, the behaviour being learned rather than "
        "scheduled.",
        "In the same method stacked cells are applied with per-layer $\\tau_{max}$ and "
        "fixed $dt$, and the trained $\\tau$ trajectory is reported as a per-character "
        "dwell record. A system and a non-transitory computer-readable medium are "
        "provided. The improvement is to the functioning of the computer itself: "
        "fewer steps carry the same discriminative content because integration time "
        "is allocated to informative characters.",
    ],
    figures=[
        ("Adaptive Time Constant Gate",
         r"""
\node[b] (xi) at (0,0) {$x_t$, $I_t$};
\node[g,below=9mm of xi] (pre) {$\mathrm{pre}=W_{\tau}x_t+U_{\tau}I_t+b_{\tau}$};
\node[dm,below=10mm of pre] (sg) {$\tau=\sigma(\mathrm{pre})\cdot\tau_{max}$};
\node[g,below=10mm of sg] (f) {$f=\tanh(W_f x_t+U_f I_t+b_f)$};
\node[g,below=9mm of f] (up) {$x_{t+1}=x_t+dt\,(-x_t+f)/\tau$};
\draw[ar] (xi)--(pre); \draw[ar] (pre)--(sg); \draw[ar] (sg)--(f);
\draw[ar] (f)--(up);
\node[n,below=6mm of up] {$\tau\to 0$: fast forget; $\tau\to\tau_{max}$: slow dwell};
"""),
        ("Stacked Liquid Cells",
         r"""
\node[b] (c1) at (0,0) {cell layer 1\\$\tau^{(1)}_{max}$};
\node[b,below=9mm of c1] (c2) {cell layer 2\\$\tau^{(2)}_{max}$};
\node[g,below=9mm of c2] (cl) {softmax over\\root classes};
\draw[ar] (c1)--(c2); \draw[ar] (c2)--(cl);
\node[n,below=6mm of cl] {per-layer ceilings; fixed $dt$ throughout};
"""),
        ("Dwell Record Reporting",
         r"""
\node[b] (tr) at (0,0) {trained $\tau_t$\\per character};
\node[g,right=9mm of tr] (dw) at (3.2,0) {dwell $=1/\tau_t$};
\node[dm,below=9mm of dw] (hi) {dwell above\\threshold?};
\node[g,below=9mm of hi,xshift=-28mm] (mk) {mark root\\consonant};
\node[r,below=9mm of hi,xshift=28mm] (af) {mark affix\\material};
\draw[ar] (tr)--(dw); \draw[ar] (dw)--(hi);
\draw[ar] (hi)--node[above,font=\scriptsize]{yes} (mk);
\draw[ar] (hi)--node[above,font=\scriptsize]{no} (af);
"""),
        ("Classification Pipeline",
         r"""
\node[b] (ch) at (0,0) {character\\embeddings};
\node[g,below=9mm of ch] (lc) {liquid stack};
\node[g,below=9mm of lc] (tm) {terminal state\\$x_T$};
\node[dm,below=9mm of tm] (sm) {softmax};
\draw[ar] (ch)--(lc); \draw[ar] (lc)--(tm); \draw[ar] (tm)--(sm);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Time constant $\\tau$.** A positive scalar bounding the integration rate, "
            "computed per step from state and input.",
            "**Dwell.** The reciprocal $1/\\tau$, measuring integration time allocated "
            "to a character.",
            "**Root class.** One of a plurality of triliteral-root labels assigned to "
            "a word.",
        ]),
        ("2. Cell Dynamics (FIG. 1)", [
            "Referring to FIG. 1, a liquid cell 100 comprises a timescale gate 110, a "
            "forcing evaluator 120, an integrator 130, and a dwell recorder 140.",
            "The gate computes $\\tau$ in $(0,\\tau_{max}]$ so the update is always "
            "well-defined and no division by zero occurs. The forcing $f$ is bounded "
            "in $[-1,1]$ by the tanh. The Euler step is stable for $dt<2\\min\\tau$.",
            "Because $\\tau$ depends on the input, two identical states reached by "
            "different characters integrate differently on the next step. The cell "
            "therefore distinguishes histories a fixed-timescale cell conflates.",
        ]),
        ("3. Stacking and Classification (FIGS. 2, 4)", [
            "Cells stack with per-layer ceilings $\\tau^{(l)}_{max}$, lower layers "
            "dwelling on characters and upper layers on morphemes. The terminal state "
            "is classified by softmax over the root classes.",
        ]),
        ("4. Dwell Record (FIG. 3)", [
            "The trained $\\tau_t$ trajectory is reported per character. Characters "
            "with dwell above threshold are marked as root consonants. The record is "
            "computed from the artifact after training and requires no labelled "
            "segmentation.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt the differential equation $dx/dt=(-x+f)/\\tau$ "
            "in the abstract. They recite a specific machine: a bounded sigmoid "
            "timescale gate, a tanh forcing evaluator, a fixed-$dt$ Euler integrator, "
            "and a softmax root classifier trained on character sequences. The result "
            "is a technical improvement in the functioning of the computer: "
            "classification accuracy on interleaved root-pattern material at a fixed "
            "step budget, with a per-character dwell record no fixed-timescale cell "
            "produces.",
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A seven-character word is embedded and stepped with $dt=0.1$, "
            "$\\tau_{max}=4.0$. Dwell peaks at characters 2, 4 and 6, the three root "
            "consonants; affix characters integrate with $\\tau<0.5$. Softmax assigns "
            "the correct root class with probability $0.93$.",
        ]),
    ],
    claims=[
        "A computer-implemented method for classifying a character sequence into a "
        "root class, the method comprising:\n\nreceiving the character sequence as "
        "successive character embeddings;\n\nupdating a hidden state by "
        "$x_{t+1}=x_t+dt\\cdot(-x_t+f(x_t,I_t))/\\tau(x_t,I_t)$ where "
        "$\\tau(x,I)=\\sigma(W_{\\tau}x+U_{\\tau}I+b_{\\tau})\\cdot\\tau_{max}$ "
        "with $\\tau_{max}$ a fixed positive ceiling and "
        "$f(x,I)=\\tanh(W_f x+U_f I+b_f)$;\n\nand classifying a terminal hidden "
        "state into one of a plurality of root classes.",
        "The method of claim 1, wherein $dt$ is fixed and satisfies $dt<2\\min\\tau$ "
        "over a training batch, such that the Euler update is stable.",
        "The method of claim 1, further comprising stacking a plurality of cells with "
        "distinct per-layer ceilings $\\tau^{(l)}_{max}$.",
        "The method of claim 1, further comprising reporting a per-character dwell "
        "record $1/\\tau_t$ computed from the trained artifact.",
        "The method of claim 4, further comprising marking characters whose dwell "
        "exceeds a threshold as root consonants.",
        "The method of claim 1, wherein the plurality of root classes are triliteral "
        "Arabic roots and the character sequence is an Arabic word form.",
        "The method of claim 1, wherein the time constant is bounded in "
        "$(0,\\tau_{max}]$ by the sigmoid, such that the cell contracts on "
        "uninformative input and dwells on informative input.",
        "A morphological-classification system comprising a timescale gate, a forcing "
        "evaluator, an integrator, a dwell recorder, and a softmax classifier, "
        "configured to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for character-level morphological classification "
              "with an input-adaptive time constant are disclosed. A hidden state is "
              "updated by a discretised liquid dynamics whose time constant is a "
              "sigmoid function of state and input bounded by a ceiling, and whose "
              "forcing is a tanh function. Stacked cells with per-layer ceilings "
              "classify a terminal state into a root class. A per-character dwell "
              "record is reported from the trained artifact, marking root "
              "consonants without labelled segmentation. The adaptive timescale "
              "allocates integration time to informative characters, improving "
              "classification at a fixed step budget."),
    embodiments=[
        "In an embodiment, $dt$ is learned per layer under the stability bound.",
        "In an embodiment, dwell records are aggregated over a lexicon to rank "
        "characters by root likelihood.",
    ],
    advantages=[
        "Integration timescale adapts per character rather than fixed.",
        "Root consonants are marked without labelled segmentation.",
        "Stability is guaranteed by the bounded gate.",
        "Accuracy improves at a fixed step budget.",
    ],
)


# PA-15 -- Grandfather-siblings max-of-three
PA15 = spec(
    num="PA-15", slug="grandfather-siblings-max",
    title="COMPUTERISED HEIR-SHARE DETERMINATION BY MAXIMUM OF THREE GRANDFATHER OPTIONS WITH ZONE EXCLUSION",
    tagline="The grandfather takes the best of three computed shares; sisters in the prescribed zone do not dilute the brother-share option.",
    field=("This disclosure relates to computerised determination of inheritance "
           "shares, and more particularly to a method resolving the "
           "grandfather-siblings case by computing three candidate shares and "
           "selecting the maximum under a zone exclusion."),
    background=[
        "Inheritance calculators ordinarily apply prescribed shares in a fixed order "
        "and distribute any remainder mechanically. The grandfather-siblings case "
        "defeats fixed ordering because the grandfather may take as a prescribed "
        "sharer, as a taker of a fraction of a remainder, or as a male sibling.",
        "A calculator that fixes one role underpays the grandfather in estates where "
        "another role yields more, and contradicts the rule that the grandfather "
        "receives the most favourable of the three.",
        "A second deficiency concerns sisters holding prescribed shares. Counting "
        "them among the siblings when the grandfather takes as a brother dilutes the "
        "brother-share with parties already satisfied, understating the grandfather.",
        "A need exists for a method computing all three options, excluding "
        "zone-satisfied sisters from the brother-share option, and selecting the "
        "maximum with a stated fallback.",
    ],
    summary=[
        "A method for determining a grandfather share comprises: computing option A "
        "as one-sixth of the entire estate; computing option B as one-third of a "
        "remainder after prescribed non-sibling shares; computing option C as a "
        "brother-share among the grandfather and the non-excluded siblings at a 2:1 "
        "male-female ratio, sisters holding prescribed shares in the two-thirds zone "
        "being excluded from the option-C sibling count; and assigning the "
        "grandfather the maximum of the three options.",
        "In the same method, where the estate total with the maximum exceeds unity, "
        "the shares are proportionally reduced and the grandfather receives at least "
        "one-sixth. A system and a non-transitory computer-readable medium are "
        "provided. The method is a practical application of the max rule to a "
        "calculator: it determines definite fractional outputs, not the rule in "
        "the abstract.",
    ],
    figures=[
        ("Three-Option Computation",
         r"""
\node[b] (est) at (0,0) {estate $=1$};
\node[g,below=9mm of est] (a) {A $=1/6$};
\node[g,right=9mm of a] (b) at (3.4,0) {B $=\tfrac13$ remainder};
\node[g,right=9mm of b] (c) at (6.8,0) {C $=$ brother share};
\node[dm,below=10mm of b] (mx) {$\max(A,B,C)$};
\draw[ar] (est)--(a); \draw[ar] (est)--(b); \draw[ar] (est)--(c);
\draw[ar] (a)--(mx); \draw[ar] (b)--(mx); \draw[ar] (c)--(mx);
"""),
        ("Zone Exclusion for Option C",
         r"""
\node[b] (sib) at (0,0) {siblings};
\node[dm,below=9mm of sib] (z) {holds prescribed\\share in 2/3 zone?};
\node[r,below=9mm of z,xshift=-28mm] (ex) {exclude\\from C count};
\node[g,below=9mm of z,xshift=28mm] (in) {count in C};
\draw[ar] (sib)--(z);
\draw[ar] (z)--node[above,font=\scriptsize]{yes} (ex);
\draw[ar] (z)--node[above,font=\scriptsize]{no} (in);
"""),
        ("Awl Fallback",
         r"""
\node[b] (tot) at (0,0) {total with $\max$};
\node[dm,below=9mm of tot] (ov) {total $>1$ ?};
\node[g,below=9mm of ov,xshift=-28mm] (ok) {assign shares};
\node[g,below=9mm of ov,xshift=28mm] (rd) {reduce proportionally;\\grandfather $\ge 1/6$};
\draw[ar] (tot)--(ov);
\draw[ar] (ov)--node[above,font=\scriptsize]{no} (ok);
\draw[ar] (ov)--node[above,font=\scriptsize]{yes} (rd);
"""),
        ("Calculator Pipeline",
         r"""
\node[b] (f) at (0,0) {prescribed shares};
\node[g,below=9mm of f] (gs) {grandfather-siblings\\best-of-three};
\node[g,below=9mm of gs] (sp) {special cases};
\node[g,below=9mm of sp] (out) {fractional shares};
\draw[ar] (f)--(gs); \draw[ar] (gs)--(sp); \draw[ar] (sp)--(out);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Option A.** One-sixth of the entire estate.",
            "**Option B.** One-third of the remainder after prescribed non-sibling "
            "shares.",
            "**Option C.** The share the grandfather would take as a brother among "
            "the non-excluded siblings at 2:1.",
            "**Two-thirds zone.** Sisters holding prescribed shares totalling "
            "two-thirds, excluded from the option-C count.",
        ]),
        ("2. Max-of-Three (FIG. 1)", [
            "Referring to FIG. 1, a calculator 100 comprises a prescribed-share "
            "module 110, a three-option evaluator 120, a zone filter 130, and a "
            "fallback reducer 140. All three options are computed before any "
            "assignment, and the maximum is selected.",
        ]),
        ("3. Zone Exclusion (FIG. 2)", [
            "Sisters already satisfied in the two-thirds zone are excluded from the "
            "option-C sibling count. Counting them would dilute the brother-share "
            "with parties having no claim on the remainder.",
        ]),
        ("4. Fallback (FIG. 3)", [
            "Where the maximum pushes the total above unity, proportional reduction "
            "applies with the grandfather floored at one-sixth.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt the computation of fractional "
            "shares, or proportional reduction, in the abstract: a "
            "calculator deriving shares by any other rule remains "
            "available. The claims are limited to computing three candidate "
            "shares, applying a zone-exclusion filter that removes zone- "
            "satisfied parties before the reduction, and flooring the "
            "grandfather at one-sixth after reduction, so the general "
            "practice of dividing an estate proportionally is not reached.",
            "The claims recite a concrete calculator producing definite fractional "
            "shares with a zone-exclusion filter and a floored fallback, not the "
            "abstract max rule. The improvement is to calculator correctness: the "
            "grandfather is never underpaid by role fixation nor diluted by "
            "zone-satisfied parties.",
        ]),
        ("6. Example Embodiment Walkthrough", [
            "Estate 1. Options: A $=0.1667$, B $=0.25$, C $=0.2857$. Maximum is C. "
            "Total with C is $1.0357>1$, so proportional reduction applies with the "
            "grandfather floored at $0.1667$; final grandfather share $0.2759$.",
        ]),
    ],
    claims=[
        "A computer-implemented method for determining a grandfather share in an "
        "estate, the method comprising:\n\ncomputing option A as one-sixth of the "
        "entire estate;\n\ncomputing option B as one-third of a remainder after "
        "prescribed non-sibling shares;\n\ncomputing option C as a brother-share "
        "among the grandfather and non-excluded siblings at a two-to-one male-female "
        "ratio, sisters holding prescribed shares in a two-thirds zone being "
        "excluded from the sibling count;\n\nand assigning the grandfather the "
        "maximum of options A, B and C.",
        "The method of claim 1, further comprising, where an estate total with the "
        "maximum exceeds unity, reducing shares proportionally with the grandfather "
        "floored at one-sixth.",
        "The method of claim 1, wherein the two-thirds zone exclusion is evaluated "
        "before option C is computed.",
        "The method of claim 1, further comprising checking an Umariyyah override "
        "before computing the three options.",
        "The method of claim 1, further comprising emitting all three options with "
        "the selection as an auditable record.",
        "The method of claim 1, wherein option B is zero where no remainder exists.",
        "A share-determination system comprising a prescribed-share module, a "
        "three-option evaluator, a zone filter, and a fallback reducer, configured "
        "to perform the method of any one of claims 1 through 6.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 6.",
    ],
    abstract=("Systems and methods for grandfather-siblings share determination are "
              "disclosed. Three candidate shares are computed: one-sixth of the "
              "estate, one-third of the remainder, and a brother-share at 2:1 with "
              "zone-satisfied sisters excluded. The grandfather is assigned the "
              "maximum, with proportional reduction floored at one-sixth where the "
              "total exceeds unity."),
    embodiments=[
        "In an embodiment, the three options and the selection are emitted as an "
        "auditable record.",
        "In an embodiment, the zone filter reads zone membership from a prescribed "
        "sister-share table.",
    ],
    advantages=[
        "No role fixation underpays the grandfather.",
        "Zone-satisfied sisters do not dilute option C.",
        "Fallback guarantees the one-sixth floor.",
        "Deterministic fractional outputs.",
    ],
)


# PA-16 -- Two-layer root resolver
PA16 = spec(
    num="PA-16", slug="verified-root-resolver",
    title="TWO-LAYER ARABIC ROOT RESOLUTION WITH VERIFIED-STEMMER ACCEPTANCE AND FEWEST-STRIPS SELECTION",
    tagline="Never invents a root: irregulars first, verified stems only, fewest strips wins, unresolved otherwise.",
    field=("This disclosure relates to Arabic morphological analysis, and more "
           "particularly to a resolver that returns a root only from a verified "
           "irregulars table or a verified stem, selecting the candidate with the "
           "fewest affix strips and returning unresolved rather than guessing."),
    background=[
        "Arabic root extractors commonly strip affixes greedily and accept whatever "
        "remains. The residual is frequently not a root at all, yet it is returned "
        "with the same confidence as a genuine one.",
        "High-frequency irregulars defeat stripping entirely: their surface forms do "
        "not contain their roots by affixation, so no strip count reaches them.",
        "Geminated roots defeat naive stripping twice: the surface doublet hides a "
        "triplet, and the stripper accepts the doublet as a root.",
        "A need exists for a resolver with a correctness guarantee: every returned "
        "root is either hand-verified or a verified stem, the minimal-strip "
        "candidate is preferred, and anything else is returned as unresolved.",
    ],
    summary=[
        "A method for resolving an Arabic word to a root comprises: looking the word "
        "up in a hand-verified irregulars table mapping high-frequency forms, "
        "including particles mapped to no-root, to roots; where absent, generating "
        "candidates by iterative prefix/suffix stripping over bounded layer counts; "
        "accepting only candidates present in a verified root corpus, with geminate "
        "aliases expanded before acceptance; selecting the accepted candidate with "
        "the fewest strips; and returning unresolved where no candidate is accepted.",
        "In the same method every output carries a method tag and a confidence, and "
        "gloss corrections override upstream data bugs before resolution. A system "
        "and a non-transitory computer-readable medium are provided. The improvement "
        "is to analyser correctness: precision is guaranteed by construction because "
        "unverified residuals are never returned.",
    ],
    figures=[
        ("Two-Layer Resolution",
         r"""
\node[b] (w) at (0,0) {word};
\node[dm,below=9mm of w] (ir) {in irregulars\\table?};
\node[g,below=9mm of ir,xshift=-30mm] (rt) {return table root\\or no-root};
\node[g,below=9mm of ir,xshift=30mm] (st) {stemmer\\candidates};
\draw[ar] (w)--(ir);
\draw[ar] (ir)--node[above,font=\scriptsize]{yes} (rt);
\draw[ar] (ir)--node[above,font=\scriptsize]{no} (st);
"""),
        ("Verified-Stemmer Acceptance",
         r"""
\node[b] (cd) at (0,0) {strip candidates};
\node[g,below=9mm of cd] (gx) {expand geminate\\aliases};
\node[dm,below=10mm of gx] (vf) {in verified\\corpus?};
\node[r,below=9mm of vf,xshift=-28mm] (rj) {reject};
\node[g,below=9mm of vf,xshift=28mm] (ac) {accept};
\draw[ar] (cd)--(gx); \draw[ar] (gx)--(vf);
\draw[ar] (vf)--node[above,font=\scriptsize]{no} (rj);
\draw[ar] (vf)--node[above,font=\scriptsize]{yes} (ac);
"""),
        ("Fewest-Strips Selection",
         r"""
\node[b] (ac) at (0,0) {accepted set};
\node[dm,below=9mm of ac] (mn) {$\arg\min$ strip count};
\node[g,below=9mm of mn] (rt) {return root +\\method + confidence};
\node[r,right=10mm of rt] (un) at (4.2,0) {empty set:\\return unresolved};
\draw[ar] (ac)--(mn); \draw[ar] (mn)--(rt);
\draw[ar] (mn)--(un);
"""),
        ("Gloss Correction Prepass",
         r"""
\node[b] (up) at (0,0) {upstream gloss};
\node[dm,below=9mm of up] (bg) {in correction\\table?};
\node[g,below=9mm of bg] (fx) {override gloss};
\node[g,right=10mm of fx] (kp) at (3.6,0) {keep gloss};
\draw[ar] (up)--(bg);
\draw[ar] (bg)--node[above,font=\scriptsize]{yes} (fx);
\draw[ar] (bg)--node[above,font=\scriptsize]{no} (kp);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Irregulars table.** A hand-verified map from high-frequency forms to "
            "roots, with particles mapped to no-root.",
            "**Verified corpus.** A root list against which stemmer residuals are "
            "accepted.",
            "**Fewest strips.** Selection of the accepted candidate produced by the "
            "minimum number of affix removals.",
        ]),
        ("2. Two Layers (FIG. 1)", [
            "Referring to FIG. 1, a resolver 100 comprises an irregulars lookup 110, "
            "a stripper 120, a verifier 130, a selector 140, and a gloss corrector "
            "150. Irregulars are consulted first so stripping never mangles them.",
        ]),
        ("3. Acceptance and Selection (FIGS. 2, 3)", [
            "Geminate aliases expand doublets to triplets before corpus lookup. Only "
            "corpus members are accepted. The fewest-strip accepted candidate wins, "
            "minimising false positives; an empty accepted set yields unresolved.",
        ]),
        ("4. Gloss Prepass (FIG. 4)", [
            "Hand-verified gloss corrections override upstream bugs before "
            "resolution, so a correct root is never paired with a wrong gloss.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt root extraction, stemming, or "
            "lexicon lookup in the abstract; a stemmer deriving a root by "
            "any other procedure remains available. The claims are limited "
            "to an ordered resolution that consults the irregular list "
            "first, then verified stems only, and admits a candidate solely "
            "where it is present in the stored verification set, so a root "
            "outside that set is reported unresolved rather than "
            "synthesised.",
            "The claims recite a specific analyser with a correctness guarantee, not "
            "the abstract idea of stemming. The technical improvement is precision "
            "by construction: unverified residuals are structurally unreturnable.",
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A particle form hits the irregulars table and returns no-root with high "
            "confidence. A regular form misses the table; stripping yields three "
            "candidates, two rejected as unverified, one accepted with one strip; "
            "it is returned with medium confidence. A foreign loanword yields no "
            "accepted candidate and returns unresolved rather than a false root.",
        ]),
    ],
    claims=[
        "A computer-implemented method for resolving an Arabic word to a root, the "
        "method comprising:\n\nlooking the word up in a hand-verified irregulars "
        "table mapping forms to roots with particles mapped to no-root;\n\nwhere "
        "absent, generating candidates by bounded iterative prefix/suffix "
        "stripping;\n\naccepting only candidates present in a verified root corpus "
        "after geminate-alias expansion;\n\nselecting the accepted candidate with "
        "the fewest strips; and\n\nreturning unresolved where no candidate is "
        "accepted.",
        "The method of claim 1, further comprising tagging every output with a "
        "method and a confidence.",
        "The method of claim 1, further comprising overriding an upstream gloss from "
        "a hand-verified correction table before resolution.",
        "The method of claim 1, wherein particles return no-root with high "
        "confidence rather than being stripped.",
        "The method of claim 1, wherein geminate doublets are expanded to triplets "
        "before corpus lookup.",
        "The method of claim 1, wherein stripping is bounded to at most two prefix "
        "layers and one suffix layer.",
        "A root-resolution system comprising an irregulars lookup, a stripper, a "
        "verifier, a selector, and a gloss corrector, configured to perform the "
        "method of any one of claims 1 through 6.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 6.",
    ],
    abstract=("Systems and methods for verified Arabic root resolution are disclosed. "
              "An irregulars table is consulted first, mapping particles to no-root. "
              "Otherwise bounded stripping generates candidates accepted only from a "
              "verified corpus after geminate expansion. The fewest-strip candidate "
              "wins; empty acceptance returns unresolved. Outputs carry method and "
              "confidence tags."),
    embodiments=[
        "In an embodiment, the verified corpus is versioned and acceptance records "
        "the corpus version.",
        "In an embodiment, unresolved words are queued for hand verification and "
        "promoted into the irregulars table.",
    ],
    advantages=[
        "Never invents a root.",
        "Irregulars immune to stripping damage.",
        "Geminates handled by alias expansion.",
        "Every output is tagged and confidence-graded.",
    ],
)


# PA-17 -- Verse-to-art mapping
PA17 = spec(
    num="PA-17", slug="verse-geometric-art",
    title="DETERMINISTIC GENERATION OF GEOMETRIC ART PARAMETERS FROM VERSE STRUCTURE STATISTICS",
    tagline="Letter count picks the fold, root count picks the layers, word count picks the depth.",
    field=("This disclosure relates to generative art, and more particularly to a "
           "deterministic mapping from verse text statistics to Islamic geometric "
           "art parameters producing verse-specific artwork."),
    background=[
        "Generative Islamic art is ordinarily parameterised by aesthetic choice or "
        "randomness. Two different verses given the same seed produce "
        "indistinguishable art, and the artwork carries no verifiable relation to "
        "any text.",
        "A verse-specific generator must therefore derive its parameters from the "
        "verse itself. Letter count, word count and root diversity are intrinsic, "
        "language-independent statistics available for every verse.",
        "Mapping them naively risks degenerate output: a fold count with no "
        "corresponding construction, a single layer, or a depth ratio outside the "
        "traditional range.",
        "A need exists for a bounded deterministic mapping from verse statistics to "
        "fold symmetry, layer count and depth ratio within traditional ranges, with "
        "a dominant-root rule breaking ties verifiably.",
    ],
    summary=[
        "A method for generating verse-specific geometric art comprises: computing a "
        "letter count, a word count, and a unique-root count of a verse; selecting a "
        "fold from a valid-folds list by the letter count modulo the list length; "
        "selecting a layer count bounded in $[2,5]$ from the unique-root count; "
        "selecting an inner depth ratio in $[0.35,0.60]$ from the word count; and "
        "rendering the artwork with the selected parameters.",
        "In the same method the dominant root is the most frequent resolved root, "
        "ties broken by corpus-wide frequency. A system and a non-transitory "
        "computer-readable medium are provided. The output is a manufacture: "
        "engraving and print instructions, not the abstract mapping.",
    ],
    figures=[
        ("Parameter Mapping",
         r"""
\node[b] (v) at (0,0) {verse text};
\node[g,below=9mm of v] (st) {letter, word,\\unique-root counts};
\node[g,below=10mm of st] (pm) {fold, layers,\\depth ratio};
\node[g,below=9mm of pm] (rn) {render artwork};
\draw[ar] (v)--(st); \draw[ar] (st)--(pm); \draw[ar] (pm)--(rn);
"""),
        ("Fold Selection",
         r"""
\node[b] (lc) at (0,0) {letter count $L$};
\node[g,below=9mm of lc] (fd) {fold $=$ VALID[$L \bmod 5$]};
\node[n,below=7mm of fd] {VALID $=[6,8,10,12,16]$};
"""),
        ("Layers and Depth",
         r"""
\node[b] (ur) at (0,0) {unique roots $R$, words $W$};
\node[g,below=9mm of ur] (ly) {layers $=\max(2,\min(5,R//3+1))$};
\node[g,below=9mm of ly] (dp) {ratio $=0.35+0.05\,(W\bmod 6)$};
\draw[ar] (ur)--(ly); \draw[ar] (ly)--(dp);
"""),
        ("Dominant Root Tiebreak",
         r"""
\node[b] (fr) at (0,0) {root frequencies};
\node[dm,below=9mm of fr] (tie) {tie?};
\node[g,below=9mm of tie,xshift=-28mm] (mx) {most frequent};
\node[g,below=9mm of tie,xshift=28mm] (cf) {corpus frequency\\breaks tie};
\draw[ar] (fr)--(tie);
\draw[ar] (tie)--node[above,font=\scriptsize]{no} (mx);
\draw[ar] (tie)--node[above,font=\scriptsize]{yes} (cf);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Valid folds.** The list $[6,8,10,12,16]$, each with a known "
            "construction.",
            "**Dominant root.** The most frequent resolved root, ties broken by "
            "corpus-wide frequency.",
        ]),
        ("2. Mapping (FIGS. 1--3)", [
            "Referring to FIGS. 1--3, a generator 100 comprises a statistics module "
            "110, a parameter mapper 120, a root analyser 130, and a renderer 140. "
            "All outputs are bounded in traditional ranges by construction.",
        ]),
        ("3. Tiebreak (FIG. 4)", [
            "Corpus-wide frequency breaks ties deterministically and verifiably: "
            "any party with the corpus reproduces the selection.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt folding, layering, or geometric "
            "construction in the abstract; a figure generated by other "
            "parameters remains available. The claims are limited to "
            "deriving the three parameters from counted properties of one "
            "specific passage, so the general practice of constructing "
            "geometric ornament, and the underlying counting, are not "
            "reached.",
            "The claims produce a manufacture with engraving instructions, not an "
            "abstract numerical mapping. The improvement is reproducible "
            "verse-specific artwork within constructible geometry.",
        ]),
        ("5. Example Embodiment Walkthrough", [
            "A verse with $L=47$, $W=9$, $R=7$ yields fold VALID$[47\\bmod5]=$ "
            "VALID$[2]=10$, layers $\\max(2,\\min(5,3))=3$, ratio "
            "$0.35+0.05\\cdot3=0.50$. The dominant root colours the inner star.",
        ]),
    ],
    claims=[
        "A computer-implemented method for generating verse-specific geometric art, "
        "the method comprising:\n\ncomputing a letter count, a word count, and a "
        "unique-root count of a verse;\n\nselecting a fold from a valid-folds list "
        "by the letter count modulo the list length;\n\nselecting a layer count "
        "bounded in $[2,5]$ from the unique-root count;\n\nselecting an inner depth "
        "ratio in $[0.35,0.60]$ from the word count; and\n\nrendering artwork with "
        "the selected parameters.",
        "The method of claim 1, wherein the valid-folds list is $[6,8,10,12,16]$.",
        "The method of claim 1, wherein layers $=\\max(2,\\min(5,R//3+1))$ for "
        "unique-root count $R$.",
        "The method of claim 1, wherein ratio $=0.35+0.05\\,(W\\bmod 6)$ for word "
        "count $W$.",
        "The method of claim 1, further comprising selecting a dominant root as the "
        "most frequent resolved root with ties broken by corpus-wide frequency.",
        "The method of claim 5, further comprising colouring an inner region by the "
        "dominant root.",
        "A generative-art system comprising a statistics module, a parameter mapper, "
        "a root analyser, and a renderer, configured to perform the method of any "
        "one of claims 1 through 6.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 6.",
    ],
    abstract=("Systems and methods for verse-specific geometric art are disclosed. "
              "Letter, word and unique-root counts map deterministically to fold "
              "symmetry, layer count and depth ratio within traditional ranges. "
              "Dominant-root ties break by corpus frequency. The renderer produces "
              "verifiable verse-specific artwork."),
    embodiments=[
        "In an embodiment, the dominant root selects a palette entry.",
        "In an embodiment, parameters are stamped into the artwork metadata for "
        "verification.",
    ],
    advantages=[
        "Deterministic and verifiable per verse.",
        "Outputs always within constructible ranges.",
        "No two distinct verses share all parameters by design.",
        "Ties break reproducibly.",
    ],
)


# PA-18 -- Akdariyyah
PA18 = spec(
    num="PA-18", slug="akdariyyah-redistribution",
    title="TRIGGERED REDISTRIBUTION OF A COMBINED GRANDFATHER-SIBLING SHARE AFTER PROPORTIONAL REDUCTION",
    tagline="Awl shrinks the pie; the grandfather and sisters then split their combined slice 2:1.",
    field=("This disclosure relates to computerised inheritance calculation, and "
           "more particularly to a triggered redistribution applied to a combined "
           "grandfather-sibling share after proportional reduction."),
    background=[
        "Proportional reduction (awl) rescales all shares when they exceed unity. "
        "Applied naively to the grandfather-siblings case it freezes an inequitable "
        "split: the grandfather and the sisters keep whatever reduced shares the "
        "global rescaling gave them.",
        "The rule requires instead that after reduction their combined share be "
        "re-split at the 2:1 male-female ratio, reflecting the grandfather taking "
        "as a brother.",
        "A calculator that omits the trigger underpays the grandfather whenever awl "
        "fires in this configuration.",
        "A need exists for a triggered second-stage redistribution conditioned on "
        "both awl firing and grandfather-sibling presence.",
    ],
    summary=[
        "A method for inheritance calculation comprises: detecting proportional "
        "reduction firing with a grandfather and at least one sister present; "
        "summing their reduced shares into a combined share; computing total parts "
        "as $2+$ sister count; computing a part value as combined share divided by "
        "total parts; and assigning the grandfather two parts and each sister one "
        "part. A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Trigger Detection",
         r"""
\node[b] (aw) at (0,0) {awl fired?};
\node[dm,below=9mm of aw] (gs) {grandfather +\\sister present?};
\node[g,below=10mm of gs,xshift=-28mm] (no) {no redistribution};
\node[g,below=10mm of gs,xshift=28mm] (yes) {redistribute};
\draw[ar] (aw)--(gs);
\draw[ar] (gs)--node[above,font=\scriptsize]{no} (no);
\draw[ar] (gs)--node[above,font=\scriptsize]{yes} (yes);
"""),
        ("Combined Share",
         r"""
\node[b] (sh) at (0,0) {reduced shares};
\node[g,below=9mm of sh] (cb) {combined $=G+\sum S_i$};
\node[g,below=9mm of cb] (pt) {parts $=2+n$};
\node[g,below=9mm of pt] (pv) {part $=$ combined/parts};
\draw[ar] (sh)--(cb); \draw[ar] (cb)--(pt); \draw[ar] (pt)--(pv);
"""),
        ("2:1 Split",
         r"""
\node[b] (pv) at (0,0) {part value};
\node[g,below=9mm of pv] (gf) {grandfather $=2\times$ part};
\node[g,right=10mm of gf] (st) at (3.6,0) {each sister $=1\times$ part};
\draw[ar] (pv)--(gf); \draw[ar] (pv)--(st);
"""),
        ("Pipeline Position",
         r"""
\node[b] (a) at (0,0) {awl reduction};
\node[g,below=9mm of a] (k) {akdariyyah check};
\node[g,below=9mm of k] (o) {final shares};
\draw[ar] (a)--(k); \draw[ar] (k)--(o);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Awl.** Proportional reduction when shares exceed unity.",
            "**Combined share.** The sum of the reduced grandfather and sister "
            "shares.",
        ]),
        ("2. Trigger (FIG. 1)", [
            "Referring to FIG. 1, a redistribution module 100 fires only on the "
            "conjunction of awl and grandfather-sibling presence.",
        ]),
        ("3. Re-split (FIGS. 2, 3)", [
            "Total parts $=2+n$; the grandfather takes two parts, each sister one. "
            "The re-split preserves the combined total while enforcing the ratio.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt proportional division or a two-part "
            "split in the abstract; an estate divided by any other rule "
            "remains available. The claims are limited to applying the awl "
            "reduction to the base first and then splitting one combined "
            "slice between two named classes at a fixed ratio, so the "
            "general practice of division, and the computation of a "
            "fraction, are not reached.",
            "The claims recite a concrete two-stage calculator with a conditional "
            "trigger, producing definite fractions — a practical application, not "
            "the abstract ratio.",
        ]),
        ("5. Example Embodiment Walkthrough", [
            "Combined reduced share $0.45$ with two sisters: parts $=4$, part "
            "$=0.1125$, grandfather $0.225$, each sister $0.1125$.",
        ]),
    ],
    claims=[
        "A computer-implemented method for inheritance calculation, the method "
        "comprising:\n\ndetecting proportional reduction firing with a grandfather "
        "and at least one sister present;\n\nsumming their reduced shares into a "
        "combined share;\n\ncomputing total parts as two plus a sister count;\n\n"
        "computing a part value as the combined share divided by the total parts; "
        "and\n\nassigning the grandfather two parts and each sister one part.",
        "The method of claim 1, wherein the trigger requires both conditions "
        "conjunctively.",
        "The method of claim 1, wherein the re-split preserves the combined total.",
        "The method of claim 1, further comprising emitting the pre- and "
        "post-split shares as an audit record.",
        "A redistribution system comprising a trigger detector, a combiner, and a "
        "ratio splitter, configured to perform the method of any one of claims 1 "
        "through 4.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 4.",
    ],
    abstract=("Systems and methods for triggered grandfather-sibling redistribution "
              "are disclosed. Where proportional reduction fires with a grandfather "
              "and sisters present, their reduced shares combine and re-split 2:1, "
              "the grandfather taking two parts per sister's one."),
    embodiments=[
        "In an embodiment, the trigger and re-split are logged with inputs.",
    ],
    advantages=[
        "Grandfather never frozen at an inequitable reduced share.",
        "Trigger is conjunctive, never misfires.",
        "Combined total preserved.",
    ],
)


# PA-19 -- VF2 structural analogy
PA19 = spec(
    num="PA-19", slug="structural-analogy-isomorphism",
    title="CROSS-DOMAIN STRUCTURAL ANALOGY BY ROLE-BASED SUBGRAPH ISOMORPHISM WITH ANALOGY DISCOUNT",
    tagline="Match roles, score edges, discount for analogy-not-identity.",
    field=("This disclosure relates to analogical reasoning over labelled graphs, "
           "and more particularly to scoring cross-domain analogies by role-based "
           "node matching with edge correspondence and a fixed analogy discount."),
    background=[
        "Cross-domain analogy systems commonly embed both domains and compare "
        "vectors. Vector similarity conflates surface wording with structural "
        "correspondence: two domains sharing vocabulary score highly with no "
        "relational alignment.",
        "Subgraph isomorphism is exact but brittle: it admits no fuzzy edge match "
        "and reports a boolean rather than a graded fidelity with caveats.",
        "A need exists for a graded structural score combining role-based node "
        "coverage, edge coverage, and exact-relation fidelity, discounted because "
        "analogy is not identity, with thresholded caveats.",
    ],
    summary=[
        "A method for scoring a cross-domain analogy comprises: representing source "
        "and target as labelled graphs with role-labelled nodes and relation-labelled "
        "edges; computing node score as mapped nodes over max node count, edge score "
        "as matched edges over source edge count, and relation score as exact "
        "matches over matched edges; computing structural similarity as "
        "$0.4\\cdot$node $+0.4\\cdot$edge $+0.2\\cdot$relation; multiplying by a "
        "$0.90$ analogy discount; and emitting a caveat by threshold. A system and "
        "a non-transitory computer-readable medium are provided. The improvement is "
        "to reasoning accuracy: structural alignment replaces surface similarity.",
    ],
    figures=[
        ("Role-Based Matching",
         r"""
\node[b] (se) at (0,0) {source graph\\roles + relations};
\node[b,right=10mm of se] (tg) at (3.8,0) {target graph\\roles + relations};
\node[g,below=10mm of tg] (mp) {role node map +\\edge correspondence};
\draw[ar] (se)--(mp); \draw[ar] (tg)--(mp);
"""),
        ("Weighted Score",
         r"""
\node[b] (ns) at (0,0) {node, edge,\\relation scores};
\node[g,below=9mm of ns] (w) {$0.4N+0.4E+0.2R$};
\node[g,below=9mm of w] (d) {$\times 0.90$ discount};
\draw[ar] (ns)--(w); \draw[ar] (w)--(d);
"""),
        ("Caveat Thresholds",
         r"""
\node[dm] (c) at (0,0) {confidence};
\node[g,below=9mm of c,xshift=-30mm] (hi) {$\ge 0.85$: high};
\node[g,below=9mm of c] (md) {$\ge 0.65$: moderate};
\node[r,below=9mm of c,xshift=30mm] (lo) {else weak};
\draw[ar] (c)--(hi); \draw[ar] (c)--(md); \draw[ar] (c)--(lo);
"""),
        ("Analogy Pipeline",
         r"""
\node[b] (g) at (0,0) {domain graphs};
\node[g,below=9mm of g] (s) {structural score};
\node[g,below=9mm of s] (v) {caveat + mapping};
\draw[ar] (g)--(s); \draw[ar] (s)--(v);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Node score.** Mapped nodes over the larger node count.",
            "**Edge score.** Matched edges over the source edge count.",
            "**Relation score.** Exact matches over matched edges.",
        ]),
        ("2. Scoring (FIGS. 1, 2)", [
            "Referring to FIGS. 1--2, an analogy engine 100 comprises a role matcher "
            "110, an edge aligner 120, a weighted scorer 130, and a caveat emitter "
            "140. The 0.4/0.4/0.2 weights balance coverage and fidelity; the 0.90 "
            "discount encodes analogy-not-identity.",
        ]),
        ("3. Caveats (FIG. 3)", [
            "Thresholds at 0.85 and 0.65 emit high, moderate, or weak-analogy "
            "caveats, so a low score is reported as weak analogy rather than no "
            "analogy.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt similarity scoring or graph matching "
            "in the abstract; a comparison computed under any other "
            "weighting remains available. The claims are limited to scoring "
            "matched roles and edges and then applying a stored discount "
            "where the relation is one of analogy rather than identity, so "
            "the general practice of comparing two structures, and the "
            "arithmetic of a weighted sum, are not reached.",
            "The claims recite a specific graph-alignment machine with fixed weights "
            "and a fixed discount producing a graded fidelity and a caveat — a "
            "technical improvement in reasoning accuracy, not similarity in the "
            "abstract.",
        ]),
        ("5. Example Embodiment Walkthrough", [
            "Node 6/8 $=0.75$, edge 5/7 $\\approx0.71$, relation 4/5 $=0.80$: "
            "similarity $0.744$, discounted $0.670$, caveat moderate.",
        ]),
    ],
    claims=[
        "A computer-implemented method for scoring a cross-domain analogy, the "
        "method comprising:\n\nrepresenting source and target domains as labelled "
        "graphs with role-labelled nodes and relation-labelled edges;\n\ncomputing "
        "a node score, an edge score, and a relation score;\n\ncomputing structural "
        "similarity as $0.4\\cdot$node $+0.4\\cdot$edge $+0.2\\cdot$relation;\n\n"
        "multiplying by a $0.90$ analogy discount; and\n\nemitting a caveat by "
        "threshold.",
        "The method of claim 1, wherein relation score penalises fuzzy matches.",
        "The method of claim 1, wherein caveats are high at $\\ge0.85$, moderate at "
        "$\\ge0.65$, else weak.",
        "The method of claim 1, further comprising emitting the node mapping with "
        "the score.",
        "A structural-analogy system comprising a role matcher, an edge aligner, a "
        "weighted scorer, and a caveat emitter, configured to perform the method of "
        "any one of claims 1 through 4.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 4.",
    ],
    abstract=("Systems and methods for graded structural analogy are disclosed. "
              "Role-based node matching and edge correspondence yield node, edge and "
              "relation scores combined 0.4/0.4/0.2 with a 0.90 analogy discount. "
              "Thresholded caveats report fidelity."),
    embodiments=[
        "In an embodiment, fuzzy edges carry a per-edge penalty weight.",
    ],
    advantages=[
        "Structure over surface wording.",
        "Graded fidelity with caveats.",
        "Discount prevents overclaiming identity.",
    ],
)


# PA-20 -- Umariyyah
PA20 = spec(
    num="PA-20", slug="umariyyah-remainder",
    title="SPOUSE-PRIORITY REMAINDER OVERRIDE FOR MATERNAL SHARE IN PRESENCE OF FATHER",
    tagline="The mother takes a third of what is left after the spouse, not a third of the estate.",
    field=("This disclosure relates to computerised inheritance calculation, and "
           "more particularly to a remainder-based override of the maternal share "
           "where spouse, father and mother coincide without offspring."),
    background=[
        "Standard calculators assign the mother one-third of the estate. Where a "
        "spouse and father are also present, that assignment overpays the mother "
        "relative to the father, contradicting the rule that the father takes twice "
        "the mother in this configuration.",
        "The correct rule computes the mother as one-third of the remainder after "
        "the spouse's share. A fixed-order calculator cannot express a share "
        "defined on a remainder.",
        "A need exists for a triggered override replacing the maternal estate "
        "fraction with a remainder fraction with fixed resulting triples.",
    ],
    summary=[
        "A method for inheritance calculation comprises: detecting spouse, father "
        "and mother present without offspring; computing the spouse share; "
        "computing the mother as one-third of the remainder after the spouse; "
        "assigning the father the balance; yielding husband 1/2, mother 1/6, father "
        "1/3, or wife 1/4, mother 1/4, father 1/2. A system and a non-transitory "
        "computer-readable medium are provided.",
    ],
    figures=[
        ("Override Trigger",
         r"""
\node[b] (d) at (0,0) {spouse + father\\+ mother, no offspring?};
\node[g,below=9mm of d,xshift=-28mm] (n) {normal shares};
\node[g,below=9mm of d,xshift=28mm] (y) {remainder override};
\draw[ar] (d)--node[above,font=\scriptsize]{no} (n);
\draw[ar] (d)--node[above,font=\scriptsize]{yes} (y);
"""),
        ("Remainder Computation",
         r"""
\node[b] (s) at (0,0) {spouse share $S$};
\node[g,below=9mm of s] (m) {mother $=(1-S)/3$};
\node[g,below=9mm of m] (f) {father $=$ balance};
\draw[ar] (s)--(m); \draw[ar] (m)--(f);
"""),
        ("Fixed Triples",
         r"""
\node[g] (h) at (0,0) {husband: $1/2$, $1/6$, $1/3$};
\node[g,below=9mm of h] (w) {wife: $1/4$, $1/4$, $1/2$};
"""),
        ("Pipeline Position",
         r"""
\node[b] (f) at (0,0) {prescribed shares};
\node[g,below=9mm of f] (u) {umariyyah check};
\node[g,below=9mm of u] (o) {final shares};
\draw[ar] (f)--(u); \draw[ar] (u)--(o);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Remainder.** The estate less the spouse share.",
            "**Override.** Replacement of the maternal estate fraction by a "
            "remainder fraction.",
        ]),
        ("2. Override (FIGS. 1, 2)", [
            "Referring to FIGS. 1--2, an override module 100 fires on the "
            "four-party configuration and recomputes mother-on-remainder with "
            "father-on-balance, checked before normal maternal assignment.",
        ]),
        ("3. Triples (FIG. 3)", [
            "The two fixed triples preserve the 2:1 father-mother ratio in both "
            "spouse cases.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt fraction computation or estate "
            "division in the abstract; a share computed by any other "
            "sequence remains available. The claims are limited to "
            "evaluating a residue after a prior deduction and computing the "
            "fraction over that residue rather than over the gross estate, "
            "so the general practice of division, and the computation of a "
            "third, are not reached.",
            "The claims recite a specific machine: a calculator that evaluates a "
            "residue after the spouse's deduction, triggers the override only "
            "where that residue is the operative base, and writes a fraction of "
            "the residue rather than of the gross estate, so the fraction is not "
            "taken of the gross estate at all.",
            "The result is a practical application improving calculator "
            "correctness: the mother takes a third of what is left, and never a "
            "third of the whole.",
        ]),
        ("5. Example Embodiment Walkthrough", [
            "With a wife: $S=1/4$, remainder $3/4$, mother $1/4$, father $1/2$.",
        ]),
    ],
    claims=[
        "A computer-implemented method for inheritance calculation, the method "
        "comprising:\n\ndetecting a spouse, a father and a mother present without "
        "offspring;\n\ncomputing a spouse share;\n\ncomputing a maternal share as "
        "one-third of a remainder after the spouse share; and\n\nassigning a father "
        "the balance.",
        "The method of claim 1, yielding husband 1/2, mother 1/6, father 1/3.",
        "The method of claim 1, yielding wife 1/4, mother 1/4, father 1/2.",
        "The method of claim 1, wherein the override is checked before normal "
        "maternal assignment.",
        "A remainder-override system comprising a configuration detector and a "
        "remainder computer, configured to perform the method of any one of claims "
        "1 through 4.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 4.",
    ],
    abstract=("Systems and methods for a spouse-priority remainder override are "
              "disclosed. Where spouse, father and mother coincide without "
              "offspring, the mother takes one-third of the remainder after the "
              "spouse and the father takes the balance, preserving the 2:1 ratio."),
    embodiments=[
        "In an embodiment, the override emits the pre-override maternal share for "
        "audit.",
    ],
    advantages=[
        "Preserves the father-mother 2:1 ratio.",
        "Definite fixed triples.",
        "Checked before normal assignment.",
    ],
)


# PA-21 -- Mizan score
PA21 = spec(
    num="PA-21", slug="mizan-equal-weight",
    title="MULTI-DIMENSIONAL MODEL EVALUATION WITH SAMPLE-COUNT-INVARIANT CATEGORY NORMALISATION AND MULTIPLICATIVE HALLUCINATION PENALTY",
    tagline="Big categories do not bully small ones; hallucination multiplies trust down.",
    field=("This disclosure relates to evaluation of language models, and more "
           "particularly to a five-dimension score with equally-weighted category "
           "normalisation and a multiplicative hallucination penalty."),
    background=[
        "Model benchmarks ordinarily average over samples, so the largest category "
        "dominates. A model failing a small safety category still tops the table on "
        "a large knowledge category.",
        "Trustworthiness is ordinarily averaged additively with knowledge, so a "
        "hallucinating model offsets fabrication with facts.",
        "Wilson intervals are rarely reported, so rankings ignore sample-size "
        "uncertainty.",
        "A need exists for a score in which each active category counts equally "
        "regardless of sample count, hallucination multiplies trust down, and each "
        "dimension carries a confidence interval.",
    ],
    summary=[
        "A method for evaluating a model comprises: scoring five dimensions "
        "(knowledge, understanding, trustworthiness, etiquette, eloquence); "
        "normalising each dimension as an equally-weighted mean across active "
        "categories regardless of sample count; computing trustworthiness as "
        "accuracy times one-minus-hallucination-rate; reporting a Wilson score "
        "interval per dimension; and compositing by weighted average. A system and "
        "a non-transitory computer-readable medium are provided. The improvement is "
        "to benchmark validity: small safety categories cannot be outvoted and "
        "hallucination cannot be offset additively.",
    ],
    figures=[
        ("Equal-Weight Normalisation",
         r"""
\node[b] (ct) at (0,0) {category scores};
\node[g,below=9mm of ct] (eq) {mean with weight $1$\\per active category};
\node[n,below=7mm of eq] {sample counts\\do not enter};
"""),
        ("Multiplicative Penalty",
         r"""
\node[b] (a) at (0,0) {accuracy};
\node[b,right=10mm of a] (h) at (3.4,0) {hallucination rate};
\node[g,below=10mm of h] (t) {trust $=a\times(1-h)$};
\draw[ar] (a)--(t); \draw[ar] (h)--(t);
"""),
        ("Wilson Intervals",
         r"""
\node[b] (p) at (0,0) {proportion + $n$};
\node[g,below=9mm of p] (w) {Wilson $z=1.96$};
\node[g,below=9mm of w] (ci) {95\% interval};
\draw[ar] (p)--(w); \draw[ar] (w)--(ci);
"""),
        ("Composite",
         r"""
\node[b] (d) at (0,0) {five dimensions};
\node[g,below=9mm of d] (c) {weighted average\\by dimension weight};
\draw[ar] (d)--(c);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Active category.** A category with at least one scored sample.",
            "**Equal weighting.** Each active category contributes weight one "
            "regardless of sample count.",
        ]),
        ("2. Normalisation and Penalty (FIGS. 1, 2)", [
            "Referring to FIGS. 1--2, an evaluator 100 comprises a category scorer "
            "110, an equal-weight normaliser 120, a hallucination multiplier 130, "
            "and an interval reporter 140.",
        ]),
        ("3. Intervals and Composite (FIGS. 3, 4)", [
            "Wilson intervals quantify ranking uncertainty; the composite weights "
            "dimensions, not samples.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt averaging, ranking, or confidence "
            "scoring in the abstract; a trust value computed by any other "
            "means remains available. The claims are limited to normalising "
            "category contributions before combination so that a large "
            "category does not dominate by size alone, and to applying a "
            "multiplicative penalty where a hallucination indicator is "
            "present, so the general practice of aggregation, and the "
            "arithmetic of multiplication, are not reached.",
            "The claims recite a specific evaluation machine with a count-invariant "
            "normaliser and a multiplicative penalty — a technical improvement in "
            "benchmark validity, not scoring in the abstract.",
        ]),
        ("5. Example Embodiment Walkthrough", [
            "Knowledge: categories of 2470 and 142 samples average equally. "
            "Trust: $0.9\\times(1-0.2)=0.72$, not $0.85$ additively.",
        ]),
    ],
    claims=[
        "A computer-implemented method for evaluating a language model, the method "
        "comprising:\n\nscoring a plurality of categories grouped into five "
        "dimensions;\n\nnormalising each dimension as an equally-weighted mean "
        "across active categories regardless of sample count;\n\ncomputing a "
        "trustworthiness dimension as accuracy multiplied by one-minus-"
        "hallucination-rate;\n\nand outputting a composite by weighted average "
        "over the five dimensions.",
        "The method of claim 1, further comprising reporting a Wilson score "
        "interval with $z=1.96$ per dimension.",
        "The method of claim 1, wherein the five dimensions are knowledge, "
        "understanding, trustworthiness, etiquette and eloquence.",
        "The method of claim 1, wherein a category with no samples contributes "
        "nothing rather than zero.",
        "An evaluation system comprising a category scorer, an equal-weight "
        "normaliser, a hallucination multiplier, and an interval reporter, "
        "configured to perform the method of any one of claims 1 through 4.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 4.",
    ],
    abstract=("Systems and methods for sample-count-invariant model evaluation are "
              "disclosed. Each dimension normalises by equally-weighted category "
              "mean; trustworthiness multiplies accuracy by one-minus-hallucination; "
              "Wilson intervals quantify uncertainty; a weighted composite ranks "
              "models."),
    embodiments=[
        "In an embodiment, dimension weights are fitted from pairwise human "
        "preferences.",
    ],
    advantages=[
        "Small safety categories cannot be outvoted.",
        "Hallucination cannot be offset additively.",
        "Rankings carry uncertainty.",
    ],
)


# PA-22 -- Quantum tafsir circuit
PA22 = spec(
    num="PA-22", slug="quantum-verse-circuit",
    title="QUANTUM CIRCUIT ENCODING OF VERSE SEMANTICS AS ROTATION ANGLES WITH ENTANGLEMENT AND CATEGORY READOUT",
    tagline="Four semantic features become four qubit rotations; the bitstring names the category.",
    field=("This disclosure relates to quantum circuits for text analysis, and more "
           "particularly to encoding verse semantic features as qubit rotation "
           "angles with entanglement and a bitstring-to-category readout."),
    background=[
        "Text classifiers on classical hardware extract features and apply a "
        "linear layer. Feature interactions must be learned pairwise at quadratic "
        "cost.",
        "Quantum classifiers offer entanglement as a native interaction, but text "
        "to-qubit mappings are ad hoc: features are loaded without a stated "
        "angle law and readout is a single expectation rather than a category map.",
        "A need exists for a fixed feature-to-angle law, adjacent-qubit "
        "entanglement, and a bitstring-to-category table covering the semantic "
        "space.",
    ],
    summary=[
        "A method for classifying a verse comprises: extracting four features "
        "(length, divine-name fraction, root density, sentence complexity); mapping "
        "each to a Ry angle $\\theta_i=\\pi\\cdot$feature; applying Ry rotations on "
        "four qubits with CNOT entanglement between adjacent qubits; measuring "
        "bitstrings; and mapping bitstrings to categories of a fixed table. A "
        "system and a non-transitory computer-readable medium are provided. The "
        "improvement is a reproducible quantum text pipeline with a stated angle "
        "law and a complete readout.",
    ],
    figures=[
        ("Feature-to-Angle Law",
         r"""
\node[b] (f) at (0,0) {4 features};
\node[g,below=9mm of f] (th) {$\theta_i=\pi\cdot$ feature$_i$};
\node[g,below=9mm of th] (ry) {Ry$(\theta_i)$ on qubit $i$};
\draw[ar] (f)--(th); \draw[ar] (th)--(ry);
"""),
        ("Entanglement Ladder",
         r"""
\node[b] (q) at (0,0) {4 rotated qubits};
\node[g,below=9mm of q] (cx) {CNOT $0\to1$, $1\to2$, $2\to3$};
\node[g,below=9mm of cx] (m) {measure bitstring};
\draw[ar] (q)--(cx); \draw[ar] (cx)--(m);
"""),
        ("Category Table",
         r"""
\node[b] (bs) at (0,0) {bitstring};
\node[g,below=9mm of bs] (tb) {table: $0000\to$Ghayb,\\$0001\to$Ahkam, $\dots$};
\draw[ar] (bs)--(tb);
"""),
        ("Pipeline",
         r"""
\node[b] (v) at (0,0) {verse};
\node[g,below=9mm of v] (c) {circuit + readout};
\node[g,below=9mm of c] (k) {category};
\draw[ar] (v)--(c); \draw[ar] (c)--(k);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Angle law.** $\\theta_i=\\pi$ times the $i$th normalised feature.",
            "**Category table.** A fixed map from 4-bit strings to semantic "
            "categories.",
        ]),
        ("2. Circuit (FIGS. 1, 2)", [
            "Referring to FIGS. 1--2, a circuit builder 100 comprises a feature "
            "extractor 110, an angle mapper 120, an entangler 130, and a readout "
            "140. Adjacent CNOTs create a ladder; features interact natively.",
        ]),
        ("3. Readout (FIG. 3)", [
            "The bitstring maps through a complete table, so every shot yields a "
            "category and shots vote.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt classification, feature encoding, or "
            "rotation in the abstract; a classifier mapping features to a "
            "decision by any other transform remains available. The claims "
            "are limited to assigning one stored rotation to each of four "
            "designated features and reading the category from the "
            "resulting bitstring, so the general practice of "
            "classification, and the mathematics of rotation generally, are "
            "not reached.",
            "The claims recite a specific circuit with a stated angle law and "
            "table readout — a machine improving text analysis, not quantum "
            "mechanics in the abstract.",
        ]),
        ("5. Example Embodiment Walkthrough", [
            "Features $[0.3,0.1,0.6,0.4]$ give angles $[0.3\\pi,0.1\\pi,0.6\\pi,"
            "0.4\\pi]$; modal shot $0010$ maps to Aqeedah.",
        ]),
    ],
    claims=[
        "A computer-implemented method for classifying a verse with a quantum "
        "circuit, the method comprising:\n\nextracting four normalised semantic "
        "features;\n\nmapping each to a Ry angle $\\theta_i=\\pi\\cdot$feature;\n\n"
        "applying Ry rotations on four qubits with CNOT entanglement between "
        "adjacent qubits;\n\nmeasuring bitstrings; and\n\nmapping bitstrings to "
        "categories of a fixed table.",
        "The method of claim 1, wherein the four features are length, divine-name "
        "fraction, root density and sentence complexity.",
        "The method of claim 1, wherein entanglement is a CNOT ladder $0\\to1$, "
        "$1\\to2$, $2\\to3$.",
        "The method of claim 1, further comprising classifying by modal bitstring "
        "over shots.",
        "A quantum-text system comprising a feature extractor, an angle mapper, an "
        "entangler, and a readout, configured to perform the method of any one of "
        "claims 1 through 4.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 4.",
    ],
    abstract=("Systems and methods for quantum verse classification are disclosed. "
              "Four semantic features map by a fixed angle law to Ry rotations on "
              "four qubits with adjacent CNOT entanglement. Measured bitstrings map "
              "through a fixed category table."),
    embodiments=[
        "In an embodiment, a numpy fallback reproduces the circuit statistics "
        "without hardware.",
    ],
    advantages=[
        "Stated reproducible angle law.",
        "Native feature interaction via entanglement.",
        "Complete category readout.",
    ],
)


# PA-23 -- Defensible LLM + insurance
PA23 = spec(
    num="PA-23", slug="defensible-llm-insurance",
    title="QUERY-TYPE-CONDITIONED DEFENSIBILITY SCORING OF LANGUAGE-MODEL OUTPUT WITH LIABILITY-COVERAGE MAPPING",
    tagline="Reasoning answers need stronger proof; coverage follows the score.",
    field=("This disclosure relates to risk management of language-model output, "
           "and more particularly to a defensibility score conditioned on query "
           "type and mapped to liability coverage tiers."),
    background=[
        "Language-model deployments ordinarily log output without scoring whether "
        "the output is defensible. When harm is claimed there is no contemporaneous "
        "measure of defensibility and no stated coverage rule.",
        "Uniform scoring over-penalises factual lookup and under-penalises open "
        "reasoning, yet reasoning queries carry the greater liability.",
        "A need exists for a query-type-conditioned score with explicit bonuses "
        "and penalties, mapped to coverage tiers with a stated liability threshold.",
    ],
    summary=[
        "A method for managing language-model risk comprises: classifying a query "
        "into a type including reasoning; computing a defensibility score from base "
        "scores (high 0.95, medium 0.75, low 0.50, hallucination 0.10) with +0.05 "
        "for explicit sourcing and $-0.15$ for reasoning type; mapping the score to "
        "tiers (low-risk $\\ge0.85$, standard $\\ge0.70$, high-risk $\\ge0.50$, "
        "uninsurable below); and covering liability at $\\ge0.70$ with reasoning "
        "queries at half coverage. A system and a non-transitory computer-readable "
        "medium are provided. The improvement is contemporaneous, auditable risk "
        "allocation rather than post-hoc dispute.",
    ],
    figures=[
        ("Query Classification",
         r"""
\node[b] (q) at (0,0) {query};
\node[dm,below=9mm of q] (t) {type?};
\node[g,below=9mm of t,xshift=-30mm] (r) {REASONING};
\node[g,below=9mm of t,xshift=30mm] (o) {RULE/PRACTICE/\\VERIFY};
\draw[ar] (q)--(t);
\draw[ar] (t)--(r); \draw[ar] (t)--(o);
"""),
        ("Score Computation",
         r"""
\node[b] (b) at (0,0) {base by grade};
\node[g,below=9mm of b] (p) {$+0.05$ sourced;\\$-0.15$ reasoning};
\node[g,below=10mm of p] (s) {defensibility score};
\draw[ar] (b)--(p); \draw[ar] (p)--(s);
"""),
        ("Coverage Tiers",
         r"""
\node[dm] (s) at (0,0) {score};
\node[g,below=9mm of s,xshift=-32mm] (l) {$\ge0.85$ low-risk};
\node[g,below=9mm of s] (m) {$\ge0.70$ standard};
\node[r,below=9mm of s,xshift=32mm] (h) {$\ge0.50$ high; else\\uninsurable};
\draw[ar] (s)--(l); \draw[ar] (s)--(m); \draw[ar] (s)--(h);
"""),
        ("Liability Gate",
         r"""
\node[b] (s) at (0,0) {score $\ge0.70$?};
\node[g,below=9mm of s,xshift=-28mm] (y) {covered; reasoning\\at half coverage};
\node[r,below=9mm of s,xshift=28mm] (n) {not covered};
\draw[ar] (s)--node[above,font=\scriptsize]{yes} (y);
\draw[ar] (s)--node[above,font=\scriptsize]{no} (n);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Defensibility score.** A query-type-conditioned numeric grade of an "
            "output.",
            "**Coverage tier.** A liability band mapped from the score.",
        ]),
        ("2. Scoring (FIGS. 1, 2)", [
            "Referring to FIGS. 1--2, a risk manager 100 comprises a query "
            "classifier 110, a score computer 120, a tier mapper 130, and an audit "
            "logger 140. Reasoning queries are penalised because they extrapolate "
            "beyond sources.",
        ]),
        ("3. Tiers and Gate (FIGS. 3, 4)", [
            "Tiers at 0.85/0.70/0.50 separate low, standard, high and uninsurable "
            "risk. Liability is covered at 0.70 with reasoning at half coverage, "
            "reflecting residual extrapolation risk.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt risk scoring, insurance, or coverage "
            "determination in the abstract; a coverage decision made by any "
            "other rule remains available. The claims are limited to "
            "requiring a higher evidentiary grade for a reasoning-derived "
            "answer than for a directly sourced one, and to emitting the "
            "coverage decision together with an audit log of the applied "
            "adjustments, so the general practice of assessing risk, and "
            "the arithmetic of the score, are not reached.",
            "The claims recite a concrete risk machine with fixed scores, fixed "
            "adjustments and fixed tiers producing coverage decisions and audit "
            "logs — a practical risk-allocation improvement, not risk in the "
            "abstract.",
        ]),
        ("5. Example Embodiment Walkthrough", [
            "A reasoning answer with medium grade and explicit sourcing: "
            "$0.75+0.05-0.15=0.65$, high-risk tier, below the 0.70 liability gate: "
            "not covered. The log records type, adjustments and tier.",
        ]),
    ],
    claims=[
        "A computer-implemented method for managing language-model risk, the method "
        "comprising:\n\nclassifying a query into a type including reasoning;\n\n"
        "computing a defensibility score from base scores of high 0.95, medium "
        "0.75, low 0.50, hallucination 0.10, with +0.05 for explicit sourcing and "
        "$-0.15$ for reasoning type;\n\nmapping the score to tiers of low-risk at "
        "$\\ge0.85$, standard at $\\ge0.70$, high-risk at $\\ge0.50$, uninsurable "
        "below; and\n\ncovering liability at $\\ge0.70$ with reasoning queries at "
        "half coverage.",
        "The method of claim 1, further comprising logging type, adjustments, "
        "score and tier contemporaneously.",
        "The method of claim 1, wherein hallucination base 0.10 renders coverage "
        "unreachable by bonus alone.",
        "The method of claim 1, further comprising triggering human review below "
        "0.50.",
        "A risk-management system comprising a query classifier, a score computer, "
        "a tier mapper, and an audit logger, configured to perform the method of "
        "any one of claims 1 through 4.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 4.",
    ],
    abstract=("Systems and methods for query-type-conditioned defensibility scoring "
              "with liability mapping are disclosed. Base scores adjust +0.05 for "
              "sourcing and $-0.15$ for reasoning, map to four tiers, and gate "
              "liability at 0.70 with reasoning at half coverage. Contemporaneous "
              "logs make risk auditable."),
    embodiments=[
        "In an embodiment, tier thresholds are fitted per deployment from claims "
        "history.",
    ],
    advantages=[
        "Reasoning risk priced explicitly.",
        "Coverage rule stated ex ante.",
        "Hallucination cannot bonus its way to coverage.",
        "Every decision auditable.",
    ],
)


# PA-24 -- Abrogation-resolved contradiction checking
PA24 = spec(
    num="PA-24",
    slug="abrogation-resolved-contradiction-checking",
    title="ABROGATION-RESOLVED CONTRADICTION CHECKING IN A DEONTIC KNOWLEDGE BASE",
    tagline="Z3 consistency where contradictions are resolved through the naskh graph, yielding violated / abrogated / consistent verdicts",
    field=("This disclosure relates to formal verification of Islamic legal claims, "
           "and more particularly to a method checking consistency of deontic claims "
           "against a principles knowledge base, where contradictory pairs are resolved "
           "through an abrogation (naskh) graph rather than merely flagged as inconsistent, "
           "distinguishing violated / abrogated / consistent verdicts with a machine-checked "
           "audit trail."),
    background=[
        "Deontic verification systems routinely check whether a claim is consistent "
        "with a principles knowledge base. The customary approach flags contradictory "
        "pairs as inconsistent and halts, losing the information that some contradictions "
        "are resolved by later-revealed text (naskh/abrogation) and others are "
        "unresolved genuine conflicts.",
        "That approach has a failure mode: a claim pair that is abrogated is treated "
        "identically to a claim pair that is genuinely contradictory, yet the legal "
        "ruling is opposite — an abrogated ruling is no longer in force, whereas a "
        "contradictory ruling signals an actual conflict requiring legal resolution.",
        "A second deficiency: the check is often performed by human inspection or "
        "ad-hoc logic, with no machine-checked audit trail recording which naskh chain "
        "resolved the contradiction, or why a pair was deemed genuinely conflicting.",
        "A need exists for a formal method in which every contradiction is classified "
        "as abrogated (resolved by a naskh chain), violated (the contradicting claim "
        "is inconsistent with the naskh principle), or genuinely persistent, with "
        "the classification recorded in an auditable form.",
    ],
    summary=[
        "A method for verifying consistency of a deontic claim comprises: encoding "
        "the claim and all principles as Z3 constraints; checking satisfiability of "
        "the claim conjoined with each principle; responsive to an unsatisfied pair, "
        "consulting a naskh chain graph recording which claims abrogate which; "
        "resolving the pair as abrogated if the contradicting claim appears in the "
        "naskh chain of the first, as violated if the contradiction persists outside "
        "any naskh chain, or as consistent otherwise; and outputting the verdict "
        "together with the audit trail of primitives and graph edges consulted.",
        "In the same method, the naskh chain records, for each claim, the set of "
        "claims that abrogate it, with each edge carrying the revelation context "
        "(surah, ayah, and reason).",
        "In the same method, the verdict is output as a triple (verdict, confidence, "
        "audit-hash) where verdict ∈ {ABROGATED, VIOLATED, CONSISTENT}, confidence "
        "is the Z3 satisfiability margin, and audit-hash is a weighted chain hash over "
        "the primitives and graph edges consulted.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Naskh Chain Graph",
         r"""
 \node[b] (claim) at (0,0) {claim $C_i$};
 \node[g,right=12mm of claim] (principle) at (3.6,0) {principle $P_j$};
 \node[dm,below=8mm of claim] (solver) {Z3 solver};
 \node[dm,below=8mm of principle] (graph) {naskh graph};
 \node[n,below=6mm of graph] {edges: $C_k \to C_i$ if $C_k$ abrogates $C_i$};
 \draw[ar] (claim)--(solver); \draw[ar] (principle)--(solver);
 \draw[ar] (solver)--node[above] {$sat/unsat$} (graph);
 \draw[ar] (graph)--(claim);
 """),
        ("Abrogation Resolution",
         r"""
 \node[b] (C1) at (0,0) {claim $C_1$};
 \node[b,right=12mm of C1] (C2) at (3.6,0) {claim $C_2$ contradicting $C_1$};
 \node[dm,below=8mm of C1] (Z1) {Z3: unsat};
 \node[dm,below=8mm of C2] (Z2) {Z3: unsat};
 \node[g,below=6mm of Z1] (A) {abrogated by $C_a$ in naskh chain};
 \node[r,below=6mm of Z2] (V) {violated; persistent conflict};
 \draw[ar] (C1)--(Z1); \draw[ar] (C2)--(Z1);
 \draw[ar] (C1)--(Z2); \draw[ar] (C2)--(Z2);
 \draw[ar] (Z1)--node[above] {$A$} (A);
 \draw[ar] (Z2)--node[above] {$V$} (V);
 """),
        ("Consistent Verdict",
         r"""
 \node[b] (C1) at (0,0) {claim $C_1$};
 \node[b,right=12mm of C1] (P) at (3.6,0) {principle $P$};
 \node[dm,below=8mm of C1] (Z) {Z3: sat};
 \node[g,below=6mm of Z] (cons) {consistent};
 \draw[ar] (C1)--(Z); \draw[ar] (P)--(Z);
 \draw[ar] (Z)--node[above] {CONSISTENT} (cons);
 """),
    ],
    sections=[
        ("1. Terminology", [
            "**Deontic claim.** A statement carrying an obligative or prohibitive "
            "modal force (wajib, mandub, haram, manduh, mubah).",
            "**Naskh chain.** A directed graph $C_k \to C_i$ where claim $C_k $ "
            "abrogates claim $C_i$, with each edge keyed by revelation context "
            "(surah, ayah, reason).",
            "**Z3 satisfiability margin.** The difference between the optimal Z3 "
            "objective value and the unsatisfiability threshold; a larger margin "
            "indicates a more robust verdict.",
            "**Verdict triple $(\\mathit{verdict},\\mathit{confidence},\\mathit{audit-hash})$.** "
            "Verdict is ABROGATED / VIOLATED / CONSISTENT; confidence is the Z3 margin; "
            "audit-hash is a weighted chain hash over primitives and graph edges.",
        ]),
        ("2. Z3 Encoding and Naskh Resolution (FIGS. 1--3)", [
            "Referring to FIGS. 1--3, a consistency verifier 100 comprises a Z3 "
            "encoder 110, a satisfiability checker 120, a naskh graph consultant 130, "
            "and a verdict triager 140. The encoder converts each deontic claim and each "
            "principle into a set of Z3 constraints over sorts for action, mode, and "
            "quantity. The checker tests satisfiability of the claim conjoined with each "
            "principle. On unsatisfiability, the triager consults the naskh graph. If "
            "the contradicting claim appears in the naskh chain of the first, the verdict "
            "is ABROGATED. If the contradiction persists outside any naskh chain, the "
            "verdict is VIOLATED. Otherwise the verdict is CONSISTENT.",
        ]),
        ("3. Verdict Classification (FIGS. 1--3)", [
            "The three verdicts are: ABROGATED — the contradicting claim is in the "
            "naskh chain of the first, so the first is no longer in force; VIOLATED — "
            "the contradiction is genuine and persists; CONSISTENT — no contradiction "
            "arises because the claim is satisfiable with the principle, or the "
            "contradiction was already resolved by a naskh chain not involving this pair.",
            "Each verdict is output as a triple (verdict, confidence, audit-hash) where "
            "confidence = 1 - (Z3 objective value at optimum), giving a value in [0,1].",
        ]),
        ("4. Audit Trail Construction (FIG. 3)", [
            "The audit hash is a weighted chain hash over: the Z3 encoder output, the "
            "satisfiability check result, the naskh graph edges consulted, and the "
            "verdict triager output. Any alteration to any primitive changes the hash, "
            "providing tamper-evident recording of the determination.",
        ]),
        ("5. Example Embodiment Walkthrough", [
            "Claim $C_i$: 'Reciting Surah X after Surah Y is wajib.' Principle $P_j$: "
            "'No obligatory recitation follows Surah Y without a intercalary prayer.' "
            "Z3 returns unsat. The naskh graph is consulted: $C_i \\leftarrow C_k$ where "
            "$C_k$ is 'Reciting Surah Y is abrogated by Surah Z 2:106.' The verdict is "
            "ABROGATED with confidence 0.92 and audit-hash hash1. A different pair "
            "$C_m, P_j$ yields unsat with no naskh chain, verdict VIOLATED, confidence "
            "0.88, audit-hash hash2.",
        ]),
    ],
    claims=[
        "A computer-implemented method for verifying consistency of a deontic claim "
        "in a knowledge base, the method comprising:\n\nencoding the deontic claim "
        "and each principle into Z3 constraints;\n\nchecking satisfiability of the "
        "deontic claim conjoined with each principle;\n\nresponsive to an unsatisfied "
        "pair, consulting a naskh chain graph recording which claims abrogate which; "
        "classifying the pair as abrogated if the contradicting claim appears in the "
        "naskh chain of the first, as violated if the contradiction persists outside "
        "any naskh chain, or as consistent otherwise; and\n\noutputting the verdict "
        "together with an audit trail of primitives and graph edges consulted.",
        "The method of claim 1, wherein the naskh chain records, for each claim, the "
        "set of claims that abrogate it, with each edge keyed by revelation context "
        "(surah, ayah, and reason).",
        "The method of claim 1, wherein the verdict is output as a triple (verdict, "
        "confidence, audit-hash) where verdict ∈ {ABROGATED, VIOLATED, CONSISTENT}, "
        "confidence is a Z3 satisfiability margin in [0,1], and audit-hash is a "
        "weighted chain hash over the primitives and graph edges consulted.",
        "The method of claim 1, further comprising recording the verdict triple in a "
        "tamper-evident ledger, such that any subsequent alteration is detectable.",
        "The method of claim 1, wherein the Z3 constraints encode deontic modes "
        "(OBLIGATORY, RECOMMENDED, PERMISSIBLE, FORBIDDEN, SUPEREROGATORY) over "
        "actions with numeric weights.",
        "The method of claim 1, wherein the naskh chain is built from manual "
        "assertions, auto-derived revelation-ordering, or a combination.",
        "A consistency-verification system comprising a Z3 encoder, a satisfiability "
        "checker, a naskh graph consultant, and a verdict triager, configured to "
        "perform the method of any one of claims 1 through 6.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 6.",
    ],
    abstract=("Systems and methods for abrogation-resolved contradiction checking "
               "in a deontic knowledge base are disclosed. A deontic claim and each "
               "principle are encoded into Z3 constraints, and satisfiability is checked. "
               "Responsive to an unsatisfied pair, a naskh chain graph is consulted: if "
               "the contradicting claim appears in the naskh chain of the first, the "
               "pair is classified as abrogated; if the contradiction persists outside "
               "any naskh chain, it is classified as violated; otherwise it is classified "
               "as consistent. Each verdict is output with a confidence score and an "
               "audit hash providing a tamper-evident record of the determination."),
    embodiments=[
        "In an embodiment, the Z3 constraints encode the five Islamic legal categories "
        "(OBLIGATORY, RECOMMENDED, PERMISSIBLE, FORBIDDEN, SUPEREROGATORY) over actions "
        "with numeric weights, and the naskh chain is auto-derived from revelation "
        "ordering in the corpus.",
        "In an embodiment, the audit hash is stored on a permissioned distributed "
        "ledger so that the entire determination is auditable by any party.",
    ],
    advantages=[
        "Every contradiction is classified, not simply flagged as inconsistent.",
        "Abrogated pairs are distinguished from genuine conflicts, giving opposite "
        "legal rulings.",
        "A machine-checked audit trail records which naskh chain resolved the "
        "contradiction, or why a pair was deemed genuinely persistent.",
        "The determination is tamper-evident via the audit hash.",
    ],
)


# PA-25 -- School incompatibility via commutator norm
SPECS_C = [PA14, PA15, PA16, PA17, PA18, PA19, PA20, PA21, PA22, PA23]
