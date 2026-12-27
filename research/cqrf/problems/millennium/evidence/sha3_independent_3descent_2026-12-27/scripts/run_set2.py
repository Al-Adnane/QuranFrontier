import sys, json, time
sys.path.insert(0, "scripts")
import stage2
MODE = "plain"; MUTATE = "none"
def _init(m, mu):
    global MODE, MUTATE
    MODE, MUTATE = m, mu
def work(row):
    label, a1, a3, exp, src, gens = row
    t = time.time()
    try:
        o = stage2.result2(int(a1), int(a3), widen=(MODE == "widen"), mutate=(None if MUTATE == "none" else MUTATE))
    except Exception as ex:
        return {"label": label, "error": f"{type(ex).__name__}: {ex}"}
    return {"label": label, "a1": int(a1), "a3": int(a3), "expected": int(exp), "split": o["split"], "dim": o["dim"],
            "dim_lower": o["dim_lower"], "complete": o["complete"], "closed": o["closed"], "n_undecided": o["n_undecided"],
            "accepted": o["accepted"], "seconds": round(time.time()-t, 2)}
if __name__ == "__main__":
    import multiprocessing as mp
    name, outp = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else "plain"
    mut = sys.argv[4] if len(sys.argv) > 4 else "none"
    rows = [l.rstrip("\n").split("\t") for l in open(f"work/set2_{name}.tsv")]
    rows = [r + [""]*(6-len(r)) for r in rows]
    with mp.Pool(3, initializer=_init, initargs=(mode, mut)) as pool:
        res = pool.map(work, rows, chunksize=1)
    with open(outp, "w") as f:
        for r in res: f.write(json.dumps(r, sort_keys=True) + "\n")
    ok = sum(1 for r in res if r.get("complete") and r["dim"] == r["expected"])
    und = sum(1 for r in res if "error" not in r and not r["complete"])
    err = [r for r in res if "error" in r]
    mism = [r["label"] for r in res if r.get("complete") and r["dim"] != r["expected"]]
    notc = [r["label"] for r in res if "error" not in r and not r["closed"]]
    print(f"stage2 set {name} mode={mode} mutate={mut}: n={len(res)} match={ok} undecided={und} errors={len(err)} mismatch={len(mism)} notclosed={len(notc)}")
    print("mismatch", mism[:15]); print("notclosed", notc[:8]); print("errors", [(e['label'], e['error']) for e in err[:3]])
