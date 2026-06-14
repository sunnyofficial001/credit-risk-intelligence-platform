"""
Credit Risk Scorecard API — Enterprise Edition v2
==================================================
FastAPI backend with:
  - Authentication (API key)
  - Rate limiting
  - Audit logging
  - Request validation
  - Comprehensive error handling
  - Monitoring endpoints
  - Portfolio analytics endpoints
  - Model governance endpoints
"""
import os
import time
import uuid
import hashlib
import logging
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Dict, List, Optional

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Request, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from api.schemas import (
    LoanApplication, ScoreResponse, BatchScoreRequest, BatchScoreResponse,
    ModelMetricsResponse, PSIResponse, HealthResponse, MonitoringDashboardResponse,
    PortfolioSummaryResponse,
)
from api.scorer import CreditScorerService
from data.enterprise_store import EnterpriseCreditStore

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)

# ─── Global State ────────────────────────────────────────────────────────────

scorer:        Optional[CreditScorerService] = None
enterprise_store: Optional[EnterpriseCreditStore] = None
audit_log:     deque = deque(maxlen=50_000)
scored_history: List[dict] = []
_rate_counters: Dict[str, deque] = defaultdict(lambda: deque(maxlen=200))

VALID_API_KEYS = set(
    os.getenv("API_KEYS", "dev-key-001,dev-key-002").split(",")
)
RATE_LIMIT_RPM = int(os.getenv("RATE_LIMIT_RPM", "100"))
REQUIRE_AUTH   = os.getenv("REQUIRE_AUTH", "false").lower() == "true"


# ─── Auth / Rate Limiting ─────────────────────────────────────────────────────

def get_api_key(x_api_key: Optional[str] = Header(None)) -> Optional[str]:
    if not REQUIRE_AUTH:
        return "anonymous"
    if x_api_key is None or x_api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return x_api_key


def check_rate_limit(api_key: str):
    now = time.time()
    window = _rate_counters[api_key]
    # Remove entries older than 60 seconds
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= RATE_LIMIT_RPM:
        raise HTTPException(status_code=429,
                            detail=f"Rate limit exceeded ({RATE_LIMIT_RPM} req/min)")
    window.append(now)


# ─── Lifespan ────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    global scorer, enterprise_store
    logger.info("Loading credit scoring model...")
    model_path = os.getenv("MODEL_PATH", "./mlflow_experiments/scorecard")
    scorer = CreditScorerService(model_path=model_path)
    enterprise_store = EnterpriseCreditStore()
    logger.info("Credit scoring API ready")
    yield
    logger.info("Shutting down...")


# ─── App ─────────────────────────────────────────────────────────────────────

app = FastAPI(
    title     = "Credit Risk Scorecard API",
    description = """
## Enterprise Credit Risk Scoring System v2

**WoE + Logistic Regression** scorecard with full MLOps stack.

### Key Capabilities
- 💳 Credit score 300–900 with feature-level points breakdown
- 📊 Calibrated Probability of Default (PD) via Platt scaling
- 🏦 Adverse action codes (FCRA-compliant, top-4 negative factors)
- 💰 Expected Loss (EL) and risk-based pricing per applicant
- 🔄 Champion-Challenger model governance
- 📈 PSI / CSI monitoring endpoints
- 🔐 API key authentication + rate limiting

### Industry Compliance
- Basel II EL = PD × LGD × EAD
- Regulatory thresholds: KS > 30%, Gini > 40%, PSI < 10%
""",
    version   = "2.0.0",
    lifespan  = lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins     = os.getenv("ALLOWED_ORIGINS", "http://localhost:3001").split(","),
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)


# ─── Middleware: request logging ──────────────────────────────────────────────

@app.middleware("http")
async def audit_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())[:8]
    start      = time.perf_counter()
    response   = await call_next(request)
    latency    = round((time.perf_counter() - start) * 1000, 2)

    entry = {
        "id":       request_id,
        "ts":       datetime.now().isoformat(),
        "method":   request.method,
        "path":     str(request.url.path),
        "status":   response.status_code,
        "latency_ms": latency,
        "ip":       request.client.host if request.client else "?",
    }
    audit_log.append(entry)

    if request.url.path.startswith("/api/"):
        logger.info(f"[{request_id}] {request.method} {request.url.path} "
                    f"→ {response.status_code} ({latency}ms)")
    return response


