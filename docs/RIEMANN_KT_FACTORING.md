# The Riemann Hypothesis, the Kosterlitz–Thouless Transition, and RSA

**Research note, 2026-12-12.**

**Question.** Is there a legitimate mathematical path from (a) the Riemann Hypothesis (RH) and/or (b) the Kosterlitz–Thouless (KT) transition to an alternative RSA-breaking algorithm in the spirit of Shor's period-finding algorithm? The proposed chain is

> RH → KT transition → alternative RSA-breaking algorithm similar to Shor.

**Short answer.** No such path exists in the literature. The chain fails at the first link (RH → KT: no primary source, only a chain of model analogies) and is a category error at the second link (a phase transition is not an algorithm). Even a proof of RH would not by itself break RSA: RH controls the error term in the prime number theorem, not the difficulty of factoring a given integer. The one established RSA-breaking route is Shor's quantum algorithm, whose period-finding core has no zeta-function or KT input.

---

## 1. Executive verdict

There is no legitimate mathematical path from RH or KT to an RSA-breaking algorithm, and the specific chain "RH → KT → Shor-like algorithm" does not exist in the literature. RH is a conjecture about the zeros of the Riemann zeta function; KT is a phase-transition mechanism for the two-dimensional XY model and the 2D Coulomb gas. I found no theorem, construction, or paper connecting them. The genuine zeta ↔ statistical-mechanics bridges are different objects: the primon gas (ζ as a partition function), the Bost–Connes KMS transition, Lee–Yang zero theorems, GUE spectral statistics, and Berry–Keating/Sierra spectral models. The only KT-adjacent route I found is a chain of models (KT renormalization-group flows → cyclic RG → Russian-doll model → Berry–Keating quantization) that reproduces the smooth part of the zero-counting formula and yields no algorithm. RH gives prime-counting error bounds (von Koch; Schoenfeld), and the best RH-conditional classical factoring methods remain exponential. Shor's algorithm is a proven quantum factoring algorithm based on order finding and the quantum Fourier transform modulo N; no alternative derived from ζ or KT is known. The chain should be treated as speculative at RH → KT and a category error at KT → factoring.

---

## 2. Method and negative searches

I checked the claimed links against arXiv metadata, web search, and the primary papers themselves. Negative results are reported explicitly, as requested.

- **arXiv metadata query** `all:"Kosterlitz-Thouless" AND all:"Riemann"` returns **2 results**, neither about the Riemann zeta function: a sigma model on a hyperbolic Riemann surface [35] and a Gaussian-free-field reconstruction paper that mentions Riemann-theta functions [36].
- **arXiv metadata query** `all:"Kosterlitz" AND all:"prime"` returns **8 results**, all using "prime" as an ordinary adjective (prime candidate, prime example, etc.); none is number-theoretic.
- Web searches for "Kosterlitz–Thouless" together with "Riemann zeta", "prime numbers", or "XY model zeta" produced no paper connecting KT to ζ or primes.
- I found **no primary source** claiming that RH implies a faster factoring algorithm. The only real RH-conditional factoring results are classical class-group methods that remain exponential (Section 4.3).
- The closest published hits are (i) Sierra's Russian-doll quantization of the Berry–Keating model, which is adjacent to KT renormalization-group flows [5, 6], and (ii) a recent series claiming an equivalence between ζ zeros and a 2D Ising model [32, 33]. Neither is a KT-to-factoring path; the second is not KT at all.

**Status vocabulary used below.** ESTABLISHED = a theorem or proven algorithm in the literature. PARTIAL = real mathematical content, but the desired link is incomplete or conditional. SPECULATIVE = analogy, conjecture, or model, with no proof of the link. CATEGORY ERROR = the two sides are objects of different types, so no implication can even be formulated without additional definitions.

---

## 3. Per-link assessment

