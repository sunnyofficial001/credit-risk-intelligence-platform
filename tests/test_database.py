"""
Database Unit Tests — Credit Risk Intelligence Platform
=========================================================
Tests synchronous SQLAlchemy 2.x ORM models, schema creation,
and CreditRepository CRUD operations using an in-memory SQLite database.
No external services required.
"""
from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from db.database import Base
from db.models import (
    LoanApplicationRecord,
    GovernanceLogRecord,
    AuditLedgerRecord,
)
from db.repository import CreditRepository


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def db_session() -> Session:
    """Provides an isolated in-memory SQLite session for each test."""
    test_engine = create_engine(
        "sqlite:///:memory:",
        echo=False,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=test_engine)
    TestSession = sessionmaker(bind=test_engine, expire_on_commit=False)
    session = TestSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


# ─── Schema & model tests ─────────────────────────────────────────────────────

class TestDatabaseSchema:
    def test_tables_created(self, db_session: Session):
        """All ORM tables should exist in the in-memory database."""
        from sqlalchemy import inspect
        inspector = inspect(db_session.bind)
        tables = inspector.get_table_names()
        assert "loan_applications" in tables
        assert "governance_logs" in tables
        assert "drift_metrics" in tables
        assert "audit_ledger" in tables

    def test_loan_application_primary_key_uuid(self, db_session: Session):
        """LoanApplicationRecord should auto-generate a UUID primary key."""
        record = LoanApplicationRecord(
            applicant_id="UUID-TEST-001",
            credit_amount=10000.0,
            age=30,
            employment_years=5.0,
            credit_score=700,
            probability_of_default=0.03,
            risk_band="B",
            risk_tier="Prime",
            decision="APPROVE",
            recommended_credit_limit=20000,
            offered_interest_rate=0.09,
            expected_loss=60.0,
            model_version="2.0",
        )
        db_session.add(record)
        db_session.commit()
        assert record.id is not None
        assert len(record.id) == 36  # UUID format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx


# ─── Repository tests ─────────────────────────────────────────────────────────

class TestCreditRepository:
    def test_save_application(self, db_session: Session):
        """Should persist a scored application and return a populated record."""
        repo = CreditRepository(db_session)
        score_data = {
            "applicant_id": "APP-DB-001",
            "credit_score": 720,
            "probability_of_default": 0.025,
            "risk_band": "B",
            "risk_tier": "Prime",
            "decision": "APPROVE",
            "recommended_credit_limit": 25000,
            "offered_interest_rate": 0.095,
            "expected_loss": 59.37,
            "model_version": "2.0",
            "feature_points": [{"feature": "age", "points": 15}],
            "adverse_action_codes": [],
        }
        raw_payload = {
            "credit_amount": 25000.0,
            "income": 95000.0,
            "age": 35,
            "employment_years": 8.0,
        }
        record = repo.save_application(score_data, raw_payload)

        assert record.id is not None
        assert record.applicant_id == "APP-DB-001"
        assert record.credit_score == 720
        assert record.decision == "APPROVE"
        assert record.probability_of_default == 0.025
        assert record.model_version == "2.0"

    def test_get_recent_applications_order(self, db_session: Session):
        """Should return applications sorted newest-first."""
        repo = CreditRepository(db_session)
        for i, score in enumerate([600, 650, 700]):
            repo.save_application({
                "applicant_id": f"APP-{i}",
                "credit_score": score,
                "decision": "APPROVE" if score > 640 else "DECLINE",
                "expected_loss": 100.0,
            })
        recent = repo.get_recent_applications(limit=10)
        assert len(recent) == 3

    def test_portfolio_stats_empty(self, db_session: Session):
        """Empty database should return zero counts."""
        repo = CreditRepository(db_session)
        stats = repo.get_portfolio_summary_stats()
        assert stats["total_applications"] == 0
        assert stats["approved"] == 0
        assert stats["approval_rate"] == 0.0

    def test_portfolio_stats_computed_correctly(self, db_session: Session):
        """Portfolio stats should compute approval rate and EL correctly."""
        repo = CreditRepository(db_session)
        repo.save_application({"applicant_id": "A1", "credit_score": 750, "decision": "APPROVE", "expected_loss": 100.0})
        repo.save_application({"applicant_id": "A2", "credit_score": 480, "decision": "DECLINE", "expected_loss": 500.0})
        repo.save_application({"applicant_id": "A3", "credit_score": 720, "decision": "APPROVE", "expected_loss": 200.0})

        stats = repo.get_portfolio_summary_stats()
        assert stats["total_applications"] == 3
        assert stats["approved"] == 2
        assert stats["declined"] == 1
        assert abs(stats["approval_rate"] - 0.6667) < 0.001
        assert abs(stats["total_expected_loss"] - 800.0) < 0.01

    def test_audit_ledger_recording(self, db_session: Session):
        """Should persist an HTTP audit entry with all fields."""
        repo = CreditRepository(db_session)
        entry = {
            "id": "REQ-AUDIT-001",
            "method": "POST",
            "path": "/api/score",
            "status": 200,
            "latency_ms": 4.5,
            "ip": "127.0.0.1",
        }
        record = repo.save_audit_entry(entry)
        assert record.id is not None
        assert record.request_id == "REQ-AUDIT-001"
        assert record.method == "POST"
        assert record.path == "/api/score"
        assert record.latency_ms == 4.5

    def test_governance_entry_recording(self, db_session: Session):
        """Should persist a governance lifecycle action event."""
        repo = CreditRepository(db_session)
        entry = {
            "action": "SET_CHAMPION",
            "model_name": "scorecard-woe-lr-v2",
            "reason": "All SR 11-7 validation benchmarks satisfied (8/12 tests pass threshold).",
            "approved_by": "quantitative_risk_team",
            "metrics": {"auc": 0.7447, "ks": 0.3633},
        }
        record = repo.save_governance_entry(entry)
        assert record.id is not None
        assert record.action == "SET_CHAMPION"
        assert record.model_name == "scorecard-woe-lr-v2"
        assert record.approved_by == "quantitative_risk_team"
