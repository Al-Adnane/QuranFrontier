"""Outputs of the original modules, saved before the merge."""
import json, sys, dataclasses, enum
sys.path.insert(0, "."); sys.setrecursionlimit(5000)
from research.cqrf.ml import (fatiha_model as fm, fatiha_cosmic as fc, fatiha_exhaustive as fe, fatiha_protocol as fp, fatiha_page as pg,
  isnad_menger, institution, ars_confluence, typed_dispatch, extraction_bounds)
from research.cqrf.qmath.text import READINGS as ALL
out = {}
for r in ALL:
    m = fm.build(r)
    out["model/" + r] = m
for r in ("asim.hafs", "nafi.warsh", "hamza.khalaf", "kisai.duri"):
    if r not in ALL: continue
    m = out["model/" + r]; ch = fm.verify(m)
    out["report/" + r] = fm.report(m, ch); out["math/" + r] = fm.math_only(m); out["checks/" + r] = ch
    out["open/" + r] = fm.open_points(m); out["protocol/" + r] = fp.build(r, fm.COMMENTATORS, m["verses"])
for r in ("asim.hafs", "nafi.warsh"):
    c = fc.cosmic(r); out["cosmic/" + r] = {k: v for k, v in c.items() if k not in ("model", "protocol")}
    out["cosmicchecks/" + r] = fc.verify_cosmic(c)
out["exhaustive"] = fe.build_both()
out["page"] = pg.page(fm.build())
out["demo"] = repr((isnad_menger.demo(), sorted(institution.demo().items(), key=str), ars_confluence.claim_confluence(*ars_confluence.state_dependent_counterexample()[:2]),
  [(n, typed_dispatch.codomain_of(n).value) for n, *_ in fm.LAYERS], extraction_bounds.certify_by_sampling(None, 100, 0)))
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, sort_keys=True, indent=0)
print(len(out), "outputs; readings", len(ALL))
