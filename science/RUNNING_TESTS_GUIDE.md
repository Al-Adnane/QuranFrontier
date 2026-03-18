# 🧪 How to Run the Tests

**Generated:** March 17, 2026

---

## Test 1: QSM-004 (Rizq Routing)

**What it tests:** Martingale-based routing on network topology

**Requirements:**
```bash
pip install networkx numpy
```

**Run:**
```bash
cd /Users/mac/Desktop/quranfrontier/science
python3 test_rizq_routing.py
```

**Expected runtime:** 2-5 minutes
**Expected output:** Delivery rate comparison vs OSPF

**Success criteria:**
- Delivery ≥99%
- Cost savings ≥30% vs OSPF

---

## Test 2: QSM-040 (Tawakkul Portfolio)

**What it tests:** Trust-based portfolio optimization

**Requirements:**
```bash
pip install yfinance numpy pandas scipy
```

**Run:**
```bash
cd /Users/mac/Desktop/quranfrontier/science
python3 test_tawakkul_portfolio.py
```

**Expected runtime:** 1-3 minutes (with cached data)
**Expected output:** Sharpe ratio comparison across trust parameters

**Success criteria:**
- Sharpe improvement ≥50% vs MVO

---

## Remaining Tests (Code in REALISTIC_TESTABLE_MODELS.md)

### QSM-024 (Jama'ah Consensus)
```bash
pip install web3
# Code in REALISTIC_TESTABLE_MODELS.md
```

### QSM-047 (Falah Optimizer)
```bash
pip install scipy numpy
# Code in REALISTIC_TESTABLE_MODELS.md
```

### QSM-035 (Mizan Climate)
```bash
pip install pandas numpy requests
# Code in REALISTIC_TESTABLE_MODELS.md
```

### QSM-053 (Wasatiyyah Polarization)
```bash
pip install networkx numpy
# Code in REALISTIC_TESTABLE_MODELS.md
```

---

## All Tests Use

- ✅ Public data sources (no special access)
- ✅ Zero budget required
- ✅ Open-source Python libraries
- ✅ Reproducible methodology

---

## Publishing Results

All results (positive or negative) should be:

1. **Pre-registered** on OSF (Open Science Framework)
2. **Code published** on GitHub
3. **Paper submitted** to relevant venue:
   - QSM-004: Networking (SIGCOMM, INFOCOM)
   - QSM-040: Finance (Journal of Finance, RFS)
   - QSM-024: Distributed systems (PODC, DISC)
   - QSM-047: Optimization (NeurIPS, ICML)
   - QSM-035: Climate (Nature Climate Change)
   - QSM-053: Social science (Nature Human Behaviour)

---

*Testing guide - March 17, 2026*
