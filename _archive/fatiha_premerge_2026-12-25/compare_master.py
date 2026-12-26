"""Compare fatiha_master with the outputs saved from the original modules."""
import ast, json, sys
from pathlib import Path
sys.path.insert(0, "."); H = Path(__file__).parent
from research.cqrf.ml import fatiha_master as fm, fatiha_page as pg
old = json.load(open(H / "baseline/original.json")); n = lambda x: json.loads(json.dumps(x, ensure_ascii=False)); bad = []; same = 0
def eq(k, new):
    global same
    if n(new) == old[k]: same += 1
    else: bad.append(k)
for k in [k for k in old if k.startswith("model/")]: eq(k, fm.build(k[6:]))
for k in [k for k in old if k.startswith("report/")]:
    r = k[7:]; m = fm.build(r); ch = fm.verify(m)
    eq(k, fm.report(m, ch)); eq("math/"+r, fm.math_only(m)); eq("checks/"+r, ch); eq("open/"+r, fm.open_points(m)); eq("protocol/"+r, fm.build_protocol(r, fm.COMMENTATORS, m["verses"]))
eq("page", pg.page(fm.build()))
import dataclasses
d = repr((fm.demo_isnad(), sorted(fm.demo_institution().items(), key=str), fm.claim_confluence(*fm.state_dependent_counterexample()[:2]), [(x, fm.codomain_of(x).value) for x, *_ in fm.LAYERS], fm.certify_by_sampling(None, 100, 0)))
eq("demo", d)
print("identical:", same, "of", same + len(bad), "| differ:", bad)
for r in fm.READINGS:
    c = fm.cosmic(r); o = old["cosmic/"+r]
    x = {k: v for k, v in n(c).items() if k not in ("model", "protocol")}
    for f in o["fibres"].values(): f["extensions"]["in every extension"] = f["extensions"].pop("ijmāʿ")
    print(r, "cosmic keys that differ:", [k for k in o if o[k] != x.get(k)], "| new open points:", [p for p in x["open_points"] if p not in o["open_points"]])
    v = fm.verify_cosmic(c); print("  checks", sum(v.values()), "/", len(v), "| gone:", set(old["cosmicchecks/"+r]) - set(v), "| new:", set(v) - set(old["cosmicchecks/"+r]))
    e, oe = n(fm.build_exhaustive(r)), old["exhaustive"]["readings"][r]
    print("  exhaustive keys that differ:", [k for k in oe if oe[k] != e[k]])
names = set(dir(fm)); gone = []
for f in sorted((H / "replaced").glob("*.py")):
    for x in ast.parse(f.read_text()).body:
        for nm in ([x.name] if isinstance(x, (ast.FunctionDef, ast.ClassDef)) else [t.id for t in ast.walk(x) if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store)] if isinstance(x, (ast.Assign, ast.AnnAssign)) else []):
            if nm not in names: gone.append(f"{f.stem}.{nm}")
print("original names not in the master under the same name:", gone)
