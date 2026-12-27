import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from localsol import *
# known: x^3+2y^3+4z^3 = 0 has only the trivial... (insoluble at 3? x^3+3y^3+9z^3... ) use Selmer's classical: 3x^3+4y^3+5z^3=0 insoluble over Q_3 and Q_5? (Selmer: locally soluble except at 3)
F={(3,0,0):3,(0,3,0):4,(0,0,3):5}
for p in [2,3,5,7,11,13]: print("3x^3+4y^3+5z^3 at",p,search(F,p)["status"])
G={(3,0,0):1,(0,3,0):7,(0,0,3):49}
for p in [2,3,5,7,13]: print("x^3+7y^3+49z^3 at",p,search(G,p)["status"],"(expect insoluble only at 7)")
H={(3,0,0):1,(0,3,0):1,(0,0,3):1,(1,1,1):-3}  # singular curve x^3+y^3+z^3=3xyz, has points
print(search(H,7)["status"],search(H,3)["status"])
