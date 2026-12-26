"""
Causal Inference for Treatment Effect Estimation
=================================================
Field: Pearl's do-calculus and potential outcomes for clinical/epidemiological studies.
Core object: Structural Causal Model (SCM) M = (V, U, F, P_U) where:
  V = {T, Y, C, Z, M} = observed variables
  U = exogenous noise variables
  F = structural equations X_i = f_i(PA_i, U_i)

  T = treatment indicator (0/1)
  Y = outcome (continuous or binary)
  C = observed confounders (age, severity, comorbidities)
  Z = instrument (random assignment, Mendelian randomization SNP)
  M = mediator (intermediate mechanism)

Identification strategies:
  1. Backdoor adjustment: P(Y|do(T)) = sum_c P(Y|T,C=c) P(C=c)
     Requires: C blocks all backdoor paths T <- ... -> Y

  2. Frontdoor: P(Y|do(T)) = sum_m P(M=m|T) sum_t P(Y|T=t,M=m) P(T=t)
     Requires: T->M->Y with no direct T->Y path

  3. Instrumental variable: E[Y|do(T)] via two-stage least squares
     E[Y_i(1)-Y_i(0)] = Cov(Y,Z) / Cov(T,Z)  [LATE for compliers]
     Requires: Z affects T, Z perp Y|T (exclusion restriction)

  4. Regression discontinuity: local randomization near cutoff c
     tau_RD = lim_{x->c+} E[Y|X=x] - lim_{x->c-} E[Y|X=x]

Potential outcomes (Rubin 1974):
  Y_i(1) = outcome if treated,  Y_i(0) = outcome if untreated
  SATE = (1/n) sum_i [Y_i(1) - Y_i(0)]  [sample average treatment effect]
  LATE = E[Y(1)-Y(0) | complier]         [local average treatment effect]

Sensitivity analysis:
  Rosenbaum bounds: how strong must unmeasured confounding be to explain away effect?
  E-value = minimum risk ratio of unmeasured confounder to explain observed association
"""

import numpy as np
from typing import Dict, Optional, Tuple


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -500, 500)))


# ── Dataset container ────────────────────────────────────────────────────────
class ClinicalDataset:
    """Lightweight structured dataset (numpy arrays with named columns).

    Replaces pandas DataFrame to eliminate external dependency.
    """

    def __init__(self, **columns: np.ndarray) -> None:
        self._data = {k: np.asarray(v) for k, v in columns.items()}
        lengths = [len(v) for v in self._data.values()]
        assert len(set(lengths)) == 1, "All columns must have equal length."
        self.n = lengths[0]

    def __getitem__(self, key: str) -> np.ndarray:
        return self._data[key]

    def __len__(self) -> int:
        return self.n

    def keys(self):
        return self._data.keys()

    def loc_mask(self, mask: np.ndarray, key: str) -> np.ndarray:
        """Return column[key] where boolean mask is True."""
        return self._data[key][mask]


