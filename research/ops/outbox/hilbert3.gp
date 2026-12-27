default(realprecision, 100);
/* Check PARI hilbert function for 3-torsion */
print("p=3:");
print("  hilbert(7, 5, 3) = ", hilbert(7, 5, 3));
print("  hilbert(7, 7, 3) = ", hilbert(7, 7, 3));
print("  hilbert(5, 5, 3) = ", hilbert(5, 5, 3));
print();
print("p=7 (split, p ≡ 1 mod 3):");
print("  hilbert(7, 5, 7) = ", hilbert(7, 5, 7));
print();
print("p=5 (inert, p ≡ 2 mod 3):");
print("  hilbert(7, 5, 5) = ", hilbert(7, 5, 5));