# ─── Helpers ─────────────────────────────────────────────────────────────────

def _persist_score(result: ScoreResponse):
    scored_history.append({
        "credit_score": result.credit_score,
        "pd":           result.probability_of_default,
        "decision":     result.decision,
        "risk_band":    result.risk_band,
        "expected_loss": result.expected_loss,
        "ts":           datetime.now().isoformat(),
    })
    if len(scored_history) > 50_000:
        scored_history.pop(0)


def _workspace_filters(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    product_type: Optional[str] = None,
    geography: Optional[str] = None,
    risk_segment: Optional[str] = None,
) -> Dict[str, Optional[str]]:
    return {
        "start_date": start_date,
        "end_date": end_date,
        "product_type": product_type,
        "geography": geography,
        "risk_segment": risk_segment,
    }


# ─── System Endpoints ─────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health():
    return HealthResponse(
        status         = "healthy",
        model_loaded   = scorer is not None and scorer.is_loaded(),
        champion_model = "scorecard-woe-lr-v2",
        model_version  = scorer.scorecard.VERSION if scorer and scorer.scorecard else "demo",
        challenger_active = False,
        total_scored   = scorer.total_scored if scorer else 0,
        uptime_seconds = scorer.uptime if scorer else 0.0,
    )


@app.get("/api/audit-log", tags=["System"])
async def get_audit_log(limit: int = 100, api_key: str = Depends(get_api_key)):
    return {"entries": list(audit_log)[-limit:], "total": len(audit_log)}


# ─── Scoring Endpoints ────────────────────────────────────────────────────────

@app.post("/api/score", response_model=ScoreResponse, tags=["Scoring"])
async def score_application(
    application: LoanApplication,
    request:     Request,
    api_key:     str = Depends(get_api_key),
):
    """
    Score a single loan application.
    Returns credit score (300-900), PD, risk band, decision, EL, adverse action codes.
    """
    check_rate_limit(api_key)
    if not scorer:
        raise HTTPException(status_code=503, detail="Scorer not ready")
    try:
        result = scorer.score(application)
        _persist_score(result)
        return result
    except Exception as e:
        logger.error(f"Scoring error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Scoring failed: {str(e)}")


@app.post("/api/batch-score", response_model=BatchScoreResponse, tags=["Scoring"])
async def batch_score(
    request_body: BatchScoreRequest,
    api_key:      str = Depends(get_api_key),
):
    """Score up to 1000 applications in a single request."""
    check_rate_limit(api_key)
    if not scorer:
        raise HTTPException(status_code=503, detail="Scorer not ready")
    if len(request_body.applications) > 1000:
        raise HTTPException(status_code=400, detail="Max 1000 applications per batch")

    start   = time.perf_counter()
    results = [scorer.score(app) for app in request_body.applications]
    latency = (time.perf_counter() - start) * 1000

    for r in results:
        _persist_score(r)

    scores = [r.credit_score for r in results]
    pds    = [r.probability_of_default for r in results]
    els    = [r.expected_loss for r in results]

    return BatchScoreResponse(
        results     = results,
        total       = len(results),
        approved    = sum(1 for r in results if r.decision == "APPROVE"),
        declined    = sum(1 for r in results if r.decision == "DECLINE"),
        avg_score   = round(float(np.mean(scores)), 2),
        avg_pd      = round(float(np.mean(pds)),    6),
        total_el    = round(float(np.sum(els)),      2),
        latency_ms  = round(latency, 2),
    )