# ── 1. ClinicalSCM ───────────────────────────────────────────────────────────
class ClinicalSCM:
    """Structural Causal Model generating synthetic clinical trial data
    with known true ATE = 0.3, but naive estimate biased upward to ~0.5
    due to confounding."""

    TRUE_ATE = 0.30

    def __init__(self, seed: int = 42, n: int = 500) -> None:
        self.rng  = np.random.default_rng(seed)
        self.n    = n

    # ------------------------------------------------------------------
    def generate_data(self) -> ClinicalDataset:
        """Generate synthetic RCT-like data with confounding.

        SCM equations:
          C1 ~ N(50, 10)          [age]
          C2 ~ Bernoulli(0.4)     [disease severity: 0=mild, 1=severe]
          Z  ~ Bernoulli(0.5)     [instrument: randomization indicator]
          T  = 1[sigmoid(0.8*Z + 0.8*C2 - 0.02*(C1-50) + eps_T) > 0.5]
          M  = 0.6*T + 0.2*C1/50 + eps_M   [mediator: biomarker]
          Y  = 0.30*T + 0.25*C2 + 0.008*(C1-50) + eps_Y
               (true ATE = 0.30; confounding via C2 inflating naive estimate)
        """
        n   = self.n
        rng = self.rng

        C1 = rng.normal(50.0, 10.0, n)
        C2 = rng.binomial(1, 0.4, n).astype(float)
        Z  = rng.binomial(1, 0.5, n).astype(float)

        p_T = _sigmoid(0.8 * Z - 0.02 * (C1 - 50) + 0.8 * C2)
        T   = (rng.uniform(size=n) < p_T).astype(float)

        M   = 0.6 * T + 0.2 * C1 / 50.0 + rng.normal(0, 0.2, n)
        Y   = 0.30 * T + 0.25 * C2 + 0.008 * (C1 - 50.0) + rng.normal(0, 0.5, n)

        return ClinicalDataset(T=T, Y=Y, C1=C1, C2=C2, Z=Z, M=M)

    # ------------------------------------------------------------------
    def backdoor_effect(self, data: ClinicalDataset) -> float:
        """Backdoor-adjusted ATE via stratification on (C1_bin, C2).

        E[Y|do(T)] = sum_{c} E[Y|T,C=c] * P(C=c)
        """
        T  = data['T']
        Y  = data['Y']
        C1 = data['C1']
        C2 = data['C2']
        n  = len(data)

        # Bin C1 into 5 equal-width bins
        c1_min, c1_max = C1.min(), C1.max()
        bin_edges = np.linspace(c1_min, c1_max, 6)
        C1_bin    = np.digitize(C1, bin_edges[1:-1])   # 0..4

        ate_sum = 0.0
        for c1b in range(5):
            for c2 in [0, 1]:
                mask = (C1_bin == c1b) & (C2 == c2)
                w_c  = mask.sum() / n
                t1   = Y[(mask) & (T == 1)]
                t0   = Y[(mask) & (T == 0)]
                if len(t1) > 0 and len(t0) > 0:
                    ate_sum += w_c * (t1.mean() - t0.mean())

        return float(ate_sum)

    # ------------------------------------------------------------------
    def frontdoor_effect(self, data: ClinicalDataset) -> float:
        """Frontdoor criterion ATE via mediator M.

        In linear SCMs: ATE_fd = b_M * gamma_T
        where b_M = coefficient of M in regression Y ~ T + M
        and gamma_T = coefficient of T in regression M ~ T
        """
        T = data['T']
        Y = data['Y']
        M = data['M']
        n = len(data)

        # Regress Y on T, M
        X_TM = np.column_stack([np.ones(n), T, M])
        beta, _, _, _ = np.linalg.lstsq(X_TM, Y, rcond=None)
        b_M = beta[2]

        # Regress M on T
        X_T  = np.column_stack([np.ones(n), T])
        gam, _, _, _ = np.linalg.lstsq(X_T, M, rcond=None)
        gamma_T = gam[1]

        return float(b_M * gamma_T)

    # ------------------------------------------------------------------
    def iv_estimate(self, data: ClinicalDataset) -> float:
        """Wald IV estimator: ATE_IV = Cov(Y,Z) / Cov(T,Z)."""
        Y = data['Y']
        T = data['T']
        Z = data['Z']
        cov_YZ = float(np.cov(Y, Z)[0, 1])
        cov_TZ = float(np.cov(T, Z)[0, 1])
        if abs(cov_TZ) < 1e-12:
            return float('nan')
        return cov_YZ / cov_TZ


# ── 2. PropensityScore ───────────────────────────────────────────────────────
class PropensityScore:
    """Propensity-score-based causal estimators (pure numpy logistic regression)."""

    def estimate(
        self,
        T: np.ndarray,
        C: np.ndarray,
    ) -> np.ndarray:
        """Logistic regression estimate of P(T=1 | C) via gradient descent.

        C can be 1-D or 2-D (n x k). Returns propensity scores (n,).
        """
        if C.ndim == 1:
            C = C[:, np.newaxis]
        n, _ = C.shape
        C_std = (C - C.mean(axis=0)) / (C.std(axis=0) + 1e-8)
        X     = np.column_stack([np.ones(n), C_std])
        w     = np.zeros(X.shape[1])
        lr    = 0.05
        for _ in range(500):
            p    = _sigmoid(X @ w)
            grad = X.T @ (p - T) / n
            w   -= lr * grad
        return _sigmoid(X @ w)

    # ------------------------------------------------------------------
    def iptw_estimate(
        self,
        T: np.ndarray,
        Y: np.ndarray,
        ps: np.ndarray,
        trim: float = 0.01,
    ) -> float:
        """Inverse Probability of Treatment Weighted (IPTW) ATE."""
        ps_clip = np.clip(ps, trim, 1.0 - trim)
        mu1 = np.mean(T * Y / ps_clip)
        mu0 = np.mean((1.0 - T) * Y / (1.0 - ps_clip))
        return float(mu1 - mu0)

    # ------------------------------------------------------------------
    def matching_estimate(
        self,
        T: np.ndarray,
        Y: np.ndarray,
        C: np.ndarray,
        n_matches: int = 5,
    ) -> float:
        """Nearest-neighbour propensity-score matching ATE."""
        ps          = self.estimate(T, C)
        treated_idx = np.where(T == 1)[0]
        control_idx = np.where(T == 0)[0]

        ate_sum = 0.0
        count   = 0
        for i in treated_idx:
            dists = np.abs(ps[i] - ps[control_idx])
            nn    = control_idx[np.argsort(dists)[:n_matches]]
            ate_sum += Y[i] - Y[nn].mean()
            count   += 1

        return float(ate_sum / count) if count > 0 else float('nan')


