#!/usr/bin/env python3
"""Regression: the generalized builder reproduces the two known r2_124_239 cubics."""
import sys, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, "code"))
from torsor_build import build_cubic_from_ex, prim_int, coeffs_as_list, cubic_c4_c6, find_pi
from fractions import Fraction as Fr

a1, a3 = 124, 239
c4E = a1 ** 4 - 24 * a1 * a3
c6E = -(a1 ** 6) + 36 * a1 ** 3 * a3 - 216 * a3 ** 2
PI = {p: find_pi(p) for p in [7, 13, 19, 157]}
known = {
    (0, 2, 0, 0, 0): [-271453, 0, 0, 372, -372, 372, 1, 12, -15, 1],
    (1, 0, 2, 0, 0): [-146167, 0, 0, 372, -372, 372, 5, -21, 6, 5],
}
ok = True
for ex, expect in known.items():
    F, u, n = build_cubic_from_ex(ex, [7, 13, 19, 157], PI, a1, a3)
    Fi, scale = prim_int(F)
    got = coeffs_as_list(Fi)
    jac = cubic_c4_c6(Fi, c4E, c6E)
    match = got == expect
    ok = ok and match and jac["jacobian_is_E_over_Q"] and jac["mu"] == "9"
    print(ex, "class_rep u,n=", u, n, "scale=", scale)
    print("  got   ", got)
    print("  expect", expect, "match:", match, "mu:", jac["mu"], "jac_ok:", jac["jacobian_is_E_over_Q"])
print("REGRESSION_OK:", ok)
raise SystemExit(0 if ok else 1)