| Link | Status | What the literature actually supports | Sources |
|---|---|---|---|
| **RH → KT** | **SPECULATIVE** (no primary source; analogy only) | No theorem, construction, or paper connects Riemann zeros to the KT transition. The only KT-adjacent route is KT RG flows → cyclic RG → Russian-doll model → Berry–Keating quantization, which reproduces only the smooth zero density. | [1]–[11], [4]–[6] |
| **KT → factoring** | **CATEGORY ERROR** | KT is a phase-transition statement about the 2D XY model / Coulomb gas. There is no encoding of an integer N into a KT Hamiltonian, no algorithm, and no complexity statement. The only computational use of spin models in factoring is heuristic annealing/QUBO. | [7]–[11], [27] |
| **RH → factoring** | **PARTIAL** (weak, conditional, not RSA-breaking) | RH gives prime-counting error bounds. GRH gives an N^(1/5+o(1)) class-group factoring method (still exponential) and deterministic primality testing. No RH-conditional polynomial-time factoring algorithm is known. | [17], [18], [24], [31], [34] |
| **Shor → alternatives** | **ESTABLISHED for Shor; no ζ/KT alternative** | Shor's period-finding algorithm is a proven quantum factoring algorithm; Regev gives a different quantum algorithm. Classical NFS/ECM and quantum annealing are the non-Shor routes. None uses ζ or KT. | [19]–[30] |

---

## 4. Detailed assessment

### 4.1 RH → KT

#### 4.1.1 What each side actually says

RH is the conjecture that every non-trivial zero of ζ(s) has real part 1/2 [37]. It is equivalent to the prime-counting error bound π(x) = li(x) + O(√x log x) (von Koch) [17], with explicit constants under RH [18].

The KT transition is a mechanism in two-dimensional statistical mechanics. Berezinskii [7, 8] and Kosterlitz–Thouless [9] showed that the 2D XY model has no conventional long-range order but can have a low-temperature phase with power-law correlations, separated from the high-temperature phase by vortex–antivortex unbinding. The transition is of infinite order, with an essential singularity in the correlation length rather than power-law critical behaviour; Kosterlitz's renormalization-group treatment gives the flow equations [10]. Aspects of the transition for the Coulomb gas and Abelian spin systems were put on a rigorous footing by Fröhlich and Spencer [11]. None of this refers to primes, ζ zeros, or computation.

#### 4.1.2 The genuine zeta ↔ statistical-mechanics connections (none is KT)

These are real mathematics, but they are different connections from the one proposed.

- **Primon gas / Riemann gas.** Julia [12] and Spector [13] observed that ζ(β) is the grand partition function of a free bosonic gas with one species per prime and energies E_p = log p. The pole at β = 1 is a Hagedorn singularity. This is an identity between ζ and a partition function; it is not a KT transition.
- **Bost–Connes system.** Bost and Connes [14] constructed a C\*-dynamical system whose partition function is ζ(β), with a unique KMS state for β ≤ 1 and spontaneous symmetry breaking of the idèle class group for β > 1. This is a genuine phase transition with symmetry breaking, but it is not a KT vortex-unbinding transition; it is a number-theoretic quantum statistical system.
- **Lee–Yang zeros.** The Lee–Yang theorem [15, 16] locates the zeros of Ising-type partition functions on a line or circle in the complex field variable. It is an analogy with the critical line, not an implication for ζ; a review of older statistical-mechanics/RH connections is [38].
- **GUE spectral statistics.** Montgomery [1] proved a pair-correlation theorem under RH and conjectured that the zeros follow Gaussian Unitary Ensemble statistics. Odlyzko's numerical work [2] supports this, and Keating–Snaith [3] give random-matrix predictions for moments. This is a statistical conjecture, not a phase transition.
- **Berry–Keating.** Berry and Keating [4] proposed the formal Hamiltonian H = xp, whose semiclassical spectrum matches the average density of zeros. This is a spectral conjecture, not a theorem about ζ.

#### 4.1.3 The one KT-adjacent route: cyclic RG

The only published route from KT-type physics to a ζ-related model that I found is the following chain:

1. LeClair, Román and Sierra [6] studied the cyclic regime of the Kosterlitz–Thouless renormalization-group flows and the associated Russian-doll scaling spectrum.
2. Sierra [5] mapped the Berry–Keating model [4] onto the Russian-doll model of superconductivity and obtained a consistent quantization with a cyclic RG. In his construction the zeros appear as *missing states* of the spectrum, and only the smooth part of the Riemann counting formula is reproduced; he proposes a generalization to explain the oscillatory part.

This is a chain of exactly solvable models and analogies, not an implication RH → KT. It does not prove RH, does not identify the zeros as eigenvalues, and contains no factoring algorithm. Its status is PARTIAL for the model analogy and SPECULATIVE for any RH connection.

#### 4.1.4 The 2D Ising claims

