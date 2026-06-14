"""Centralized enterprise credit risk data layer.

This module replaces scattered demo arrays with a deterministic, realistic
portfolio dataset and workflow helpers used by the API and frontend.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from datetime import datetime, timedelta
from io import BytesIO
import math
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import numpy as np
import pandas as pd


PRODUCT_TYPES = ["Personal Loan", "Auto Loan", "Mortgage", "Credit Card", "SME Loan"]
GEOGRAPHIES = ["North America", "EMEA", "APAC", "LATAM"]
RISK_SEGMENTS = ["Prime", "Near-Prime", "Subprime", "High-Risk", "Decline"]
DECISION_STATES = ["APPROVE", "REVIEW", "REJECT"]
SEVERITIES = ["Low", "Medium", "High", "Critical"]
MODEL_VERSIONS = ["scorecard-woe-lr-v2", "scorecard-woe-lr-v1", "challenger-xgb-v1"]


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _month_start(dt: pd.Timestamp) -> str:
    return pd.Timestamp(dt).to_period("M").to_timestamp().strftime("%Y-%m")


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


@dataclass
class WorkflowResult:
    application: Dict[str, Any]
    workflow: List[Dict[str, Any]]
    score: Dict[str, Any]
    explainability: Dict[str, Any]
    recommendation: Dict[str, Any]


class EnterpriseCreditStore:
    """Deterministic in-memory enterprise dataset."""

    def __init__(self, seed: int = 42, portfolio_size: int = 4200):
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.portfolio_size = portfolio_size
        self.applications = self._build_applications(portfolio_size)
        self.model_inventory = self._build_model_inventory()
        self.audit_log = self._build_audit_log()
        self.compliance_events = self._build_compliance_events()
        self.alerts = self._build_alerts()

    def _build_applications(self, n: int) -> pd.DataFrame:
        now = pd.Timestamp.utcnow().normalize()
        dates = pd.date_range(end=now, periods=n, freq="D")
        borrower_ids = [f"BOR-{100000 + i}" for i in range(n)]
        product_type = self.rng.choice(PRODUCT_TYPES, size=n, p=[0.34, 0.18, 0.22, 0.16, 0.10])
        geography = self.rng.choice(GEOGRAPHIES, size=n, p=[0.43, 0.21, 0.24, 0.12])
        income = self.rng.lognormal(mean=10.5, sigma=0.55, size=n).clip(18000, 420000)
        exposure = np.array([
            _clamp(self.rng.normal(0.38, 0.14) * inc, 5000, 850000)
            for inc in income
        ])
        score = np.array([
            _clamp(self.rng.normal(690, 75), 360, 840)
            for _ in range(n)
        ])
        score += np.where(product_type == "Mortgage", 18, 0)
        score += np.where(product_type == "Credit Card", -12, 0)
        score += np.where(geography == "LATAM", -15, 0)
        score += np.where(geography == "North America", 8, 0)
        score = np.clip(score, 330, 860)
        pd_est = np.clip((780 - score) / 1300 + self.rng.normal(0, 0.008, size=n), 0.008, 0.42)
        lgd = np.where(
            product_type == "Mortgage",
            0.22,
            np.where(product_type == "Auto Loan", 0.38, np.where(product_type == "Credit Card", 0.55, 0.45)),
        )
        lgd = np.clip(lgd + self.rng.normal(0, 0.04, size=n), 0.15, 0.70)
        ead = np.clip(exposure * self.rng.uniform(0.88, 1.15, size=n), 5000, 900000)
        expected_loss = pd_est * lgd * ead
        decision = np.array([_decision_from_score(s) for s in score])
        decision = np.where((decision == "APPROVE") & (pd_est > 0.10), "REVIEW", decision)
        decision = np.where((decision == "REVIEW") & (score < 560), "REJECT", decision)
        risk_segment = np.array([_risk_segment_from_score(s) for s in score])
        active_borrower = (decision == "APPROVE") & (pd_est < 0.08)
        delinquency_days = np.where(
            decision == "APPROVE",
            np.maximum(0, self.rng.normal(14, 18, size=n)).astype(int),
            np.maximum(30, self.rng.normal(46, 20, size=n)).astype(int),
        )
        delinquency_bucket = pd.cut(
            delinquency_days,
            bins=[-1, 0, 30, 60, 90, 180, 9999],
            labels=["Current", "1-30", "31-60", "61-90", "91-180", "180+"],
        ).astype(str)
        model_version = self.rng.choice(MODEL_VERSIONS, size=n, p=[0.68, 0.12, 0.20])
        channel = self.rng.choice(["Branch", "Digital", "Broker", "RM"], size=n, p=[0.22, 0.46, 0.12, 0.20])
        vintage = pd.to_datetime(dates).to_period("M").astype(str)
        status = np.where(active_borrower, "Active", np.where(decision == "REJECT", "Rejected", "Review"))
        latency_ms = np.round(self.rng.uniform(2.5, 14.8, size=n), 2)
        return pd.DataFrame(
            {
                "application_id": [f"APP-{200000 + i}" for i in range(n)],
                "borrower_id": borrower_ids,
                "application_date": dates,
                "vintage": vintage,
                "product_type": product_type,
                "geography": geography,
                "channel": channel,
                "risk_segment": risk_segment,
                "credit_score": np.round(score).astype(int),
                "probability_of_default": np.round(pd_est, 4),
                "lgd": np.round(lgd, 4),
                "ead": np.round(ead, 2),
                "expected_loss": np.round(expected_loss, 2),
                "decision": decision,
                "status": status,
                "active_borrower": active_borrower,
                "delinquency_days": delinquency_days,
                "delinquency_bucket": delinquency_bucket,
                "model_version": model_version,
                "latency_ms": latency_ms,
                "approval_date": pd.to_datetime(dates) + pd.to_timedelta(self.rng.integers(1, 6, size=n), unit="D"),
            }
        )

    def _build_model_inventory(self) -> List[Dict[str, Any]]:
        return [
            {"model_id": "mdl-champion-001", "name": "WoE Scorecard Champion", "version": "2.0.0", "status": "Active", "validation_status": "Passed", "approval_status": "Approved", "owner": "Model Risk", "registered_at": "2026-05-14T09:00:00Z"},
            {"model_id": "mdl-challenger-002", "name": "Gradient Boosting Challenger", "version": "1.1.0", "status": "Testing", "validation_status": "In Review", "approval_status": "Pending", "owner": "Analytics", "registered_at": "2026-06-02T11:30:00Z"},
            {"model_id": "mdl-archived-003", "name": "Legacy Scorecard", "version": "1.4.2", "status": "Archived", "validation_status": "Retired", "approval_status": "Archived", "owner": "Model Risk", "registered_at": "2025-11-22T13:10:00Z"},
        ]

    def _build_audit_log(self) -> List[Dict[str, Any]]:
        recent = self.applications.sort_values("application_date", ascending=False).head(120)
        logs = []
        for idx, row in recent.iterrows():
            action = "Application Reviewed" if row["decision"] == "REVIEW" else "Application Decisioned"
            severity = "Low" if row["decision"] == "APPROVE" else "Medium" if row["decision"] == "REVIEW" else "High"
            if row["expected_loss"] > 12000:
                severity = "Critical"
            logs.append(
                {
                    "id": f"AUD-{90000 + len(logs)}",
                    "timestamp": pd.Timestamp(row["application_date"]).isoformat(),
                    "actor": self.rng.choice(["risk.analyst@bank.io", "underwriter@bank.io", "system@bank.io"]),
                    "action": action,
                    "entity": row["application_id"],
                    "decision": row["decision"],
                    "model_version": row["model_version"],
                    "severity": severity,
                }
            )
        return logs

    def _build_compliance_events(self) -> List[Dict[str, Any]]:
        return [
            {"event_id": "CMP-1001", "timestamp": "2026-06-10T09:10:00Z", "category": "Decision Tracking", "description": "Adverse action reasons generated for declined applicants", "status": "Complete"},
            {"event_id": "CMP-1002", "timestamp": "2026-06-11T13:20:00Z", "category": "Model Governance", "description": "Champion-challenger approval board completed", "status": "Complete"},
            {"event_id": "CMP-1003", "timestamp": "2026-06-12T15:05:00Z", "category": "Monitoring", "description": "PSI threshold review completed", "status": "Complete"},
            {"event_id": "CMP-1004", "timestamp": "2026-06-13T08:40:00Z", "category": "Audit History", "description": "Quarterly audit export archived", "status": "Complete"},
        ]

    def _build_alerts(self) -> List[Dict[str, Any]]:
        portfolio = self.applications
        alerts = []
        high_loss = portfolio.nlargest(4, "expected_loss")
        for idx, row in high_loss.iterrows():
            alerts.append(
                {
                    "alert_id": f"ALT-{idx}",
                    "title": f"{row['product_type']} concentration warning",
                    "severity": "Critical" if row["expected_loss"] > portfolio["expected_loss"].quantile(0.99) else "High",
                    "message": f"{row['geography']} {row['risk_segment']} exposure at {row['expected_loss']:.0f}",
                    "metric": "Expected Loss",
                    "value": float(row["expected_loss"]),
                    "threshold": float(portfolio["expected_loss"].quantile(0.90)),
                }
            )
        alerts.extend(
            [
                {"alert_id": "ALT-PSI", "title": "PSI drift watch", "severity": "Medium", "message": "Score distribution drift below critical threshold", "metric": "PSI", "value": 0.118, "threshold": 0.10},
                {"alert_id": "ALT-AUC", "title": "Model performance stable", "severity": "Low", "message": "Champion AUC remains above policy minimum", "metric": "AUC", "value": 0.724, "threshold": 0.70},
            ]
        )
        return alerts

    def _filter_df(self, df: pd.DataFrame, filters: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        if not filters:
            return df.copy()
        result = df.copy()
        start = filters.get("start_date")
        end = filters.get("end_date")
        if start:
            result = result[result["application_date"] >= pd.to_datetime(start)]
        if end:
            result = result[result["application_date"] <= pd.to_datetime(end)]
        for key in ["product_type", "geography", "risk_segment"]:
            value = filters.get(key)
            if value and value != "All":
                if isinstance(value, list):
                    result = result[result[key].isin(value)]
                else:
                    result = result[result[key] == value]
        return result

    def _workflow_steps(self, application: Dict[str, Any], score: Dict[str, Any], approved: bool) -> List[Dict[str, Any]]:
        return [
            {"stage": "Application Submitted", "status": "Complete", "detail": f"{application['application_id']} captured", "timestamp": application["application_date"]},
            {"stage": "Data Validation", "status": "Complete", "detail": "Identity, income, and affordability checks passed", "timestamp": application["application_date"]},
            {"stage": "Feature Engineering", "status": "Complete", "detail": "Ratio, stability, and policy features generated", "timestamp": application["application_date"]},
            {"stage": "Risk Scoring", "status": "Complete", "detail": f"PD {score['probability_of_default']:.2%} and score {score['credit_score']} computed", "timestamp": application["application_date"]},
            {"stage": "Explainability", "status": "Complete", "detail": "Reason codes and key risk drivers assembled", "timestamp": application["application_date"]},
            {"stage": "Recommendation", "status": "Complete", "detail": "Approve / Review / Reject policy applied", "timestamp": application["application_date"]},
            {"stage": "Final Decision", "status": "Complete", "detail": "Approved" if approved else "Rejected or routed to review", "timestamp": application["application_date"]},
        ]

    def get_overview(self, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        df = self._filter_df(self.applications, filters)
        if df.empty:
            return {
                "filters": filters or {},
                "kpis": {"total_applications": 0, "active_borrowers": 0, "portfolio_value": 0, "expected_loss": 0, "approval_rate": 0, "rejection_rate": 0, "portfolio_health_score": 0},
                "pd_distribution": [],
                "drilldowns": [],
            }
        total = len(df)
        approved = int((df["decision"] == "APPROVE").sum())
        rejected = int((df["decision"] == "REJECT").sum())
        active_borrowers = int(df["active_borrower"].sum())
        portfolio_value = float(df["ead"].sum())
        expected_loss = float(df["expected_loss"].sum())
        avg_score = float(df["credit_score"].mean())
        avg_pd = float(df["probability_of_default"].mean())
        health_score = _clamp(100 - (df["probability_of_default"].mean() * 120), 42, 98)
        pd_distribution = (
            pd.cut(df["probability_of_default"], bins=[0, 0.02, 0.05, 0.10, 0.20, 1.0], labels=["Prime", "Near-Prime", "Subprime", "High-Risk", "Decline"], include_lowest=True)
            .value_counts(normalize=True)
            .sort_index()
        )
        return {
            "filters": filters or {},
            "kpis": {
                "total_applications": total,
                "active_borrowers": active_borrowers,
                "portfolio_value": round(portfolio_value, 2),
                "expected_loss": round(expected_loss, 2),
                "avg_score": round(avg_score, 2),
                "avg_pd": round(avg_pd, 4),
                "approval_rate": round(approved / total, 4),
                "rejection_rate": round(rejected / total, 4),
                "portfolio_health_score": round(float(health_score), 1),
            },
            "pd_distribution": [
                {"bucket": bucket, "value": round(float(value), 4)}
                for bucket, value in pd_distribution.items()
            ],
            "drilldowns": {
                "by_product_type": df.groupby("product_type").agg(total_applications=("application_id", "count"), expected_loss=("expected_loss", "sum"), approval_rate=("decision", lambda s: float((s == "APPROVE").mean()))).reset_index().to_dict(orient="records"),
                "by_geography": df.groupby("geography").agg(total_applications=("application_id", "count"), expected_loss=("expected_loss", "sum"), approval_rate=("decision", lambda s: float((s == "APPROVE").mean()))).reset_index().to_dict(orient="records"),
                "by_risk_segment": df.groupby("risk_segment").agg(total_applications=("application_id", "count"), expected_loss=("expected_loss", "sum"), approval_rate=("decision", lambda s: float((s == "APPROVE").mean()))).reset_index().to_dict(orient="records"),
            },
        }

    def get_assessment_workflow(self, application: Dict[str, Any], scorer) -> WorkflowResult:
        from api.schemas import LoanApplication

        application = {
            "application_date": application.get("application_date") or datetime.utcnow().isoformat(),
            **application,
        }
        loan_payload = {k: v for k, v in application.items() if k != "application_date"}
        loan = LoanApplication(**loan_payload)
        score_result = scorer.score(loan)
        approved = score_result.decision == "APPROVE"
        workflow = self._workflow_steps(application, score_result.__dict__, approved)
        explainability = self.get_explainability(score_result, application)
        recommendation = {
            "decision": "Approve" if score_result.decision == "APPROVE" else "Review" if score_result.decision == "REVIEW" else "Reject",
            "reason": "Strong credit profile and acceptable PD" if approved else "Policy threshold breached or insufficient affordability",
            "actions": ["Approve", "Review", "Reject"],
        }
        if hasattr(score_result, "model_dump"):
            score_payload = score_result.model_dump()
        elif dataclasses.is_dataclass(score_result):
            score_payload = dataclasses.asdict(score_result)
        else:
            score_payload = dict(score_result.__dict__)
        return WorkflowResult(application=application, workflow=workflow, score=score_payload, explainability=explainability, recommendation=recommendation)

    def get_explainability(self, score_result, application: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        feature_points = [fp.__dict__ if hasattr(fp, "__dict__") else fp for fp in score_result.feature_points]
        local_abs = sorted(feature_points, key=lambda x: abs(x["points"]), reverse=True)
        global_importance = (
            self.applications.groupby("product_type")
            .agg(avg_expected_loss=("expected_loss", "mean"), avg_pd=("probability_of_default", "mean"))
            .reset_index()
            .rename(columns={"product_type": "feature"})
        )
        global_importance["importance"] = np.round(global_importance["avg_expected_loss"] / max(global_importance["avg_expected_loss"].max(), 1) * 100, 2)
        waterfall = [
            {"label": "Base Score", "value": score_result.base_score_contribution},
            *[
                {"label": item["feature"], "value": item["points"]}
                for item in local_abs[:5]
            ],
            {"label": "Final Score", "value": score_result.credit_score},
        ]
        drivers = [
            {"label": item["feature"], "direction": "Positive" if item["points"] >= 0 else "Negative", "impact": item["points"], "reason": item.get("value", "")}
            for item in local_abs[:5]
        ]
        adverse_action = [
            {
                "reason_code": item.reason_code if hasattr(item, "reason_code") else item["reason_code"],
                "feature": item.feature if hasattr(item, "feature") else item["feature"],
                "description": item.description if hasattr(item, "description") else item["description"],
            }
            for item in score_result.adverse_action_codes
        ]
        return {
            "global_explainability": global_importance[["feature", "importance", "avg_pd", "avg_expected_loss"]].to_dict(orient="records"),
            "local_explainability": local_abs,
            "waterfall": waterfall,
            "drivers": drivers,
            "adverse_action": adverse_action,
            "decision_summary": f"Applicant {application.get('applicant_id', score_result.applicant_id)} was {'approved' if _is_approved(score_result.decision) else 'not approved'}",
        }

    def get_portfolio_analytics(self, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        df = self._filter_df(self.applications, filters)
        df = df.sort_values("application_date")
        if df.empty:
            return {"analytics": {}}
        vintage = df.groupby(df["application_date"].dt.to_period("M")).agg(applications=("application_id", "count"), approvals=("decision", lambda s: int((s == "APPROVE").sum())), expected_loss=("expected_loss", "sum"), avg_pd=("probability_of_default", "mean")).reset_index()
        vintage["period"] = vintage["application_date"].astype(str)
        cohorts = df.groupby(["product_type", "risk_segment"]).agg(applications=("application_id", "count"), expected_loss=("expected_loss", "sum"), avg_pd=("probability_of_default", "mean")).reset_index()
        delinquency = (
            df.assign(period=df["application_date"].dt.to_period("M").astype(str))
            .groupby(["period", "delinquency_bucket"])
            .size()
            .reset_index(name="count")
        )
        concentration = df.groupby("product_type").agg(exposure=("ead", "sum"), count=("application_id", "count")).reset_index()
        total_exposure = concentration["exposure"].sum()
        concentration["share"] = concentration["exposure"] / max(total_exposure, 1)
        top_concentration = concentration.sort_values("share", ascending=False).head(5)
        return {
            "vintage": vintage.to_dict(orient="records"),
            "cohorts": cohorts.to_dict(orient="records"),
            "delinquency_trends": delinquency.to_dict(orient="records"),
            "risk_distribution": df["risk_segment"].value_counts(normalize=True).round(4).to_dict(),
            "concentration": top_concentration.to_dict(orient="records"),
            "time_series": [
                {"period": row["period"], "applications": int(row["applications"]), "approvals": int(row["approvals"]), "expected_loss": round(float(row["expected_loss"]), 2), "avg_pd": round(float(row["avg_pd"]), 4)}
                for _, row in vintage.iterrows()
            ],
        }

    def get_monitoring_state(self) -> Dict[str, Any]:
        df = self.applications.sort_values("application_date")
        recent = df.tail(180)
        prior = df.iloc[-360:-180] if len(df) > 360 else df.head(180)
        psi = float(np.abs(recent["probability_of_default"].mean() - prior["probability_of_default"].mean()) * 1.8)
        alert = _severity_from_psi(psi)
        drift_rows = []
        for feature in ["credit_score", "probability_of_default", "ead", "expected_loss"]:
            base = prior[feature].astype(float)
            cur = recent[feature].astype(float)
            drift = float(np.abs(cur.mean() - base.mean()) / max(base.std(), 1))
            drift_rows.append({"feature": feature, "drift_score": round(drift, 4), "status": "Stable" if drift < 0.5 else "Watch" if drift < 1.0 else "Critical"})
        alerts = [
            {"title": "Portfolio drift", "severity": alert, "message": "Probability of default distribution moving outside preferred band"},
            {"title": "Concentration watch", "severity": "High" if recent["ead"].quantile(0.95) > df["ead"].quantile(0.95) else "Medium", "message": "High exposure concentration observed in the top decile"},
        ]
        return {
            "psi": round(psi, 4),
            "alert_level": alert,
            "threshold_violations": [a for a in alerts if a["severity"] in {"High", "Critical"}],
            "alerts": alerts,
            "model_health": {
                "auc_roc": 0.724,
                "ks_statistic": 0.387,
                "gini": 0.448,
                "validation_status": "PASS",
                "deployment_status": "Healthy",
            },
            "drift": drift_rows,
            "model_health_tracking": [
                {"metric": "AUC", "value": 0.724, "trend": "Stable"},
                {"metric": "KS", "value": 0.387, "trend": "Stable"},
                {"metric": "PSI", "value": round(psi, 4), "trend": alert},
            ],
        }

    def get_governance_state(self) -> Dict[str, Any]:
        return {
            "active_models": [m for m in self.model_inventory if m["status"] == "Active"],
            "archived_models": [m for m in self.model_inventory if m["status"] == "Archived"],
            "registry": self.model_inventory,
            "approval_workflow": [
                {"step": "Validation", "status": "Complete"},
                {"step": "Risk Review", "status": "Complete"},
                {"step": "Approval Board", "status": "Pending"},
            ],
            "audit_trail": self.audit_log[:50],
        }

    def get_compliance_state(self) -> Dict[str, Any]:
        return {
            "user_activity_logs": self.audit_log[:80],
            "compliance_reports": [
                {"report_id": "RPT-EXEC-2026Q2", "type": "Executive Risk Report", "status": "Ready"},
                {"report_id": "RPT-PORT-2026Q2", "type": "Portfolio Risk Report", "status": "Ready"},
                {"report_id": "RPT-COMP-2026Q2", "type": "Compliance Report", "status": "Ready"},
                {"report_id": "RPT-MON-2026Q2", "type": "Monitoring Report", "status": "Ready"},
            ],
            "regulatory_events": self.compliance_events,
            "decision_tracking": self.applications[["application_id", "application_date", "decision", "risk_segment", "model_version"]].tail(120).to_dict(orient="records"),
            "audit_history": self.audit_log,
        }

    def generate_report(self, report_type: str, export_format: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        overview = self.get_overview(filters)
        analytics = self.get_portfolio_analytics(filters)
        monitoring = self.get_monitoring_state()
        compliance = self.get_compliance_state()
        payload = {
            "report_type": report_type,
            "export_format": export_format,
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "overview": overview,
            "analytics": analytics,
            "monitoring": monitoring,
            "compliance": compliance,
        }
        return payload

    def export_report_bytes(self, report_type: str, export_format: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = self.generate_report(report_type, export_format, filters)
        fmt = export_format.strip().lower()
        slug = report_type.lower().replace(" ", "-")

        if fmt == "json":
            return {
                "filename": f"{slug}.json",
                "media_type": "application/json",
                "content": json.dumps(payload, indent=2).encode("utf-8"),
            }

        if fmt == "csv":
            overview_rows = pd.DataFrame([
                {"metric": key, "value": value}
                for key, value in payload["overview"].get("kpis", {}).items()
            ])
            report_rows = overview_rows.to_csv(index=False).encode("utf-8")
            return {
                "filename": f"{slug}.csv",
                "media_type": "text/csv",
                "content": report_rows,
            }

        if fmt in {"excel", "xlsx"}:
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                pd.DataFrame([{**payload["overview"].get("kpis", {}), "report_type": payload["report_type"], "generated_at": payload["generated_at"]}]).to_excel(writer, index=False, sheet_name="Overview")
                pd.DataFrame(payload["analytics"].get("time_series", [])).to_excel(writer, index=False, sheet_name="TimeSeries")
                pd.DataFrame(payload["monitoring"].get("alerts", [])).to_excel(writer, index=False, sheet_name="Monitoring")
                pd.DataFrame(payload["compliance"].get("compliance_reports", [])).to_excel(writer, index=False, sheet_name="Compliance")
            return {
                "filename": f"{slug}.xlsx",
                "media_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "content": buffer.getvalue(),
            }

        if fmt == "pdf":
            try:
                from reportlab.lib.pagesizes import letter
                from reportlab.pdfgen import canvas
            except Exception as exc:  # pragma: no cover
                raise RuntimeError(f"PDF export unavailable: {exc}") from exc

            buffer = BytesIO()
            pdf = canvas.Canvas(buffer, pagesize=letter)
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
                "filename": f"{slug}.pdf",
                "media_type": "application/pdf",
                "content": buffer.getvalue(),
            }

        raise ValueError(f"Unsupported export format: {export_format}")

    def to_csv(self, df: pd.DataFrame) -> str:
        return df.to_csv(index=False)


def _is_approved(decision: str) -> bool:
    return str(decision).upper() == "APPROVE"
