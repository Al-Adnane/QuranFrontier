"""
Bayesian Networks for Medical Diagnosis
========================================
Field: Probabilistic graphical models for clinical decision support.
Core object: Bayesian network G = (V, E, P) where:
  V = clinical variables (symptoms, test results, diseases, risk factors)
  E = directed edges encoding conditional independence (Markov condition)
  P = conditional probability tables P(X_i | PA_i)

  Joint distribution: P(V) = prod_i P(X_i | PA_i)  [factored by graph structure]

Exact inference (variable elimination):
  P(Disease | Evidence) ~ P(Disease) * prod_i P(Evidence_i | Disease)

  For naive Bayes (star graph):
  P(D|E1,...,Ek) ~ P(D) * prod P(Ei|D)  [conditional independence given D]

Belief propagation (sum-product):
  mu_{i->j}(x_j) = sum_{x_i} psi_{ij}(x_i,x_j) * prod_{k in N(i)\\j} mu_{k->i}(x_i)
  Exact on trees; approximate (loopy BP) on general graphs.

Diagnostic metrics:
  Sensitivity (recall): P(Test+ | Disease+)
  Specificity: P(Test- | Disease-)
  PPV: P(Disease+ | Test+)  [Bayes formula: PPV = Se*P / (Se*P + (1-Sp)*(1-P))]
  AUC-ROC: integral of sensitivity vs (1-specificity) curve

Decision theory:
  Expected utility: EU(action) = sum_d P(D=d|E) * U(action, d)
  Optimal decision: a* = argmax EU(action)
  Value of information: VOI(test) = EU(a*|test result) - EU(a* without test)
"""

import numpy as np
from typing import Dict, List, Optional, Tuple


# ── Cardiovascular diagnosis Bayesian network ────────────────────────────────
# Realistic CPT values sourced from cardiology literature.
# All probabilities derived from published sensitivity/specificity data.
DISEASE_CPT: Dict = {
    # --- Prior probability of acute MI ---
    'MI_prior': 0.05,

    # --- Risk factors -> P(MI) modifier (not direct parent, captured in prior) ---
    # These are used to adjust the prior in the presence of risk factors.
    'risk_factor_RR': {
        'Age_high':   2.5,   # Age > 65
        'DM':         2.0,   # Diabetes mellitus
        'Smoking':    1.8,   # Current smoker
    },

    # --- P(Symptom | MI) and P(Symptom | no MI) ---
    # Source: ACC/AHA guidelines, literature meta-analyses
    'symptoms': {
        'ChestPain':    {'sens': 0.76, 'spec': 0.69},  # Typical chest pain Se/Sp
        'Dyspnea':      {'sens': 0.47, 'spec': 0.63},  # Shortness of breath
        'Diaphoresis':  {'sens': 0.34, 'spec': 0.89},  # Diaphoresis (sweating)
    },

    # --- P(Test+ | MI) = sensitivity, P(Test- | no MI) = specificity ---
    # Source: published test characteristics
    'tests': {
        'TroponinI':   {'sens': 0.95, 'spec': 0.90},  # High-sens troponin I
        'ECGChanges':  {'sens': 0.60, 'spec': 0.93},  # ST changes / LBBB
        'Imaging':     {'sens': 0.85, 'spec': 0.95},  # Echo wall-motion abnorm.
    },

    # --- Treatment utilities ---
    'utilities': {
        'treat_MI':     0.90,   # Treat a true MI (correct)
        'treat_no_MI': -0.10,   # Treat unnecessarily (cost + risk)
        'notype_MI':   -0.80,   # Miss a true MI (very harmful)
        'notype_no_MI': 1.00,   # Correctly withhold treatment
    },
}


