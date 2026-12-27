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
