# N2 Audit — 3,827-row Sha[3] family result

Independent recomputation of every invariant from the existing evidence files. Read-only on all inputs; writes only this audit. No claim beyond machine-bounded verification.

**Overall: PASS**

## Input files (SHA-256)

| file | sha256 |
|---|---|
| family_list.tsv | 541fc3875932dc1d19171834a2730f29edb4ba371ae8564bac050eedbd1633aa |
| results.jsonl | 37fa86bf678775de85813a9db2178e24e610c73e05e0d34636027de66d1e36d2 |
| rank_check_result.json | ef472dee1d4b63bdbd405949d8d521c93f84d945b11e889f8149fd913ddaf9f9 |
| p3_comparison.json | 1e5b28c4ecde2dda54329c8f6857fb0146bf7303312e10dea0d6f5e5b7d7ed68 |
| sage_p3.json | 365ff56f3dd36b9a19f4c88aaf24cc1ad5ed5994b2ea9efb5451328cdf9ad458 |

## Check results

### check1_family_vs_results
- **OK: True**
  - family_rows: 3827
  - results_rows: 3827
  - family_unique_labels: 3827
  - results_unique_labels: 3827

### check2_row_recomputation
- **OK: True**
  - rows_checked: 3827
  - excess_formula_ok: 3827
  - excess_zero_ok: 3827
  - parity_ok_ok: 3827
  - local_span_ok: 17692
  - spans_ok_all_true: 0

### check3_rank_check
- **OK: True**
  - curves: 3827
  - returned: 3827
  - n_missing: 0
  - upper_bound_equals_table_rank: 3827
  - lower_eq_upper_eq_table: 3827
  - n_conflicts: 0
  - n_gap: 0

### check4_p3_comparison
- **OK: True**
  - curves: 3827
  - n_dim_mismatch: 0
  - n_tamagawa_mismatch: 0
  - n_scaling_mismatch: 0
  - phi0_neron_values: {'3': 722, '1': 3105}
  - sage_p3_total: 3827
  - sage_neron_counts: {'3': 722, '1': 3105}
  - results_u_Ep_counts: {'1': 3105, '3': 722}
  - phi0_neron_matches_u_Ep: 3827

## Summary

- checks_run: 4
- checks_passed: 4
- checks_failed: 0
- all_ok: True