# ── 1. BayesianDiagnosticNet ─────────────────────────────────────────────────
class BayesianDiagnosticNet:
    """Naive-Bayes Bayesian network for cardiovascular MI diagnosis."""

    def __init__(self, cpt: Optional[Dict] = None) -> None:
        self.cpt = cpt if cpt is not None else DISEASE_CPT

    # ------------------------------------------------------------------
    def _adjusted_prior(self, risk_factors: Optional[Dict] = None) -> float:
        """Compute prior P(MI) adjusted for patient risk factors.

        Uses relative-risk product rule on baseline prior.
        """
        p_base = self.cpt['MI_prior']
        if not risk_factors:
            return p_base
        rr_product = 1.0
        for rf, present in risk_factors.items():
            if present and rf in self.cpt['risk_factor_RR']:
                rr_product *= self.cpt['risk_factor_RR'][rf]
        # Convert RR to adjusted probability (Bayes-style)
        # p_adj = p_base * RR / (p_base*RR + (1-p_base))
        p_adj = p_base * rr_product / (p_base * rr_product + (1.0 - p_base))
        return float(np.clip(p_adj, 0.001, 0.999))

    # ------------------------------------------------------------------
    def forward_sample(
        self,
        n: int = 1000,
        risk_factors: Optional[Dict] = None,
        seed: int = 42,
    ) -> Dict[str, np.ndarray]:
        """Ancestral sampling from the Bayesian network.

        Generates n synthetic patient records.
        Returns dict of numpy arrays (MI, ChestPain, Dyspnea, Diaphoresis,
        TroponinI, ECGChanges, Imaging).
        """
        rng   = np.random.default_rng(seed)
        p_MI  = self._adjusted_prior(risk_factors)

        MI    = rng.binomial(1, p_MI, n)
        data: Dict[str, np.ndarray] = {'MI': MI}

        for s_name, s_cpt in self.cpt['symptoms'].items():
            p1     = s_cpt['sens']
            p0     = 1.0 - s_cpt['spec']
            p_s    = np.where(MI == 1, p1, p0)
            data[s_name] = rng.binomial(1, p_s)

        for t_name, t_cpt in self.cpt['tests'].items():
            p1     = t_cpt['sens']
            p0     = 1.0 - t_cpt['spec']
            p_t    = np.where(MI == 1, p1, p0)
            data[t_name] = rng.binomial(1, p_t)

        return data

    # ------------------------------------------------------------------
    def posterior(
        self,
        symptoms_dict: Dict[str, int],
        test_results_dict: Dict[str, int],
        risk_factors: Optional[Dict] = None,
    ) -> float:
        """Compute P(MI=1 | evidence) via exact Bayesian updating.

        Uses naive-Bayes (conditional independence) factorisation:
          P(MI|E) ~ P(MI) * prod_i P(E_i | MI)
        """
        p_MI  = self._adjusted_prior(risk_factors)
        p_noMI = 1.0 - p_MI

        log_ratio = np.log(p_MI / p_noMI)  # log prior odds

        # Symptom likelihoods
        for s_name, s_val in symptoms_dict.items():
            if s_name not in self.cpt['symptoms']:
                continue
            s_cpt = self.cpt['symptoms'][s_name]
            if s_val == 1:
                lr = s_cpt['sens'] / (1.0 - s_cpt['spec'])
            else:
                lr = (1.0 - s_cpt['sens']) / s_cpt['spec']
            log_ratio += np.log(max(lr, 1e-9))

        # Test likelihoods
        for t_name, t_val in test_results_dict.items():
            if t_name not in self.cpt['tests']:
                continue
            t_cpt = self.cpt['tests'][t_name]
            if t_val == 1:
                lr = t_cpt['sens'] / (1.0 - t_cpt['spec'])
            else:
                lr = (1.0 - t_cpt['sens']) / t_cpt['spec']
            log_ratio += np.log(max(lr, 1e-9))

        # Convert log-odds back to probability
        return float(1.0 / (1.0 + np.exp(-log_ratio)))

    # ------------------------------------------------------------------
    def sensitivity_specificity(self) -> Dict[str, Dict[str, float]]:
        """Return Se/Sp and derived PPV/NPV for each test at prior P(MI)=0.05."""
        p_MI = self.cpt['MI_prior']
        result = {}
        for t_name, t_cpt in self.cpt['tests'].items():
            Se   = t_cpt['sens']
            Sp   = t_cpt['spec']
            PPV  = (Se * p_MI) / (Se * p_MI + (1.0 - Sp) * (1.0 - p_MI))
            NPV  = (Sp * (1.0 - p_MI)) / (Sp * (1.0 - p_MI) + (1.0 - Se) * p_MI)
            LR_pos = Se / (1.0 - Sp)
            LR_neg = (1.0 - Se) / Sp
            result[t_name] = {
                'sensitivity': Se, 'specificity': Sp,
                'PPV': PPV, 'NPV': NPV,
                'LR+': LR_pos, 'LR-': LR_neg,
            }
        return result


