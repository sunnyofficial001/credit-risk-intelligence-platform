"""
Credit Repository Pattern — Credit Risk Intelligence Platform
==============================================================
Provides high-level CRUD interfaces for database entities using SQLAlchemy 2.x.
Fully decoupled from FastAPI routes and business scoring logic.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session

from db.models import (
    LoanApplicationRecord,
    GovernanceLogRecord,
    DriftMetricRecord,
    AuditLedgerRecord,
)

logger = logging.getLogger(__name__)


class CreditRepository:
    """Repository handling all database operations."""

    def __init__(self, session: Session):
        self.session = session

    def save_application(self, score_data: Dict[str, Any], raw_payload: Optional[Dict[str, Any]] = None) -> LoanApplicationRecord:
        """Persist a scored loan application result."""
        record = LoanApplicationRecord(
            applicant_id=score_data.get("applicant_id", "ANONYMOUS"),
            credit_amount=float(raw_payload.get("credit_amount", 0.0) if raw_payload else 0.0),
            income=float(raw_payload.get("income", 0.0)) if raw_payload and raw_payload.get("income") is not None else None,
            age=int(raw_payload.get("age", 30) if raw_payload else 30),
            employment_years=float(raw_payload.get("employment_years", 0.0) if raw_payload else 0.0),
            credit_score=int(score_data.get("credit_score", 600)),
            probability_of_default=float(score_data.get("probability_of_default", 0.05)),
            risk_band=str(score_data.get("risk_band", "C")),
            risk_tier=str(score_data.get("risk_tier", "Sub-Prime")),
            decision=str(score_data.get("decision", "REVIEW")),
            recommended_credit_limit=int(score_data.get("recommended_credit_limit", 10000)),
            offered_interest_rate=float(score_data.get("offered_interest_rate", 0.15)),
            expected_loss=float(score_data.get("expected_loss", 0.0)),
            model_version=str(score_data.get("model_version", "2.0")),
            raw_payload=raw_payload,
            scorecard_attribution=score_data.get("feature_points"),
            adverse_action_codes=score_data.get("adverse_action_codes"),
        )
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record

    def get_recent_applications(self, limit: int = 100) -> List[LoanApplicationRecord]:
        """Fetch latest scored applications sorted by timestamp."""
        stmt = select(LoanApplicationRecord).order_by(desc(LoanApplicationRecord.created_at)).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_portfolio_summary_stats(self) -> Dict[str, Any]:
        """Calculate real-time portfolio statistics over persisted DB records."""
        stmt_total = select(func.count(LoanApplicationRecord.id))
        total_res = self.session.execute(stmt_total)
        total_n = total_res.scalar() or 0

        if total_n == 0:
            return {
                "total_applications": 0, "approved": 0, "declined": 0,
                "approval_rate": 0.0, "avg_score": 0.0, "avg_pd": 0.0,
                "total_expected_loss": 0.0,
            }

        stmt_approved = select(func.count(LoanApplicationRecord.id)).where(LoanApplicationRecord.decision == "APPROVE")
        appr_res = self.session.execute(stmt_approved)
        approved_n = appr_res.scalar() or 0

        stmt_avg_score = select(func.avg(LoanApplicationRecord.credit_score))
        avg_score_res = self.session.execute(stmt_avg_score)
        avg_score = float(avg_score_res.scalar() or 0.0)

        stmt_avg_pd = select(func.avg(LoanApplicationRecord.probability_of_default))
        avg_pd_res = self.session.execute(stmt_avg_pd)
        avg_pd = float(avg_pd_res.scalar() or 0.0)

        stmt_total_el = select(func.sum(LoanApplicationRecord.expected_loss))
        total_el_res = self.session.execute(stmt_total_el)
        total_el = float(total_el_res.scalar() or 0.0)

        return {
            "total_applications": total_n,
            "approved": approved_n,
            "declined": total_n - approved_n,
            "approval_rate": round(approved_n / total_n, 4),
            "avg_score": round(avg_score, 2),
            "avg_pd": round(avg_pd, 6),
            "total_expected_loss": round(total_el, 2),
        }

    def save_audit_entry(self, entry: Dict[str, Any]) -> AuditLedgerRecord:
        """Persist an HTTP request audit record."""
        record = AuditLedgerRecord(
            request_id=str(entry.get("id", "")),
            method=str(entry.get("method", "GET")),
            path=str(entry.get("path", "/")),
            status_code=int(entry.get("status", 200)),
            latency_ms=float(entry.get("latency_ms", 0.0)),
            client_ip=str(entry.get("ip", "?")),
        )
        self.session.add(record)
        self.session.commit()
        return record

    def save_governance_entry(self, entry: Dict[str, Any]) -> GovernanceLogRecord:
        """Persist a model governance lifecycle event."""
        record = GovernanceLogRecord(
            action=str(entry.get("action", "INFO")),
            model_name=str(entry.get("model_name", "scorecard_v2")),
            reason=str(entry.get("reason", "")),
            approved_by=str(entry.get("approved_by", "automated")),
            metrics_snapshot=entry.get("metrics"),
        )
        self.session.add(record)
        self.session.commit()
        return record
