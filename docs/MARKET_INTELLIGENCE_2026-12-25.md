# Market intelligence — QuranFrontier products (2026-12-25)

Sources are web results retrieved 2026-12-25. Reliability key:
**A** = primary/official (Pew-derived population, vendor terms pages, store listings).
**B** = reputable secondary (journal study, established tech press).
**C** = agency/vendor marketing estimates — direction only, do not quote as fact.

## 1. Demand anchors

- ~1.9–2.0 billion Muslims worldwide; median age ~24; 2.8B projected by 2050. **(A/B: Pew via multiple secondary sources)**
- Islamic digital/halal economy ">$2 trillion" (DinarStandard SGIE via secondary). **(B)**
- Vendor claims to treat as **C**: "Islamic app market $12.8B, 18.5% CAGR" (SlideShare deck); "MEA AI Islamic apps $190M (2024) → $2.42B (2030), 47% CAGR" (UAE agency blog); "$2–10B TAM religious AI" (idea-platform page). Direction (fast growth) is consistent across sources; magnitudes are not verifiable.

## 2. Farāʾiḍ calculators — a real but *small* niche

Competitive set (2026 store/review evidence, largely **A/B**):
- **FairShare** (Guiga Labs): 5 school modes, Quranic citations per share, offline, PDF export, special cases (ʿawl, radd, ʿumariyyatān, mushāraka, grandfather-siblings). New web app, iOS pending. This is the quality bar.
- **IRTH / Mawāreth clones**: mostly 1 school, no citations, ad-supported, frequently wrong on special cases.
- **IslamicFinder Inheritance**: free, 1 school, online-only.
- **Faraid – Learn & Calculator** (Demirci): 4 schools, 6 languages, 10K+ downloads; category leaders in Indonesia reach ~38.5K downloads, most competitors <10K (chrome-stats, **B**).
- Academic benchmark (2025): best tested calculator solved 41/45 cases fully (~86%) — fiqh errors are the #1 user complaint (36% of negative themes in a 679-review netnography, **B**).

**Implication for our engine** (exact fractions, all six named special cases, 134 external test cases): differentiation is *accuracy + school transparency + citations*, exactly FairShare's wedge — but the download ceiling in this niche is low (tens of thousands). Monetization realism: low-price subscription or one-time unlock; do not forecast venture scale. Offline + privacy ("no data collected") is a stated purchase criterion — our library already supports offline by construction.

## 3. Quran/verse APIs — free incumbents, paid search layer

- **Quran Foundation API**: free, 300 req/min/IP; commercial apps permitted, but **selling/sublicensing/redistributing raw content or data as your own API/dataset is prohibited** — no paid license offered. **(A: vendor terms)**
  → Our CQRF API cannot resell raw Quran Foundation/tafsir data. The sellable surface is our *computed* layers (riwāyāt statuses, waqf tiers/marks, extension views, provenance), which are original derivations — terms review still required per source.
- **Madeenan AI**: public verse lookups free; search/chat paid — Starter $5/mo (3,000 searches), Organization $39/mo (30,000). Proves willingness to pay for *search + citations*, not raw text. **(A: pricing page)**
- **QuraniAPI**: $20/mo, $100/yr, $900 lifetime dataset. **(A)**
- **SunnahSource Tafseer API**: premium subscription, 50+ tafaseer. **(A)**
- Free static alternatives (spa5k/tafsir_api 16M req/mo, fawazahmed0) set the price floor for raw text at zero. **(A/B)**

**Implication:** raw-text API = commodity, price $0. Paid layer = semantic search, citation payloads, and *derived* scholarly data (qirāʾāt consequences, waqf, riwāya status) — which is precisely our computed layer.

## 4. Islamic AI assistants — crowded, state-backed at the top

- Consumer apps (**A**: App Store listings, Sept 2026): Niyat $4.99–5.99/mo (473 ratings), Deen Buddy $4.99/wk–$29.99/yr (9,531 ratings — largest tested base), Qaf $19.99/mo, Qalam from $0.49/wk; MuslimGPT/SheikhGPT free/no-IAP. Hidaya: $10/mo subscription, 5,000+ users, bootstrapped. **(A/B)**
- State-backed: Saudi **Humain Chat** (ALLAM-34B, PIF-owned, Aug 2025), Malaysia **NurAI** (Zetrix, freemium B2C then B2B/B2G; inheritance calculator is a named premium feature). **(B)**
- Research direction validates grounding: Fanar-Sadiq multi-agent grounded Islamic QA with madhhab-sensitive branching (arXiv 2603.08501, via secondary summary, **B**). Ansari Chat is the noted open-source/RAG outlier.
- The differentiator users actually test: *clickable citation or it didn't happen* — grounded retrieval vs. confident prose.

**Implication for the auditor product:** do not compete as another chatbot against Humain/NurAI/Muslim Pro's Ask AiDeen. The open slot is the **verification layer sold to the chatbot makers and institutions**: epistemic gates (ḍaʿīf-as-ḥujjah refusal), ijmāʿ filter, silence-vs-permissibility discipline, per-answer audit trails. Nobody in the surveyed set sells that. Buyer = Islamic AI startups, publishers, education platforms — B2B, not $5/mo consumers.

## 5. Adjacent benchmarks

- Islamic fintech market estimates vary wildly by vendor (**C**: $252B 2026 FMI vs lower figures elsewhere) — do not use for planning; direction only.
- Muslim Pro 100M+ installs (**B**) shows distribution incumbency in prayer/Quran utilities; education/qirāʾāt tooling is the growing segment, monetized via subscriptions (Bayyinah model).

## Bottom line per product

| Product | Market verdict |
|---|---|
| Farāʾiḍ app | Real quality wedge (accuracy/citations/school-switching) in a **small** niche (leaders ~10–40K downloads). Price low, expect modest revenue; value is also as a credibility flagship |
| CQRF Verse API | Raw data is $0 and rights-restricted; sell **derived layers + search/citation payloads** (Madeenan proves $5–39/mo willingness). Needs source-rights review per layer |
| Religious-AI auditor | Open B2B slot; no surveyed competitor sells verification. Highest strategic value, longest sales cycle |
| Qirāʾāt explorer | Education segment growing; no direct competitor found in search to the consequence-graph concept. Subscription/education pricing plausible |
| Waqf practice app | Adjacent to recitation-feedback (Tarteel category); our data (tiers+marks) is differentiated but audio pipeline absent |

**Not supported by evidence:** venture-scale TAM claims for any single product here; consumer willingness to pay above ~$10/mo for Islamic AI (observed ceiling except Qaf's $19.99).
