import sys, json, time
from multiprocessing import Pool
sys.path.insert(0, "scripts")
import indep3
from fractions import Fraction

def parse_pts(s):
    if not s: return []
    pts = json.loads(s.replace("/", "/").replace(" ", "")) if False else None
    s = s.strip()[1:-1]
    out = []; depth = 0; cur = ""
    for ch in s:
        if ch == "[": depth += 1
        if depth: cur += ch
        if ch == "]":
            depth -= 1
            if depth == 0:
                x, y = cur.strip("[]").split(","); out.append((Fraction(x.strip()), Fraction(y.strip()))); cur = ""
    return out

MODE='cache'; MUTATE='none'
def _init(m, mu):
    global MODE, MUTATE
    MODE, MUTATE = m, mu

def work(row):
    label, a1, a3, exp, src, gens = row
    t = time.time()
    try:
        o, r = indep3.result(int(a1), int(a3), cache=(MODE != "nocache"), mutate=(None if MUTATE == "none" else MUTATE))
    except Exception as ex:
        return {"label": label, "error": f"{type(ex).__name__}: {ex}"}
    rec = {"label": label, "a1": int(a1), "a3": int(a3), "expected": int(exp), "S0": o["S0"], "dim": o["dim"],
           "dim_lower": o["dim_lower"], "complete": o["complete"], "closed": o["closed"],
           "n_undecided": o["n_undecided"], "seconds": round(time.time()-t, 2)}
    # I5: images of known points and of the torsion point lie in the accepted set
    acc = set(o["accepted"])
    img = []
    if gens:
        for (x, y) in parse_pts(gens):
            a1i, a3i = int(a1), int(a3)
            assert y*y + a1i*x*y + a3i*y == x**3, ("point not on curve", label)
            img.append(indep3.point_class(a1i, a3i, o["S0"], x, y))
    img.append(indep3.torsion_class(int(a3), o["S0"]))
    rec["image_classes"] = [list(v) if isinstance(v, tuple) and (not v or isinstance(v[0], int)) else str(v) for v in img]
    rec["images_in_selmer"] = all(isinstance(v, tuple) and (not v or isinstance(v[0], int)) and v in acc for v in img) if o["complete"] else None
    return rec

if __name__ == "__main__":
    name, outp = sys.argv[1], sys.argv[2]
    MODE = sys.argv[3] if len(sys.argv) > 3 else "cache"
    MUTATE = sys.argv[4] if len(sys.argv) > 4 else "none"
    rows = [l.rstrip("\n").split("\t") for l in open(f"work/set_{name}.tsv")]
    rows = [r + [""]*(6-len(r)) for r in rows]
    import multiprocessing as mp
    with mp.Pool(3, initializer=_init, initargs=(MODE, MUTATE)) as pool:
        res = pool.map(work, rows, chunksize=1)
    with open(outp, "w") as f:
        for r in res: f.write(json.dumps(r, sort_keys=True) + "\n")
    ok = sum(1 for r in res if r.get("complete") and r["dim"] == r["expected"])
    und = sum(1 for r in res if "error" not in r and not r["complete"])
    err = sum(1 for r in res if "error" in r)
    mism = [r["label"] for r in res if r.get("complete") and r["dim"] != r["expected"]]
    notclosed = [r["label"] for r in res if "error" not in r and not r["closed"]]
    imgbad = [r["label"] for r in res if r.get("images_in_selmer") is False]
    print(f"set {name} mode={MODE} mutate={MUTATE}: n={len(res)} match={ok} undecided={und} errors={err} mismatch={len(mism)} notclosed={len(notclosed)} images_bad={len(imgbad)}")
    print("mismatch", mism[:20]); print("notclosed", notclosed[:10]); print("imgbad", imgbad[:10])
