"""
Model Monitoring & Drift Detection — Enterprise Edition
PSI, CSI, KS feature drift, performance degradation tracking.
"""
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp, chi2_contingency
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import warnings
import joblib
from pathlib import Path

warnings.filterwarnings("ignore")


class AlertLevel:
    GREEN  = "GREEN"
    YELLOW = "YELLOW"
    RED    = "RED"


def _psi_level(psi):
    if psi < 0.10: return AlertLevel.GREEN
    if psi < 0.25: return AlertLevel.YELLOW
    return AlertLevel.RED


def compute_psi(expected, actual, n_bins=10, bins=None):
    """PSI = Σ (Actual% - Expected%) * ln(Actual% / Expected%)"""
    if bins is None:
        p = np.percentile(expected, np.linspace(0, 100, n_bins + 1))
        p[0] -= 1e-6; p[-1] += 1e-6
        bins = np.unique(p)
    ec = np.histogram(expected, bins=bins)[0].astype(float)
    ac = np.histogram(actual,   bins=bins)[0].astype(float)
    ep = np.where(ec == 0, 1e-8, ec / max(len(expected), 1))
    ap = np.where(ac == 0, 1e-8, ac / max(len(actual),   1))
    psi_bins = (ap - ep) * np.log(ap / ep)
    psi_total = float(np.nansum(psi_bins))
    status = ("STABLE" if psi_total < 0.10 else
              "MINOR SHIFT" if psi_total < 0.25 else "MAJOR SHIFT")
    detail = pd.DataFrame({
        "bin_lower": bins[:-1], "bin_upper": bins[1:],
        "pct_expected": np.round(ep, 6), "pct_actual": np.round(ap, 6),
        "psi": np.round(psi_bins, 6),
    })
    return {"psi": round(psi_total, 6), "status": status,
            "alert": _psi_level(psi_total), "detail": detail, "bins": bins}


def detect_feature_drift(X_ref, X_cur, categorical_cols=None, alpha=0.05):
    """KS test (continuous) / chi-square (categorical) per feature."""
    cat_cols = set(categorical_cols or [])
    rows = []
    for col in X_ref.columns:
        if col not in X_cur.columns:
            continue
        rv = X_ref[col].dropna()
        cv = X_cur[col].dropna()
        if col in cat_cols or X_ref[col].dtype == object:
            all_cats = sorted(set(rv.unique()) | set(cv.unique()))
            rc = pd.Series(rv).value_counts().reindex(all_cats, fill_value=0)
            cc = pd.Series(cv).value_counts().reindex(all_cats, fill_value=0)
            ct = pd.DataFrame({"ref": rc, "cur": cc})
            try:
                stat, p_val, _, _ = chi2_contingency(ct.T)
            except Exception:
                stat, p_val = 0.0, 1.0
            rp = rc / max(len(rv), 1); cp = cc / max(len(cv), 1)
            csi = float(sum(
                (max(float(cp.get(c,1e-8)),1e-8) - max(float(rp.get(c,1e-8)),1e-8)) *
                np.log(max(float(cp.get(c,1e-8)),1e-8) / max(float(rp.get(c,1e-8)),1e-8))
                for c in all_cats
            ))
            test_type = "chi2"
        else:
            stat, p_val = ks_2samp(rv.values.astype(float), cv.values.astype(float))
            psi_r = compute_psi(rv.values.astype(float), cv.values.astype(float))
            csi = psi_r["psi"]
            test_type = "ks"
        alert = AlertLevel.GREEN if p_val > 0.05 else (AlertLevel.YELLOW if p_val > 0.01 else AlertLevel.RED)
        rows.append({"feature": col, "test_type": test_type, "statistic": round(float(stat),6),
                     "p_value": round(float(p_val),6), "csi": round(float(csi),6),
                     "drift_detected": p_val < alpha, "alert": alert})
    return pd.DataFrame(rows).sort_values("csi", ascending=False).reset_index(drop=True)


def detect_performance_drift(perf_history, metric="auc_roc", threshold=0.03, window=4):
    if len(perf_history) < 2:
        return {"alert": AlertLevel.GREEN, "message": "Insufficient history"}
    values = [p[metric] for p in perf_history if metric in p]
    if len(values) < 2:
        return {"alert": AlertLevel.GREEN, "message": f"No {metric} history"}
    baseline = float(np.mean(values[:window]))
    current  = float(values[-1])
    drop     = baseline - current
    if drop > threshold * 2:
        alert = AlertLevel.RED
        msg   = f"{metric} dropped {drop:.4f} vs baseline {baseline:.4f} — RETRAIN"
    elif drop > threshold:
        alert = AlertLevel.YELLOW
        msg   = f"{metric} dropped {drop:.4f} vs baseline {baseline:.4f} — MONITOR"
    else:
        alert = AlertLevel.GREEN
        msg   = f"{metric} stable: current={current:.4f}, baseline={baseline:.4f}"
    return {"metric": metric, "current": round(current,4), "baseline": round(baseline,4),
            "drop": round(drop,4), "alert": alert, "message": msg}


@dataclass
class MonitoringSnapshot:
    timestamp:     str
    period:        str
    psi:           float
    psi_status:    str
    feature_csi:   Dict = field(default_factory=dict)
    feature_drift: Dict = field(default_factory=dict)
    auc_roc:       Optional[float] = None
    ks_stat:       Optional[float] = None
    gini:          Optional[float] = None
    n_scored:      int = 0
    avg_pd:        Optional[float] = None
    alert_level:   str = AlertLevel.GREEN
    alerts:        List[str] = field(default_factory=list)


