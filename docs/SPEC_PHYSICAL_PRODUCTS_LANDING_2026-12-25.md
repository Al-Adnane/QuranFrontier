# Specification and Verification: Physical Product Landing Pages (3D)

Status: DRAFT, awaiting approval. Nothing is built, committed or published yet.
Date: 2026-12-25. Repo HEAD at drafting: 9cd042d2 (branch cqrf/sixteen-layers).

## 1. Goal

Build a visual, interactive landing page for each approved physical product, with a
real 3D view of the object, and a storefront that links them. Products must be physical
goods. Digital calculators, APIs and data licences are out of scope.

## 2. Sources (verified today)

| Fact | Source | Verified how |
|---|---|---|
| 99 physical product ideas, one mechanism and risk check each | `deliverable/physical_products/idea_catalogue/catalogue.json` | Read all 99 names and mechanisms |
| 1 item marked "built" in the catalogue (Ayah Garden); the catalogue text says five others are also built | same file, metadata.description | Read |
| Built folders: asl_pendant, ayah_garden, ayah_pattern, coloring_ar, dhikr_ring, eink_mushaf, story_cards, common | `deliverable/physical_products/` | `ls` |
| Existing landing site: 8 HTML pages, 0 occurrences of 3D CSS or transforms | `deliverable/landing_pages/site/` | grep |
| Landing builder reads real data files and self-audits pipeline status | `deliverable/landing_pages/build_landing_pages.py` | Read header |
| Four earlier pages in `docs/landing-*.html` cover faraid, story cards and coverage map. They were never checked in a browser. | `docs/` | File list; no browser run |
| Test suites for 5 of 6 product pipelines fail on missing data files (FileNotFoundError) | `deliverable/physical_products/*/test_*.py` | Ran each suite, 2026-12-25 |
| `dhikr_ring` validation: 8 entries, all pending scholar review (dev mode) | `dhikr_ring/validate_pack.py` | Ran |

## 3. Conflicts (STOP items, shown per standing rules)

**C1. Data paths. The scripts and the files disagree.**
- Scripts expect `deliverable/data/quran/corpus_extraction/data/comprehensive/complete_root_database.json`, `.../complete_word_corpus.json` and `deliverable/corpus/asbab_corpus.json`.
- Those files are absent. The real files are at the repo root: `data/quran/corpus_extraction/data/comprehensive/complete_root_database.json` and `data/corpus/asbab_corpus.json`.
- `complete_word_corpus.json` does not exist anywhere in the repo. Only `word_corpus.json` in the same folder does.
- Effect: the root-based products (ayah_pattern layer count, asl_pendant, coloring_ar, ayah_garden word stats, common/root_resolver) cannot run as written.

**C2. Which word/root source is trusted.**
- Project memory (`word-corpus-unusable`, measured 2026-12-25): `data/corpus/word_corpus.json.gz` has false roots (right root set in 23 of 6,236 verses). Real roots come from `research/science/ops/artifacts/output/qurancom_morphology_NNN.json` via `research/math/quran/_morphology.py`.
- The product code points to `complete_word_corpus.json`, which is missing, and `root_resolver` reads `word_corpus` as its source.
- Decision needed: products must use the morphology source. Adding a fallback to the `.gz` file is forbidden by the memory note. Until C2 is resolved, no product page may claim a verse-derived root, layer count or gloss.

**C3. Earlier invented figures.** The four `docs/landing-*.html` pages and the earlier turn's pricing (SaaS $500/mo, white-label $15,000, Academic $15k/yr, Commercial $75k/yr, story deck $35) were written by the assistant without a source. The catalogue's own rule is "no invented prices". These figures must not appear on any new page. Recommendation: remove them from the storefront. Deleting files needs your explicit approval (see section 8).

**C4. Test runner.** `deliverable/physical_products/run_tests.sh` stops at its first failure (`common`). Its exit status is therefore not a full check. It is not a pass signal.

## 4. Constraints

- No invented prices, testimonials, sales claims or market-size figures.
- No fiqh or fatwa content. Quranic text is quoted from the verse source, plain text only.
- Dhikr ring is excluded from sale until scholar review is complete (its own pack says so).
- Story cards are excluded from the shortlist: the card content depends on asbab (occasion-of-revelation) grading, which carries authenticity risk.
- No emoji. Plain professional copy for partners and buyers. Brand is a working title only ("The Provenance Collection", no trademark claimed).
- No app, login or install needed to use any product.
- Pages are static HTML/CSS/JS, self-contained, no CDN dependency at runtime.
- Nothing is published or shared. Local files only, untracked, until approved.

## 5. Shortlist for 3D landing pages (proposed)

Chosen from the catalogue because each has a real 3D form, zero or low verification risk, and a clear object.

