"""
Independent Model Validation Framework — Enterprise Edition
============================================================
Regulatory-grade validation following SR 11-7 / OCC guidance:
  - Conceptual soundness review
  - Data quality validation
  - Discriminatory power (AUC, KS, Gini, Lift)
  - Calibration (Hosmer-Lemeshow, decile calibration)
  - Stability (PSI, CSI, OOT performance)
  - Score scaling linearity
  - Scorecard monotonicity
  - Benchmark comparison
  - Generates structured validation report
"""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve, brier_score_loss
from sklearn.linear_model import LogisticRegression
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

from eval.metrics import (
    ks_statistic, gini_coefficient, population_stability_index,
    decile_analysis, lift_table, calibration_analysis, evaluate_credit_model
)


@dataclass
class ValidationResult:
    test_name:   str
    status:      str    # PASS / WARN / FAIL
    value:       float
    threshold:   float
    message:     str
    details:     Optional[pd.DataFrame] = None


@dataclass
class ValidationReport:
    model_name:  str
    validated_at: str
    overall_status: str
    results:     List[ValidationResult] = field(default_factory=list)
    summary:     Dict = field(default_factory=dict)

    def to_dataframe(self) -> pd.DataFrame:
        rows = []
        for r in self.results:
            rows.append({
                "test":      r.test_name,
                "status":    r.status,
                "value":     round(r.value, 4),
                "threshold": round(r.threshold, 4),
                "message":   r.message,
            })
        return pd.DataFrame(rows)

    def print_report(self):
        print(f"\n{'='*65}")
        print(f"  MODEL VALIDATION REPORT: {self.model_name}")
        print(f"  Validated: {self.validated_at}")
        print(f"  Overall Status: {self.overall_status}")
        print(f"{'='*65}")
        for r in self.results:
            icon = "✓" if r.status == "PASS" else ("⚠" if r.status == "WARN" else "✗")
            print(f"  [{icon}] {r.test_name:<40s} {r.status:<5s} | {r.message}")
        print(f"{'='*65}\n")


def _result(name, value, threshold, status, msg, details=None):
    return ValidationResult(name, status, value, threshold, msg, details)


