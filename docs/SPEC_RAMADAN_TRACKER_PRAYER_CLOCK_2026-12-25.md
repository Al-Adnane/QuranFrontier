# Specification and verification: Ramadan Habit Tracker Board and Fill-In Prayer-Window Clock

Date: 2026-12-25
Status: DRAFT. Awaiting owner approval. No supplier has been contacted and nothing has been ordered.
Owner: Adnane Addioui (Unfair Factor SARL, working title only; not a trademark claim)

## 1. Scope

Two products, both from the catalogue at `deliverable/physical_products/idea_catalogue/catalogue.json`:

- **A. Ramadan Family Habit Tracker Board** (catalogue #62): a wipeable chart for children to track simple daily habits during Ramadan.
- **B. Fill-In Prayer-Window Clock** (catalogue #41): a wall clock with five marked zones that the owner labels with local prayer times using an included dry-erase marker.

Out of scope: the Date & Honey Serving Board (#75), the spice tins (#78), any product that prints a Quran verse, any app, and any storefront page.

## 2. Sources and evidence

| Claim | Source | Status |
|---|---|---|
| Both product ideas and their mechanisms | catalogue.json, categories `ramadan_eid_seasonal` (#62) and `daily_ritual_companions` (#41) | Verified from file |
| Ramadan starts in early February 2027 | Not yet verified | TO VERIFY with a primary calendar source before any date is printed or promoted |
| Comparable prices for a wipeable family chart | Not yet sourced | TO SOURCE (see checklist) |
| Comparable prices for a wall clock with dry-erase labelling | Not yet sourced | TO SOURCE |
| Supplier lead time from factory to customer | Not yet sourced | TO SOURCE. Must be known before a Ramadan order is possible |
| Demand for either product | Market research note `docs/MARKET_INTEL_PHYSICAL_PRODUCTS_2026-12-25.md` found no demand data for decor or household items. Gulf and UK Eid surveys put cash and clothing first | Demand is UNKNOWN. This spec does not claim it |

## 3. Conflicts (must be shown, not resolved silently)

- **C-1. Ramadan timing vs. lead time.** Ramadan starts around early February 2027, about six weeks from today. Factory production and shipping commonly take several weeks. If the supplier lead time plus shipping exceeds the time left, these products cannot be on sale for Ramadan 2027. Status: UNRESOLVED until a supplier quote is in hand.
- **C-2. "Quran-inspired" vs. content rules.** The owner asked for Quran-inspired products. The habit list (A) and the clock labels (B) must not quote or print a Quran verse unless the verse text is fetched and verified, and the printing has passed an Islamic-rulings check. The default design in this spec prints no verse. Status: OPEN. Owner decision needed on whether any verse is wanted.
- **C-3. Prayer times differ by location and source.** The clock (B) is designed so the owner writes the local times, so the product makes no claim about times. Status: RESOLVED by design. The product must not print default times.

## 4. Constraints

- No currency symbols, prices, sales claims or market-size figures on any product page or packaging draft until sourced.
- No emoji, no AI wording, in any document for partners or suppliers.
- No verse text printed on either product in the first version.
- Materials and dimensions marked "to be costed" until a supplier quote is received.
- Mass-market, low-cost manufacture. No custom tooling.

## 5. Product definitions

**A. Habit Tracker Board**
- Format: wipeable board, A3 or similar, with a 30-day grid (one column per day of Ramadan) and 4 to 6 habit rows.
- Habit rows (draft, owner to approve): reading for 10 minutes; helping at home; a kind act; drinking water; sleeping on time. Rows are plain habits and carry no religious text.
- Buyer: parents and families with children, and Islamic weekend schools.
- Materials: to be costed (candidate: laminated card or melamine board, dry-erase marker included).

**B. Fill-In Prayer-Window Clock**
- Format: wall clock, one dial with five marked zones, each zone labelled by the owner with a dry-erase marker.
- Labels: the owner writes the prayer name and time. The product prints no times.
- Buyer: households and offices that want a fixed reference for daily times.
- Materials: to be costed (candidate: clock mechanism from a standard supplier, white enamel face).

## 6. Success criteria (for approval before build)

A product passes this spec only if all of these are shown:

1. Each product has a costed unit price, minimum order quantity and lead time from at least one supplier quote, in writing.
2. The total time from order to delivery fits before the Ramadan start date (C-1), or the owner accepts a later launch.
3. The product passes the content rules in section 4, checked by grep on the draft copy.
4. Each verse or ruling-related claim, if any, is fetched and verified (or the claim is removed).
5. A demand test exists before any stock is bought: a pre-order or waitlist page, with a kill threshold set by the owner before the test starts.

## 7. Verification plan

- Supplier quotes: at least two per product, saved in `docs/` with the date and source.
- Ramadan date: checked against a primary source before use.
- Content check: grep the draft copy for prices, emoji, AI wording and verse text.
- Demand test: waitlist count against the owner's threshold, recorded before any order.

## 8. Decisions needed from the owner

1. Approve or amend the habit list in section 5A.
2. Approve the clock design in section 5B (owner-written labels, no printed times).
3. Confirm whether any Quran verse should appear on either product (C-2). Default: no.
4. Approve the pre-order test in section 7 and its kill threshold.

## 9. Checklist

- [ ] Ramadan 2027 start date verified (primary source)
- [ ] Supplier quote, habit tracker (price, MOQ, lead time)
- [ ] Supplier quote, prayer clock (price, MOQ, lead time)
- [ ] Two comparable prices sourced for each product
- [ ] Decisions 1 to 4 in section 8 answered
- [ ] Content grep passed on draft copy
- [ ] Pre-order test page drafted and kill threshold set
- [ ] Owner approval recorded

Nothing in this checklist is complete. The spec is not ready to deliver.
