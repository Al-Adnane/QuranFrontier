#!/usr/bin/env python3
"""Extract the stored minus-part K(S,3) representatives and E'(Q) Kummer image
classes for this curve from the existing direct-Selmer artifacts (read-only).

Writes out/input_classes.json (also stored in the folder for reproducibility).
"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
label = os.path.basename(HERE).split("_2026-")[0].replace("sha3_torsor_", "")
if label == "r2_159_449":
    base = os.path.join(HERE, "..", "sha3_rank2_controls_2026-12-27", "direct_selmer")
elif label in ("r2_155_1331", "r2_174_1009"):
    base = os.path.join(HERE, "..", "sha3_rank2_part2_direct_2026-12-27", "direct_selmer")
else:
    raise SystemExit("unknown label " + label)

phi = None
for line in open(os.path.join(base, "phi_side_classes.jsonl")):
    d = json.loads(line)
    if d.get("label") == label:
        phi = d
        break
side = None
for line in open(os.path.join(base, "sha_side.jsonl")):
    d = json.loads(line)
    if d.get("label") == label:
        side = d
        break
assert phi is not None and side is not None, (label, phi, side)
a1, a3 = phi["label"].split("_")[1:3]
cfg = {
    "label": label,
    "a1": int(a1),
    "a3": int(a3),
    "S": phi["S"],
    "basis": phi["basis"],
    "representatives": phi["representatives"],
    "alphas": side["Gp_alpha_classes"],
    "phi_source": os.path.relpath(os.path.join(base, "phi_side_classes.jsonl"), os.path.join(HERE, "..")),
    "sha_side_source": os.path.relpath(os.path.join(base, "sha_side.jsonl"), os.path.join(HERE, "..")),
}
json.dump(cfg, open("out/input_classes.json", "w"), indent=1)
print("wrote out/input_classes.json for", label)
