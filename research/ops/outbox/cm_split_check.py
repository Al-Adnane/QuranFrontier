#!/usr/bin/env python3.14
"""Check CM status of sample family curves via PARI."""
import subprocess, tempfile, json, re

GP = "/opt/homebrew/bin/gp"

curves = [
    [-7, 0, 7, 0, 0],
    [1, 0, 1, -75, 242],
    [1, 0, 1, -680, 6762],
    [1, 0, 0, -387, 2881],
    [0, 1, 1, -1373, 19131],
    [0, 1, 1, -1293, 21540],
    [0, 1, 1, -5155, 140756],
    [0, 1, 0, 23, 24],
    [0, 1, 1, -13491, 598665],
    [0, 0, 1, -450, 3674],
]

script = """
default(realprecision, 100);
""" + "\n".join([
    f"E=ellinit({c}); j=ellj(E); print('N=', ellglobalred(E)[1], ' j=', j);"
    for c in curves
]) + "\n"

with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
    f.write(script)
    path = f.name

r = subprocess.run([GP, "-q", path], capture_output=True, text=True, timeout=120)
print(r.stdout)
if r.stderr:
    print("STDERR:", r.stderr[-500:])
