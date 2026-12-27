/* CORRECTION (2026-12-27, coordinator lane): this file computes NAIVE GLOBAL HILBERT
   SYMBOLS of the two Selmer classes. That is NOT a Cassels-Tate pairing value: both
   classes lie in Sel^phihat(E'), while the local Tate pairing requires one class from
   H^1(E[phi]) and one from H^1(E'[phihat]); the naive cup product is zero because the
   Weil pairing is trivial on E'[phihat] x E'[phihat]. Do not cite this file as a CT
   computation. The actual Cassels-Tate pairing for r2_11_630 (van Beek-Fisher
   algorithm, alternating matrix of rank 2, non-zero on [7] vs [5]) is in
   evidence/sha3_cassels_tate_pairing_2026-12-27/RESULT.md. See also
   evidence/PENDING_ELEMENTS_UPDATE_2026-12-27.md item 4 (type correction). */
default(realprecision, 100);
/* Compute Cassels-Tate pairing value for r2_11_630 class [7] and [5] */
/* The pairing is the Hilbert symbol (a,b) at the bad primes */
print("Cassels-Tate pairing for r2_11_630 (class [7] vs class [5]):");
print();
print("  hilbert(7, 5, 7) = ", hilbert(7, 5, 7));
print("  hilbert(7, 5, 3) = ", hilbert(7, 5, 3));
print("  hilbert(7, 5, 2) = ", hilbert(7, 5, 2));
print("  hilbert(7, 5, 5) = ", hilbert(7, 5, 5));
print("  hilbert(7, 5, 15679) = ", hilbert(7, 5, 15679));
print();
print("  Self-pairing hilbert(7, 7, 7) = ", hilbert(7, 7, 7));
print("  Self-pairing hilbert(5, 5, 5) = ", hilbert(5, 5, 5));