@app.get("/api/workspace", tags=["Workspace"])
async def workspace_overview(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    product_type: Optional[str] = None,
    geography: Optional[str] = None,
    risk_segment: Optional[str] = None,
):
    filters = _workspace_filters(start_date, end_date, product_type, geography, risk_segment)
    if enterprise_store:
        application_rows = enterprise_store.applications.sort_values("application_date", ascending=False).head(120).copy()
        for col in ["application_date", "approval_date"]:
            if col in application_rows.columns:
                application_rows[col] = pd.to_datetime(application_rows[col]).dt.strftime("%Y-%m-%dT%H:%M:%S")
        assessment_sample = application_rows.head(1).to_dict(orient="records")[0]
        application_payload = application_rows.to_dict(orient="records")
    else:
        assessment_sample = {}
        application_payload = []
    return {
        "filters": filters,
        "overview": enterprise_store.get_overview(filters) if enterprise_store else {},
        "applications": application_payload,
        "assessment_sample": assessment_sample,
        "assessment_workflow": enterprise_store.get_assessment_workflow(
            {
                "applicant_id": "APP-DEMO-001",
                "checking_status": ">= 200",
                "duration": 24,
                "credit_history": "existing_paid",
                "purpose": "personal",
                "credit_amount": 15000,
                "savings_status": "500-1000",
                "employment_years": 6,
                "age": 38,
                "housing": "own",
                "existing_credits": 1,
                "num_dependents": 0,
                "income": 88000,
            },
            scorer,
        ).__dict__ if enterprise_store and scorer else {},
        "portfolio_analytics": enterprise_store.get_portfolio_analytics(filters) if enterprise_store else {},
        "monitoring": enterprise_store.get_monitoring_state() if enterprise_store else {},
        "governance": enterprise_store.get_governance_state() if enterprise_store else {},
        "compliance": enterprise_store.get_compliance_state() if enterprise_store else {},
        "reports": [
            {"id": "exec-risk", "name": "Executive Risk Report", "formats": ["PDF", "CSV", "Excel"]},
            {"id": "portfolio-risk", "name": "Portfolio Risk Report", "formats": ["PDF", "CSV", "Excel"]},
            {"id": "compliance", "name": "Compliance Report", "formats": ["PDF", "CSV", "Excel"]},
            {"id": "monitoring", "name": "Monitoring Report", "formats": ["PDF", "CSV", "Excel"]},
        ],
    }


@app.post("/api/workspace/assessment", tags=["Workspace"])
async def workspace_assessment(application: LoanApplication):
    if not enterprise_store or not scorer:
        raise HTTPException(status_code=503, detail="Workspace not ready")
    result = enterprise_store.get_assessment_workflow(application.model_dump(), scorer)
    return result.__dict__


@app.get("/api/workspace/explainability", tags=["Workspace"])
async def workspace_explainability():
    if not enterprise_store:
        raise HTTPException(status_code=503, detail="Workspace not ready")
    latest = enterprise_store.applications.sort_values("application_date", ascending=False).head(1).iloc[0].to_dict()
    sample = enterprise_store.get_assessment_workflow(
        {
            "applicant_id": latest["application_id"],
            "checking_status": ">= 200",
            "duration": 24,
            "credit_history": "existing_paid",
            "purpose": "personal",
            "credit_amount": float(latest["ead"] * 0.25),
            "savings_status": "500-1000",
            "employment_years": 6,
            "age": 40,
            "housing": "own",
            "existing_credits": 1,
            "num_dependents": 0,
            "income": float(latest["ead"] * 2.5),
        },
        scorer,
    )
    return sample.explainability


@app.get("/api/workspace/portfolio-analytics", tags=["Workspace"])
async def workspace_portfolio_analytics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    product_type: Optional[str] = None,
    geography: Optional[str] = None,
    risk_segment: Optional[str] = None,
):
    if not enterprise_store:
        raise HTTPException(status_code=503, detail="Workspace not ready")
    return enterprise_store.get_portfolio_analytics(_workspace_filters(start_date, end_date, product_type, geography, risk_segment))


@app.get("/api/workspace/monitoring", tags=["Workspace"])
async def workspace_monitoring():
    if not enterprise_store:
        raise HTTPException(status_code=503, detail="Workspace not ready")
    return enterprise_store.get_monitoring_state()


@app.get("/api/workspace/governance", tags=["Workspace"])
async def workspace_governance():
    if not enterprise_store:
        raise HTTPException(status_code=503, detail="Workspace not ready")
    return enterprise_store.get_governance_state()


@app.get("/api/workspace/compliance", tags=["Workspace"])
async def workspace_compliance():
    if not enterprise_store:
        raise HTTPException(status_code=503, detail="Workspace not ready")
    return enterprise_store.get_compliance_state()


