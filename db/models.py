"""
SQLAlchemy 2.x ORM Models — Credit Risk Intelligence Platform
================================================================
Defines database schemas for scored loan applications, audit ledgers,
model governance history, and statistical drift metrics.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import Float, Index, Integer, String, Text, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from db.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class LoanApplicationRecord(Base):
    """Persisted scored credit application record."""
    __tablename__ = "loan_applications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    applicant_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    
    # Applicant input features
    credit_amount: Mapped[float] = mapped_column(Float, nullable=False)
    income: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    employment_years: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Model scoring outputs
    credit_score: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    probability_of_default: Mapped[float] = mapped_column(Float, nullable=False)
    risk_band: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    risk_tier: Mapped[str] = mapped_column(String(32), nullable=False)
    decision: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    recommended_credit_limit: Mapped[int] = mapped_column(Integer, nullable=False)
    offered_interest_rate: Mapped[float] = mapped_column(Float, nullable=False)
    expected_loss: Mapped[float] = mapped_column(Float, nullable=False)
    model_version: Mapped[str] = mapped_column(String(64), nullable=False)
    
    # Full JSON payloads for auditing and feature analysis
    raw_payload: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    scorecard_attribution: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    adverse_action_codes: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    __table_args__ = (
        Index("idx_app_created_score", "created_at", "credit_score"),
        Index("idx_app_decision_band", "decision", "risk_band"),
    )


class GovernanceLogRecord(Base):
    """Immutable audit trail for model risk governance actions (SR 11-7)."""
    __tablename__ = "governance_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    action: Mapped[str] = mapped_column(String(64), nullable=False, index=True)  # SET_CHAMPION, PROMOTE, etc.
    model_name: Mapped[str] = mapped_column(String(128), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    approved_by: Mapped[str] = mapped_column(String(128), default="automated")
    metrics_snapshot: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)


class DriftMetricRecord(Base):
    """Population Stability Index (PSI) and Characteristic Stability Index (CSI) records."""
    __tablename__ = "drift_metrics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    period: Mapped[str] = mapped_column(String(64), nullable=False)
    psi_value: Mapped[float] = mapped_column(Float, nullable=False)
    psi_status: Mapped[str] = mapped_column(String(32), nullable=False)
    alert_level: Mapped[str] = mapped_column(String(32), nullable=False)
    feature_stability_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)


class AuditLedgerRecord(Base):
    """API request audit ledger log entry."""
    __tablename__ = "audit_ledger"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    request_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    method: Mapped[str] = mapped_column(String(16), nullable=False)
    path: Mapped[str] = mapped_column(String(256), nullable=False)
    status_code: Mapped[int] = mapped_column(Integer, nullable=False)
    latency_ms: Mapped[float] = mapped_column(Float, nullable=False)
    client_ip: Mapped[str] = mapped_column(String(64), nullable=False)
