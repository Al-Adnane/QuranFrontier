import sys, json, os, time
os.environ["S2_PMAX_CHILD"] = "4000"
sys.path.insert(0, "scripts")
import stage2
rows = [("r2_174_1009", 174, 1009), ("39753d2", 174, 631), ("183638n1", 31, 1009), ("206622e2", -87, 883),
        ("345163a2", 110, 49309), ("285894d2", 111, 2269), ("467334h2", -69, 3709)]
out = open("logs/hard_widen.jsonl", "a")
for lab, a1, a3 in rows:
    t = time.time(); o = stage2.result2(a1, a3, widen=True)
    out.write(json.dumps({"label": lab, "a1": a1, "a3": a3, "dim": o["dim"], "complete": o["complete"], "n_undecided": o["n_undecided"], "n_accepted": o["n_accepted"], "seconds": round(time.time()-t)}) + "\n"); out.flush()
