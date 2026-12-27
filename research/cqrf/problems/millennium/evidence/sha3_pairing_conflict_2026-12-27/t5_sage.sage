E=EllipticCurve([11,0,630,0,0]); Ep=E.isogeny_codomain(E(0,0)); Ep=Ep.minimal_model()
for name,C in (("E",E),("E'",Ep)):
    G=C.saturation(C.gens())[0] if hasattr(C,'saturation') else C.gens()
    R=C.regulator(proof=False) if False else matrix(QQ,[[C.height_pairing_matrix(G)[i,j] for j in range(2)] for i in range(2)]).det()
    cp=prod(C.tamagawa_numbers()); T=C.torsion_order(); Om=C.period_lattice().omega()
    Lr=C.lseries().deriv_at1(1) if False else None
    print(name,"conductor",C.conductor(),"torsion",T,"prod c_p",cp,"Omega",Om,"Reg",R)
    # analytic sha from L''(1)
    Ld=C.lseries().dokchitser(prec=30).derivative(1,2)
    sha=Ld/2/(Om*R*cp/T^2)
    print(name,"L''(1)/2 =",Ld/2," analytic Sha (BSD-conditional) =",sha)
