"""
Credit Risk Evaluation Metrics — Enterprise Edition
====================================================
Metrics used by banking regulators (Basel III, RBI, FFIEC):
  - AUC-ROC, KS Statistic, Gini Coefficient
  - Lift Charts, Gain Charts, Calibration
  - PSI (Population Stability Index)
  - CSI (Characteristic Stability Index)
  - Decile Analysis
  - Expected Loss & Risk-Based Pricing metrics
  - Model performance benchmarks (Hosmer-Lemeshow test)
"""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve, brier_score_loss
from sklearn.calibration import calibration_curve
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Tuple
import warnings

warnings.filterwarnings("ignore")


# ─── Data Classes ─────────────────────────────────────────────────────────────

@dataclass
class CreditMetrics:
    auc_roc:       float
    ks_statistic:  float
    ks_decile:     int
    gini:          float
    psi:           Optional[float] = None
    brier_score:   Optional[float] = None
    log_loss:      Optional[float] = None
    approval_rate: Optional[float] = None
    bad_rate_approved: Optional[float] = None

    # ── Benchmark thresholds (industry standard) ──
    # AUC: >= 0.70 acceptable, >= 0.75 good, >= 0.80 excellent
    # KS : >= 0.20 acceptable, >= 0.30 good, >= 0.40 excellent
    # Gini: >= 0.40 acceptable, >= 0.50 good, >= 0.60 excellent

    def grade(self) -> str:
        if self.auc_roc >= 0.80 and self.ks_statistic >= 0.40:
            return "EXCELLENT"
        if self.auc_roc >= 0.75 and self.ks_statistic >= 0.30:
            return "GOOD"
        if self.auc_roc >= 0.70 and self.ks_statistic >= 0.20:
            return "ACCEPTABLE"
        return "POOR — Requires Review"

    def __str__(self):
        return (
            f"AUC={self.auc_roc:.4f} | KS={self.ks_statistic:.4f} "
            f"(Dec {self.ks_decile}) | Gini={self.gini:.4f} | {self.grade()}"
        )

    def to_dict(self) -> dict:
        return {
            "auc_roc":      round(self.auc_roc, 6),
            "ks_statistic": round(self.ks_statistic, 6),
            "ks_decile":    self.ks_decile,
            "gini":         round(self.gini, 6),
            "psi":          round(self.psi, 6) if self.psi is not None else None,
            "brier_score":  round(self.brier_score, 6) if self.brier_score is not None else None,
            "grade":        self.grade(),
        }


@dataclass
class CalibrationResult:
    hosmer_lemeshow_stat:  float
    hosmer_lemeshow_pval:  float
    mean_predicted_pd:     float
    mean_actual_bad_rate:  float
    calibration_ratio:     float      # actual/predicted — should be ~1.0
    is_well_calibrated:    bool
    decile_calibration:    pd.DataFrame = field(default_factory=pd.DataFrame)


# ─── Core Metrics ─────────────────────────────────────────────────────────────

def ks_statistic(y_true: np.ndarray, y_score: np.ndarray) -> Tuple[float, int, pd.DataFrame]:
    """
    KS = max(|CumBads% - CumGoods%|) across the score distribution.
    Industry: KS > 20% acceptable, > 30% good, > 40% excellent.
    """
    df = pd.DataFrame({"target": y_true, "score": y_score})
    df = df.sort_values("score", ascending=False).reset_index(drop=True)

    total_bads  = df["target"].sum()
    total_goods = len(df) - total_bads

    df["cum_bads"]  = df["target"].cumsum()    / max(total_bads,  1)
    df["cum_goods"] = (1 - df["target"]).cumsum() / max(total_goods, 1)
    df["ks"]        = (df["cum_bads"] - df["cum_goods"]).abs()

    ks_val   = float(df["ks"].max())
    ks_idx   = int(df["ks"].idxmax())
    ks_decile = int((ks_idx / max(len(df) - 1, 1)) * 10) + 1
    ks_decile = min(max(ks_decile, 1), 10)

    return ks_val, ks_decile, df


