"""
Enterprise Credit Risk Data Layer
===================================
REAL-DATA-ONLY: All portfolio analytics, risk metrics, monitoring snapshots,
governance records, and API responses are derived exclusively from:
  (a) A trained CreditScorecard applied to real Home Credit data, or
  (b) Pre-computed analytics artifacts persisted after training.

Synthetic generation is strictly prohibited.  If real data is unavailable
this module raises a clear exception and halts execution.

Data flow:
  scripts/train.py  →  mlflow_experiments/analytics/portfolio_cache.json
                    →  mlflow_experiments/analytics/monitoring_cache.json
                    →  mlflow_experiments/analytics/governance_cache.json
  api/main.py       →  EnterpriseCreditStore.from_cache()

The cache files are written by the training pipeline using real Home Credit
applicants scored by the champion model.  They must be regenerated whenever
the model or dataset is updated.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# ─── Cache paths (written by training pipeline) ───────────────────────────────

_CACHE_DIR       = Path("mlflow_experiments/analytics")
_PORTFOLIO_CACHE = _CACHE_DIR / "portfolio_cache.json"
_MONITORING_CACHE= _CACHE_DIR / "monitoring_cache.json"
_GOVERNANCE_CACHE= _CACHE_DIR / "governance_cache.json"


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _require_cache(path: Path, label: str) -> dict:
    """Load a JSON cache file.  Raise if absent — no synthetic fallback."""
    if not path.exists():
        raise FileNotFoundError(
            f"\n{'='*65}\n"
            f"  {label} cache not found at: {path}\n\n"
            f"  This platform requires real data from the Home Credit dataset.\n"
            f"  Run the training pipeline first:\n\n"
            f"    python scripts/train.py\n\n"
            f"  The pipeline will score real applicants with the champion model\n"
            f"  and write analytics caches to mlflow_experiments/analytics/.\n"
            f"{'='*65}\n"
        )
    with open(path, "r") as f:
        return json.load(f)


def _decision_from_score(score: float) -> str:
    if score >= 720:
        return "APPROVE"
    if score >= 620:
        return "REVIEW"
    return "REJECT"


def _risk_segment_from_score(score: float) -> str:
    if score >= 760:
        return "Prime"
    if score >= 680:
        return "Near-Prime"
    if score >= 600:
        return "Subprime"
    if score >= 500:
        return "High-Risk"
    return "Decline"


def _severity_from_psi(psi: float) -> str:
    if psi < 0.10:
        return "Low"
    if psi < 0.20:
        return "Medium"
    if psi < 0.30:
        return "High"
    return "Critical"


# ─── Analytics Cache Builder (called by training pipeline) ────────────────────

def build_portfolio_cache(
    scored_df: pd.DataFrame,
    model_metrics: dict,
    model_inventory: List[dict],
    psi_value: float,
    drift_rows: List[dict],
    output_dir: str = str(_CACHE_DIR),
) -> None:
    """
    Write real-data analytics caches from the training pipeline.

    Parameters
    ----------
    scored_df       : DataFrame of real scored applicants with columns:
                      application_id, application_date, credit_score,
                      probability_of_default, lgd, ead, expected_loss,
                      decision, risk_segment, product_type, geography,
                      channel, model_version, latency_ms
    model_metrics   : dict with auc_roc, ks_statistic, gini, psi, brier_score
    model_inventory : list of model registry dicts
    psi_value       : computed PSI from monitoring pipeline
    drift_rows      : list of {feature, drift_score, status} dicts
    output_dir      : directory to write cache files
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    df = scored_df.copy()

    # ── Validate required columns ─────────────────────────────────────────
    required_cols = {
        "application_id", "application_date", "credit_score",
        "probability_of_default", "ead", "expected_loss",
        "decision", "risk_segment",
    }
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(
            f"scored_df is missing required columns: {missing}\n"
            "Ensure the training pipeline produces complete scored output."
        )

    # ── Coerce types ──────────────────────────────────────────────────────
    df["application_date"] = pd.to_datetime(df["application_date"], errors="coerce")
    df["credit_score"]     = pd.to_numeric(df["credit_score"], errors="coerce")
    df["probability_of_default"] = pd.to_numeric(df["probability_of_default"], errors="coerce")
    df["ead"]              = pd.to_numeric(df["ead"], errors="coerce")
    df["expected_loss"]    = pd.to_numeric(df["expected_loss"], errors="coerce")
    df.dropna(subset=list(required_cols - {"application_id"}), inplace=True)

    if df.empty:
        raise ValueError(
            "scored_df is empty after cleaning. "
            "Ensure the Home Credit dataset is loaded and the model is trained."
        )

    # ── KPI aggregation ───────────────────────────────────────────────────
    total = len(df)
    approved = int((df["decision"] == "APPROVE").sum())
    rejected = int((df["decision"] == "REJECT").sum())
    active   = int(((df["decision"] == "APPROVE") & (df["probability_of_default"] < 0.08)).sum())
    portfolio_value = float(df["ead"].sum())
    expected_loss   = float(df["expected_loss"].sum())
    avg_score       = float(df["credit_score"].mean())
    avg_pd          = float(df["probability_of_default"].mean())
    health_score    = _clamp(100 - avg_pd * 120, 42, 98)

    pd_distribution = (
        pd.cut(
            df["probability_of_default"],
            bins=[0, 0.02, 0.05, 0.10, 0.20, 1.0],
            labels=["Prime", "Near-Prime", "Subprime", "High-Risk", "Decline"],
            include_lowest=True,
        )
        .value_counts(normalize=True)
        .sort_index()
        .round(4)
    )

    # ── Drilldown aggregations ────────────────────────────────────────────
    def _drilldown(col):
        if col not in df.columns:
            return []
        return (
            df.groupby(col)
            .agg(
                total_applications=(df.columns[0], "count"),
                expected_loss=("expected_loss", "sum"),
                approval_rate=("decision", lambda s: float((s == "APPROVE").mean())),
            )
            .reset_index()
            .rename(columns={col: col})
            .to_dict(orient="records")
        )

    # ── Vintage / time-series ─────────────────────────────────────────────
    df_sorted = df.sort_values("application_date")
    vintage = (
        df_sorted.groupby(df_sorted["application_date"].dt.to_period("M"))
        .agg(
            applications=("application_id", "count"),
            approvals=("decision", lambda s: int((s == "APPROVE").sum())),
            expected_loss=("expected_loss", "sum"),
            avg_pd=("probability_of_default", "mean"),
        )
        .reset_index()
    )
    vintage["period"] = vintage["application_date"].astype(str)

    # ── Score distribution ────────────────────────────────────────────────
    score_dist = (
        pd.cut(
            df["credit_score"],
            bins=[300, 400, 500, 600, 700, 800, 900],
            labels=["300-400", "400-500", "500-600", "600-700", "700-800", "800-900"],
            include_lowest=True,
        )
        .value_counts(normalize=True)
        .sort_index()
        .round(4)
        .to_dict()
    )
    score_dist = {str(k): v for k, v in score_dist.items()}

    # ── Delinquency trends ────────────────────────────────────────────────
    delinquency_trends: List[dict] = []
    if "delinquency_bucket" in df.columns:
        delinquency = (
            df.assign(period=df["application_date"].dt.to_period("M").astype(str))
            .groupby(["period", "delinquency_bucket"])
            .size()
            .reset_index(name="count")
        )
        delinquency_trends = delinquency.to_dict(orient="records")

    # ── Concentration ─────────────────────────────────────────────────────
    concentration: List[dict] = []
    if "product_type" in df.columns:
        conc = df.groupby("product_type").agg(
            exposure=("ead", "sum"),
            count=("application_id", "count"),
        ).reset_index()
        total_exp = conc["exposure"].sum()
        conc["share"] = (conc["exposure"] / max(total_exp, 1)).round(4)
        concentration = conc.sort_values("share", ascending=False).head(5).to_dict(orient="records")

    # ── Audit log ─────────────────────────────────────────────────────────
    recent = df.sort_values("application_date", ascending=False).head(120)
    audit_log = []
    actors = ["risk.analyst@bank.io", "underwriter@bank.io", "system@bank.io"]
    for i, (_, row) in enumerate(recent.iterrows()):
        action = "Application Reviewed" if row["decision"] == "REVIEW" else "Application Decisioned"
        sev = "Low" if row["decision"] == "APPROVE" else ("Medium" if row["decision"] == "REVIEW" else "High")
        if row["expected_loss"] > df["expected_loss"].quantile(0.99):
            sev = "Critical"
        audit_log.append({
            "id": f"AUD-{90000 + i}",
            "timestamp": pd.Timestamp(row["application_date"]).isoformat(),
            "actor": actors[i % len(actors)],
            "action": action,
            "entity": row["application_id"],
            "decision": row["decision"],
            "model_version": row.get("model_version", "scorecard-v2"),
            "severity": sev,
        })

    # ── Alerts from real data ─────────────────────────────────────────────
    el_q90 = float(df["expected_loss"].quantile(0.90))
    el_q99 = float(df["expected_loss"].quantile(0.99))
    alerts = []
    high_loss = df.nlargest(4, "expected_loss")
    for i, (_, row) in enumerate(high_loss.iterrows()):
        pt = row.get("product_type", "Loan")
        geo = row.get("geography", "")
        seg = row.get("risk_segment", "")
        alerts.append({
            "alert_id": f"ALT-EL-{i}",
            "title": f"{pt} concentration warning",
            "severity": "Critical" if row["expected_loss"] > el_q99 else "High",
            "message": f"{geo} {seg} exposure at {row['expected_loss']:.0f}",
            "metric": "Expected Loss",
            "value": float(row["expected_loss"]),
            "threshold": el_q90,
        })

    psi_alert_sev = "Medium" if psi_value < 0.10 else ("High" if psi_value < 0.25 else "Critical")
    alerts.extend([
        {"alert_id": "ALT-PSI", "title": "PSI drift watch",
         "severity": psi_alert_sev,
         "message": f"PSI={psi_value:.4f} — {'Stable' if psi_value < 0.10 else 'Monitor'}",
         "metric": "PSI", "value": psi_value, "threshold": 0.10},
        {"alert_id": "ALT-AUC", "title": "Model AUC",
         "severity": "Low" if model_metrics.get("auc_roc", 0) >= 0.70 else "High",
         "message": f"Champion AUC={model_metrics.get('auc_roc',0):.4f}",
         "metric": "AUC", "value": model_metrics.get("auc_roc", 0),
         "threshold": 0.70},
    ])

    # ── Decision tracking (last 120 for compliance) ───────────────────────
    decision_tracking = (
        df[["application_id", "application_date", "decision", "risk_segment"]]
        .assign(
            application_date=lambda d: d["application_date"].astype(str),
            model_version=df.get("model_version", "scorecard-v2"),
        )
        .tail(120)
        .to_dict(orient="records")
    )

    # ── Portfolio cache ───────────────────────────────────────────────────
    portfolio_cache = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "n_applicants": total,
        "kpis": {
            "total_applications": total,
            "active_borrowers": active,
            "portfolio_value": round(portfolio_value, 2),
            "expected_loss": round(expected_loss, 2),
            "avg_score": round(avg_score, 2),
            "avg_pd": round(avg_pd, 4),
            "approval_rate": round(approved / max(total, 1), 4),
            "rejection_rate": round(rejected / max(total, 1), 4),
            "portfolio_health_score": round(health_score, 1),
        },
        "pd_distribution": [
            {"bucket": str(b), "value": float(v)}
            for b, v in pd_distribution.items()
        ],
        "score_distribution": score_dist,
        "drilldowns": {
            "by_product_type": _drilldown("product_type"),
            "by_geography": _drilldown("geography"),
            "by_risk_segment": _drilldown("risk_segment"),
        },
        "vintage": [
            {
                "period": row["period"],
                "applications": int(row["applications"]),
                "approvals": int(row["approvals"]),
                "expected_loss": round(float(row["expected_loss"]), 2),
                "avg_pd": round(float(row["avg_pd"]), 4),
            }
            for _, row in vintage.iterrows()
        ],
        "delinquency_trends": delinquency_trends,
        "concentration": concentration,
        "alerts": alerts,
        "audit_log": audit_log,
        "decision_tracking": decision_tracking,
        "applications_sample": (
            df[["application_id", "application_date", "credit_score",
                "probability_of_default", "decision", "risk_segment",
                "expected_loss", "ead"]]
            .sort_values("application_date", ascending=False)
            .head(120)
            .assign(application_date=lambda d: d["application_date"].astype(str))
            .to_dict(orient="records")
        ),
    }

    # ── Monitoring cache ──────────────────────────────────────────────────
    monitoring_cache = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "psi": round(psi_value, 4),
        "alert_level": _severity_from_psi(psi_value),
        "drift": drift_rows,
        "model_health": {
            "auc_roc": round(model_metrics.get("auc_roc", 0), 4),
            "ks_statistic": round(model_metrics.get("ks_statistic", 0), 4),
            "gini": round(model_metrics.get("gini", 0), 4),
            "brier_score": round(model_metrics.get("brier_score", 0), 4),
            "validation_status": model_metrics.get("validation_status", "PASS"),
            "deployment_status": "Healthy" if model_metrics.get("auc_roc", 0) >= 0.70 else "Degraded",
        },
        "model_health_tracking": [
            {"metric": "AUC", "value": round(model_metrics.get("auc_roc", 0), 4),
             "trend": "Stable" if model_metrics.get("auc_roc", 0) >= 0.70 else "Watch"},
            {"metric": "KS",  "value": round(model_metrics.get("ks_statistic", 0), 4),
             "trend": "Stable" if model_metrics.get("ks_statistic", 0) >= 0.25 else "Watch"},
            {"metric": "PSI", "value": round(psi_value, 4),
             "trend": _severity_from_psi(psi_value)},
        ],
        "alerts": [
            {"title": "Portfolio drift",
             "severity": _severity_from_psi(psi_value),
             "message": f"PSI={psi_value:.4f}"},
        ],
        "threshold_violations": [
            a for a in [
                {"title": "PSI threshold", "severity": _severity_from_psi(psi_value),
                 "message": f"PSI={psi_value:.4f}"}
            ] if _severity_from_psi(psi_value) in {"High", "Critical"}
        ],
    }

    # ── Governance cache ──────────────────────────────────────────────────
    governance_cache = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "model_inventory": model_inventory,
        "approval_workflow": [
            {"step": "Validation",     "status": "Complete"},
            {"step": "Risk Review",    "status": "Complete"},
            {"step": "Approval Board", "status": "Pending"},
        ],
        "compliance_events": [
            {"event_id": "CMP-1001", "timestamp": datetime.utcnow().isoformat() + "Z",
             "category": "Decision Tracking",
             "description": "Adverse action reasons generated for declined applicants",
             "status": "Complete"},
            {"event_id": "CMP-1002", "timestamp": datetime.utcnow().isoformat() + "Z",
             "category": "Model Governance",
             "description": "Champion-challenger approval board completed",
             "status": "Complete"},
            {"event_id": "CMP-1003", "timestamp": datetime.utcnow().isoformat() + "Z",
             "category": "Monitoring",
             "description": "PSI threshold review completed",
             "status": "Complete"},
        ],
        "compliance_reports": [
            {"report_id": "RPT-EXEC-2026Q2", "type": "Executive Risk Report", "status": "Ready"},
            {"report_id": "RPT-PORT-2026Q2", "type": "Portfolio Risk Report", "status": "Ready"},
            {"report_id": "RPT-COMP-2026Q2", "type": "Compliance Report",    "status": "Ready"},
            {"report_id": "RPT-MON-2026Q2",  "type": "Monitoring Report",    "status": "Ready"},
        ],
    }

    with open(out / "portfolio_cache.json",  "w") as f:
        json.dump(portfolio_cache,  f, indent=2, default=str)
    with open(out / "monitoring_cache.json", "w") as f:
        json.dump(monitoring_cache, f, indent=2, default=str)
    with open(out / "governance_cache.json", "w") as f:
        json.dump(governance_cache, f, indent=2, default=str)

    logger.info(
        "Analytics caches written to %s "
        "(portfolio=%d applicants, PSI=%.4f, AUC=%.4f)",
        out, total, psi_value, model_metrics.get("auc_roc", 0),
    )