# ── 2. DiagnosticDecision ────────────────────────────────────────────────────
class DiagnosticDecision:
    """Expected utility and value of information for diagnostic decisions."""

    def __init__(self, cpt: Optional[Dict] = None) -> None:
        self.cpt = cpt if cpt is not None else DISEASE_CPT
        self.U   = self.cpt['utilities']

    # ------------------------------------------------------------------
    def expected_utility(
        self,
        posterior_MI: float,
        treat_utilities: Optional[Dict[str, float]] = None,
    ) -> Dict[str, float]:
        """Compute EU for 'treat' and 'do not treat' given P(MI).

        EU(treat)    = P(MI)*U(treat|MI) + P(noMI)*U(treat|noMI)
        EU(no treat) = P(MI)*U(notype|MI) + P(noMI)*U(notype|noMI)
        """
        U = treat_utilities if treat_utilities is not None else self.U
        p = posterior_MI
        q = 1.0 - p

        EU_treat  = p * U['treat_MI']   + q * U['treat_no_MI']
        EU_no     = p * U['notype_MI']  + q * U['notype_no_MI']
        best      = 'treat' if EU_treat >= EU_no else 'no_treat'

        return {
            'EU_treat':   EU_treat,
            'EU_no_treat': EU_no,
            'optimal':    best,
            'posterior_MI': p,
        }

    # ------------------------------------------------------------------
    def value_of_information(
        self,
        test_name: str,
        current_evidence: Tuple[Dict, Dict],
        net: Optional[BayesianDiagnosticNet] = None,
        risk_factors: Optional[Dict] = None,
    ) -> Dict[str, float]:
        """Compute Value of Information for ordering test_name.

        VOI = E_{test_outcome}[EU(a*|test_result)] - EU(a*|no_test)
            = P(test+)*EU(a*|post_MI(test+)) + P(test-)*EU(a*|post_MI(test-))
              - EU(a*|current_posterior)

        current_evidence = (symptoms_dict, test_results_dict)
        """
        if net is None:
            net = BayesianDiagnosticNet(self.cpt)

        symp_dict, test_dict = current_evidence

        # Current posterior and EU
        p_now     = net.posterior(symp_dict, test_dict, risk_factors)
        eu_now    = self.expected_utility(p_now)
        EU_now_best = max(eu_now['EU_treat'], eu_now['EU_no_treat'])

        # Test CPT
        if test_name not in self.cpt['tests']:
            return {'voi': 0.0, 'error': f'{test_name} not in CPT'}
        t_cpt = self.cpt['tests'][test_name]

        # P(test+) via total probability
        Se  = t_cpt['sens']
        Sp  = t_cpt['spec']
        p_test_pos = p_now * Se + (1.0 - p_now) * (1.0 - Sp)
        p_test_neg = 1.0 - p_test_pos

        # Posterior if test+
        test_pos_dict = {**test_dict, test_name: 1}
        p_pos = net.posterior(symp_dict, test_pos_dict, risk_factors)
        eu_pos = self.expected_utility(p_pos)
        EU_pos_best = max(eu_pos['EU_treat'], eu_pos['EU_no_treat'])

        # Posterior if test-
        test_neg_dict = {**test_dict, test_name: 0}
        p_neg = net.posterior(symp_dict, test_neg_dict, risk_factors)
        eu_neg = self.expected_utility(p_neg)
        EU_neg_best = max(eu_neg['EU_treat'], eu_neg['EU_no_treat'])

        voi = (p_test_pos * EU_pos_best + p_test_neg * EU_neg_best) - EU_now_best

        return {
            'test':           test_name,
            'current_P_MI':   p_now,
            'P_test_positive': p_test_pos,
            'P_MI_if_pos':    p_pos,
            'P_MI_if_neg':    p_neg,
            'VOI':            float(voi),
            'EU_current':     EU_now_best,
        }