A recent series by Z. D. Zhang claims an equivalence between the zero distribution of ζ (and Dirichlet L-functions) and the partition function of a 2D Ising model with competing random interactions, and concludes that the generalized Riemann hypothesis holds [32, 33]. This is a 2D Ising model, not a KT transition (the Ising transition is in the Ising universality class). The claim to have *proved* GRH is extraordinary; I found no independent verification or acceptance of it. It should be treated as unverified, not as an established link.

#### 4.1.5 Conclusion

No primary source connects RH to KT. The nearest real content is a chain of spectral/renormalization-group model analogies. RH → KT is SPECULATIVE at best.

### 4.2 KT → factoring

Factoring is a discrete computational problem: given an integer N, output its prime factors. A KT transition is a property of a family of measures on spin configurations. To connect them one would need at least:

1. an efficient encoding N ↦ (Hamiltonian H_N on a 2D XY-type system);
2. a proof that a KT transition point (or some critical datum) encodes a factor of N;
3. an efficient preparation of the state and readout of the factor;
4. a scaling argument showing the required precision is polynomial in log N.

No such construction exists in the literature. The nearest computational use of spin models in factoring is heuristic: encode the multiplication constraints as a QUBO/Ising Hamiltonian and minimize it with quantum annealing. Jiang et al. [27] used this to factor 376289 on a D-Wave 2000Q with 94 logical qubits. That approach involves optimization-landscape transitions (if any), not the KT transition of the 2D XY model, and has no proven asymptotic advantage. A phase transition can be a useful *analysis* concept for algorithm hardness, but it is not itself an algorithm.

The link KT → factoring is therefore a CATEGORY ERROR: there is no known mathematical object that carries an integer's factors through a KT transition, and even a physical system sitting at a KT point would still need an algorithmic readout and a complexity proof.

### 4.3 RH → factoring

**What RH gives.** RH is equivalent to π(x) = li(x) + O(√x log x) [17]. Schoenfeld made the constant explicit: under RH, |π(x) − li(x)| < √x log x / (8π) for x ≥ 2657 [18]. These are error-term bounds, not algorithms.

**What RH does not give.** Factoring N is a question about the divisors of one integer N. RH is a statement about the global distribution of primes. There is no known reduction from factoring to computing ζ zeros or vice versa. A proof of RH would sharpen prime-counting estimates; it would not by itself exhibit a factor of N.

**The real L-function connection.** There is a genuine but weak link through class groups of quadratic fields. Shanks's class-group method factors N using the class group of a quadratic order; the class number is given by a Dirichlet L-function at s = 1 (the class number formula), not by zeros on the critical line. Under GRH the method runs in N^(1/5+o(1)) operations [34], which is still exponential in the bit length of N. The best unconditional rigorous bound for a general factoring algorithm is L[1/2, 1+o(1)] (subexponential, not polynomial) [24]. GRH also gives deterministic Miller–Rabin primality testing [31], but primality is not factoring.