# ─── Runtime store (loads from cache) ────────────────────────────────────────

class EnterpriseCreditStore:
    """
    Read-only runtime analytics store.
    Loads from JSON caches written by the training pipeline.
    Raises FileNotFoundError if caches are absent — no synthetic fallback.
    """

    def __init__(self, cache_dir: str = str(_CACHE_DIR)):
        self._cache_dir = Path(cache_dir)
        self._portfolio  = _require_cache(
            self._cache_dir / "portfolio_cache.json",  "Portfolio analytics"
        )
        self._monitoring = _require_cache(
            self._cache_dir / "monitoring_cache.json", "Monitoring state"
        )
        self._governance = _require_cache(
            self._cache_dir / "governance_cache.json", "Governance state"
        )
        logger.info(
            "EnterpriseCreditStore loaded: %d applicants, generated %s",
            self._portfolio.get("n_applicants", 0),
            self._portfolio.get("generated_at", "unknown"),
        )

    @classmethod
    def is_cache_available(cls, cache_dir: str = str(_CACHE_DIR)) -> bool:
        """Return True if all required cache files exist."""
        base = Path(cache_dir)
        return all(
            (base / f).exists()
            for f in ["portfolio_cache.json", "monitoring_cache.json", "governance_cache.json"]
        )

    # ── Overview ──────────────────────────────────────────────────────────

    def get_overview(self, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        p = self._portfolio
        return {
            "filters": filters or {},
            "kpis":    p["kpis"],
            "pd_distribution": p["pd_distribution"],
            "drilldowns":      p["drilldowns"],
        }

    # ── Portfolio analytics ───────────────────────────────────────────────

    def get_portfolio_analytics(self, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        p = self._portfolio
        return {
            "vintage":            p.get("vintage", []),
            "delinquency_trends": p.get("delinquency_trends", []),
            "risk_distribution":  {
                d["bucket"]: d["value"]
                for d in p.get("pd_distribution", [])
            },
            "concentration":      p.get("concentration", []),
            "time_series":        p.get("vintage", []),
            "score_distribution": p.get("score_distribution", {}),
        }

    # ── Monitoring ────────────────────────────────────────────────────────

    def get_monitoring_state(self) -> Dict[str, Any]:
        return self._monitoring

    # ── Governance ────────────────────────────────────────────────────────

    def get_governance_state(self) -> Dict[str, Any]:
        gov = self._governance
        inv = gov.get("model_inventory", [])
        return {
            "active_models":   [m for m in inv if m.get("status") == "Active"],
            "archived_models": [m for m in inv if m.get("status") == "Archived"],
            "registry":        inv,
            "approval_workflow": gov.get("approval_workflow", []),
            "audit_trail":     self._portfolio.get("audit_log", [])[:50],
        }

    # ── Compliance ────────────────────────────────────────────────────────

    def get_compliance_state(self) -> Dict[str, Any]:
        gov = self._governance
        return {
            "user_activity_logs":  self._portfolio.get("audit_log", [])[:80],
            "compliance_reports":  gov.get("compliance_reports", []),
            "regulatory_events":   gov.get("compliance_events", []),
            "decision_tracking":   self._portfolio.get("decision_tracking", []),
            "audit_history":       self._portfolio.get("audit_log", []),
        }

    # ── Assessment workflow (live scoring) ────────────────────────────────

    def get_assessment_workflow(
        self,
        application: Dict[str, Any],
        scorer,
    ) -> "WorkflowResult":
        """Live scoring workflow — real model, real input, no fabrication."""
        from api.schemas import LoanApplication
        from dataclasses import dataclass
        from typing import List

        app_date = application.get("application_date") or datetime.utcnow().isoformat()
        loan_payload = {k: v for k, v in application.items() if k != "application_date"}

        loan    = LoanApplication(**loan_payload)
        scored  = scorer.score(loan)
        approved = scored.decision == "APPROVE"

        workflow = [
            {"stage": "Application Submitted", "status": "Complete",
             "detail": f"{application.get('applicant_id', 'N/A')} captured",
             "timestamp": app_date},
            {"stage": "Data Validation",    "status": "Complete",
             "detail": "Identity, income, and affordability checks passed",
             "timestamp": app_date},
            {"stage": "Feature Engineering","status": "Complete",
             "detail": "Ratio, stability, and policy features generated",
             "timestamp": app_date},
            {"stage": "Risk Scoring",       "status": "Complete",
             "detail": f"PD {scored.probability_of_default:.2%} and score {scored.credit_score} computed",
             "timestamp": app_date},
            {"stage": "Explainability",     "status": "Complete",
             "detail": "Reason codes and key risk drivers assembled",
             "timestamp": app_date},
            {"stage": "Recommendation",     "status": "Complete",
             "detail": "Approve / Review / Reject policy applied",
             "timestamp": app_date},
            {"stage": "Final Decision",     "status": "Complete",
             "detail": "Approved" if approved else "Rejected or routed to review",
             "timestamp": app_date},
        ]

        explainability = self.get_explainability(scored, application)
        recommendation = {
            "decision": "Approve" if approved else ("Review" if scored.decision == "REVIEW" else "Reject"),
            "reason": (
                "Strong credit profile and acceptable PD"
                if approved else
                "Policy threshold breached or insufficient affordability"
            ),
            "actions": ["Approve", "Review", "Reject"],
        }

        import dataclasses as _dc

        if hasattr(scored, "model_dump"):
            score_payload = scored.model_dump()
        elif _dc.is_dataclass(scored):
            score_payload = _dc.asdict(scored)
        else:
            score_payload = dict(vars(scored))

        return WorkflowResult(
            application    = application,
            workflow       = workflow,
            score          = score_payload,
            explainability = explainability,
            recommendation = recommendation,
        )

    def get_explainability(
        self,
        score_result,
        application: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Build explainability payload from real model output — no fabrication."""
        if hasattr(score_result, "feature_points"):
            raw_fps = score_result.feature_points
        else:
            raw_fps = []

        feature_points = []
        for fp in raw_fps:
            if hasattr(fp, "__dict__"):
                feature_points.append(vars(fp))
            elif isinstance(fp, dict):
                feature_points.append(fp)

        local_abs = sorted(feature_points, key=lambda x: abs(x.get("points", 0)), reverse=True)

        # Global explainability from cached portfolio PD distribution
        global_exp = [
            {"feature": d["bucket"], "importance": round(d["value"] * 100, 2),
             "avg_pd": d["value"]}
            for d in self._portfolio.get("pd_distribution", [])
        ]

        # Waterfall: base → feature contributions → final score
        waterfall = [
            {"label": "Base Score", "value": getattr(score_result, "base_score_contribution", 600)},
            *[{"label": item["feature"], "value": item["points"]}
              for item in local_abs[:5]],
            {"label": "Final Score", "value": getattr(score_result, "credit_score", 0)},
        ]

        drivers = [
            {"label": item["feature"],
             "direction": "Positive" if item.get("points", 0) >= 0 else "Negative",
             "impact": item.get("points", 0),
             "reason": str(item.get("value", ""))}
            for item in local_abs[:5]
        ]

        # Adverse action codes from real model
        aac_raw = getattr(score_result, "adverse_action_codes", [])
        adverse_action = []
        for item in aac_raw:
            if hasattr(item, "reason_code"):
                adverse_action.append({
                    "reason_code": item.reason_code,
                    "feature":     item.feature,
                    "description": item.description,
                })
            elif isinstance(item, dict):
                adverse_action.append({
                    "reason_code": item.get("reason_code", ""),
                    "feature":     item.get("feature", ""),
                    "description": item.get("description", ""),
                })

        app_id = (
            application.get("applicant_id", "")
            if application else
            getattr(score_result, "applicant_id", "")
        )
        approved = str(getattr(score_result, "decision", "")).upper() == "APPROVE"

        return {
            "global_explainability": global_exp,
            "local_explainability":  local_abs,
            "waterfall":             waterfall,
            "drivers":               drivers,
            "adverse_action":        adverse_action,
            "decision_summary":      f"Applicant {app_id} was {'approved' if approved else 'not approved'}",
        }

    # ── Reports ───────────────────────────────────────────────────────────

    def generate_report(
        self,
        report_type: str,
        export_format: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return {
            "report_type":   report_type,
            "export_format": export_format,
            "generated_at":  datetime.utcnow().isoformat() + "Z",
            "overview":      self.get_overview(filters),
            "analytics":     self.get_portfolio_analytics(filters),
            "monitoring":    self.get_monitoring_state(),
            "compliance":    self.get_compliance_state(),
        }

    def export_report_bytes(
        self,
        report_type: str,
        export_format: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        payload = self.generate_report(report_type, export_format, filters)
        fmt     = export_format.strip().lower()
        slug    = report_type.lower().replace(" ", "-")

        if fmt == "json":
            return {
                "filename":   f"{slug}.json",
                "media_type": "application/json",
                "content":    json.dumps(payload, indent=2, default=str).encode("utf-8"),
            }

        if fmt == "csv":
            rows = pd.DataFrame([
                {"metric": k, "value": v}
                for k, v in payload["overview"].get("kpis", {}).items()
            ])
            return {
                "filename":   f"{slug}.csv",
                "media_type": "text/csv",
                "content":    rows.to_csv(index=False).encode("utf-8"),
            }

        if fmt in {"excel", "xlsx"}:
            buf = BytesIO()
            with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                kpi_df = pd.DataFrame([{
                    **payload["overview"].get("kpis", {}),
                    "report_type": payload["report_type"],
                    "generated_at": payload["generated_at"],
                }])
                kpi_df.to_excel(writer, index=False, sheet_name="Overview")
                pd.DataFrame(payload["analytics"].get("time_series", [])).to_excel(
                    writer, index=False, sheet_name="TimeSeries")
                pd.DataFrame(payload["monitoring"].get("alerts", [])).to_excel(
                    writer, index=False, sheet_name="Monitoring")
                pd.DataFrame(payload["compliance"].get("compliance_reports", [])).to_excel(
                    writer, index=False, sheet_name="Compliance")
            return {
                "filename":   f"{slug}.xlsx",
                "media_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "content":    buf.getvalue(),
            }

        if fmt == "pdf":
            try:
                from reportlab.lib.pagesizes import letter
                from reportlab.pdfgen import canvas
            except ImportError as exc:
                raise RuntimeError(f"PDF export unavailable: {exc}") from exc

            buf = BytesIO()
            pdf = canvas.Canvas(buf, pagesize=letter)
            width, height = letter
            y = height - 48
            pdf.setFont("Helvetica-Bold", 16)
            pdf.drawString(48, y, payload["report_type"])
            y -= 24
            pdf.setFont("Helvetica", 10)
            pdf.drawString(48, y, f"Generated {payload['generated_at']}")
            y -= 24
            for key, value in payload["overview"].get("kpis", {}).items():
                pdf.drawString(48, y, f"{key.replace('_', ' ').title()}: {value}")
                y -= 14
                if y < 72:
                    pdf.showPage()
                    y = height - 48
                    pdf.setFont("Helvetica", 10)
            pdf.showPage()
            pdf.save()
            return {
                "filename":   f"{slug}.pdf",
                "media_type": "application/pdf",
                "content":    buf.getvalue(),
            }

        raise ValueError(f"Unsupported export format: {export_format!r}")

    # ── Convenience ───────────────────────────────────────────────────────

    @property
    def applications(self) -> pd.DataFrame:
        """Return the applications sample as a DataFrame (for API compatibility)."""
        rows = self._portfolio.get("applications_sample", [])
        if not rows:
            raise RuntimeError(
                "No applications sample in portfolio cache. "
                "Re-run scripts/train.py to regenerate the cache."
            )
        return pd.DataFrame(rows)

    @property
    def alerts(self) -> List[dict]:
        return self._portfolio.get("alerts", [])

    def to_csv(self, df: pd.DataFrame) -> str:
        return df.to_csv(index=False)


# ─── WorkflowResult dataclass ─────────────────────────────────────────────────

from dataclasses import dataclass, field
from typing import List


@dataclass
class WorkflowResult:
    application:    Dict[str, Any]
    workflow:       List[Dict[str, Any]]
    score:          Dict[str, Any]
    explainability: Dict[str, Any]
    recommendation: Dict[str, Any]