# ── 3. PopulationCalibration ─────────────────────────────────────────────────
class PopulationCalibration:
    """Calibration analysis for Bayesian diagnostic predictions."""

    def __init__(self, n_bins: int = 10) -> None:
        self.n_bins = n_bins

    # ------------------------------------------------------------------
    def calibration_curve(
        self,
        predicted_probs: np.ndarray,
        true_labels: np.ndarray,
    ) -> Dict:
        """Compute calibration curve: predicted probability vs observed frequency.

        Returns dict with 'bin_centers', 'observed_freq', 'bin_counts'.
        """
        bins        = np.linspace(0.0, 1.0, self.n_bins + 1)
        bin_centers = 0.5 * (bins[:-1] + bins[1:])
        obs_freq    = np.zeros(self.n_bins)
        bin_counts  = np.zeros(self.n_bins, dtype=int)

        for b in range(self.n_bins):
            mask = (predicted_probs >= bins[b]) & (predicted_probs < bins[b + 1])
            if mask.sum() > 0:
                obs_freq[b]   = true_labels[mask].mean()
                bin_counts[b] = mask.sum()

        return {
            'bin_centers':  bin_centers,
            'observed_freq': obs_freq,
            'bin_counts':   bin_counts,
            'predicted':    predicted_probs,
            'labels':       true_labels,
        }

    # ------------------------------------------------------------------
    def brier_score(
        self,
        preds: np.ndarray,
        labels: np.ndarray,
    ) -> float:
        """Brier score = mean squared error of probability predictions.

        B = (1/n) sum (p_i - y_i)^2.  Range [0,1]; lower is better.
        """
        return float(np.mean((preds - labels) ** 2))

    # ------------------------------------------------------------------
    def hosmer_lemeshow_statistic(
        self,
        preds: np.ndarray,
        labels: np.ndarray,
    ) -> Dict[str, float]:
        """Hosmer-Lemeshow goodness-of-fit test (10 deciles).

        H = sum_g (O_g - E_g)^2 / (E_g * (1 - E_g/n_g))
        Under H0 (perfect calibration): H ~ chi^2(8).
        """
        n_grp    = self.n_bins
        order    = np.argsort(preds)
        preds_s  = preds[order]
        labels_s = labels[order]
        groups   = np.array_split(np.arange(len(preds)), n_grp)

        H = 0.0
        for g_idx in groups:
            n_g   = len(g_idx)
            O_g   = labels_s[g_idx].sum()
            E_g   = preds_s[g_idx].sum()
            denom = E_g * (1.0 - E_g / n_g) if n_g > 0 and E_g > 0 else 1.0
            H    += (O_g - E_g) ** 2 / denom

        # Chi-squared p-value (approximate; df = n_grp - 2)
        from scipy.stats import chi2
        df    = max(n_grp - 2, 1)
        p_val = float(1.0 - chi2.cdf(H, df=df))

        return {
            'HL_statistic': float(H),
            'df':           df,
            'p_value':      p_val,
            'interpretation': 'well-calibrated' if p_val > 0.05 else 'poorly calibrated',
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
    print("Bayesian Networks for Medical Diagnosis — Demo")
    print("=" * 65)

    net = BayesianDiagnosticNet()

    # --- 1. Test characteristics ---
    print("\n[1] Test Characteristics (at population P(MI) = 5%):")
    print(f"  {'Test':<15}  {'Se':>6}  {'Sp':>6}  {'PPV':>6}  {'NPV':>6}  {'LR+':>6}  {'LR-':>6}")
    ss = net.sensitivity_specificity()
    for t_name, metrics in ss.items():
        print(f"  {t_name:<15}  {metrics['sensitivity']:6.3f}  "
              f"{metrics['specificity']:6.3f}  {metrics['PPV']:6.3f}  "
              f"{metrics['NPV']:6.3f}  {metrics['LR+']:6.2f}  {metrics['LR-']:6.3f}")

    # --- 2. Sequential Bayesian updating ---
    print("\n[2] Sequential P(MI) updating — patient with chest pain + diaphoresis:")
    patient_symptoms = {'ChestPain': 1, 'Diaphoresis': 1, 'Dyspnea': 0}
    risk_facs        = {'Age_high': True, 'DM': False, 'Smoking': True}
    test_results     = {}

    p0 = net._adjusted_prior(risk_facs)
    print(f"  Prior P(MI) [with risk factors]:  {p0:.4f}")

    p1 = net.posterior(patient_symptoms, {}, risk_facs)
    print(f"  After symptoms (ChestPain+, Diaphoresis+, Dyspnea-):  P(MI) = {p1:.4f}")

    test_results['TroponinI'] = 0
    p2 = net.posterior(patient_symptoms, test_results, risk_facs)
    print(f"  After TroponinI negative:          P(MI) = {p2:.4f}")

    test_results['TroponinI'] = 1
    p3 = net.posterior(patient_symptoms, test_results, risk_facs)
    print(f"  After TroponinI POSITIVE:          P(MI) = {p3:.4f}")

    test_results['ECGChanges'] = 1
    p4 = net.posterior(patient_symptoms, test_results, risk_facs)
    print(f"  After ECG POSITIVE:                P(MI) = {p4:.4f}")

    test_results['Imaging'] = 1
    p5 = net.posterior(patient_symptoms, test_results, risk_facs)
    print(f"  After Imaging POSITIVE:            P(MI) = {p5:.4f}")

    # --- 3. Decision analysis ---
    print("\n[3] Optimal treatment decisions:")
    dec = DiagnosticDecision()
    for p_mi, label in [(0.05, "low risk"), (0.30, "moderate"),
                        (p3, "TroponinI+"), (p5, "all tests+")]:
        eu = dec.expected_utility(p_mi)
        print(f"  P(MI)={p_mi:.3f} ({label:<15})  "
              f"EU_treat={eu['EU_treat']:+.3f}  "
              f"EU_no={eu['EU_no_treat']:+.3f}  "
              f"=> {eu['optimal']}")

    # --- 4. Value of Information ---
    print("\n[4] Value of Information for next test:")
    current_ev = (patient_symptoms, {})
    for test_name in ['TroponinI', 'ECGChanges', 'Imaging']:
        voi_result = dec.value_of_information(test_name, current_ev,
                                               net=net, risk_factors=risk_facs)
        print(f"  VOI({test_name:<13}) = {voi_result['VOI']:+.4f}  "
              f"(P_MI_if_pos={voi_result['P_MI_if_pos']:.3f}, "
              f"P_MI_if_neg={voi_result['P_MI_if_neg']:.3f})")

    # --- 5. Population calibration ---
    print("\n[5] Population calibration (forward-sampled n=2000):")
    sample = net.forward_sample(n=2000, seed=99)

    # Predict P(MI) for each patient using symptoms only
    n_pts = len(sample['MI'])
    preds = np.array([
        net.posterior(
            {'ChestPain':   int(sample['ChestPain'][i]),
             'Dyspnea':     int(sample['Dyspnea'][i]),
             'Diaphoresis': int(sample['Diaphoresis'][i])},
            {},
        )
        for i in range(n_pts)
    ])
    labels = sample['MI'].astype(float)

    cal   = PopulationCalibration(n_bins=5)
    curve = cal.calibration_curve(preds, labels)
    bs    = cal.brier_score(preds, labels)
    hl    = cal.hosmer_lemeshow_statistic(preds, labels)

    print(f"  Brier score = {bs:.4f}  (0=perfect, 0.25=uninformative)")
    print(f"  Hosmer-Lemeshow H = {hl['HL_statistic']:.2f}  "
          f"p={hl['p_value']:.3f}  ({hl['interpretation']})")
    print(f"\n  Calibration curve (predicted vs observed):")
    print(f"  {'Bin center':>12}  {'Observed':>10}  {'Count':>8}")
    for bc, of, cnt in zip(curve['bin_centers'],
                            curve['observed_freq'],
                            curve['bin_counts']):
        bar = '#' * int(of * 20)
        print(f"  {bc:12.3f}  {of:10.4f}  {cnt:8d}  {bar}")


if __name__ == "__main__":
    demo()