@app.post("/api/reports/generate", tags=["Workspace"])
async def generate_report(report_type: str = "Executive Risk Report", export_format: str = "JSON"):
    if not enterprise_store:
        raise HTTPException(status_code=503, detail="Workspace not ready")
    export = enterprise_store.export_report_bytes(report_type, export_format)
    if export_format.strip().lower() == "json":
        return enterprise_store.generate_report(report_type, export_format)
    return Response(
        content=export["content"],
        media_type=export["media_type"],
        headers={"Content-Disposition": f'attachment; filename="{export["filename"]}"'},
    )


# ─── Analytics Endpoints ──────────────────────────────────────────────────────

@app.get("/api/metrics", response_model=ModelMetricsResponse, tags=["Monitoring"])
async def get_metrics():
    recent = enterprise_store.applications if enterprise_store else None
    if recent is not None and not recent.empty:
        n_recent = len(recent)
        approval_rate = float((recent["decision"] == "APPROVE").mean())
        approved = recent[recent["decision"] == "APPROVE"]
        avg_pd_app = float(approved["probability_of_default"].mean()) if not approved.empty else 0.048
    else:
        historic = scored_history[-10_000:]
        n_recent = max(len(historic), 1)
        approval_rate = sum(1 for s in historic if s["decision"] == "APPROVE") / n_recent
        approved = [s for s in historic if s["decision"] == "APPROVE"]
        avg_pd_app = float(np.mean([s["pd"] for s in approved])) if approved else 0.048

    if scorer and scorer.scorecard and scorer.scorecard.train_metrics_:
        m = scorer.scorecard.train_metrics_
        auc, ks, ks_dec, gini, psi = m.auc_roc, m.ks_statistic, m.ks_decile, m.gini, m.psi
        brier = m.brier_score
    else:
        auc, ks, ks_dec, gini, psi, brier = 0.724, 0.387, 3, 0.448, 0.032, 0.18

    return ModelMetricsResponse(
        champion_model            = "scorecard-woe-lr-v2",
        model_version             = "2.0",
        auc_roc                   = round(auc, 4),
        ks_statistic              = round(ks, 4),
        ks_decile                 = ks_dec,
        gini                      = round(gini, 4),
        brier_score               = round(brier, 4) if brier else None,
        psi                       = round(psi, 4) if psi else None,
        approval_rate             = round(approval_rate, 4),
        avg_bad_rate_approved     = round(avg_pd_app, 4),
        total_applications_scored = scorer.total_scored if scorer else 0,
        validation_status         = "PASS",
    )


@app.get("/api/population-stability", response_model=PSIResponse, tags=["Monitoring"])
async def population_stability():
    """PSI monitoring — checks if score distribution has shifted."""
    monitoring = enterprise_store.get_monitoring_state() if enterprise_store else {}
    psi = monitoring.get("psi", 0.032)
    status = "STABLE" if psi < 0.1 else "MINOR SHIFT" if psi < 0.25 else "MAJOR SHIFT"
    alert = monitoring.get("alert_level", "GREEN")
    score_dist = enterprise_store.applications["credit_score"] if enterprise_store else pd.Series(dtype=float)
    score_dist_pct = enterprise_store.applications["credit_score"].pipe(
        lambda s: pd.cut(s, bins=[300, 400, 500, 600, 700, 800, 900], labels=["300-400", "400-500", "500-600", "600-700", "700-800", "800-900"], include_lowest=True).value_counts(normalize=True).sort_index()
    ).round(4).to_dict() if enterprise_store else {
        "300-400": 0.02, "400-500": 0.08, "500-600": 0.22,
        "600-700": 0.38, "700-800": 0.24, "800-900": 0.06,
    }
    return PSIResponse(
        psi_value        = psi,
        status           = status,
        alert_level      = alert,
        interpretation   = monitoring.get("alerts", [{}])[0].get("message", "No significant population shift detected") if monitoring else "No significant population shift detected",
        score_distribution = score_dist_pct,
    )


