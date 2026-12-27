import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=int(sys.argv[1])
rows=json.load(open('out/all_243_cubics.json'))
def run(r):
    out=subprocess.run(['./code/ptsearch',str(H)]+[str(x) for x in r['c']],capture_output=True,text=True).stdout
    pts=sorted(set(tuple(map(int,l.split()[1:])) for l in out.splitlines() if l.startswith('POINT')))
    return r['class'],pts
with ThreadPoolExecutor(4) as ex: res=list(ex.map(run,rows))
json.dump([{"class":c,"npoints":len(p),"smallest_points":sorted(p,key=lambda q:max(map(abs,q)))[:3]} for c,p in res],open(f'out/step9_points_H{H}.json','w'))
have=[c for c,p in res if p]
print("H =",H,": classes (of 243) with a primitive rational point of height <=H:",len(have))
for c,p in res:
    if p: print(c,min(p,key=lambda q:max(map(abs,q))))
