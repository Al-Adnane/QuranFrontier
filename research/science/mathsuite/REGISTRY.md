# Math Registry — every math framework in QuranFrontier

`CANONICAL` = lives in `research/science/mathsuite/`. `IN_PLACE` = registered, not moved (reason given).

| Framework | Path | Size | Status | Purpose |
|---|---|---|---|---|
| frontier | `research/science/mathsuite/frontier/` | 6 files | CANONICAL (moved from `cqrf/frontier`) | Fiber/spectral/PH/additive + status lattice |
| prover | `research/science/mathsuite/prover/` | 10 files | CANONICAL (moved from `cqrf/math_frontier`) | Prover, Lean bridge, MCTS, Lean search |
| lean theories | `research/science/mathsuite/lean/` | 8 files | CANONICAL (moved from `cqrf/lean_scaffold`) | Sigma28Letter, TopBoundary, R3Small, Epistemic, GapLaw (+BehrendLemma, gen_tables) |
| mathlab | `research/science/mathsuite/mathlab/` | 1 file | CANONICAL (moved from `cqrf/mathlab`) | Verified r₃ table |
| report | `research/science/mathsuite/report.py` | 1 file | CANONICAL (moved from `tools/scripts/frontier_report.py`) | Surah-2 frontier report generator |
| cqrf core math | `cqrf/core/` (abjad, morph_parikh, prover, quantum_info, dimensions, word_combinatorics) + `cqrf/v4/` + `cqrf/formal/` + `cqrf/lean/DeckKernel.lean` | ~60 files | IN_PLACE (imported by 100+ modules repo-wide; move = break world) | Text→math substrate the suite builds on |
| science models | `research/science/` | ~2584 files / ~236k LOC | IN_PLACE (size; per-model tests) | 500+ ayah→STEM micro-models |
| neuro-symbolic | `research/science/frontier_neuro_symbolic/` | ~143 files / ~45k LOC | CONSOLIDATED here (was `research/frontier_neuro_symbolic/`; symlink replaced by real move) | GNN / sheaf-NN / quantum-tafsir / topos |
| nomos | `nomos/` | ~246 files / ~37k LOC | IN_PLACE (orchestration stack) | Agents, solvers, debate; math in core/engine |
| quran math framework | `research/math_framework/quran/` (+ `core/quran_math/` mirror) | ~52 files / ~8k LOC | IN_PLACE (mirrored package) | Verse matrices, surah formulas, ontology |
| hadith math | `core/hadith_math/` | ~163 files | IN_PLACE | Hadith-side math framework |
| ledger + content | `research/science/math_ledger/` + `research/science/math_content/` | ~13 files / ~3k LOC | CONSOLIDATED here (were `research/*`) | Math-claim extraction → formal docs |
| faraid engine | `deliverable/apps/faraid-engine/` | TS, ~2.3k LOC | IN_PLACE (different language/toolchain) | Inheritance calculator (vitest) |
| products | `products/frontier/app.py`, `products/quantum_tafsir/` | — | IN_PLACE (apps, not libs) | Frontier demo app, circuit builder |
| benchmark | `research/science/benchmark/` | ~21 files | CONSOLIDATED here (was `research/benchmark/`) | QF-bench, IslamicMMLU synth |
| APIs | `tools/entrypoints/api_server.py`, `tools/entrypoints/faraid_api.py`, `tools/entrypoints/quran_mcp_server.py` | — | IN_PLACE (entry points) | Math endpoints (faraid_*, frontier tools) |
| reports | `research/science/artifacts/reports/` (incl. `frontier_report_surah002.json`) | 27 files | IN_PLACE (artifacts) | Generated math outputs |

Rule: new math goes in `research/science/`. Anything imported by >5 outside modules stays put.