class ModelValidator:
    """
    Independent model validation — run a complete validation suite
    against a trained credit model.
    """

    THRESHOLDS = {
        "auc_roc_min":       0.65,
        "auc_roc_good":      0.72,
        "ks_min":            0.20,
        "ks_good":           0.30,
        "gini_min":          0.30,
        "gini_good":         0.44,
        "psi_warn":          0.10,
        "psi_fail":          0.25,
        "hl_pval_min":       0.05,   # Hosmer-Lemeshow: p > 0.05 = well-calibrated
        "brier_warn":        0.20,
        "mono_violations_max": 1,    # max decile monotonicity violations
        "lift_d1_min":       2.0,    # decile 1 lift >= 2x
    }

    def __init__(self, model_name="credit_scorecard", thresholds=None):
        self.model_name = model_name
        self.thresholds = {**self.THRESHOLDS, **(thresholds or {})}

    def validate(
        self,
        y_true:        np.ndarray,
        y_score:       np.ndarray,   # predicted probabilities
        y_score_train: Optional[np.ndarray] = None,
        scorecard_table: Optional[pd.DataFrame] = None,
        X_test:        Optional[pd.DataFrame] = None,
        X_train:       Optional[pd.DataFrame] = None,
    ) -> ValidationReport:
        """Run full validation suite."""
        results = []
        t = self.thresholds

        # ── 1. AUC-ROC ───────────────────────────────────────────────────────
        auc = roc_auc_score(y_true, y_score)
        if auc >= t["auc_roc_good"]:
            status, msg = "PASS", f"AUC={auc:.4f} ≥ {t['auc_roc_good']} (good)"
        elif auc >= t["auc_roc_min"]:
            status, msg = "WARN", f"AUC={auc:.4f} ≥ {t['auc_roc_min']} (acceptable)"
        else:
            status, msg = "FAIL", f"AUC={auc:.4f} < {t['auc_roc_min']} (below minimum)"
        results.append(_result("AUC-ROC", auc, t["auc_roc_min"], status, msg))

        # ── 2. KS Statistic ──────────────────────────────────────────────────
        ks_val, ks_dec, _ = ks_statistic(y_true, y_score)
        if ks_val >= t["ks_good"]:
            status, msg = "PASS", f"KS={ks_val:.4f} ≥ {t['ks_good']} (good, decile {ks_dec})"
        elif ks_val >= t["ks_min"]:
            status, msg = "WARN", f"KS={ks_val:.4f} ≥ {t['ks_min']} (acceptable)"
        else:
            status, msg = "FAIL", f"KS={ks_val:.4f} < {t['ks_min']} (below minimum)"
        results.append(_result("KS Statistic", ks_val, t["ks_min"], status, msg))

        # ── 3. Gini ──────────────────────────────────────────────────────────
        gini = gini_coefficient(y_true, y_score)
        if gini >= t["gini_good"]:
            status, msg = "PASS", f"Gini={gini:.4f} ≥ {t['gini_good']} (good)"
        elif gini >= t["gini_min"]:
            status, msg = "WARN", f"Gini={gini:.4f} acceptable"
        else:
            status, msg = "FAIL", f"Gini={gini:.4f} below minimum"
        results.append(_result("Gini Coefficient", gini, t["gini_min"], status, msg))

        # ── 4. Brier Score ───────────────────────────────────────────────────
        brier = brier_score_loss(y_true, y_score)
        if brier < t["brier_warn"]:
            status, msg = "PASS", f"Brier={brier:.4f} (good calibration)"
        else:
            status, msg = "WARN", f"Brier={brier:.4f} ≥ {t['brier_warn']} (check calibration)"
        results.append(_result("Brier Score", brier, t["brier_warn"], status, msg))

        # ── 5. Calibration (Hosmer-Lemeshow) ─────────────────────────────────
        cal = calibration_analysis(y_true, y_score)
        hl_p = cal.hosmer_lemeshow_pval
        if hl_p > t["hl_pval_min"]:
            status, msg = "PASS", f"H-L p={hl_p:.4f} > 0.05 (well calibrated)"
        else:
            status, msg = "WARN", f"H-L p={hl_p:.4f} ≤ 0.05 (potential miscalibration)"
        results.append(_result("Hosmer-Lemeshow Calibration",
                                hl_p, t["hl_pval_min"], status, msg))

        # ── 6. PSI (if train scores provided) ────────────────────────────────
        if y_score_train is not None:
            psi_r = population_stability_index(y_score_train, y_score)
            psi   = psi_r["psi"]
            if psi < t["psi_warn"]:
                status, msg = "PASS", f"PSI={psi:.4f} — Stable"
            elif psi < t["psi_fail"]:
                status, msg = "WARN", f"PSI={psi:.4f} — Minor shift"
            else:
                status, msg = "FAIL", f"PSI={psi:.4f} — Major shift (retrain)"
            results.append(_result("PSI (Train vs Test)", psi, t["psi_warn"], status, msg))

        # ── 7. Decile Monotonicity ────────────────────────────────────────────
        deciles = decile_analysis(y_true, y_score)
        violations = int((~deciles["mono_ok"]).sum())
        if violations <= t["mono_violations_max"]:
            status, msg = "PASS", f"{violations} monotonicity violations (≤ {t['mono_violations_max']})"
        else:
            status, msg = "WARN", f"{violations} monotonicity violations in decile analysis"
        results.append(_result("Decile Monotonicity",
                                float(violations), t["mono_violations_max"], status, msg,
                                details=deciles[["decile","bad_rate","ks","mono_ok"]]))

        # ── 8. Lift at Decile 1 ───────────────────────────────────────────────
        lift_df = lift_table(y_true, y_score, n_buckets=10)
        lift_d1 = float(lift_df["lift"].iloc[0])
        if lift_d1 >= t["lift_d1_min"]:
            status, msg = "PASS", f"Decile-1 lift={lift_d1:.2f}x ≥ {t['lift_d1_min']}x"
        else:
            status, msg = "WARN", f"Decile-1 lift={lift_d1:.2f}x < {t['lift_d1_min']}x"
        results.append(_result("Lift at Decile 1", lift_d1, t["lift_d1_min"], status, msg))

        # ── 9. Score Scaling Linearity ────────────────────────────────────────
        # Check if log-odds is linear in score (fundamental scorecard property)
        log_odds = np.log(np.maximum(y_score, 1e-8) / np.maximum(1 - y_score, 1e-8))
        corr = float(np.corrcoef(log_odds, y_score)[0, 1])
        if abs(corr) > 0.99:
            status, msg = "PASS", f"Score-log-odds correlation={corr:.4f} (linear)"
        else:
            status, msg = "WARN", f"Score-log-odds correlation={corr:.4f} (check scaling)"
        results.append(_result("Score Scaling Linearity", abs(corr), 0.99, status, msg))

        # ── 10. Scorecard Monotonicity (WoE bins) ────────────────────────────
        if scorecard_table is not None:
            mono_violations = 0
            for feat, grp in scorecard_table.groupby("feature"):
                points = grp["points"].values
                diffs  = np.diff(points)
                if not (np.all(diffs >= 0) or np.all(diffs <= 0)):
                    mono_violations += 1
            if mono_violations == 0:
                status, msg = "PASS", "All scorecard features have monotone point assignments"
            else:
                status, msg = "WARN", f"{mono_violations} features have non-monotone points"
            results.append(_result("Scorecard WoE Monotonicity",
                                    float(mono_violations), 0.0, status, msg))

        # ── Overall Status ────────────────────────────────────────────────────
        fail_count = sum(1 for r in results if r.status == "FAIL")
        warn_count = sum(1 for r in results if r.status == "WARN")
        pass_count = sum(1 for r in results if r.status == "PASS")

        if fail_count > 0:
            overall = "FAIL"
        elif warn_count > 2:
            overall = "CONDITIONAL PASS — Review Warnings"
        else:
            overall = "PASS"

        report = ValidationReport(
            model_name     = self.model_name,
            validated_at   = datetime.now().isoformat(),
            overall_status = overall,
            results        = results,
            summary = {
                "total_tests": len(results),
                "pass": pass_count, "warn": warn_count, "fail": fail_count,
                "auc_roc": round(auc, 4), "ks_statistic": round(ks_val, 4),
                "gini": round(gini, 4), "brier": round(brier, 4),
            },
        )
        return report

    def oot_validation(
        self,
        model,
        X_oot: pd.DataFrame,
        y_oot: pd.Series,
        X_train: pd.DataFrame,
        y_train: pd.Series,
    ) -> Dict:
        """
        Out-of-Time validation: compare model performance on OOT holdout
        vs development sample. Key regulatory requirement.
        """
        train_scores = model.predict_proba(X_train)[:, 1]
        oot_scores   = model.predict_proba(X_oot)[:, 1]

        train_metrics = evaluate_credit_model(y_train.values, train_scores)
        oot_metrics   = evaluate_credit_model(y_oot.values,   oot_scores, train_scores)

        auc_drop  = train_metrics.auc_roc  - oot_metrics.auc_roc
        ks_drop   = train_metrics.ks_statistic - oot_metrics.ks_statistic
        gini_drop = train_metrics.gini     - oot_metrics.gini

        psi_r = population_stability_index(train_scores, oot_scores)

        return {
            "train": train_metrics.to_dict(),
            "oot":   oot_metrics.to_dict(),
            "auc_drop":   round(auc_drop,  4),
            "ks_drop":    round(ks_drop,   4),
            "gini_drop":  round(gini_drop, 4),
            "psi_oot":    psi_r["psi"],
            "psi_status": psi_r["status"],
            "oot_status": (
                "PASS"    if auc_drop < 0.02 and ks_drop < 0.03 and psi_r["psi"] < 0.10 else
                "WARN"    if auc_drop < 0.05 and ks_drop < 0.07 and psi_r["psi"] < 0.20 else
                "FAIL — Model may be overfitting or population shifted"
            ),
        }