| # | Product (catalogue id) | 3D object to model | Data needed | Risk | Blocker |
|---|---|---|---|---|---|
| A | Muqarnas Lattice Nightlight (#22) | Lattice lampshade, 3D-printed, geometric shadow | Pattern math only, no text | Zero | None; strongest 3D form |
| B | Ayah Pattern Rosette (ayah_pattern folder) | Stacked laser-cut rosette sculpture, one layer per fold | Verse words and roots | Low | C1, C2 for root-derived layers. Until fixed, layers from word length, disclosed on the page |
| C | Ayah Garden seed packets (#1, built) | Packet tin/box with plant | `seed_packets.json` (already has verse text) | Zero | None |
| D | Spider-Web Suncatcher (#4) | Laser-cut brass web, hangs and turns | None | Zero | None |
| E | Ant Valley Puzzle Box (#5) | Wooden tunnel puzzle box | None | Zero | None |
| F | Gnat-in-Amber Keychain (#3) | Resin keychain with embedded gnat | None | Zero | None |

Excluded from the first build: Dhikr ring (scholar review), Story cards (asbab grading), e-ink mushaf (hardware, not validated), Coloring book (depends on the word corpus; C2).

## 6. Deliverable plan (after approval)

1. Fix C1 and C2 for the shortlist only. Resolve paths to real files. Use the morphology source for any root-based line. Show the diff before writing.
2. For each product, create a parametric 3D model (geometry generated from the product's own parameters, e.g. fold count from `pattern_engine.derive_params`). Export glTF/GLB.
3. Build one landing page per product: hero with a live 3D viewer (drag to rotate, scroll to zoom), what it is, materials and dimensions (marked "to be costed" where unknown), the data-source line, a "what is verified" panel, and a contact link. No price unless a costing exists.
4. Build a storefront index linking the six pages, with a short statement of what is not yet available.
5. Retire the four earlier `docs/landing-*.html` pages from the storefront (not deleted; see section 8).

3D approach (decision needed, section 8): a vendored three.js build in `site/vendor/` with GLB models, so pages work offline. Fallback if approved otherwise: CSS-3D pages (no model file, lower fidelity).

## 7. Verification (success criteria)

- Each page opens from `file://` with no network errors (checked in a browser, not assumed).
- Each 3D viewer renders at least one frame with non-empty geometry. Verified by screenshot.
- Every number and quoted verse on a page traces to a named file and key. A checker script compares page text against the source files and fails on any unmatched number.
- Zero prices, zero testimonials, zero emoji, zero "AI" phrasing. Checked by grep.
- The C1 and C2 fixes are verified by running the product's own test file; a suite that still fails is reported as failing.
- Storefront links resolve to the six pages.

## 8. Decisions needed from you before building

1. Approve the shortlist A-F, or change it.
2. 3D approach: vendored three.js with GLB models (recommended), or CSS-3D only.
3. C2: confirm the morphology source (`qurancom_morphology_NNN.json`) as the only root source for product lines.
4. C3: confirm the four earlier landing pages and their invented pricing are retired from the storefront. Retiring means moving them to an archive folder, not deleting.
5. Brand: keep "The Provenance Collection" as a placeholder, or give a name.

## 9. Checklist

- [ ] Shortlist approved
- [ ] 3D approach approved
- [ ] C1 path fix verified by product test files
- [ ] C2 source decision made and applied
- [ ] C3 retirement approved
- [ ] Brand decided
- [ ] Six 3D models generated and rendered
- [ ] Six pages and storefront built
- [ ] Browser check from file:// passed, with screenshots
- [ ] Number and verse checker passed
- [ ] Grep checks (prices, emoji, AI wording) passed
- [ ] Final report lists anything not verified

## 10. Ideation: other physical products worth a later spec

Not in the shortlist; listed so the next round starts from the full set.
- Bee & Blossom Kit (#2): pollination window-box, tied to 16:68-69. Zero risk; needs a seed and packaging supplier.
- Two Gardens Terrarium (#6): grapevine and palm sapling, tied to 18:32. Living product; shipping risk.
- Muqarnas-style Rosette Trivet (#25) and Brass Star Bookmark (#21): simple geometric objects, same engine as A and B.
- Moon Phase Tracker Wheel (#28) and Garden Prayer-Time Sundial (#32): useful objects; the sundial needs a correctness check for prayer-time estimates before any claim.
- Name-Meaning Charm Bracelet (#90) and Newborn Name Plaque (#45): depend on name etymology data (`asl_pendant/name_etymology.json`), which has its own source line; needs C2 fixed first.

## 11. Honest limits of this draft

- I read all 99 catalogue entries by name and mechanism. I did not read each product folder's code beyond the file list and the data-path lines.
- I did not run the landing-page builder, because it overwrites `site/`.
- I did not open any page in a browser. Earlier claims that the pages "render correctly" were not verified and are withdrawn.
- No costs, lead times or margins were found in the repo, so none are given.
