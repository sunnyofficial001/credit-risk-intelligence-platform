"""
API Schemas — Enterprise Credit Risk Intelligence Platform v2
===================================================
Pydantic v2-native models with field validators for production-grade
input validation. All fields are strictly typed and bounded.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


# ─── Request schemas ──────────────────────────────────────────────────────────

class LoanApplication(BaseModel):
    """
    Single loan application scoring request.
    Maps to German Credit / Home Credit feature space for demo scoring.
    """
    applicant_id:      str   = Field(..., min_length=1, max_length=128,
                                     description="Unique applicant identifier")
    checking_status:   str   = Field(..., description="Checking account status category")
    duration:          int   = Field(..., ge=1, le=360,
                                     description="Loan duration in months (1–360)")
    credit_history:    str   = Field(..., description="Credit history category")
    purpose:           str   = Field(..., description="Purpose of the loan")
    credit_amount:     float = Field(..., gt=0, le=10_000_000,
                                     description="Requested credit amount (>0)")
    savings_status:    str   = Field(..., description="Savings account status category")
    employment_years:  float = Field(..., ge=0, le=60,
                                     description="Years of employment (0–60)")
    age:               int   = Field(..., ge=18, le=120,
                                     description="Applicant age in years (18–120)")
    housing:           str   = Field(..., description="Housing situation category")
    existing_credits:  int   = Field(..., ge=0, le=20,
                                     description="Number of existing credits at this bank (0–20)")
    num_dependents:    int   = Field(..., ge=0, le=20,
                                     description="Number of dependants (0–20)")
    income:            Optional[float] = Field(
        None, ge=0, le=1_000_000_000,
        description="Annual gross income (optional)"
    )

    @field_validator("applicant_id")
    @classmethod
    def applicant_id_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("applicant_id must not be blank")
        return stripped

    @field_validator("credit_amount")
    @classmethod
    def credit_amount_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("credit_amount must be positive")
        return v

    model_config = {"str_strip_whitespace": True}


# ─── Feature-level scoring output ────────────────────────────────────────────

class FeaturePoint(BaseModel):
    feature:    str
    value:      Optional[str] = None
    bin_label:  Optional[str] = None
    woe:        float
    points:     int
    impact:     str           = Field(default="neutral",
                                      pattern="^(positive|negative|neutral)$")
    iv:         Optional[float] = None


class AdverseActionCode(BaseModel):
    rank:          int   = Field(..., ge=1, le=10)
    reason_code:   str
    feature:       str
    description:   str
    points_impact: int


# ─── Scoring response ─────────────────────────────────────────────────────────

class ScoreResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    applicant_id:             str
    credit_score:             int   = Field(..., ge=300, le=900)
    probability_of_default:   float = Field(..., ge=0.0, le=1.0)
    risk_band:                str
    risk_tier:                str
    decision:                 str   = Field(..., pattern="^(APPROVE|REVIEW|DECLINE)$")
    recommended_credit_limit: int   = Field(..., ge=0)
    offered_interest_rate:    float = Field(..., ge=0.0, le=5.0)
    expected_loss:            float = Field(..., ge=0.0)
    economic_capital:         float = Field(..., ge=0.0)
    feature_points:           List[FeaturePoint]
    adverse_action_codes:     List[AdverseActionCode]
    base_score_contribution:  int
    model_used:               Optional[str] = None
    model_version:            str
    latency_ms:               float = Field(..., ge=0.0)
    scored_at:                str


# ─── Batch scoring ────────────────────────────────────────────────────────────

class BatchScoreRequest(BaseModel):
    applications: List[LoanApplication] = Field(..., min_length=1, max_length=1000)


class BatchScoreResponse(BaseModel):
    results:     List[ScoreResponse]
    total:       int
    approved:    int
    declined:    int
    avg_score:   float
    avg_pd:      float
    total_el:    float
    latency_ms:  float


# ─── Monitoring / analytics responses ─────────────────────────────────────────

class ModelMetricsResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    champion_model:            str
    model_version:             str
    auc_roc:                   float
    ks_statistic:              float
    ks_decile:                 int
    gini:                      float
    brier_score:               Optional[float] = None
    psi:                       Optional[float] = None
    approval_rate:             float
    avg_bad_rate_approved:     float
    total_applications_scored: int
    validation_status:         str


class PSIResponse(BaseModel):
    psi_value:          float
    status:             str
    alert_level:        str
    interpretation:     str
    score_distribution: Dict[str, Any]
    feature_stability:  Optional[List[Dict]] = None


class PortfolioSummaryResponse(BaseModel):
    total_applications:     int
    approved:               int
    declined:               int
    approval_rate:          float
    avg_score:              float
    avg_pd:                 float
    total_expected_loss:    float
    el_rate:                float
    risk_band_distribution: Dict[str, Any]
    score_distribution:     Dict[str, Any]


class MonitoringDashboardResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    model_name:        str
    last_updated:      str
    current_alert:     str
    alerts:            List[str]
    latest_psi:        float
    psi_status:        str
    latest_auc:        Optional[float] = None
    latest_ks:         Optional[float] = None
    latest_gini:       Optional[float] = None
    n_scored_latest:   int
    psi_trend:         List[Dict]
    performance_trend: List[Dict]
    feature_stability: List[Dict]


class HealthResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    status:              str
    model_loaded:        bool
    champion_model:      str
    model_version:       str
    challenger_active:   bool
    total_scored:        int
    uptime_seconds:      float
    cache_available:     bool = False
