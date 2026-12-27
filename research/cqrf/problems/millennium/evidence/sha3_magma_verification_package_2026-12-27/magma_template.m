// Template only. Written from memory; the function names below have NOT been checked against any Magma version.
// Check the Handbook chapter "Elliptic Curves over the Rational Field" (section on descent) for the exact names:
// the full 3-Selmer group is obtained through Stoll's ThreeDescent (it returns the Selmer elements as ternary cubics)
// or a ThreeSelmerGroup call, depending on the version.
// Curves: E = EllipticCurve([a1, 0, a3, 0, 0]); E' = EllipticCurve([...]) from the column Eprime_a_invariants.
// The printed line per curve should be: label, dim Sel^3(E), dim Sel^3(E'), software and version.
// Example of the intended loop (adapt the two Selmer calls):
//   for each row of curves.tsv do
//       E  := EllipticCurve([a1, 0, a3, 0, 0]);
//       Ep := EllipticCurve([ep1, ep2, ep3, ep4, ep6]);
//       // dimE  := <dimension over F_3 of the 3-Selmer group of E>;
//       // dimEp := <dimension over F_3 of the 3-Selmer group of Ep>;
//       print label, dimE, dimEp;
//   end for;
