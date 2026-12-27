// Verification script for Magma. Curves: Tate form  y^2 + a1*x*y + a3*y = x^3,  rational 3-torsion point (0,0).
// Curves are given in curves.tsv (columns a1, a3). The two names below
// (ThreeSelmerGroup and the isogeny-descent function) are written from memory and have NOT been
// checked against any Magma version: if a call is not recognised, replace it with the corresponding
// function in your Handbook (chapter "Elliptic Curves over the Rational Field", section "Descent").
// Quantities to report for each curve, printed one line per curve (see REQUEST.md):
//   label, dim Sel^3(E/Q), dim Sel^3(E'/Q), and, if your version has a descent by the 3-isogeny
//   with kernel <(0,0)>, dim Sel^phi(E/Q) and dim Sel^phihat(E'/Q).
SetLogFile("magma_output.txt");
curves := [* *];   // fill from curves.tsv: curves := [* <"label", a1, a3>, ... *];
function dim3(S)       // dimension over F_3 of a finite elementary abelian 3-group
    return Valuation(#S, 3);
end function;
for c in curves do
    label, a1, a3 := Explode(c);
    E := EllipticCurve([a1, 0, a3, 0, 0]);
    Ep := Codomain(IsogenyFromKernel(E, DivisionPolynomial(E, 3) div 1 select ... ));  // see note below
end for;
// NOTE for the user: constructing E' = E/<(0,0)> in Magma: 
//   T := E![0,0]; phi := IsogenyFromKernel(E, [T]);  Ep := Codomain(phi);   // verify against the Handbook
// and then, for each of E and Ep, the 3-Selmer group via the descent function of your version
// (the function that returns the 3-Selmer group as a set of ternary cubics is Stoll's ThreeDescent;
//  the 3-Selmer group itself is usually obtained from its output or from a ThreeSelmerGroup call).
