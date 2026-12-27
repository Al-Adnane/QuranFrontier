#!/usr/bin/env bash
# One-command reproduction for the Sha[3] family note (2026-12-27).
#
# Reruns, into a fresh temporary directory, and compares with the stored outputs:
#   A. the 9 descent certificates evidence/sha3_isogeny_descent_*.json
#      (3 named curves 1862a1_E5, 201042o1, 308691b1; 6 rank-0 controls:
#      1638j3, 1953g3, 2366d1, 4914n1, 5514a2 with analytic Sha = 9, and 14a1 with Sha = 1);
#   B. the 28 rank-1 controls (evidence/sha3_positive_rank_controls_2026-12-27/);
#   C. a fixed sample of 50 family curves (evidence/sha3_family_2026-12-27/).
# Prints PASS/FAIL per block; exits nonzero on any mismatch or error.
#
# Nothing in evidence/ is written. The tooling scripts are imported/run unchanged.
# Requirements: PARI/GP 2.19.1 at /opt/homebrew/bin/gp (with elldata), python3.14.
# Sage is not needed for this script.
#
# Family sample: random.Random(20261227).sample(sorted(labels of family_list.tsv), 50),
# sorted; the 50 labels are listed below so the sample does not depend on Python's RNG.
#
# Compared fields.
#   A: rank, dim_sel_phihat, dim_sel_phi, excess, r_plus_1, cassels_ratio_exp,
#      all_local_spans_meet_formula, conclusion, S. The stored digest is NOT compared:
#      the stored certificates predate the field local_cassels_exp, so fresh digests
#      differ (recorded in evidence/sha3_isogeny_descent_verification_2026-12-27.md).
#   B, C: every field of the stored results.jsonl record except "seconds" (timing),
#      including digest, joined by label.
#
# Usage: bash tooling/reproduce_sha3_note.sh [WORKERS]   (default 6)
#        COMPARE_ONLY=<dir> bash tooling/reproduce_sha3_note.sh   (rerun only the comparison
#        against outputs already in <dir>; used for the negative test)
set -u
export PYTHONDONTWRITEBYTECODE=1
M="$(cd "$(dirname "$0")/.." && pwd)"
T="$M/tooling"; E="$M/evidence"
PY="${PY:-python3.14}"
GP="${GP:-/opt/homebrew/bin/gp}"
WORKERS="${1:-6}"

SAMPLE="108942e1 128490p1 130293a2 143299a1 144738t1 152235d2 155820i1 158442c1 179388e1
190860d1 204204b1 206710h1 210630f1 21793b1 221949h1 231714h2 245548a1 256158c1 263718x2
272610a4 282030o2 288820c1 292242i2 293898d1 313047b2 31689d2 328770s1 32942c1 33980a1
347490ck1 354159a2 373230cq2 389235k1 413490bg2 417582c1 418876c1 440910i1 472230z1 47235g1
478170dg1 486450do2 495414a2 49626d1 497070by2 497930f1 60822h1 81130x2 83230h1 87870n1
89870c1"

echo "reproduce_sha3_note.sh  start $(date -u +%FT%TZ)"
echo "M=$M"
echo "gp: $(echo 'print(version())' | "$GP" -q 2>/dev/null)   python: $("$PY" -V 2>&1)"
echo "sha256 tooling/sha3_isogeny_descent.py $(shasum -a 256 "$T/sha3_isogeny_descent.py" | cut -c1-64)"
echo "sha256 tooling/sha3_family_run.py      $(shasum -a 256 "$T/sha3_family_run.py" | cut -c1-64)"

if [ -n "${COMPARE_ONLY:-}" ]; then
  W="$COMPARE_ONLY"; echo "COMPARE_ONLY: using existing outputs in $W"
else
  W="$(mktemp -d "${TMPDIR:-/tmp}/sha3_repro.XXXXXX")"
  echo "work dir (kept): $W"
  t0=$(date +%s)
  # Block A: certificates, via the module's run(label); no --write.
  "$PY" - "$T" "$W" <<'EOF'
import json, sys
sys.path.insert(0, sys.argv[1])
import sha3_isogeny_descent as D
out = {}
for lab in sorted(D.CURVES):
    try:
        out[lab] = D.run(lab)
    except Exception as ex:
        out[lab] = {"error": f"{type(ex).__name__}: {ex}"}