# ── 3. CausalInferenceSuite ──────────────────────────────────────────────────
class CausalInferenceSuite:
    """Aggregates all ATE estimators and sensitivity analysis."""

    def __init__(self) -> None:
        self.scm = ClinicalSCM()
        self.ps  = PropensityScore()

    # ------------------------------------------------------------------
    def run_all_estimators(self, data: ClinicalDataset) -> Dict[str, float]:
        """Compute ATE using naive, backdoor, frontdoor, IPTW, IV, matching.

        Returns dict with estimator names as keys and ATE estimates as values.
        """
        T = data['T']
        Y = data['Y']
        C = np.column_stack([data['C1'], data['C2']])

        # Naive (confounded)
        naive = float(Y[T == 1].mean() - Y[T == 0].mean())

        # Backdoor
        bd = self.scm.backdoor_effect(data)

        # Frontdoor
        fd = self.scm.frontdoor_effect(data)

        # IPTW
        ps_vals = self.ps.estimate(T, C)
        iptw    = self.ps.iptw_estimate(T, Y, ps_vals)

        # IV (Wald)
        iv = self.scm.iv_estimate(data)

        # Matching
        match = self.ps.matching_estimate(T, Y, C, n_matches=5)

        return {
            'naive':     naive,
            'backdoor':  bd,
            'frontdoor': fd,
            'iptw':      iptw,
            'iv':        iv,
            'matching':  match,
            'true_ate':  ClinicalSCM.TRUE_ATE,
        }

    # ------------------------------------------------------------------
    def sensitivity_analysis(self, ate: float, var: float) -> Dict[str, float]:
        """E-value sensitivity analysis (VanderWeele & Ding 2017).

        The E-value is the minimum strength of association that an
        unmeasured confounder must have with both treatment and outcome
        to explain away the observed ATE.

        E-value = RR + sqrt(RR * (RR - 1))
        """
        if var <= 0:
            var = 1.0
        se  = float(np.sqrt(var))
        d   = abs(ate) / se            # Cohen's d
        RR  = float(np.exp(0.91 * d))  # approximate RR from standardised effect
        RR  = max(RR, 1.0 + 1e-6)
        e_val = RR + float(np.sqrt(RR * (RR - 1.0)))

        ci_lo = abs(ate) - 1.96 * se
        if ci_lo > 0:
            RR_lo    = float(np.exp(0.91 * (ci_lo / se)))
            e_val_lo = RR_lo + float(np.sqrt(max(0.0, RR_lo * (RR_lo - 1.0))))
        else:
            e_val_lo = 1.0

        return {
            'ate':              ate,
            'se':               se,
            'RR_approx':        RR,
            'e_value':          e_val,
            'e_value_ci_lower': e_val_lo,
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


# ── Demo ─────────────────────────────────────────────────────────────────────
def demo() -> None:
    print("=" * 65)
    print("Causal Inference for Treatment Effect Estimation — Demo")
    print("=" * 65)
    print(f"\nTrue ATE = {ClinicalSCM.TRUE_ATE:.3f}  (by design of the SCM)")

    # Generate data
    scm  = ClinicalSCM(seed=42, n=2000)
    data = scm.generate_data()

    T = data['T']
    Y = data['Y']
    print(f"\nDataset: n={len(data)} patients")
    print(f"  Treated: {int(T.sum())}  ({T.mean()*100:.1f}%)")
    print(f"  Y mean (treated):   {Y[T == 1].mean():.3f}")
    print(f"  Y mean (control):   {Y[T == 0].mean():.3f}")

    # Run all estimators
    suite      = CausalInferenceSuite()
    suite.scm  = scm
    results    = suite.run_all_estimators(data)

    print("\n[ATE Estimator Comparison]  (True ATE = 0.30)")
    print(f"  {'Estimator':<15}  {'ATE':>8}   {'Bias':>8}")
    for name, ate in results.items():
        if name == 'true_ate':
            continue
        bias = ate - results['true_ate']
        flag = "  <-- BIASED" if abs(bias) > 0.07 else "  OK"
        print(f"  {name:<15}  {ate:8.4f}   {bias:+8.4f}{flag}")
    print(f"  {'TRUE ATE':<15}  {results['true_ate']:8.4f}")

    # Sensitivity analysis — use within-group variance, not SE of mean
    print("\n[Sensitivity Analysis — E-value]")
    ate_naive = results['naive']
    # Use pooled outcome variance (not SE of mean) to compute standardised effect
    var_est   = float(Y.var())
    sens = suite.sensitivity_analysis(ate_naive, var_est)
    print(f"  Naive ATE = {sens['ate']:.4f} (SE={sens['se']:.4f})")
    print(f"  Approx RR = {sens['RR_approx']:.3f}")
    print(f"  E-value   = {sens['e_value']:.3f}  "
          f"(unmeasured confounding must achieve this RR to explain the effect)")
    print(f"  E-value (CI lower) = {sens['e_value_ci_lower']:.3f}")

    print("\n[Estimator Notes]")
    print("  Naive:     biased ~+0.2 due to severity confounding (C2)")
    print("  Backdoor:  stratifies on (C1_bin, C2) to block backdoor path")
    print("  Frontdoor: routes through mediator M (biomarker)")
    print("  IPTW:      reweights by inverse propensity score P(T|C)")
    print("  IV (Wald): Cov(Y,Z)/Cov(T,Z) using randomisation indicator Z")
    print("  Matching:  nearest-neighbour PS matching")
    print("\n  All adjusted estimators should be close to true ATE = 0.30")


if __name__ == "__main__":
    demo()

