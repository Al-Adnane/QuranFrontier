import json, itertools
sel=set(map(tuple,json.load(open('out/step5b_selmer_classes.json'))))
def add(a,b): return tuple((x+y)%3 for x,y in zip(a,b))
def mul(k,a): return tuple((k*x)%3 for x in a)
def span(gens):
    S={(0,)*5}
    for g in gens:
        S={add(s,mul(k,g)) for s in S for k in range(3)}
    return S
# image of E'(Q) (from out/step7_*): H1 -> (1,2,1,0,1), H2 -> (1,1,0,1,1)
I=span([(1,2,1,0,1),(1,1,0,1,1)])
rep1,rep2=(0,2,0,0,0),(1,0,2,0,0)
G=span([(1,2,1,0,1),(1,1,0,1,1),rep1,rep2])
# closure/group test of the locally soluble set
is_group=all(add(a,b) in sel for a in sel for b in sel)
print("locally soluble everywhere (243 tested):",len(sel),"; closed under addition:",is_group)
print("image of E'(Q) (Kummer, from resolvent):",len(I),"classes; contained in soluble set:",I<=sel)
print("<image, rep1, rep2> has",len(G),"elements; equals the soluble set:",G==sel)
print("rep1 in image:",rep1 in I," rep2 in image:",rep2 in I)
sha=sorted(sel-I)
print("Selmer \\ image =",len(sha),"classes (nonzero elements of Sha(E)[phi]=Sel/image, 9 cosets of the image => 8 nonzero cosets)")
# cosets
cos=set(frozenset(add(s,i) for i in I) for s in sel); print("number of cosets of image in Selmer:",len(cos), "(= |Sha(E)[phi]| = 9 expected)")
json.dump({"selmer":sorted(map(list,sel)),"image":sorted(map(list,I)),"sha_classes":[list(c) for c in sha]},open('out/step11_groups.json','w'))