class ModelMonitor:
    """Stateful monitor: PSI, CSI, feature drift, performance over time."""

    def __init__(self, model_name="credit_scorecard", psi_bins=10, alpha=0.05,
                 psi_yellow=0.10, psi_red=0.25, perf_drop_yellow=0.03, perf_drop_red=0.05):
        self.model_name = model_name
        self.psi_bins   = psi_bins
        self.alpha      = alpha
        self.psi_yellow = psi_yellow
        self.psi_red    = psi_red
        self.perf_drop_yellow = perf_drop_yellow
        self.perf_drop_red    = perf_drop_red
        self.reference_scores = None
        self.reference_X      = None
        self.psi_bins_        = None
        self.snapshots: List[MonitoringSnapshot] = []
        self.perf_history: List[Dict] = []

    def set_reference(self, scores, X=None):
        self.reference_scores = scores.copy()
        self.reference_X = X.copy() if X is not None else None
        p = np.percentile(scores, np.linspace(0, 100, self.psi_bins + 1))
        p[0] -= 1e-6; p[-1] += 1e-6
        self.psi_bins_ = np.unique(p)
        print(f"[Monitor] Reference: {len(scores):,} scores, mean={scores.mean():.4f}")

    def snapshot(self, current_scores, period="latest", current_X=None,
                 y_true=None, categorical_cols=None):
        assert self.reference_scores is not None, "Call set_reference() first"
        psi_r = compute_psi(self.reference_scores, current_scores, bins=self.psi_bins_)
        psi_val, psi_status = psi_r["psi"], psi_r["status"]

        feature_csi, feature_drift = {}, {}
        if current_X is not None and self.reference_X is not None:
            drift_df = detect_feature_drift(self.reference_X, current_X, categorical_cols, self.alpha)
            for _, row in drift_df.iterrows():
                feature_csi[row["feature"]]   = row["csi"]
                feature_drift[row["feature"]] = row["alert"]

        auc = ks = gini = None
        if y_true is not None:
            from eval.metrics import evaluate_credit_model
            m = evaluate_credit_model(y_true, current_scores)
            auc, ks, gini = m.auc_roc, m.ks_statistic, m.gini
            self.perf_history.append({"period": period, "auc_roc": auc, "ks_statistic": ks})

        alerts, alert_lvl = [], AlertLevel.GREEN
        if psi_val >= self.psi_red:
            alerts.append(f"CRITICAL: PSI={psi_val:.4f} — Major population shift")
            alert_lvl = AlertLevel.RED
        elif psi_val >= self.psi_yellow:
            alerts.append(f"WARNING: PSI={psi_val:.4f} — Minor shift")
            alert_lvl = AlertLevel.YELLOW

        for feat, lvl in feature_drift.items():
            if lvl == AlertLevel.RED:
                alerts.append(f"CRITICAL: Feature '{feat}' major drift")
                alert_lvl = AlertLevel.RED
            elif lvl == AlertLevel.YELLOW and alert_lvl != AlertLevel.RED:
                alerts.append(f"WARNING: Feature '{feat}' minor drift")
                alert_lvl = AlertLevel.YELLOW

        if len(self.perf_history) >= 2 and auc is not None:
            pr = detect_performance_drift(self.perf_history, threshold=self.perf_drop_yellow)
            if pr["alert"] != AlertLevel.GREEN:
                alerts.append(pr["message"])
                if pr["alert"] == AlertLevel.RED: alert_lvl = AlertLevel.RED
                elif alert_lvl != AlertLevel.RED: alert_lvl = AlertLevel.YELLOW

        snap = MonitoringSnapshot(
            timestamp=datetime.now().isoformat(), period=period, psi=psi_val,
            psi_status=psi_status, feature_csi=feature_csi, feature_drift=feature_drift,
            auc_roc=auc, ks_stat=ks, gini=gini, n_scored=len(current_scores),
            avg_pd=float(current_scores.mean()) if current_scores.max() <= 1 else None,
            alert_level=alert_lvl, alerts=alerts,
        )
        self.snapshots.append(snap)
        return snap

    def dashboard_data(self):
        if not self.snapshots:
            return {"message": "No snapshots yet"}
        latest = self.snapshots[-1]
        return {
            "model_name":        self.model_name,
            "last_updated":      latest.timestamp,
            "current_alert":     latest.alert_level,
            "alerts":            latest.alerts,
            "latest_psi":        latest.psi,
            "psi_status":        latest.psi_status,
            "latest_auc":        latest.auc_roc,
            "latest_ks":         latest.ks_stat,
            "latest_gini":       latest.gini,
            "n_scored_latest":   latest.n_scored,
            "psi_trend":         [{"period": s.period, "psi": s.psi} for s in self.snapshots],
            "perf_trend":        [{"period": s.period, "auc": s.auc_roc, "ks": s.ks_stat}
                                   for s in self.snapshots if s.auc_roc],
            "feature_stability": [{"feature": f, "csi": c, "alert": latest.feature_drift.get(f)}
                                   for f, c in sorted(latest.feature_csi.items(), key=lambda x: -x[1])[:15]],
        }

    def save(self, path):
        Path(path).mkdir(parents=True, exist_ok=True)
        joblib.dump(self, f"{path}/monitor.pkl")

    @classmethod
    def load(cls, path):
        return joblib.load(f"{path}/monitor.pkl")
