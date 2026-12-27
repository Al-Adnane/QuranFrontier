import inspect
E = EllipticCurve([-7,0,7,0,0])
doc = E.sha().p_primary_bound.__doc__
print(doc[:2500])
for lab,a in [("1862a1",[-7,0,7,0,0]),("201042o1",[1,-1,0,-3516,81116]),("308691b1",[0,0,1,306,2135])]:
    E = EllipticCurve(a).minimal_model()
    print(lab, "reduction at 3:", "good" if E.has_good_reduction(3) else "bad", "a3 =", E.ap(3) if E.has_good_reduction(3) else None, flush=True)
    for p in [3]:
        try:
            print("  p_primary_bound(%d) ="%p, E.sha().p_primary_bound(p), flush=True)
        except Exception as ex:
            print("  p_primary_bound(%d) error:"%p, type(ex).__name__, str(ex)[:300], flush=True)