open(sys.argv[2] + "/certs.json", "w").write(json.dumps(out, sort_keys=True))
EOF
  echo "block A computed in $(( $(date +%s) - t0 )) s"
  # Block B: 28 rank-1 controls, fresh output file.
  t1=$(date +%s)
  "$PY" "$T/sha3_family_run.py" "$E/sha3_positive_rank_controls_2026-12-27/control_list.tsv" \
        "$W/controls.jsonl" --workers "$WORKERS" > "$W/controls.log" 2>&1
  rb=$?
  echo "block B computed in $(( $(date +%s) - t1 )) s (runner exit $rb)"
  # Block C: the 50-curve family sample, fresh output file.
  t2=$(date +%s)
  : > "$W/sample_list.tsv"
  for lab in $SAMPLE; do
    awk -F'\t' -v L="$lab" '$1==L' "$E/sha3_family_2026-12-27/family_list.tsv" >> "$W/sample_list.tsv"
  done
  "$PY" "$T/sha3_family_run.py" "$W/sample_list.tsv" "$W/sample.jsonl" \
        --workers "$WORKERS" > "$W/sample.log" 2>&1
  rc_=$?
  echo "block C computed in $(( $(date +%s) - t2 )) s (runner exit $rc_)"
fi

"$PY" - "$E" "$W" $SAMPLE <<'EOF'
import json, sys
from pathlib import Path
E, W, sample = Path(sys.argv[1]), Path(sys.argv[2]), sorted(sys.argv[3:])
bad_total = 0

def report(name, n, bad):
    global bad_total
    bad_total += len(bad)
    print(f"[{'PASS' if not bad else 'FAIL'}] block {name}: {n - len(set(b[0] for b in bad))}/{n} match")
    for b in bad[:20]:
        print("    mismatch:", *b)

# A
KEYS = ["rank", "dim_sel_phihat", "dim_sel_phi", "excess", "r_plus_1", "cassels_ratio_exp",
        "all_local_spans_meet_formula", "conclusion", "S"]
fresh = json.loads((W / "certs.json").read_text())
bad = []
stored_files = sorted(E.glob("sha3_isogeny_descent_*.json"))
labs = [p.stem.replace("sha3_isogeny_descent_", "") for p in stored_files]
if sorted(labs) != sorted(fresh):
    bad.append(("labelset", sorted(labs), sorted(fresh)))
for p, lab in zip(stored_files, labs):
    s = json.loads(p.read_text())
    f = fresh.get(lab, {"error": "missing"})
    if "error" in f:
        bad.append((lab, "error", f["error"])); continue
    for k in KEYS:
        if s.get(k) != f.get(k):
            bad.append((lab, k, s.get(k), f.get(k)))
    print(f"    A {lab}: rank {f['rank']} sel_phihat {f['dim_sel_phihat']} sel_phi {f['dim_sel_phi']} excess {f['excess']}"
          f"  (stored digest {'equal' if s.get('digest') == f.get('digest') else 'differs, not compared'})")
report("A (9 certificates)", len(labs), bad)

def cmp_jsonl(name, stored_path, fresh_path, expect):
    stored = {}
    for l in open(stored_path):
        if l.strip():
            r = json.loads(l); stored[r["label"]] = r
    fr = {}
    if Path(fresh_path).exists():
        for l in open(fresh_path):
            if l.strip():
                r = json.loads(l); fr[r["label"]] = r
    bad = []
    if sorted(fr) != sorted(expect):
        bad.append(("labelset", f"expected {len(expect)}", f"got {len(fr)}",
                    "missing: " + " ".join(sorted(set(expect) - set(fr)))))
    for lab in expect:
        f = fr.get(lab)
        if f is None:
            continue
        if "error" in f:
            bad.append((lab, "error", f["error"])); continue
        s = stored[lab]
        for k in sorted(set(s) | set(f)):
            if k == "seconds":
                continue
            if s.get(k) != f.get(k):
                bad.append((lab, k, s.get(k), f.get(k)))
    report(name, len(expect), bad)

ctrl_stored = E / "sha3_positive_rank_controls_2026-12-27/results.jsonl"
ctrl_labels = sorted(json.loads(l)["label"] for l in open(ctrl_stored) if l.strip())
cmp_jsonl("B (28 rank-1 controls)", ctrl_stored, W / "controls.jsonl", ctrl_labels)
cmp_jsonl("C (50-curve family sample)", E / "sha3_family_2026-12-27/results.jsonl", W / "sample.jsonl", sample)
print("OVERALL:", "PASS" if bad_total == 0 else f"FAIL ({bad_total} mismatches)")
sys.exit(0 if bad_total == 0 else 1)
EOF
rc=$?
echo "reproduce_sha3_note.sh  end $(date -u +%FT%TZ)  exit $rc"
exit $rc