**Heuristic effect on the number field sieve.** The standard NFS analysis [23] uses smoothness heuristics (Dickman's function), not the distribution of primes. I found no step in the NFS/ECM analyses where an RH-improved prime-counting error term changes the asymptotic exponent. A numerical test of this is proposed in Section 5.

**Conclusion.** RH → factoring is PARTIAL at most: conditional speedups exist, but they remain exponential, and no RSA-breaking implication is known. I found no primary source claiming RH implies faster factoring.

### 4.4 Shor → alternatives

**Shor's structure.** Shor's algorithm [19, 20] factors N as follows. Choose a random a coprime to N. Use phase estimation on the unitary U_a: |x⟩ ↦ |ax mod N⟩ to find the order r (the smallest r with a^r ≡ 1 mod N). The eigenvalues of U_a are e^(2πik/r), and the quantum Fourier transform over Z_Q reveals k/r; continued fractions recover r. If r is even and a^(r/2) ≢ −1 mod N, then gcd(a^(r/2) ± 1, N) gives a non-trivial factor. A textbook treatment is Nielsen–Chuang §5.3 [21]. Factoring reduces to order finding, and order finding is an instance of the abelian hidden-subgroup problem solved by the QFT. The zeta function plays no role in the algorithm, its correctness, or its analysis; the number theory used is elementary group theory.

**Classical alternatives.** The general number field sieve is the fastest known general classical algorithm, with heuristic complexity L_N[1/3, c] [23]. The elliptic curve method has complexity depending on the smallest prime factor and is the method of choice for small factors [22]. Schnorr's 2021 lattice-based claim [25] ("This destroys the RSA cryptosystem") was withdrawn in its original form and re-posted as a corrected preprint; Ducas's implementation and tests did not reproduce the claimed relation yield and indicated that a much larger lattice dimension is required [26]. No large factors from Schnorr's method have been published. Quantum annealing [27] is a heuristic with no asymptotic advantage.

**Other quantum alternatives.** Regev's algorithm [30] is a genuinely different quantum factoring algorithm (lattice reduction plus a multidimensional QFT), with different space–time tradeoffs from Shor. It still uses no ζ or KT.

**Resource estimates.** Breaking RSA-2048 with Shor requires fault-tolerant quantum computing. Gidney–Ekerå estimate about 20 million noisy physical qubits for 8 hours, under 0.1% gate error, a 1 μs surface-code cycle, and 10 μs classical reaction time [28]. Gidney's 2025 revision estimates under one million noisy qubits for under a week [29]. These are resource estimates, not demonstrations; experimental Shor-style factorizations remain at small integers.

**Conclusion.** Shor → RSA-breaking is ESTABLISHED (given fault tolerance). Shor → a ζ/KT-derived alternative is not: no such alternative exists in the literature.

---

## 5. What is mathematically real and worth investigating

The following are genuine mathematical objects. None of them currently yields an RSA-breaking algorithm, but each admits a sharp, falsifiable question.

### 5.1 Real objects

1. **GUE spectral statistics.** Montgomery's pair-correlation conjecture [1], Odlyzko's numerical evidence [2], and Keating–Snaith moment predictions [3]. The zeros behave statistically like GUE eigenvalues; the conjecture remains open.
2. **Primon gas and Bost–Connes.** ζ as a partition function [12, 13], and a genuine KMS phase transition with symmetry breaking at β = 1 [14]. This is the sharpest existing "ζ ↔ phase transition" theorem, and it is not KT.
3. **Berry–Keating / Russian-doll / cyclic RG.** A formal spectral realization [4], a quantization with cyclic RG [5], and KT RG flow cycles [6]. Only the smooth zero density is reproduced.
4. **Lee–Yang zeros.** A theorem about partition-function zeros on a line/circle [15, 16], with a formal analogy to the critical line.
5. **Class-group factoring and L-functions.** A real algorithmic use of L-functions at s = 1, with GRH-conditional N^(1/5) complexity [24, 34].
6. **The Ising equivalence claims.** Extraordinary claims [32, 33] that require independent checking.

### 5.2 Falsifiable next steps

- **NS1 (spectral statistics).** Compute the nearest-neighbour spacing distribution and number variance of the spectrum of Sierra's Russian-doll Hamiltonian at finite truncation [5], and compare with GUE and with the first 10^4 ζ zeros. If only the smooth density matches and the correlations do not, the Berry–Keating/Sierra route is a density model, not a spectral realization. This is a finite numerical computation.
- **NS2 (Bost–Connes and computation).** Determine whether there is a polynomial-time reduction from order finding modulo N to sampling from a Bost–Connes KMS state at β > 1 [14]. If no reduction exists, the "phase transition → factoring" idea has no computational content. A proof of impossibility would be a theorem; a construction would be a major result.
- **NS3 (KT and ζ).** Try to construct a 2D Coulomb gas whose partition function is a Dirichlet series and whose KT transition temperature is tied to a zero of that series. This is the only way to turn "RH → KT" into a mathematical statement. A concrete test: for a truncated model, locate the KT point numerically and check whether it approaches 1/2. If no such model can be written, the link remains a word association.
- **NS4 (RH and factoring complexity).** Determine whether the GRH-conditional N^(1/5) class-group bound [34] can be improved to polynomial under RH/GRH, or prove a barrier. This is a well-posed question in computational number theory.
- **NS5 (NFS heuristics).** At 100–200 bits, compare NFS relation-collection rates using actual prime counts with those using RH-optimal prime counts [17, 18]. If the rate is unchanged (the expected outcome), RH has no algorithmic content for factoring.
- **NS6 (Ising claims).** Independently check the claimed equivalence [32] against known zeros and known pair correlation [1]. If the claimed proof of GRH were correct, it should reproduce the known statistics; a mismatch falsifies it.

---

## 6. What is not real

Stated plainly:

- **RH does not imply KT, and KT does not imply RH.** No theorem, construction, or paper connects them (Section 4.1).
- **KT has no known connection to prime numbers or ζ zeros.** The arXiv metadata searches return only unrelated papers (Section 2).
- **A phase transition is not an algorithm.** Neither RH nor KT yields a factoring procedure; the KT → factoring link is a category error (Section 4.2).
- **Shor's algorithm does not use ζ zeros or KT.** Its speedup comes from phase estimation and the QFT over Z_N (Section 4.4).
- **RH does not break RSA.** Even a proof of RH would leave factoring hard as far as anyone knows; no implication is known (Section 4.3).
- **Schnorr's "destroys RSA" claim is not established.** The original preprint was withdrawn, and independent tests did not reproduce it [25, 26].
- **Quantum annealing has no demonstrated asymptotic advantage for factoring.** The D-Wave demonstrations are small [27].
- **The Ising-model "proof" of GRH is unverified.** It should not be treated as established [32, 33].

---

## 7. References

[1] H. L. Montgomery, "The pair correlation of zeros of the zeta function", *Proc. Sympos. Pure Math.* **24** (1973), 181–193.

[2] A. M. Odlyzko, "On the distribution of spacings between zeros of the zeta function", *Math. Comp.* **48** (1987), 273–308. DOI: 10.1090/S0025-5718-1987-0866115-0.

[3] J. P. Keating and N. C. Snaith, "Random matrix theory and ζ(1/2+it)", *Comm. Math. Phys.* **214** (2000), 57.

[4] M. V. Berry and J. P. Keating, "H = xp and the Riemann zeros", in *Supersymmetry and Trace Formulae: Chaos and Disorder* (eds. J. P. Keating, D. E. Khmelnitskii, I. V. Lerner), NATO ASI Series **370**, Kluwer/Plenum (1999), 355–367. DOI: 10.1007/978-1-4615-4875-1_19.

[5] G. Sierra, "The Riemann zeros and the cyclic renormalization group", *J. Stat. Mech.* (2005) P12006. arXiv:math/0510572. DOI: 10.1088/1742-5468/2005/12/P12006.

[6] A. LeClair, J. M. Román and G. Sierra, "Russian doll renormalization group, Kosterlitz–Thouless flows, and the cyclic sine-Gordon model", *Nucl. Phys.* **B675** (2003), 584. arXiv:hep-th/0301042.

[7] V. L. Berezinskii, "Destruction of long-range order in one-dimensional and two-dimensional systems having a continuous symmetry group I. Classical systems", *Sov. Phys. JETP* **32** (1971), 493. (Russian original: *Zh. Eksp. Teor. Fiz.* **59** (1970), 907.)

[8] V. L. Berezinskii, "Destruction of long-range order in one-dimensional and two-dimensional systems possessing a continuous symmetry group II. Quantum systems", *Sov. Phys. JETP* **34** (1972), 610. (Russian original: *Zh. Eksp. Teor. Fiz.* **61** (1971), 1144.)

[9] J. M. Kosterlitz and D. J. Thouless, "Ordering, metastability and phase transitions in two-dimensional systems", *J. Phys. C: Solid State Phys.* **6** (1973), 1181–1203. DOI: 10.1088/0022-3719/6/7/010.

[10] J. M. Kosterlitz, "The critical properties of the two-dimensional XY model", *J. Phys. C: Solid State Phys.* **7** (1974), 1046. DOI: 10.1088/0022-3719/7/6/005.

[11] J. Fröhlich and T. Spencer, "The Kosterlitz–Thouless transition in two-dimensional Abelian spin systems and the Coulomb gas", *Comm. Math. Phys.* **81** (1981), 527–602. DOI: 10.1007/BF01208273.

[12] B. Julia, "Statistical theory of numbers", in *Number Theory and Physics* (eds. J.-M. Luck, P. Moussa, M. Waldschmidt), Springer Proc. Phys. **47**, Springer (1990), 276–293.

[13] D. Spector, "Supersymmetry and the Möbius inversion function", *Comm. Math. Phys.* **127** (1990), 239–252. DOI: 10.1007/BF02096755.

[14] J.-B. Bost and A. Connes, "Hecke algebras, type III factors and phase transitions with spontaneous symmetry breaking in number theory", *Selecta Math. (N.S.)* **1** (1995), 411–457. DOI: 10.1007/BF01589495.

[15] C. N. Yang and T. D. Lee, "Statistical theory of equations of state and phase transitions. I. Theory of condensation", *Phys. Rev.* **87** (1952), 404. DOI: 10.1103/PhysRev.87.404.

[16] T. D. Lee and C. N. Yang, "Statistical theory of equations of state and phase transitions. II. Lattice gas and Ising model", *Phys. Rev.* **87** (1952), 410. DOI: 10.1103/PhysRev.87.410.

[17] H. von Koch, "Sur la distribution des nombres premiers", *Acta Math.* **24** (1901).

[18] L. Schoenfeld, "Sharper bounds for the Chebyshev functions θ(x) and ψ(x). II", *Math. Comp.* **30** (1976), 337–360. DOI: 10.2307/2005976.

[19] P. W. Shor, "Algorithms for quantum computation: discrete logarithms and factoring", *Proc. 35th Annual Symposium on Foundations of Computer Science* (FOCS), IEEE (1994), 124–134. DOI: 10.1109/SFCS.1994.365700.

[20] P. W. Shor, "Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer", *SIAM J. Comput.* **26** (1997), 1484–1509. arXiv:quant-ph/9508027. DOI: 10.1137/S0097539795293172.

[21] M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information*, Cambridge University Press (2000), §5.3.

[22] H. W. Lenstra, Jr., "Factoring integers with elliptic curves", *Ann. of Math.* **126** (1987), 649–673. DOI: 10.2307/1971363.

[23] A. K. Lenstra and H. W. Lenstra, Jr. (eds.), *The Development of the Number Field Sieve*, Lecture Notes in Mathematics **1554**, Springer (1993). DOI: 10.1007/BFb0091534. See J. P. Buhler, H. W. Lenstra, Jr., C. Pomerance, "Factoring integers with the number field sieve", ibid., 50–94, DOI: 10.1007/BFb0091539.

[24] H. W. Lenstra, Jr. and C. Pomerance, "A rigorous time bound for factoring integers", *J. Amer. Math. Soc.* **5** (1992), 483–516. https://www.ams.org/journals/jams/1992-05-03/S0894-0347-1992-1137100-0/.

[25] C. P. Schnorr, "Fast factoring integers by SVP algorithms, corrected", IACR Cryptology ePrint Archive 2021/933. https://eprint.iacr.org/2021/933. Original version: ePrint 2021/232 (withdrawn), https://eprint.iacr.org/2021/232.

[26] L. Ducas, SchnorrGate: testing Schnorr's factorization claim in Sage. https://github.com/lducas/SchnorrGate.

[27] S. Jiang, K. A. Britt, A. J. McCaskey, T. S. Humble, S. Kais, "Quantum annealing for prime factorization", arXiv:1804.02733; *Sci. Rep.* **8** (2018), 17667.

[28] C. Gidney and M. Ekerå, "How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits", *Quantum* **5** (2021), 433. arXiv:1905.09749.

[29] C. Gidney, "How to factor 2048 bit RSA integers with less than a million noisy qubits", arXiv:2505.15917 (2025).

[30] O. Regev, "An efficient quantum factoring algorithm", arXiv:2308.06572 (2023).

[31] G. L. Miller, "Riemann's hypothesis and tests for primality", *J. Comput. System Sci.* **13** (1976), 300–317.

[32] Z. D. Zhang, "Equivalence between the zero distributions of the Riemann zeta function and a competing two-dimensional Ising model", arXiv:2411.16777; *Physics Letters A* (2026), ScienceDirect PII S0375960126005852.

[33] Z. D. Zhang, "Equivalence between the pair correlation functions of primes and of spins in a two-dimensional Ising model with randomly distributed competing interactions", arXiv:2508.14938.

[34] S. S. Wagstaff, Jr., "Complexity of factoring integers", course notes (2014). https://www.cs.purdue.edu/homes/ssw/2014c.pdf.

[35] S. Gubser, Z. H. Saleem, S. S. Schoenholz, B. Stoica, J. Stokes, "Nonlinear sigma models with compact hyperbolic target spaces", arXiv:1510.02129.

[36] C. Garban and A. Sepúlveda, "Statistical reconstruction of the Gaussian free field and KT transition", arXiv:2002.12284.

[37] B. Riemann, "Ueber die Anzahl der Primzahlen unter einer gegebenen Grösse", *Monatsberichte der Berliner Akademie* (1859).

[38] C. M. Newman, *Statistical Mechanics and the Riemann Hypothesis*, minicourse notes, East China Normal University (2016). https://math.ecnu.edu.cn/gg/Math_Minicourse_by_Prof_Newman_20160223_to_20160322.pdf.

---

## 8. Numerical checks run locally (2026-12-12)

These are my own computations, not literature claims. They were run with Python 3 +
NumPy/SciPy only (no mpmath), and they test the three links that can be tested at small
scale. They do **not** establish any RH→KT→factoring path; they measure what the real
bridges actually contain.

### 8.1 Zeta zeros are GUE-like, not Poisson (the only real RH ↔ statistical-mechanics bridge)

Zeros of ζ(½+it) on t ∈ [10, 400] were computed from the Riemann–Siegel Z function
(θ(t) from `loggamma`, first RS correction term), then unfolded with the smooth count
N(T) ≈ (T/2π) log(T/2πe) + 7/8. The computation reproduces the known zeros to ~3×10⁻³,
which is irrelevant for spacing statistics.

| statistic | measured (201 zeros) | GUE | Poisson |
|---|---|---|---|
| mean spacing | 0.9991 | 1 | 1 |
| variance | 0.131 | ≈0.178 | 1 |
| KS distance to CDF | — | **0.0713** | **0.3527** |
| small-s CDF log-log slope | 4.12 | 3 (density ∼ s²) | 1 |

The zeros show level repulsion and clearly prefer GUE over Poisson. Since GUE
eigenvalues are a 2D Coulomb gas at β = 2, this is the legitimate sense in which
"Riemann zeros" and "KT physics" share a mathematical setting. It says nothing about
algorithms, and it is a *statistical* match, not a spectral identification.

### 8.2 The exact ζ ↔ partition-function identity is the primon gas, and its singularity is not KT

∏ₚ (1 − p^−β)^−1 = ζ(β) over the 148,933 primes below 2×10⁶:

| β | product over primes | ζ(β) |
|---|---|---|
| 2.0 | 1.644934 | 1.644934 |
| 1.5 | 2.612149 | 2.612375 |
| 1.2 | 5.509496 | 5.591582 |
| 1.05 | 14.412765 | 20.580844 |
| 1.01 | 22.596095 | 100.577943 |

The identity is exact in the limit; the gap as β→1⁺ is the truncated tail. The
divergence at β = 1 is a **simple pole**, ζ(β) ~ 1/(β−1), i.e. a Hagedorn-type
singularity. A KT transition is an essential singularity, ξ ~ e^{c/√(T−T_c)}. They are
different kinds of criticality; calling the zeta pole "KT" is an analogy, not a theorem.

### 8.3 RSA-breaking needs an order oracle, and zeta statistics do not supply one

For N = p·q, with k = ord_N(a) computed by reducing λ(N) = lcm(p−1, q−1) (the factors
are known here: the experiment tests the mechanism, not the hardness), Shor's classical
tail succeeds as follows (400 random bases, seed 7):

| N | success rate | mean order k | λ(N) | classical order search ~√k |
|---|---|---|---|---|
| 3,233 | 0.615 | 422 | 780 | 20 |
| 1,022,117 | 0.890 | 93,487 | 255,024 | 305 |
| 4,295,229,443 | 1.000 | 1,010,094,786 | 2,147,549,184 | 31,781 |

Once k is known the factor follows by gcd(a^{k/2} ± 1, N). The entire problem is
obtaining k. The order lives in the finite group (ℤ/Nℤ)*; no zeta-zero statistic enters
it. Any claimed RH/KT route to RSA must therefore supply a faster order oracle, and
nothing in Sections 8.1–8.2 does.

### 8.4 What these checks leave open

- **NS1 remains open.** I checked the ζ zeros against GUE, not the spectrum of Sierra's
  Russian-doll Hamiltonian at finite truncation [5]; that is the computation that would
  decide whether the Berry–Keating/Sierra route is a density model or a spectral
  realization.
- **NS3 remains open.** No 2D Coulomb gas with a Dirichlet-series partition function was
  constructed here; until one is written down, "RH → KT" is a word association.
- **None of this touches factoring asymptotics.** The order-finding table is small-N
  and uses the known factors to compute k; it demonstrates the mechanism, not a speedup.