def gini_coefficient(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Gini = 2 * AUC - 1. Standard credit discrimination measure."""
    auc = roc_auc_score(y_true, y_score)
    return 2 * auc - 1


def population_stability_index(
    expected: np.ndarray,
    actual: np.ndarray,
    n_bins: int = 10,
    use_score_bins: bool = True,
) -> Dict:
    """
    PSI = Σ (Actual% - Expected%) * ln(Actual% / Expected%)
    PSI < 0.10 : No significant shift — stable
    PSI 0.10-0.25: Slight shift — monitor closely
    PSI > 0.25 : Major shift — investigate / retrain
    """
    if use_score_bins:
        # Use fixed bins based on expected distribution (correct approach)
        percentiles = np.percentile(expected, np.linspace(0, 100, n_bins + 1))
        percentiles[0]  -= 1e-6
        percentiles[-1] += 1e-6
        bins = np.unique(percentiles)
    else:
        lo = min(expected.min(), actual.min()) - 1e-6
        hi = max(expected.max(), actual.max()) + 1e-6
        bins = np.linspace(lo, hi, n_bins + 1)

    exp_cnt = np.histogram(expected, bins=bins)[0]
    act_cnt = np.histogram(actual,   bins=bins)[0]

    exp_pct = np.where(exp_cnt == 0, 1e-8, exp_cnt / max(len(expected), 1))
    act_pct = np.where(act_cnt == 0, 1e-8, act_cnt / max(len(actual),   1))

    psi_per_bin = (act_pct - exp_pct) * np.log(act_pct / exp_pct)
    psi_total   = float(np.sum(psi_per_bin))

    status = ("STABLE"       if psi_total < 0.10 else
              "MINOR SHIFT"  if psi_total < 0.25 else
              "MAJOR SHIFT — Retrain Required")

    detail = pd.DataFrame({
        "bin_lower": bins[:-1], "bin_upper": bins[1:],
        "pct_expected": np.round(exp_pct, 6),
        "pct_actual":   np.round(act_pct, 6),
        "psi":          np.round(psi_per_bin, 6),
    })

    return {"psi": round(psi_total, 6), "status": status, "detail": detail}


def decile_analysis(y_true: np.ndarray, y_score: np.ndarray) -> pd.DataFrame:
    """
    Decile-level analysis — standard credit model validation report.
    Bad rate should decrease monotonically from decile 1 (highest risk) to 10.
    """
    df = pd.DataFrame({"target": y_true, "score": y_score})
    df = df.sort_values("score", ascending=False).reset_index(drop=True)
    df["decile"] = pd.qcut(df.index, q=10, labels=range(1, 11))

    result = df.groupby("decile", observed=True).agg(
        count=("target",  "count"),
        bads=("target",   "sum"),
        min_score=("score", "min"),
        max_score=("score", "max"),
        avg_score=("score", "mean"),
    ).reset_index()

    total_bads  = result["bads"].sum()
    total_goods = result["count"].sum() - total_bads

    result["goods"]          = result["count"] - result["bads"]
    result["bad_rate"]       = (result["bads"]   / result["count"]).round(4)
    result["cum_bads_pct"]   = (result["bads"].cumsum()   / max(total_bads,  1)).round(4)
    result["cum_goods_pct"]  = (result["goods"].cumsum()  / max(total_goods, 1)).round(4)
    result["ks"]             = (result["cum_bads_pct"] - result["cum_goods_pct"]).abs().round(4)
    result["lift"]           = (result["bad_rate"] / max(result["bad_rate"].mean(), 1e-8)).round(4)
    result["cum_lift"]       = (result["cum_bads_pct"] / (result["count"].cumsum() / result["count"].sum())).round(4)

    # Monotonicity check
    result["mono_ok"] = result["bad_rate"].diff().fillna(0) <= 0
    result["mono_ok"].iloc[0] = True
    return result


def lift_table(y_true: np.ndarray, y_score: np.ndarray, n_buckets: int = 10) -> pd.DataFrame:
    """Lift table for gains/lift chart plotting."""
    df = pd.DataFrame({"actual": y_true, "score": y_score})
    df = df.sort_values("score", ascending=False).reset_index(drop=True)
    df["bucket"] = pd.qcut(df.index, q=n_buckets, labels=False) + 1

    total_pos = y_true.sum()
    result = []
    for bucket in range(1, n_buckets + 1):
        grp = df[df["bucket"] == bucket]
        n_pos = grp["actual"].sum()
        result.append({
            "bucket":        bucket,
            "count":         len(grp),
            "positives":     n_pos,
            "pct_of_pop":    len(grp) / max(len(df), 1),
            "pct_of_pos":    n_pos / max(total_pos, 1),
            "cum_pct_pop":   0.0,
            "cum_pct_pos":   0.0,
            "lift":          (n_pos / max(len(grp), 1)) / max(total_pos / max(len(df), 1), 1e-8),
        })
    result_df = pd.DataFrame(result)
    result_df["cum_pct_pop"] = result_df["pct_of_pop"].cumsum().round(4)
    result_df["cum_pct_pos"] = result_df["pct_of_pos"].cumsum().round(4)
    result_df["cum_lift"]    = (result_df["cum_pct_pos"] / result_df["cum_pct_pop"]).round(4)
    return result_df


# ─── Calibration ──────────────────────────────────────────────────────────────

def hosmer_lemeshow_test(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    n_groups: int = 10,
) -> Tuple[float, float]:
    """
    Hosmer-Lemeshow goodness-of-fit test for probability calibration.
    p-value > 0.05: good calibration (fail to reject H0 of good fit).
    """
    from scipy.stats import chi2

    df = pd.DataFrame({"actual": y_true, "pred": y_prob})
    df = df.sort_values("pred").reset_index(drop=True)
    df["group"] = pd.qcut(df.index, q=n_groups, labels=False)

    hl_stat = 0.0
    for g, grp in df.groupby("group", observed=True):
        n_g   = len(grp)
        obs   = grp["actual"].sum()
        exp   = grp["pred"].sum()
        if exp > 0 and (n_g - exp) > 0:
            hl_stat += ((obs - exp) ** 2 / (exp + 1e-8) +
                        ((n_g - obs) - (n_g - exp)) ** 2 / (n_g - exp + 1e-8))

    df_stat = n_groups - 2
    p_val   = float(1 - chi2.cdf(hl_stat, df_stat))
    return float(hl_stat), p_val


def calibration_analysis(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    n_bins: int = 10,
) -> CalibrationResult:
    """Full calibration analysis including H-L test and decile comparison."""
    hl_stat, hl_pval = hosmer_lemeshow_test(y_true, y_prob)

    mean_pred = float(np.mean(y_prob))
    mean_act  = float(np.mean(y_true))
    cal_ratio = mean_act / max(mean_pred, 1e-8)

    # Decile calibration
    df = pd.DataFrame({"actual": y_true, "pred": y_prob})
    df = df.sort_values("pred").reset_index(drop=True)
    df["decile"] = pd.qcut(df.index, q=n_bins, labels=range(1, n_bins+1), duplicates="drop")

    decile_cal = df.groupby("decile", observed=True).agg(
        n=("actual","count"),
        actual_bad_rate=("actual","mean"),
        predicted_pd=("pred","mean"),
    ).reset_index()
    decile_cal["calibration_ratio"] = (
        decile_cal["actual_bad_rate"] / decile_cal["predicted_pd"].clip(lower=1e-8)
    ).round(4)

    return CalibrationResult(
        hosmer_lemeshow_stat  = round(hl_stat, 4),
        hosmer_lemeshow_pval  = round(hl_pval, 4),
        mean_predicted_pd     = round(mean_pred, 6),
        mean_actual_bad_rate  = round(mean_act, 6),
        calibration_ratio     = round(cal_ratio, 4),
        is_well_calibrated    = hl_pval > 0.05,
        decile_calibration    = decile_cal,
    )


# ─── Risk-Based Pricing ───────────────────────────────────────────────────────

def expected_loss_calculation(
    pd_estimate: float,
    lgd: float = 0.45,      # Loss Given Default — Basel II standard for unsecured loans
    ead: float = 100000.0,  # Exposure at Default
) -> Dict:
    """
    Expected Loss (EL) = PD × LGD × EAD — Basel II credit risk formula.
    Used for risk-based pricing and economic capital calculation.
    """
    el    = pd_estimate * lgd * ead
    # Risk premium as basis points (bps) above risk-free rate
    # Minimum rate to cover expected losses plus margin
    risk_premium_bps = (el / max(ead, 1)) * 10_000  # convert to bps

    # RAROC framework: minimum rate to achieve target return on economic capital
    # Economic Capital ~ 8 * EL (simplified Basel II capital requirement)
    ec = 8 * el
    target_roe = 0.15   # 15% return on equity (typical bank target)
    risk_adjusted_rate = (el + ec * target_roe) / max(ead, 1)

    # Credit spread tier
    if pd_estimate <= 0.02:
        tier, base_rate = "Prime", 0.08
    elif pd_estimate <= 0.05:
        tier, base_rate = "Near-Prime", 0.12
    elif pd_estimate <= 0.10:
        tier, base_rate = "Sub-Prime", 0.18
    elif pd_estimate <= 0.20:
        tier, base_rate = "High-Risk", 0.24
    else:
        tier, base_rate = "Decline Zone", 0.35

    return {
        "pd":              round(pd_estimate, 6),
        "lgd":             round(lgd, 4),
        "ead":             round(ead, 2),
        "expected_loss":   round(el, 2),
        "economic_capital": round(ec, 2),
        "risk_premium_bps": round(risk_premium_bps, 2),
        "risk_adjusted_rate": round(risk_adjusted_rate, 4),
        "offered_rate":    round(base_rate + risk_adjusted_rate, 4),
        "risk_tier":       tier,
    }


def risk_segmentation(
    y_score: np.ndarray,
    score_col: str = "score",
    thresholds: Optional[List[float]] = None,
    labels: Optional[List[str]] = None,
) -> pd.DataFrame:
    """
    Segment portfolio into risk bands.
    Default: 5 bands A (lowest risk) → E (highest risk).
    """
    thresholds = thresholds or [0.02, 0.05, 0.10, 0.20]
    labels     = labels     or ["A — Very Low", "B — Low", "C — Medium", "D — High", "E — Very High"]

    cut_points = [0.0] + thresholds + [1.0]
    bands, rows = [], []
    for i, lbl in enumerate(labels):
        lo, hi = cut_points[i], cut_points[i+1]
        mask  = (y_score > lo) & (y_score <= hi)
        count = int(mask.sum())
        rows.append({
            "band":      lbl,
            "pd_range":  f"{lo*100:.0f}% - {hi*100:.0f}%",
            "count":     count,
            "pct_total": round(count / max(len(y_score), 1), 4),
        })
    return pd.DataFrame(rows)


# ─── Model Stability ──────────────────────────────────────────────────────────

def feature_stability_index(
    X_expected: pd.DataFrame,
    X_actual: pd.DataFrame,
    continuous_cols: Optional[List[str]] = None,
    categorical_cols: Optional[List[str]] = None,
    n_bins: int = 10,
) -> pd.DataFrame:
    """
    Compute CSI for all features between two datasets (e.g., train vs OOT).
    Returns a DataFrame sorted by instability.
    """
    rows = []
    all_cols = list(X_expected.columns)

    for col in all_cols:
        if col not in X_actual.columns:
            continue
        exp_vals = X_expected[col].dropna().values
        act_vals = X_actual[col].dropna().values

        if len(exp_vals) == 0 or len(act_vals) == 0:
            continue

        is_cat = (categorical_cols and col in categorical_cols) or (
            X_expected[col].dtype == object)

        if is_cat:
            # Categorical CSI: compare category frequency distributions
            exp_dist = pd.Series(exp_vals).value_counts(normalize=True)
            act_dist = pd.Series(act_vals).value_counts(normalize=True)
            all_cats = set(exp_dist.index) | set(act_dist.index)
            csi = sum(
                (max(act_dist.get(c, 1e-8), 1e-8) - max(exp_dist.get(c, 1e-8), 1e-8))
                * np.log(max(act_dist.get(c, 1e-8), 1e-8) / max(exp_dist.get(c, 1e-8), 1e-8))
                for c in all_cats
            )
        else:
            psi_result = population_stability_index(exp_vals.astype(float), act_vals.astype(float), n_bins)
            csi = psi_result["psi"]

        status = "STABLE" if csi < 0.10 else ("MINOR" if csi < 0.25 else "MAJOR")
        rows.append({"feature": col, "csi": round(float(csi), 6), "status": status})

    return pd.DataFrame(rows).sort_values("csi", ascending=False).reset_index(drop=True)


# ─── Main Evaluate ────────────────────────────────────────────────────────────

def evaluate_credit_model(
    y_true: np.ndarray,
    y_score: np.ndarray,
    y_score_train: Optional[np.ndarray] = None,
    compute_calibration: bool = True,
) -> CreditMetrics:
    """Master function: compute all credit model metrics."""
    auc     = roc_auc_score(y_true, y_score)
    ks_val, ks_dec, _ = ks_statistic(y_true, y_score)
    gini    = gini_coefficient(y_true, y_score)
    brier   = float(brier_score_loss(y_true, y_score))

    from sklearn.metrics import log_loss
    ll = float(log_loss(y_true, y_score))

    psi_val = None
    if y_score_train is not None:
        psi_result = population_stability_index(y_score_train, y_score)
        psi_val    = psi_result["psi"]

    return CreditMetrics(
        auc_roc           = auc,
        ks_statistic      = ks_val,
        ks_decile         = ks_dec,
        gini              = gini,
        psi               = psi_val,
        brier_score       = brier,
        log_loss          = ll,
    )
