load('code/step4_classes.sage')
import sys
def cvec(ex):
    u,n=class_rep(ex); F=prim_int(build_cubic_min(u,n)); d={tuple(m.exponents()[0]):int(c) for c,m in zip(F.coefficients(),F.monomials())}
    order=[(3,0,0),(2,1,0),(2,0,1),(1,2,0),(1,1,1),(1,0,2),(0,3,0),(0,2,1),(0,1,2),(0,0,3)]
    return [d.get(e,0) for e in order]
if __name__=="__main__":
    pass
