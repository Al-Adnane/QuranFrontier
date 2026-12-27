# Downloads (2026-12-27), approved by the owner via the coordinator (software tools only)

Project: research/cqrf/problems/millennium/lean_mathlib/ (separate from lean/). Toolchain leanprover/lean4:v4.36.0 (already installed locally; not downloaded). Free disk before: 13 GiB (df, /System/Volumes/Data); 5.7 GiB after `lake update`; 4.5 GiB after building (below the 5 GiB stop line, so no further downloads were made; the downloads were done before the dip was observed, and the free-space reading also moves with other processes on the machine).

| Package | Source | Revision |
|---|---|---|
| mathlib | https://github.com/leanprover-community/mathlib4 | tag v4.36.0, commit fc4f59e577feb1a4956671bc04ac18aaaf8cd842 |
| plausible | https://github.com/leanprover-community/plausible | 054b228ce0ac61d767c6e71ba73a24728f191b72 |
| LeanSearchClient | https://github.com/leanprover-community/LeanSearchClient | 4fb58e749ef3fc0395fe274f6cab70c2ea85f1c9 |
| importGraph | https://github.com/leanprover-community/import-graph | 8370c640afcd1cc3fb1cb9bf1560cc66eafee5e0 |
| proofwidgets | https://github.com/leanprover-community/ProofWidgets4 | 2f0f3520daeac2d9310ff25b7a877a0e5cdaa203 |
| aesop | https://github.com/leanprover-community/aesop | 66ff77cf0c4c898799e4b94d14db55f7a02d0c5a |
| Qq | https://github.com/leanprover-community/quote4 | ff055a2fcc835935e0ae607339b455a5f5896b4b |
| batteries | https://github.com/leanprover-community/batteries | b4b25a3886a16daacaf6615c2eea7170a6e8f458 |
| Cli | https://github.com/leanprover/lean4-cli | 50810f72af7618bee62fe9800dc26e806c188703 |
| Mathlib prebuilt oleans | https://cache.mathlib.org/mathlib4-master (via `lake exe cache get`, run automatically by `lake update`) | 9117 files |

Final size of lean_mathlib/.lake: 7.3 GiB (mathlib 6.9 GiB, batteries 133 MiB, aesop 133 MiB, rest small). Nothing deleted. No data or database downloads.
