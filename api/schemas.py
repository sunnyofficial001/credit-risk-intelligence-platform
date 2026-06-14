"""
API Schemas — Enterprise Credit Risk Scorecard v2
Uses dataclasses as pydantic fallback for portability.
"""
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field

# Try pydantic first, fall back to simple dataclasses
try:
    from pydantic import BaseModel, Field as PField
    PYDANTIC = True
except ImportError:
    PYDANTIC = False

if PYDANTIC:
    class LoanApplication(BaseModel):
        applicant_id:        str
        checking_status:     str
        duration:            int
        credit_history:      str
        purpose:             str
        credit_amount:       float
        savings_status:      str
        employment_years:    float
        age:                 int
        housing:             str
        existing_credits:    int
        num_dependents:      int
        income:              Optional[float] = None

        def model_dump(self, **kwargs):
            return self.dict(**{k:v for k,v in kwargs.items() if k != 'exclude'})

    class FeaturePoint(BaseModel):
        feature: str; value: Optional[str] = None; bin_label: Optional[str] = None; woe: float; points: int; impact: str; iv: Optional[float] = None

    class AdverseActionCode(BaseModel):
        rank: int; reason_code: str; feature: str; description: str; points_impact: int

    class ScoreResponse(BaseModel):
        applicant_id: str; credit_score: int; probability_of_default: float
        risk_band: str; risk_tier: str; decision: str; recommended_credit_limit: int
        offered_interest_rate: float; expected_loss: float; economic_capital: float
        feature_points: List[FeaturePoint]; adverse_action_codes: List[AdverseActionCode]
        base_score_contribution: int; model_used: Optional[str] = None; model_version: str
        latency_ms: float; scored_at: str

    class BatchScoreRequest(BaseModel):
        applications: List[LoanApplication]

    class BatchScoreResponse(BaseModel):
        results: List[ScoreResponse]; total: int; approved: int; declined: int
        avg_score: float; avg_pd: float; total_el: float; latency_ms: float

    class ModelMetricsResponse(BaseModel):
        champion_model: str; model_version: str; auc_roc: float; ks_statistic: float
        ks_decile: int; gini: float; brier_score: Optional[float]; psi: Optional[float]
        approval_rate: float; avg_bad_rate_approved: float; total_applications_scored: int
        validation_status: str

    class PSIResponse(BaseModel):
        psi_value: float; status: str; alert_level: str; interpretation: str
        score_distribution: Dict[str, Any]; feature_stability: Optional[List[Dict]] = None

    class PortfolioSummaryResponse(BaseModel):
        total_applications: int; approved: int; declined: int; approval_rate: float
        avg_score: float; avg_pd: float; total_expected_loss: float; el_rate: float
        risk_band_distribution: Dict[str, Any]; score_distribution: Dict[str, Any]

    class MonitoringDashboardResponse(BaseModel):
        model_name: str; last_updated: str; current_alert: str; alerts: List[str]
        latest_psi: float; psi_status: str; latest_auc: Optional[float]
        latest_ks: Optional[float]; latest_gini: Optional[float]; n_scored_latest: int
        psi_trend: List[Dict]; performance_trend: List[Dict]; feature_stability: List[Dict]

    class HealthResponse(BaseModel):
        status: str; model_loaded: bool; champion_model: str; model_version: str
        challenger_active: bool; total_scored: int; uptime_seconds: float

else:
    # Fallback: plain dataclasses (no runtime validation)
    @dataclass
    class LoanApplication:
        applicant_id: str; checking_status: str; duration: int; credit_history: str
        purpose: str; credit_amount: float; savings_status: str; employment_years: float
        age: int; housing: str; existing_credits: int; num_dependents: int
        income: Optional[float] = None

        def model_dump(self, exclude=None):
            import dataclasses
            d = dataclasses.asdict(self)
            if exclude:
                for k in exclude: d.pop(k, None)
            return d

    @dataclass
    class FeaturePoint:
        feature: str; value: Optional[str] = None; bin_label: Optional[str] = None; woe: float; points: int; impact: str; iv: Optional[float] = None

    @dataclass
    class AdverseActionCode:
        rank: int; reason_code: str; feature: str; description: str; points_impact: int

    @dataclass
    class ScoreResponse:
        applicant_id: str; credit_score: int; probability_of_default: float
        risk_band: str; risk_tier: str; decision: str; recommended_credit_limit: int
        offered_interest_rate: float; expected_loss: float; economic_capital: float
        feature_points: list; adverse_action_codes: list
        base_score_contribution: int; model_used: Optional[str] = None; model_version: str
        latency_ms: float; scored_at: str

    @dataclass
    class BatchScoreRequest:
        applications: list

    @dataclass
    class BatchScoreResponse:
        results: list; total: int; approved: int; declined: int
        avg_score: float; avg_pd: float; total_el: float; latency_ms: float

    @dataclass
    class ModelMetricsResponse:
        champion_model: str; model_version: str; auc_roc: float; ks_statistic: float
        ks_decile: int; gini: float; brier_score: Optional[float]; psi: Optional[float]
        approval_rate: float; avg_bad_rate_approved: float; total_applications_scored: int
        validation_status: str

    @dataclass
    class PSIResponse:
        psi_value: float; status: str; alert_level: str; interpretation: str
        score_distribution: dict; feature_stability: Optional[list] = None

    @dataclass
    class PortfolioSummaryResponse:
        total_applications: int; approved: int; declined: int; approval_rate: float
        avg_score: float; avg_pd: float; total_expected_loss: float; el_rate: float
        risk_band_distribution: dict; score_distribution: dict

    @dataclass
    class MonitoringDashboardResponse:
        model_name: str; last_updated: str; current_alert: str; alerts: list
        latest_psi: float; psi_status: str; latest_auc: Optional[float]
        latest_ks: Optional[float]; latest_gini: Optional[float]; n_scored_latest: int
        psi_trend: list; performance_trend: list; feature_stability: list

    @dataclass
    class HealthResponse:
        status: str; model_loaded: bool; champion_model: str; model_version: str
        challenger_active: bool; total_scored: int; uptime_seconds: float
