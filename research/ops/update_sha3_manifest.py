#!/usr/bin/env python3.14
"""Refresh SHA3_NOTE_MANIFEST.json hashes after the hardening/direct-Selmer/rank-2 runs.

Keeps the existing manifest entries/roles, updates sha256+bytes, adds a small curated
set of new evidence files when present, and updates count/regenerated. No source edit.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
M = ROOT / "research/cqrf/problems/millennium/evidence/SHA3_NOTE_MANIFEST.json"
NEW = [
    ("hardening report", "research/cqrf/problems/millennium/evidence/sha3_code_hardening_2026-12-27/HARDENING_RESULT.md"),
    ("hardening diff", "research/cqrf/problems/millennium/evidence/sha3_code_hardening_2026-12-27/hardening.diff"),
    ("hardening full-family comparison", "research/cqrf/problems/millennium/evidence/sha3_code_hardening_2026-12-27/run_at_hash_5b2814fb/full_family_comparison.json"),
    ("hardening full-family results", "research/cqrf/problems/millennium/evidence/sha3_code_hardening_2026-12-27/run_at_hash_5b2814fb/full_family_results.hardening.jsonl"),
    ("out-of-sample report", "research/cqrf/problems/millennium/evidence/sha3_out_of_sample_2026-12-27/OUT_OF_SAMPLE_RESULT.md"),
    ("out-of-sample summary", "research/cqrf/problems/millennium/evidence/sha3_out_of_sample_2026-12-27/summary.json"),
    ("pre-hardening pin", "research/cqrf/problems/millennium/evidence/sha3_code_hardening_2026-12-27/PRE_HARDENING_SHA256.txt"),
    ("hardening final pin", "research/cqrf/problems/millennium/evidence/sha3_code_hardening_2026-12-27/final_code_hash_at_run.txt"),
    ("hardening run-hash pin", "research/cqrf/problems/millennium/evidence/sha3_code_hardening_2026-12-27/run_at_hash_5b2814fb/final_code_hash_at_run.txt"),
    ("citation check", "research/cqrf/problems/millennium/paper/CITATION_CHECK.md"),
    ("number audit", "research/cqrf/problems/millennium/paper/NUMBER_AUDIT.md"),
]
DYNAMIC = [
    ("rank-2 control preregistration", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/PREREGISTRATION.md"),
    ("rank-2 oracle", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/oracle.jsonl"),
    ("rank-2 oracle hash", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/ORACLE_SHA256"),
    ("rank-2 candidates", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/candidates.tsv"),
    ("rank-2 Sage verification", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/work/sage/verify.jsonl"),
    ("rank-2 blind descent results", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/results.jsonl"),
    ("rank-2 comparison", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/comparison.json"),
    ("rank-2 result", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/RESULT.md"),
    ("rank-2 index", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/INDEX.md"),
    ("rank-2 frozen runner", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/frozen_code/sha3_family_run.py"),
    ("rank-2 frozen descent", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/frozen_code/sha3_isogeny_descent.py"),
    ("full direct Selmer result report", "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27/RESULT.md"),
    ("full direct Selmer comparison", "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27/comparison.json"),
    ("full direct Selmer results", "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27/results.jsonl"),
    ("full direct Selmer runner", "research/ops/run_direct_full.py"),
    ("direct Selmer script", "research/cqrf/problems/millennium/evidence/sha3_repro_2026-12-27/sel_phi_direct.py"),
    ("rank-2 direct Selmer report", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/RESULT.md"),
    ("rank-2 direct Selmer results", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/results.jsonl"),
    ("rank-2 Sha side", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/sha_side.jsonl"),
    ("rank-2 explicit classes", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/sha_classes.jsonl"),
    ("rank-2 phi-side classes", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/phi_side_classes.jsonl"),
    ("rank-2 side script", "research/ops/rank2_sha_side.py"),
    ("rank-2 class extractor", "research/ops/extract_rank2_selmer_classes.py"),
    ("rank-2 phi class extractor", "research/ops/extract_rank2_phi_classes.py"),
    ("E5 direct local certificate", "research/cqrf/problems/millennium/evidence/e5_direct_local_certificate_2026-12-27.md"),
    ("E5 Cassels-Tate ledger", "research/cqrf/problems/millennium/evidence/e5_cassels_tate_residual_ledger_2026-12-27.md"),
    ("Weiss-Zou pilot T1000 summary", "research/cqrf/problems/millennium/evidence/weiss_zou_pilot_2026-12-27/summary_T1000.json"),
    ("Weiss-Zou pilot T10000 summary", "research/cqrf/problems/millennium/evidence/weiss_zou_pilot_2026-12-27/summary_T10000.json"),
    ("Weiss-Zou pilot report", "research/cqrf/problems/millennium/evidence/weiss_zou_pilot_2026-12-27/RESULT.md"),
    ("Weiss-Zou pilot script", "research/ops/weiss_zou_pilot.py"),
    ("external review pack", "research/cqrf/problems/millennium/evidence/EXTERNAL_REVIEW_PACK_2026-12-27.md"),
    ("blocked and deferred", "research/cqrf/problems/millennium/evidence/BLOCKED_AND_DEFERRED_2026-12-27.md"),
    ("chat achievements dossier", "research/cqrf/problems/millennium/evidence/CHAT_ACHIEVEMENTS_FOR_EXTERNAL_REVIEW_2026-12-27.md"),
    ("audit fixes record", "research/cqrf/problems/millennium/evidence/AUDIT_FIXES_2026-12-27.md"),
    ("681b1 positive-control audit", "research/cqrf/problems/millennium/evidence/positive_control_681b1_audit_2026-12-27.md"),
    ("E5 F2 status", "research/cqrf/problems/millennium/evidence/e5_local_tate_f2_status_2026-12-27.md"),
    ("E5 F2 certificate", "research/cqrf/problems/millennium/evidence/e5_local_tate_certificate_2026-12-27.json"),
    ("E5 F2 script", "research/ops/e5_local_tate_certificate.py"),
    ("E5 Lean certificate", "research/cqrf/problems/millennium/lean/E5Certificate.lean"),
    ("direct 3-hash summary", "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27/provenance_3hash_summary.json"),
    ("direct 3-hash provenance", "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27/provenance_3hash.jsonl"),
    ("direct 3-hash script", "research/ops/direct_provenance.py"),
    ("Q4 boundary falsification result", "research/cqrf/problems/millennium/evidence/q4_boundary_falsification_2026-12-27/RESULT.md"),
    ("Q4 boundary falsification summary", "research/cqrf/problems/millennium/evidence/q4_boundary_falsification_2026-12-27/summary.json"),
    ("Q4 boundary falsification script", "research/ops/q4_boundary_falsification.py"),
    ("sealed direct descent ledger", "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27/direct_descent_audit.jsonl"),
    ("sealed direct descent summary", "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27/direct_descent_audit_summary.json"),
    ("sealed direct descent script", "research/ops/direct_descent_audit.py"),
    ("F2/F3 workspace README", "research/cqrf/problems/millennium/f2_f3/README.md"),
    ("F2 module README", "research/cqrf/problems/millennium/f2_f3/f2/README.md"),
    ("F3 module README", "research/cqrf/problems/millennium/f2_f3/f3/README.md"),
    ("F2 tame pairing JSON", "research/cqrf/problems/millennium/evidence/e5_f2_tame_pairing_2026-12-27.json"),
    ("F2 tame pairing script", "research/ops/e5_f2_tame_pairing.py"),
    ("E5 exact 2sat JSON", "research/cqrf/problems/millennium/evidence/e5_saturation_2026-12-27/e5_exact_2sat.json"),
    ("E5 exact 2sat script", "research/ops/e5_exact_2sat.py"),
    ("Lean finite F3 certificate", "research/cqrf/problems/millennium/lean/E5FiniteCertificate.lean"),
    ("torsor conversion attempt JSON", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/torsor_conversion_attempt.json"),
    ("torsor conversion attempt script", "research/ops/torsor_conversion_attempt.py"),
    ("four builds report", "research/cqrf/problems/millennium/evidence/FOUR_BUILDS_2026-12-27.md"),
    ("E5 Mp diagnostic JSON", "research/cqrf/problems/millennium/evidence/e5_saturation_2026-12-27/e5_mp_diagnostic.json"),
    ("E5 Mp diagnostic script", "research/ops/e5_mp_pruned.py"),
    ("E5 BSD local data report", "research/cqrf/problems/millennium/evidence/e5_bsd_local_data_2026-12-27/RESULT.md"),
    ("E5 BSD local data JSON", "research/cqrf/problems/millennium/evidence/e5_bsd_local_data_2026-12-27/e5_bsd_local_data.json"),
    ("E5 BSD local data script", "research/ops/e5_bsd_local_data.py"),
    ("r2_11_630 Cassels tame report", "research/cqrf/problems/millennium/evidence/r2_11_630_cassels_tame_2026-12-27.md"),
    ("r2_11_630 Cassels tame JSON", "research/cqrf/problems/millennium/evidence/r2_11_630_cassels_tame_2026-12-27.json"),
    ("r2_11_630 Cassels tame script", "research/ops/r2_11_630_cassels_tame.py"),
    ("r2_11_630 image check JSON", "research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/direct_selmer/r2_11_630_image_check.json"),
    ("r2_11_630 image check script", "research/ops/r2_11_630_selmer_image_check.py"),
    ("r2_11_630 consistency report", "research/cqrf/problems/millennium/evidence/r2_11_630_consistency_2026-12-27.md"),
    ("r2_11_630 consistency JSON", "research/cqrf/problems/millennium/evidence/r2_11_630_consistency_2026-12-27.json"),
    ("r2_11_630 consistency script", "research/ops/r2_11_630_consistency_check.py"),
    ("r2_11_630 pairing conflict audit", "research/cqrf/problems/millennium/evidence/sha3_pairing_conflict_2026-12-27/RESULT.md"),
    ("r2_11_630 witness note", "research/cqrf/problems/millennium/evidence/r2_11_630_WITNESS_NOTE_2026-12-27.md"),
    ("r2_11_630 torsor/CT status audit", "research/cqrf/problems/millennium/evidence/sha3_cassels_tate_2026-12-27/RESULT.md"),
    ("r2_11_630 torsor local checks", "research/cqrf/problems/millennium/evidence/sha3_cassels_tate_2026-12-27/torsor_check.out"),
    ("r2_11_630 torsor p=15679 checks", "research/cqrf/problems/millennium/evidence/sha3_cassels_tate_2026-12-27/torsor_check2.out"),
    ("r2_11_630 theorem verification", "research/cqrf/problems/millennium/evidence/r2_11_630_theorem_verification.json"),
    ("r2_11_630 theorem verification log", "research/cqrf/problems/millennium/evidence/r2_11_630_theorem_verification.log"),
    ("r2_11_630 theorem verifier", "research/cqrf/problems/millennium/tooling/verify_r2_11_630_theorem.py"),
    ("seven rank-2 torsors report", "research/cqrf/problems/millennium/evidence/r2_rank2_seven_torsors_2026-12-27/RESULT.md"),
    ("seven rank-2 torsors JSON", "research/cqrf/problems/millennium/evidence/r2_rank2_seven_torsors_2026-12-27/verification.json"),
    ("seven rank-2 torsors script", "research/ops/r2_seven_torsors_verify.py"),
    ('Cassels-Tate pairing report', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/RESULT.md'),
    ('Cassels-Tate pairing library', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/work/ct_setup.gp'),
    ('Cassels-Tate pairing battery', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/work/ct_battery.gp'),
    ('Cassels-Tate 24060f versus published', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/raw/24060f_vs_paper_local_and_global.out'),
    ('Cassels-Tate 24060f battery', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/raw/24060f_battery.out'),
    ('Cassels-Tate r2_11_630 matrix', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/raw/r2_11_630_matrix_with_local_terms.out'),
    ('Cassels-Tate r2_11_630 battery', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/raw/r2_11_630_battery.out'),
    ('Cassels-Tate rank-2 controls pairing', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/raw/rank2_controls_phihat_pairing.jsonl'),
    ('Cassels-Tate mutation sensitivity', 'research/cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/raw/mutation_sensitivity.out'),
    ('pairing literature report', 'research/cqrf/problems/millennium/evidence/sha3_pairing_literature_2026-12-27/RESULT.md'),
    ('pairing literature sources', 'research/cqrf/problems/millennium/evidence/sha3_pairing_literature_2026-12-27/papers_fetched/SOURCES.md'),
    ('rank-2 part 2 preregistration', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/PREREGISTRATION_PART2.md'),
    ('rank-2 part 2 candidates', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/candidates.tsv'),
    ('rank-2 part 2 oracle', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/oracle.jsonl'),
    ('rank-2 part 2 oracle hash', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/ORACLE_SHA256'),
    ('rank-2 part 2 blind descent results', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/results.jsonl'),
    ('rank-2 part 2 comparison', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/comparison.json'),
    ('rank-2 combined comparison', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/combined_comparison.json'),
    ('rank-2 part 2 result', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/RESULT.md'),
    ('rank-2 part 2 index', 'research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/INDEX.md'),
    ('torsor r2_124_239 report', 'research/cqrf/problems/millennium/evidence/sha3_torsor_r2_124_239_2026-12-27/RESULT.md'),
    ('torsor r2_11_630 report', 'research/cqrf/problems/millennium/evidence/sha3_torsor_r2_11_630_2026-12-27/RESULT.md'),
    ('Lean socle and parity result', 'research/cqrf/problems/millennium/evidence/sha3_lean_certificate_2026-12-27/SOCLE_PARITY_RESULT.md'),
    ('Lean socle and parity source', 'research/cqrf/problems/millennium/lean_mathlib/E5SocleParity.lean'),
    ('OpenAI claim check impact', 'research/cqrf/problems/millennium/evidence/openai_bsd_claim_check_2026-12-27/IMPACT.md'),
    ("local action plan", "research/cqrf/problems/millennium/evidence/ACTION_PLAN_2026-12-27.md"),
    ('forced controls rank-0 result', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank0_2026-12-27/RESULT.md'),
    ('forced controls rank-0 preregistration', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank0_2026-12-27/PREREGISTRATION.md'),
    ('forced controls rank-0 oracle', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank0_2026-12-27/oracle.jsonl'),
    ('forced controls rank-0 oracle hash', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank0_2026-12-27/ORACLE_SHA256'),
    ('forced controls rank-0 descent results', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank0_2026-12-27/results.jsonl'),
    ('forced controls rank-0 comparison', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank0_2026-12-27/comparison.json'),
    ('forced controls rank-2 oracle rerun', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank2_oracle_2026-12-27/comparison.json'),
    ('forced controls rank-2 oracle note', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank2_oracle_2026-12-27/PREREGISTRATION_NOTE.md'),
    ('forced controls spec', 'research/cqrf/problems/millennium/specs/SHA3_FORCED_CONTROLS_SPEC_2026-12-27.md'),
    ('forced controls probe result', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_spec_probe_2026-12-27/RESULT.md'),
    ('part-2 direct Selmer result', 'research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/RESULT.md'),
    ('part-2 direct Selmer predictions', 'research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/PREDICTIONS.json'),
    ('part-2 direct Selmer comparison', 'research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/comparison.json'),
    ('part-2 direct Selmer records', 'research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/direct_selmer/results.jsonl'),
    ('part-2 Sha side', 'research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/direct_selmer/sha_side.jsonl'),
    ('part-2 Sha classes', 'research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/direct_selmer/sha_classes.jsonl'),
    ('part-2 phi-side classes', 'research/cqrf/problems/millennium/evidence/sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl'),
    ('part-2 direct Selmer spec', 'research/cqrf/problems/millennium/specs/SHA3_RANK2_PART2_DIRECT_SPEC_2026-12-27.md'),
    ('part-2 positives unified report', 'research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/RESULT.md'),
    ('part-2 positives verification', 'research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/verification.json'),
    ('r2_159_449 torsor report', 'research/cqrf/problems/millennium/evidence/sha3_torsor_r2_159_449_2026-12-27/RESULT.md'),
    ('r2_155_1331 torsor report', 'research/cqrf/problems/millennium/evidence/sha3_torsor_r2_155_1331_2026-12-27/RESULT.md'),
    ('r2_174_1009 torsor report', 'research/cqrf/problems/millennium/evidence/sha3_torsor_r2_174_1009_2026-12-27/RESULT.md'),
    ('torsor consolidation', 'research/cqrf/problems/millennium/evidence/TORSOR_CONSOLIDATION_2026-12-27.md'),
    ('oracle unresolved audit', 'research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27/RESULT.md'),
    ('oracle unresolved JSON', 'research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27/audit.json'),
    ('mutation inconsistent report', 'research/cqrf/problems/millennium/evidence/sha3_mutation_inconsistent_2026-12-27/RESULT.md'),
    ('mutation inconsistent summary', 'research/cqrf/problems/millennium/evidence/sha3_mutation_inconsistent_2026-12-27/summary.json'),
    ('forced rank0 result', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank0_2026-12-27/RESULT.md'),
    ('forced rank2 oracle comparison', 'research/cqrf/problems/millennium/evidence/sha3_forced_controls_rank2_oracle_2026-12-27/comparison.json'),
    ('mu3 pairing prototype report', 'research/cqrf/problems/millennium/evidence/sha3_ct_mu3_prototype_2026-12-27/RESULT.md'),
    ('mu3 pairing prototype fields', 'research/cqrf/problems/millennium/evidence/sha3_ct_mu3_prototype_2026-12-27/data/r2_124_239_fields_basis_pairing.json'),
    ('mu3 pairing Ex4.1 JSON', 'research/cqrf/problems/millennium/evidence/sha3_ct_mu3_prototype_2026-12-27/data/ex41_63531c_reproduction.json'),
    ('e5 f2 p3 report', 'research/cqrf/problems/millennium/evidence/e5_f2_p3_open_2026-12-27/RESULT.md'),
    ('e5 f2 p3 certificate', 'research/cqrf/problems/millennium/evidence/e5_f2_p3_open_2026-12-27/e5_f2_p3_certificate.json'),
    ('e5 omega arb', 'research/cqrf/problems/millennium/evidence/e5_f2_p3_open_2026-12-27/e5_omega_arb.json'),
    ('paper consistency audit', 'research/cqrf/problems/millennium/evidence/paper_consistency_audit_2026-12-27.md'),
    ('inflight subagents tracker', 'research/cqrf/problems/millennium/evidence/INFLIGHT_SUBAGENTS_2026-12-27.md'),
    ('local action plan', 'research/cqrf/problems/millennium/evidence/ACTION_PLAN_2026-12-27.md'),
    ('openai spec diff', 'research/cqrf/problems/millennium/evidence/openai_bsd_claim_check_2026-12-27/SPEC_DIFF.md'),
    ('independent 3-descent result', 'research/cqrf/problems/millennium/evidence/sha3_independent_3descent_2026-12-27/RESULT.md'),
    ('independent 3-descent preregistration', 'research/cqrf/problems/millennium/evidence/sha3_independent_3descent_2026-12-27/PREREGISTRATION.md'),
    ('independent 3-descent sources', 'research/cqrf/problems/millennium/evidence/sha3_independent_3descent_2026-12-27/SOURCES.md'),
    ('independent 3-descent engine', 'research/cqrf/problems/millennium/evidence/sha3_independent_3descent_2026-12-27/scripts/indep3.py'),
    ('independent 3-descent comparison', 'research/cqrf/problems/millennium/evidence/sha3_independent_3descent_2026-12-27/comparison.json'),
    ('Magma verification request', 'research/cqrf/problems/millennium/evidence/sha3_magma_verification_package_2026-12-27/REQUEST.md'),
    ('Magma verification curves', 'research/cqrf/problems/millennium/evidence/sha3_magma_verification_package_2026-12-27/curves.tsv'),
    ('independent 3-descent spec', 'research/cqrf/problems/millennium/specs/SHA3_INDEPENDENT_3DESCENT_SPEC_2026-12-27.md'),
    ("five pending elements update", "research/cqrf/problems/millennium/evidence/PENDING_ELEMENTS_UPDATE_2026-12-27.md"),
]

def digest(p: Path):
    b = p.read_bytes()
    return hashlib.sha256(b).hexdigest(), len(b)

def main():
    d = json.loads(M.read_text())
    files = d["files"]
    by_path = {x["path"]: x for x in files}
    for x in files:
        p = ROOT / x["path"]
        if p.is_file():
            x["sha256"], x["bytes"] = digest(p)
    for role, rel in NEW + DYNAMIC:
        p = ROOT / rel
        if not p.is_file():
            continue
        if rel in by_path:
            by_path[rel]["sha256"], by_path[rel]["bytes"] = digest(p)
            by_path[rel]["role"] = role
        else:
            x = {"path": rel, "role": role}
            x["sha256"], x["bytes"] = digest(p)
            files.append(x); by_path[rel] = x
    d["count"] = len(files)
    d["regenerated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    d["checksum_status"] = ("refreshed after hardening/direct-Selmer/rank-2 updates; "
                            "old checksum files may still describe pre-hardening snapshots")
    M.write_text(json.dumps(d, indent=1, sort_keys=False) + "\n")
    print("updated", M, "entries", len(files), "at", d["regenerated"])

if __name__ == "__main__":
    main()