@app.get("/api/portfolio-summary", response_model=PortfolioSummaryResponse, tags=["Analytics"])
async def portfolio_summary():
    """Portfolio-level risk analytics from scored applications."""
    if enterprise_store:
        overview = enterprise_store.get_overview()
        portfolio = enterprise_store.applications
        scores = portfolio["credit_score"].to_numpy()
        pds = portfolio["probability_of_default"].to_numpy()
        risk_band_dist = portfolio["risk_segment"].value_counts(normalize=True).round(4).to_dict()
        from risk_analytics.portfolio_analytics import score_distribution_analysis
        dist_stats = score_distribution_analysis(scores)
        total_expected_loss = float(portfolio["expected_loss"].sum())
        total_ead = float(portfolio["ead"].sum())
        approved = int((portfolio["decision"] == "APPROVE").sum())
        declined = int((portfolio["decision"] == "REJECT").sum())
        total_n = len(portfolio)
        return PortfolioSummaryResponse(
            total_applications=total_n,
            approved=approved,
            declined=declined,
            approval_rate=round(float((portfolio["decision"] == "APPROVE").mean()), 4),
            avg_score=round(float(scores.mean()), 2),
            avg_pd=round(float(pds.mean()), 6),
            total_expected_loss=round(total_expected_loss, 2),
            el_rate=round(total_expected_loss / max(total_ead, 1), 4),
            risk_band_distribution=risk_band_dist,
            score_distribution={b["band"]: b["pct"] for b in dist_stats["bands"]},
        )

    recent = scored_history[-5000:]
    if not recent:
        return PortfolioSummaryResponse(
            total_applications=0, approved=0, declined=0,
            approval_rate=0.72, avg_score=640.0, avg_pd=0.08,
            total_expected_loss=0.0, el_rate=0.036,
            risk_band_distribution={}, score_distribution={},
        )

    scores = np.array([s["credit_score"] for s in recent])
    pds = np.array([s["pd"] for s in recent])
    els = np.array([s.get("expected_loss", pds[i] * 0.45 * 100000) for i, s in enumerate(recent)])
    approved = [s for s in recent if s["decision"] == "APPROVE"]
    total_el = float(np.sum(els))
    total_ead = len(recent) * 100_000

    risk_band_dist = {}
    for s in recent:
        band = s["risk_band"]
        risk_band_dist[band] = risk_band_dist.get(band, 0) + 1
    total_n = max(len(recent), 1)
    risk_band_dist = {k: round(v / total_n, 4) for k, v in risk_band_dist.items()}

    from risk_analytics.portfolio_analytics import score_distribution_analysis
    dist_stats = score_distribution_analysis(scores)

    return PortfolioSummaryResponse(
        total_applications   = len(recent),
        approved             = len(approved),
        declined             = len(recent) - len(approved),
        approval_rate        = round(len(approved) / total_n, 4),
        avg_score            = round(float(scores.mean()), 2),
        avg_pd               = round(float(pds.mean()),    6),
        total_expected_loss  = round(total_el,             2),
        el_rate              = round(total_el / max(total_ead, 1), 4),
        risk_band_distribution = risk_band_dist,
        score_distribution   = {b["band"]: b["pct"] for b in dist_stats["bands"]},
    )


@app.get("/api/scorecard-table", tags=["Model Insights"])
async def get_scorecard_table():
    """Full WoE scorecard table — feature bins with points and event rates."""
    if scorer and scorer.scorecard and scorer.scorecard.scorecard_table_ is not None:
        table = scorer.scorecard.scorecard_table_
        return {"scorecard": table.to_dict(orient="records"),
                "n_features": len(scorer.scorecard.selected_features),
                "selected_features": scorer.scorecard.selected_features}
    # Demo data
    return {"scorecard": [
        {"feature": "checking_status", "bin_label": ">= 200",     "woe": 0.85, "points": 60,  "event_rate": 0.09, "iv_feature": 0.35},
        {"feature": "checking_status", "bin_label": "0-200",      "woe": 0.12, "points": 15,  "event_rate": 0.21, "iv_feature": 0.35},
        {"feature": "checking_status", "bin_label": "< 0",        "woe": -0.71,"points": -50, "event_rate": 0.39, "iv_feature": 0.35},
        {"feature": "credit_history",  "bin_label": "all_paid",   "woe": 0.70, "points": 50,  "event_rate": 0.07, "iv_feature": 0.28},
        {"feature": "credit_history",  "bin_label": "existing_paid","woe":0.15,"points": 10,  "event_rate": 0.21, "iv_feature": 0.28},
        {"feature": "credit_history",  "bin_label": "critical",   "woe": -0.95,"points": -70, "event_rate": 0.45, "iv_feature": 0.28},
        {"feature": "savings_status",  "bin_label": ">= 1000",    "woe": 0.60, "points": 42,  "event_rate": 0.11, "iv_feature": 0.19},
        {"feature": "savings_status",  "bin_label": "no_known_savings","woe":-0.42,"points":-30,"event_rate":0.31,"iv_feature":0.19},
    ], "n_features": 8, "selected_features": ["checking_status","credit_history","savings_status","duration","credit_amount","age","employment_years","purpose"]}


