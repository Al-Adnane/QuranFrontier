R.<X,Y,Z>=QQ[]
E=EllipticCurve([11,0,630,0,0]); phi=E.isogenies_prime_degree(3)
print("E j",E.j_invariant(),[ (f.codomain().j_invariant(), f.kernel_polynomial()) for f in phi])
Ep=[f.codomain() for f in phi if f.kernel_polynomial().degree()==1][0]
print("Ep",Ep.ainvs(),Ep.j_invariant(), Ep.conductor())
def jac(u):
    F=u[0]*X^3+u[1]*Y^3+u[2]*Z^3-11*X*Y*Z
    P=(1,-1,0)
    return EllipticCurve_from_cubic(F,P).codomain().j_invariant()
print("trivial-class cubic (1,1,630) Jacobian j:",jac((1,1,630)), " equals E:",jac((1,1,630))==E.j_invariant()," equals Ep:",jac((1,1,630))==Ep.j_invariant())
