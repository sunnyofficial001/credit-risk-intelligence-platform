"""
Portfolio Risk Analytics — Enterprise Edition
=============================================
Vintage analysis, cohort analysis, roll-rate analysis,
approval/default analytics, risk concentration, expected loss summary.
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")


def vintage_analysis(
    df: pd.DataFrame,
    origination_col: str,
    default_col: str,
    score_col: Optional[str] = None,
    period_col: Optional[str] = None,
) -> pd.DataFrame:
    """
    Vintage analysis: track cohort bad rates by origination period.
    Shows how each 'vintage' of loans performs over time.
    """
    df = df.copy()
    df[origination_col] = pd.to_datetime(df[origination_col], errors="coerce")
    df["vintage"] = df[origination_col].dt.to_period("M").astype(str)

    result = df.groupby("vintage").agg(
        volume=(default_col, "count"),
        defaults=(default_col, "sum"),
        bad_rate=(default_col, "mean"),
    ).reset_index()

    result["bad_rate"]   = result["bad_rate"].round(4)
    result["cum_defaults"] = result["defaults"].cumsum()

    if score_col and score_col in df.columns:
        score_stats = df.groupby("vintage")[score_col].agg(["mean","median","std"]).reset_index()
        score_stats.columns = ["vintage", "avg_score", "median_score", "std_score"]
        result = result.merge(score_stats, on="vintage", how="left")

    return result.sort_values("vintage").reset_index(drop=True)


def cohort_analysis(
    df: pd.DataFrame,
    score_col: str,
    default_col: str,
    n_bands: int = 5,
    band_labels: Optional[List[str]] = None,
) -> pd.DataFrame:
    """
    Cohort analysis by score band: volume, bad rate, EL, approval contribution.
    """
    labels = band_labels or [f"Band {i+1}" for i in range(n_bands)]
    df = df.copy()

    try:
        df["band"] = pd.qcut(df[score_col], q=n_bands, labels=labels, duplicates="drop")
    except Exception:
        df["band"] = pd.cut(df[score_col], bins=n_bands, labels=labels[:n_bands])

    result = df.groupby("band", observed=True).agg(
        count=(default_col, "count"),
        defaults=(default_col, "sum"),
        bad_rate=(default_col, "mean"),
        avg_score=(score_col, "mean"),
        min_score=(score_col, "min"),
        max_score=(score_col, "max"),
    ).reset_index()

    total = result["count"].sum()
    result["pct_volume"]  = (result["count"]  / max(total, 1)).round(4)
    result["cum_volume"]  = result["pct_volume"].cumsum().round(4)
    result["expected_loss_pct"] = (result["bad_rate"] * 0.45).round(4)  # EL = PD * LGD
    return result


def roll_rate_analysis(
    df: pd.DataFrame,
    dpd_col: str,       # Days Past Due column
    period1_col: str,
    period2_col: str,
) -> pd.DataFrame:
    """
    Roll-rate matrix: shows transition between DPD buckets period-over-period.
    Standard credit risk management tool for early warning.
    """
    def _dpd_bucket(dpd):
        if pd.isna(dpd) or dpd == 0: return "Current"
        if dpd <= 30:  return "1-30 DPD"
        if dpd <= 60:  return "31-60 DPD"
        if dpd <= 90:  return "61-90 DPD"
        if dpd <= 180: return "91-180 DPD"
        return "180+ DPD / Write-off"

    df = df.copy()
    df["bucket_t0"] = df[period1_col].apply(_dpd_bucket)
    df["bucket_t1"] = df[period2_col].apply(_dpd_bucket)

    order = ["Current","1-30 DPD","31-60 DPD","61-90 DPD","91-180 DPD","180+ DPD / Write-off"]
    order = [o for o in order if o in df["bucket_t0"].unique() or o in df["bucket_t1"].unique()]

    matrix = pd.crosstab(df["bucket_t0"], df["bucket_t1"], margins=False)
    matrix = matrix.reindex(index=order, columns=order, fill_value=0)

    # Convert to rates
    roll_rates = matrix.div(matrix.sum(axis=1), axis=0).round(4)
    return roll_rates


def score_distribution_analysis(
    scores: np.ndarray,
    thresholds: Optional[List[int]] = None,
) -> Dict:
    """Score distribution statistics and band breakdown."""
    thresholds = thresholds or [300, 400, 500, 550, 600, 650, 700, 750, 800, 850, 900]
    bands = []
    for i in range(len(thresholds) - 1):
        lo, hi = thresholds[i], thresholds[i+1]
        mask  = (scores >= lo) & (scores < hi)
        bands.append({
            "band":      f"{lo}-{hi}",
            "count":     int(mask.sum()),
            "pct":       round(float(mask.mean()), 4),
        })

    return {
        "mean":   round(float(scores.mean()), 2),
        "median": round(float(np.median(scores)), 2),
        "std":    round(float(scores.std()), 2),
        "p5":     round(float(np.percentile(scores, 5)), 2),
        "p25":    round(float(np.percentile(scores, 25)), 2),
        "p75":    round(float(np.percentile(scores, 75)), 2),
        "p95":    round(float(np.percentile(scores, 95)), 2),
        "min":    int(scores.min()),
        "max":    int(scores.max()),
        "bands":  bands,
    }


def approval_analytics(
    scores: np.ndarray,
    y_true: Optional[np.ndarray] = None,
    cutoffs: Optional[List[int]] = None,
) -> pd.DataFrame:
    """
    Decision analytics at various score cutoffs.
    Shows approval rate, expected bad rate among approved, type I/II errors.
    """
    cutoffs = cutoffs or [500, 520, 540, 550, 560, 580, 600, 620, 640, 660]
    rows = []
    for cutoff in cutoffs:
        approved = scores >= cutoff
        n_app = approved.sum()
        n_dec = (~approved).sum()
        row = {
            "cutoff":        cutoff,
            "n_approved":    int(n_app),
            "n_declined":    int(n_dec),
            "approval_rate": round(float(approved.mean()), 4),
        }
        if y_true is not None:
            if n_app > 0:
                row["bad_rate_approved"]  = round(float(y_true[approved].mean()), 4)
                row["good_rate_approved"] = round(float(1 - y_true[approved].mean()), 4)
            else:
                row["bad_rate_approved"] = row["good_rate_approved"] = 0.0
            if n_dec > 0:
                row["bad_rate_declined"] = round(float(y_true[~approved].mean()), 4)
            else:
                row["bad_rate_declined"] = 0.0
            # Type I: good customers declined; Type II: bad customers approved
            total_goods = max((y_true == 0).sum(), 1)
            total_bads  = max((y_true == 1).sum(), 1)
            false_declines = ((~approved) & (y_true == 0)).sum()
            false_approvals = (approved & (y_true == 1)).sum()
            row["false_decline_rate"] = round(float(false_declines / total_goods), 4)
            row["false_approval_rate"] = round(float(false_approvals / total_bads), 4)
        rows.append(row)
    return pd.DataFrame(rows)


def risk_concentration_analysis(
    df: pd.DataFrame,
    score_col: str,
    default_col: str,
    group_col: Optional[str] = None,
) -> Dict:
    """
    Herfindahl-Hirschman Index (HHI) for risk concentration.
    Measures portfolio concentration risk.
    """
    scores = df[score_col].values

    # Score band concentration
    bands = pd.cut(scores, bins=[300,400,500,600,700,800,900],
                   labels=["300-400","400-500","500-600","600-700","700-800","800-900"],
                   include_lowest=True)
    band_counts = pd.Series(bands).value_counts()
    band_shares = (band_counts / band_counts.sum()).sort_index()
    hhi_score   = float((band_shares ** 2).sum())

    result = {
        "hhi_score_concentration": round(hhi_score, 4),
        "hhi_interpretation": (
            "Low concentration" if hhi_score < 0.15 else
            "Moderate concentration" if hhi_score < 0.25 else
            "High concentration — Diversification needed"
        ),
        "band_distribution": band_shares.round(4).to_dict(),
        "overall_bad_rate": round(float(df[default_col].mean()), 4),
        "portfolio_size":   len(df),
    }

    if group_col and group_col in df.columns:
        group_stats = df.groupby(group_col).agg(
            volume=(default_col, "count"),
            bad_rate=(default_col, "mean"),
            avg_score=(score_col, "mean"),
        ).reset_index()
        group_stats["pct_volume"]  = (group_stats["volume"] / len(df)).round(4)
        result["group_breakdown"] = group_stats.to_dict(orient="records")

    return result


def expected_loss_portfolio(
    pd_estimates: np.ndarray,
    ead_amounts: Optional[np.ndarray] = None,
    lgd: float = 0.45,
) -> Dict:
    """
    Portfolio-level Expected Loss calculation (Basel II).
    EL = Σ PD_i × LGD × EAD_i
    """
    n = len(pd_estimates)
    if ead_amounts is None:
        ead_amounts = np.ones(n) * 100_000.0

    el_per_loan   = pd_estimates * lgd * ead_amounts
    total_el      = float(el_per_loan.sum())
    total_ead     = float(ead_amounts.sum())
    el_rate       = total_el / max(total_ead, 1)

    # Economic Capital (simplified Basel II: 8x EL)
    total_ec = total_el * 8

    # Risk bands
    pd_bands = pd.cut(pd_estimates,
                      bins=[0, 0.02, 0.05, 0.10, 0.20, 1.0],
                      labels=["Prime","Near-Prime","Sub-Prime","High-Risk","Decline"],
                      include_lowest=True)
    band_stats = pd.DataFrame({"pd": pd_estimates, "el": el_per_loan, "band": pd_bands})
    band_summary = band_stats.groupby("band", observed=True).agg(
        count=("pd","count"),
        avg_pd=("pd","mean"),
        total_el=("el","sum"),
        pct_volume=("pd","count"),
    ).reset_index()
    band_summary["pct_volume"]  = (band_summary["pct_volume"] / n).round(4)
    band_summary["pct_el"]      = (band_summary["total_el"] / max(total_el, 1)).round(4)
    band_summary["avg_pd"]      = band_summary["avg_pd"].round(4)
    band_summary["total_el"]    = band_summary["total_el"].round(2)

    return {
        "n_loans":              n,
        "total_ead":            round(total_ead, 2),
        "total_expected_loss":  round(total_el, 2),
        "el_rate":              round(el_rate, 4),
        "total_economic_capital": round(total_ec, 2),
        "avg_pd":               round(float(pd_estimates.mean()), 4),
        "median_pd":            round(float(np.median(pd_estimates)), 4),
        "lgd_assumption":       lgd,
        "band_summary":         band_summary.to_dict(orient="records"),
    }
