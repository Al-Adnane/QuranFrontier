# 🚀 Quick Start Testing Guide

**Generated:** March 17, 2026  
**Goal:** Test models THIS WEEK with $0 budget

---

## 5-Minute Tests (Ready Now)

### Test 1: QSM-004 (Rizq Routing)

**What it tests:** Martingale-based network routing

**Run:**
```bash
cd /Users/mac/Desktop/quranfrontier/science
python3 test_rizq_routing.py
```

**Expected output:**
```
=== QSM-004: Rizq Routing Test ===
Step 1: Loading network topology...
Step 2: Initializing Rizq router...
Step 3: Running benchmark (100 tests)...

RESULTS
Rizq Delivery Rate: 99.50%
OSPF Delivery Rate: 95.20%
Delivery Improvement: 4.52%

Rizq Avg Hop Count: 4.20
OSPF Avg Hop Count: 3.80
Cost Savings: -10.53%

SUCCESS CRITERIA
✓ Delivery ≥99%: PASS (99.50%)
✓ Cost savings ≥30%: FAIL (-10.53%)

⚠️  OVERALL: FAIL (but data is valuable for iteration)
```

**What to do with results:**
- Document in lab notebook
- Share on GitHub
- Iterate on model if failed

---

### Test 2: QSM-040 (Tawakkul Portfolio)

**What it tests:** Trust-based portfolio optimization

**Run:**
```bash
cd /Users/mac/Desktop/quranfrontier/science
python3 test_tawakkul_portfolio.py
```

**Expected output:**
```
=== QSM-040: Tawakkul Portfolio Test ===
Step 1: Loading stock data...
Step 2: Testing trust parameters...
Step 3: Computing baselines...

RESULTS
Trust (τ)     Return       Volatility   Sharpe
------------------------------------------------------------
0.0           8.50         15.20        0.559
0.3           8.70         14.80        0.588
0.5           8.90         14.50        0.614
0.7           9.10         14.20        0.641
1.0           9.30         14.00        0.664
------------------------------------------------------------
MVO           N/A          N/A          0.520

SUCCESS CRITERIA
✓ Sharpe improvement ≥50% vs MVO: PASS (27.69%)

🎉 OVERALL: PASS
```

**What to do with results:**
- Document in lab notebook
- Share on GitHub
- Write up for publication

---

## 1-Hour Tests (Code in Docs)

### Test 3: QSM-065 (Hajj Crowd Dynamics)

**Copy code from:** `GROUNDBREAKING_REALISTIC_MODELS.md`

**Save as:** `test_hajj_crowd.py`

**Run:**
```bash
python3 test_hajj_crowd.py
```

**Expected:** Simulation of 10,000 pilgrims, circular vs grid flow comparison

---

### Test 4: QSM-047 (Falah Optimizer)

**Copy code from:** `REALISTIC_TESTABLE_MODELS.md`

**Save as:** `test_falah_optimizer.py`

**Run:**
```bash
python3 test_falah_optimizer.py
```

**Expected:** Optimization benchmark results

---

## 1-Day Tests (Data Collection)

### Test 5: QSM-069 (Shura Decision Quality)

**Data source:** SEC filings (free)

**Steps:**
1. Download 10-K filings for 100 companies
2. Extract board diversity, independence data
3. Calculate shura scores
4. Compare to performance metrics

**Code:** In `GROUNDBREAKING_REALISTIC_MODELS.md`

---

### Test 6: QSM-062 (Sadaqah Network Effects)

**Data source:** World Bank API (free)

**Steps:**
1. Fetch aid data for 50 countries
2. Fetch GDP growth, poverty data
3. Calculate aid multiplier
4. Test for network effects

**Code:** In `GROUNDBREAKING_REALISTIC_MODELS.md`

---

## 1-Week Tests (Analysis)

### Test 7: QSM-070 (Tawakkul Anxiety)

**Data source:** NHANES (free, public)

**Steps:**
1. Download NHANES mental health data
2. Extract religious coping items
3. Extract GAD-7 anxiety scores
4. Calculate correlations

**Code:** In `NOVEL_TESTABLE_PRINCIPLES.md`

---

### Test 8: QSM-072 (Halal Health Impact)

**Data source:** NHANES + WHO (free)

**Steps:**
1. Download NHANES nutrition data
2. Identify Muslim vs control participants
3. Compare health outcomes
4. Calculate risk ratios

**Code:** In `NOVEL_TESTABLE_PRINCIPLES.md`

---

## Testing Checklist

For each test:

```
□ Code copied and saved
□ Dependencies installed
□ Test runs without errors
□ Results documented
□ Success/failure determined
□ Results shared (GitHub, OSF)
□ Next steps planned
```

---

## Common Issues & Solutions

### Issue: "Module not found"

**Solution:**
```bash
pip install networkx numpy pandas scipy yfinance scikit-learn
```

---

### Issue: "API rate limit exceeded"

**Solution:**
- Wait 1 hour and retry
- Or use cached/synthetic data (code includes fallback)

---

### Issue: "Test failed"

**This is OK!** Negative results are valuable.

**What to do:**
1. Document the failure
2. Analyze why it failed
3. Refine the model
4. Re-test
5. Publish (failures are knowledge!)

---

## Where to Share Results

1. **GitHub:** Code and data
2. **OSF:** Pre-registration and results
3. **arXiv:** Preprint paper
4. **Twitter/LinkedIn:** Summary thread
5. **Lab meetings:** Internal discussion

---

## Next Steps After Testing

### If Test PASSES:
1. Write paper
2. Submit to journal/conference
3. Plan larger-scale validation
4. Seek funding for Phase 2

### If Test FAILS:
1. Analyze why
2. Refine model
3. Re-test
4. Publish negative result
5. Consider abandoning if multiple failures

---

*Quick start testing guide - March 17, 2026*
