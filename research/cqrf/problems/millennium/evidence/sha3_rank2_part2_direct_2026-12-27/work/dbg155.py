import sys,json
sys.path.insert(0,"scripts")
import rank2_sha_side as R
D=R.D
lab="r2_155_1331"
p=[l.rstrip("\n").split("\t") for l in open("candidates.tsv") if l.startswith(lab)][0]
a=json.loads(p[1]);T=json.loads(p[2]);gens=p[4]
d0=D.gp_data(a,T,gens); S=sorted(set(int(x) for x in D.parse_vec(d0["S"])))
print("S",S)
gd=R.gp_points(a,gens); G0=D._parse_points(gd["G0"]); Gp=D._parse_points(gd["Gp"])
print("G0",G0); print("Gp",Gp); print("RP",gd["RP"],"TOR",gd["TOR"])
for (x,y) in G0: print("y",y,[R.vq(y,pr)%3 for pr in S])
print("1/a3",[R.vq(R.F(1,int(a[2])),pr)%3 for pr in S])
alpha,EP,_=R.alpha_prime_data(a,T,gens)
als=[alpha(x,y) for (x,y) in Gp]; print("alphas",als)
print(R.class_rank_K(als))