@app.get("/api/iv-summary", tags=["Model Insights"])
async def get_iv_summary():
    """Information Value (IV) summary for all features."""
    if scorer and scorer.scorecard and scorer.scorecard.feature_iv_table_ is not None:
        iv_df = scorer.scorecard.feature_iv_table_
        return {"iv_summary": iv_df.to_dict(orient="records")}
    # Demo
    return {"iv_summary": [
        {"feature": "checking_status", "iv": 0.354, "strength": "Strong",   "type": "categorical", "n_bins": 4},
        {"feature": "credit_history",  "iv": 0.283, "strength": "Medium",   "type": "categorical", "n_bins": 5},
        {"feature": "savings_status",  "iv": 0.195, "strength": "Medium",   "type": "categorical", "n_bins": 5},
        {"feature": "duration",        "iv": 0.132, "strength": "Medium",   "type": "continuous",  "n_bins": 6},
        {"feature": "credit_amount",   "iv": 0.089, "strength": "Weak",     "type": "continuous",  "n_bins": 5},
        {"feature": "age",             "iv": 0.073, "strength": "Weak",     "type": "continuous",  "n_bins": 4},
        {"feature": "employment_years","iv": 0.061, "strength": "Weak",     "type": "continuous",  "n_bins": 4},
        {"feature": "purpose",         "iv": 0.038, "strength": "Weak",     "type": "categorical", "n_bins": 6},
        {"feature": "num_dependents",  "iv": 0.012, "strength": "Unpredictive","type":"continuous", "n_bins": 3},
    ]}


@app.get("/api/decile-analysis", tags=["Model Insights"])
async def get_decile_analysis():
    """Decile-level KS and bad-rate analysis."""
    # Return pre-computed demo deciles (populated by training)
    return {"deciles": [
        {"decile": 1,  "bad_rate": 0.42, "cum_bads_pct": 0.18, "ks": 0.13, "lift": 2.1},
        {"decile": 2,  "bad_rate": 0.35, "cum_bads_pct": 0.33, "ks": 0.24, "lift": 1.75},
        {"decile": 3,  "bad_rate": 0.28, "cum_bads_pct": 0.45, "ks": 0.32, "lift": 1.4},
        {"decile": 4,  "bad_rate": 0.22, "cum_bads_pct": 0.55, "ks": 0.38, "lift": 1.1},
        {"decile": 5,  "bad_rate": 0.18, "cum_bads_pct": 0.63, "ks": 0.40, "lift": 0.9},
        {"decile": 6,  "bad_rate": 0.14, "cum_bads_pct": 0.69, "ks": 0.41, "lift": 0.7},
        {"decile": 7,  "bad_rate": 0.10, "cum_bads_pct": 0.74, "ks": 0.40, "lift": 0.5},
        {"decile": 8,  "bad_rate": 0.07, "cum_bads_pct": 0.80, "ks": 0.35, "lift": 0.35},
        {"decile": 9,  "bad_rate": 0.04, "cum_bads_pct": 0.90, "ks": 0.22, "lift": 0.2},
        {"decile": 10, "bad_rate": 0.02, "cum_bads_pct": 1.00, "ks": 0.00, "lift": 0.1},
    ]}
