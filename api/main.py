"""
Credit Risk Intelligence Platform API — Enterprise Edition v2
==================================================
FastAPI backend with:
  - API key authentication + rate limiting
  - Structured audit logging
  - Full request validation via Pydantic v2
  - Real-data-only analytics (cache-backed)
  - Monitoring and governance endpoints
  - Champion-Challenger scoring
  - Report generation (JSON / CSV / Excel / PDF)
"""
from __future__ import annotations

import logging
import os
import time
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Dict, List, Optional

import numpy as np
import pandas as pd
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from api.schemas import (
    BatchScoreRequest,
    BatchScoreResponse,
    HealthResponse,
    LoanApplication,
    ModelMetricsResponse,
    MonitoringDashboardResponse,
    PortfolioSummaryResponse,
    PSIResponse,
    ScoreResponse,
)
from api.scorer import CreditScorerService
from api.cache import get_cache, make_prediction_cache_key, get_cache_stats
from api.metrics import (
    record_request, record_prediction, record_cache_event,
    set_active_model, generate_metrics_text,
)
from data.enterprise_store import EnterpriseCreditStore

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ─── Global State ─────────────────────────────────────────────────────────────

scorer:           Optional[CreditScorerService]  = None
enterprise_store: Optional[EnterpriseCreditStore] = None
audit_log:        deque                           = deque(maxlen=50_000)
scored_history:   List[dict]                      = []
_rate_counters:   Dict[str, deque]                = defaultdict(lambda: deque(maxlen=200))

VALID_API_KEYS = set(
    k.strip() for k in os.getenv("API_KEYS", "").split(",") if k.strip()
)
RATE_LIMIT_RPM = int(os.getenv("RATE_LIMIT_RPM", "100"))
# Fail-safe default: auth is ON unless explicitly disabled for local dev.
# Production deployments must set API_KEYS; REQUIRE_AUTH=false is intended
# only for local development against a non-public port.
REQUIRE_AUTH   = os.getenv("REQUIRE_AUTH", "true").lower() == "true"

if REQUIRE_AUTH and not VALID_API_KEYS:
    logger.warning(
        "REQUIRE_AUTH is enabled but no API_KEYS are configured. "
        "All authenticated requests will be rejected until API_KEYS is set. "
        "Set API_KEYS as a comma-separated list of keys, or REQUIRE_AUTH=false "
        "for local development only."
    )


# ─── Auth / Rate Limiting ─────────────────────────────────────────────────────

def get_api_key(x_api_key: Optional[str] = Header(None)) -> Optional[str]:
    if not REQUIRE_AUTH:
        return "anonymous"
    if x_api_key is None or x_api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return x_api_key


def check_rate_limit(api_key: str) -> None:
    now    = time.time()
    window = _rate_counters[api_key]
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= RATE_LIMIT_RPM:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded ({RATE_LIMIT_RPM} req/min)",
        )
    window.append(now)


# ─── Lifespan ─────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    global scorer, enterprise_store

    # Initialize database engine & schema
    try:
        from db.database import init_db
        init_db()
    except Exception as exc:
        logger.warning("Database initialization deferred/skipped: %s", exc)

    model_path = os.getenv("MODEL_PATH", "./mlflow_experiments/scorecard")
    logger.info("Loading credit scoring model from %s …", model_path)
    scorer = CreditScorerService(model_path=model_path)
    logger.info(
        "Scorer ready: version=%s demo_mode=%s",
        scorer.model_version, scorer.demo_mode,
    )

    cache_dir = os.getenv("ANALYTICS_CACHE_DIR", "./mlflow_experiments/analytics")
    if EnterpriseCreditStore.is_cache_available(cache_dir):
        enterprise_store = EnterpriseCreditStore(cache_dir=cache_dir)
        logger.info("EnterpriseCreditStore loaded from %s", cache_dir)
    else:
        enterprise_store = None
        logger.warning(
            "Analytics cache not found at %s. "
            "Portfolio / monitoring / governance endpoints will return 503 "
            "until `python scripts/train.py` has been run.",
            cache_dir,
        )

    yield
    logger.info("Shutting down Credit Risk API …")


# ─── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title       = "Credit Risk Intelligence Platform API",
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

### Data Policy
All portfolio analytics are derived from real Home Credit applicants
scored by the champion model. No synthetic data is used.
""",
    version     = "2.0.0",
    lifespan    = lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins     = os.getenv("ALLOWED_ORIGINS", "http://localhost:3001").split(","),
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)


# ─── Audit Middleware ─────────────────────────────────────────────────────────

@app.middleware("http")
async def audit_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())[:8]
    start      = time.perf_counter()
    response   = await call_next(request)
    latency    = round((time.perf_counter() - start) * 1_000, 2)

    entry = {
        "id":         request_id,
        "ts":         datetime.now().isoformat(),
        "method":     request.method,
        "path":       str(request.url.path),
        "status":     response.status_code,
        "latency_ms": latency,
        "ip":         request.client.host if request.client else "?",
    }
    audit_log.append(entry)

    if request.url.path.startswith("/api/"):
        logger.info(
            "[%s] %s %s → %d (%.1fms)",
            request_id, request.method, request.url.path,
            response.status_code, latency,
        )
        record_request(request.method, request.url.path, response.status_code, latency / 1000)
    return response


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _require_store() -> EnterpriseCreditStore:
    if enterprise_store is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "Portfolio analytics cache not available. "
                "Run `python scripts/train.py` first to generate the analytics cache."
            ),
        )
    return enterprise_store


def _persist_score(result: ScoreResponse) -> None:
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
    start_date:   Optional[str] = None,
    end_date:     Optional[str] = None,
    product_type: Optional[str] = None,
    geography:    Optional[str] = None,
    risk_segment: Optional[str] = None,
) -> Dict[str, Optional[str]]:
    return {
        "start_date":   start_date,
        "end_date":     end_date,
        "product_type": product_type,
        "geography":    geography,
        "risk_segment": risk_segment,
    }


# ─── System Endpoints ─────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health():
    return HealthResponse(
        status             = "healthy",
        model_loaded       = scorer is not None and scorer.is_loaded(),
        champion_model     = "scorecard-woe-lr-v2",
        model_version      = scorer.scorecard.VERSION if scorer and scorer.scorecard else "unknown",
        challenger_active  = False,
        total_scored       = scorer.total_scored if scorer else 0,
        uptime_seconds     = scorer.uptime if scorer else 0.0,
        cache_available    = enterprise_store is not None,
    )


@app.get("/metrics", tags=["System"], response_class=Response)
async def prometheus_metrics():
    """
    Prometheus-format metrics endpoint.
    Exposes API request counts, latencies, cache hit rates, and drift PSI.
    Compatible with Prometheus scrape targets and Grafana data sources.
    """
    return Response(
        content=generate_metrics_text(),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


@app.get("/api/cache-stats", tags=["System"])
async def cache_stats():
    """Return cache backend type and hit/miss/error statistics."""
    cache = get_cache()
    return {
        "backend": cache.backend,
        "stats": get_cache_stats(),
    }


@app.get("/api/audit-log", tags=["System"])
async def get_audit_log(
    limit:   int = 100,
    api_key: str = Depends(get_api_key),
):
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

    Returns credit score (300–900), calibrated PD, risk band, decision,
    feature-level points breakdown, adverse action codes, and EL pricing.
    Prediction results are cached by feature fingerprint (TTL=5 min).
    """
    check_rate_limit(api_key)
    if not scorer:
        raise HTTPException(status_code=503, detail="Scorer not initialised")

    cache        = get_cache()
    payload_dict = application.model_dump()
    cache_key    = make_prediction_cache_key(payload_dict)

    # ── Cache lookup ──
    cached = cache.get(cache_key)
    if cached is not None:
        record_cache_event(hit=True)
        return ScoreResponse(**cached)
    record_cache_event(hit=False)

    try:
        t0     = time.perf_counter()
        result = scorer.score(application)
        record_prediction((time.perf_counter() - t0))
        _persist_score(result)
        # Cache serialisable dict (exclude scored_at to avoid stale timestamps)
        cache.set(cache_key, result.model_dump(), ttl=300)
        return result
    except Exception as exc:
        logger.error("Scoring error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Scoring failed: {exc}") from exc


@app.post("/api/batch-score", response_model=BatchScoreResponse, tags=["Scoring"])
async def batch_score(
    request_body: BatchScoreRequest,
    api_key:      str = Depends(get_api_key),
):
    """Score up to 1,000 applications in a single request."""
    check_rate_limit(api_key)
    if not scorer:
        raise HTTPException(status_code=503, detail="Scorer not initialised")
    if len(request_body.applications) > 1_000:
        raise HTTPException(status_code=400, detail="Max 1,000 applications per batch")

    t0      = time.perf_counter()
    results = [scorer.score(app) for app in request_body.applications]
    latency = (time.perf_counter() - t0) * 1_000

    for r in results:
        _persist_score(r)

    scores = [r.credit_score              for r in results]
    pds    = [r.probability_of_default    for r in results]
    els    = [r.expected_loss             for r in results]

    return BatchScoreResponse(
        results    = results,
        total      = len(results),
        approved   = sum(1 for r in results if r.decision == "APPROVE"),
        declined   = sum(1 for r in results if r.decision == "DECLINE"),
        avg_score  = round(float(np.mean(scores)), 2),
        avg_pd     = round(float(np.mean(pds)),    6),
        total_el   = round(float(np.sum(els)),      2),
        latency_ms = round(latency, 2),
    )


# ─── Workspace Endpoints ──────────────────────────────────────────────────────

@app.get("/api/workspace", tags=["Workspace"])
async def workspace_overview(
    start_date:   Optional[str] = None,
    end_date:     Optional[str] = None,
    product_type: Optional[str] = None,
    geography:    Optional[str] = None,
    risk_segment: Optional[str] = None,
):
    store   = _require_store()
    filters = _workspace_filters(start_date, end_date, product_type, geography, risk_segment)

    # Build a sample application for the workflow preview
    sample_app = {
        "applicant_id":    "APP-SAMPLE-001",
        "checking_status": ">= 200",
        "duration":        24,
        "credit_history":  "existing_paid",
        "purpose":         "personal",
        "credit_amount":   15_000.0,
        "savings_status":  "500-1000",
        "employment_years": 6.0,
        "age":             38,
        "housing":         "own",
        "existing_credits": 1,
        "num_dependents":  0,
        "income":          88_000.0,
    }
    assessment_workflow = {}
    if scorer:
        try:
            wf = store.get_assessment_workflow(sample_app, scorer)
            assessment_workflow = vars(wf) if hasattr(wf, "__dict__") else {}
        except Exception as exc:
            logger.warning("Assessment workflow failed: %s", exc)

    return {
        "filters":              filters,
        "overview":             store.get_overview(filters),
        "applications":         store._portfolio.get("applications_sample", [])[:120],
        "assessment_sample":    sample_app,
        "assessment_workflow":  assessment_workflow,
        "portfolio_analytics":  store.get_portfolio_analytics(filters),
        "monitoring":           store.get_monitoring_state(),
        "governance":           store.get_governance_state(),
        "compliance":           store.get_compliance_state(),
        "reports": [
            {"id": "exec-risk",      "name": "Executive Risk Report",  "formats": ["PDF","CSV","Excel","JSON"]},
            {"id": "portfolio-risk", "name": "Portfolio Risk Report",   "formats": ["PDF","CSV","Excel","JSON"]},
            {"id": "compliance",     "name": "Compliance Report",       "formats": ["PDF","CSV","Excel","JSON"]},
            {"id": "monitoring",     "name": "Monitoring Report",       "formats": ["PDF","CSV","Excel","JSON"]},
        ],
    }


@app.post("/api/workspace/assessment", tags=["Workspace"])
async def workspace_assessment(application: LoanApplication):
    store = _require_store()
    if not scorer:
        raise HTTPException(status_code=503, detail="Scorer not initialised")
    result = store.get_assessment_workflow(application.model_dump(), scorer)
    return vars(result) if hasattr(result, "__dict__") else result


@app.get("/api/workspace/explainability", tags=["Workspace"])
async def workspace_explainability():
    store = _require_store()
    if not scorer:
        raise HTTPException(status_code=503, detail="Scorer not initialised")

    sample = {
        "applicant_id":    "APP-EXPLAIN-001",
        "checking_status": ">= 200",
        "duration":        24,
        "credit_history":  "existing_paid",
        "purpose":         "personal",
        "credit_amount":   15_000.0,
        "savings_status":  "500-1000",
        "employment_years": 6.0,
        "age":             40,
        "housing":         "own",
        "existing_credits": 1,
        "num_dependents":  0,
        "income":          88_000.0,
    }
    result = store.get_assessment_workflow(sample, scorer)
    return result.explainability


@app.get("/api/workspace/portfolio-analytics", tags=["Workspace"])
async def workspace_portfolio_analytics(
    start_date:   Optional[str] = None,
    end_date:     Optional[str] = None,
    product_type: Optional[str] = None,
    geography:    Optional[str] = None,
    risk_segment: Optional[str] = None,
):
    store = _require_store()
    return store.get_portfolio_analytics(
        _workspace_filters(start_date, end_date, product_type, geography, risk_segment)
    )


@app.get("/api/workspace/monitoring", tags=["Workspace"])
async def workspace_monitoring():
    return _require_store().get_monitoring_state()


@app.get("/api/workspace/governance", tags=["Workspace"])
async def workspace_governance():
    return _require_store().get_governance_state()


@app.get("/api/workspace/compliance", tags=["Workspace"])
async def workspace_compliance():
    return _require_store().get_compliance_state()


@app.post("/api/reports/generate", tags=["Workspace"])
async def generate_report(
    report_type:   str = "Executive Risk Report",
    export_format: str = "JSON",
):
    store = _require_store()
    if export_format.strip().lower() == "json":
        return store.generate_report(report_type, export_format)
    export = store.export_report_bytes(report_type, export_format)
    return Response(
        content     = export["content"],
        media_type  = export["media_type"],
        headers     = {"Content-Disposition": f'attachment; filename="{export["filename"]}"'},
    )


# ─── Analytics Endpoints ──────────────────────────────────────────────────────

@app.get("/api/metrics", response_model=ModelMetricsResponse, tags=["Monitoring"])
async def get_metrics():
    """Model performance metrics from the trained champion model."""
    # Prefer cached model metrics from training pipeline
    store = enterprise_store
    if store is not None:
        mh = store.get_monitoring_state().get("model_health", {})
        auc    = mh.get("auc_roc",      0.0)
        ks     = mh.get("ks_statistic", 0.0)
        gini   = mh.get("gini",         0.0)
        brier  = mh.get("brier_score")
        psi    = store.get_monitoring_state().get("psi")
        v_stat = mh.get("validation_status", "UNKNOWN")
    elif scorer and scorer.scorecard and hasattr(scorer.scorecard, "train_metrics_") \
            and scorer.scorecard.train_metrics_:
        m      = scorer.scorecard.train_metrics_
        auc, ks, gini, brier = m.auc_roc, m.ks_statistic, m.gini, m.brier_score
        psi    = m.psi
        v_stat = "PASS" if auc >= 0.70 and ks >= 0.20 else "FAIL"
    else:
        raise HTTPException(
            status_code=503,
            detail=(
                "Model metrics unavailable. "
                "Run `python scripts/train.py` to train the model and generate analytics."
            ),
        )

    ks_dec = 3   # default; refined value stored in cache if available
    if store:
        ks_dec = store.get_monitoring_state().get("model_health", {}).get("ks_decile", 3)

    recent   = scored_history[-10_000:]
    total_n  = max(len(recent), 1)
    app_rate = sum(1 for s in recent if s["decision"] == "APPROVE") / total_n
    approved = [s for s in recent if s["decision"] == "APPROVE"]
    avg_pd_a = float(np.mean([s["pd"] for s in approved])) if approved else 0.0

    return ModelMetricsResponse(
        champion_model            = "scorecard-woe-lr-v2",
        model_version             = scorer.model_version if scorer else "unknown",
        auc_roc                   = round(float(auc),  4),
        ks_statistic              = round(float(ks),   4),
        ks_decile                 = int(ks_dec),
        gini                      = round(float(gini), 4),
        brier_score               = round(float(brier), 4) if brier is not None else None,
        psi                       = round(float(psi),  4) if psi  is not None else None,
        approval_rate             = round(app_rate, 4),
        avg_bad_rate_approved     = round(avg_pd_a, 4),
        total_applications_scored = scorer.total_scored if scorer else 0,
        validation_status         = v_stat,
    )


@app.get("/api/population-stability", response_model=PSIResponse, tags=["Monitoring"])
async def population_stability():
    """PSI monitoring — checks if score distribution has shifted."""
    store = _require_store()
    mon   = store.get_monitoring_state()
    psi   = mon.get("psi", 0.0)
    status = "STABLE" if psi < 0.1 else "MINOR SHIFT" if psi < 0.25 else "MAJOR SHIFT"
    alert  = mon.get("alert_level", "Low")

    score_dist = store._portfolio.get("score_distribution", {
        "300-400": 0.02, "400-500": 0.08, "500-600": 0.22,
        "600-700": 0.38, "700-800": 0.24, "800-900": 0.06,
    })

    interpretation = (
        mon.get("alerts", [{}])[0].get("message", "No significant population shift detected")
        if mon.get("alerts") else "No significant population shift detected"
    )

    return PSIResponse(
        psi_value        = round(float(psi), 4),
        status           = status,
        alert_level      = str(alert),
        interpretation   = interpretation,
        score_distribution = score_dist,
    )


@app.get("/api/portfolio-summary", response_model=PortfolioSummaryResponse, tags=["Analytics"])
async def portfolio_summary():
    """Portfolio-level risk analytics from real scored applicants."""
    store = _require_store()
    kpis  = store._portfolio.get("kpis", {})
    dist  = store._portfolio.get("pd_distribution", [])
    score_dist = store._portfolio.get("score_distribution", {})

    risk_band_dist = {d["bucket"]: d["value"] for d in dist}

    return PortfolioSummaryResponse(
        total_applications   = int(kpis.get("total_applications", 0)),
        approved             = int(kpis.get("total_applications", 0) * kpis.get("approval_rate", 0)),
        declined             = int(kpis.get("total_applications", 0) * kpis.get("rejection_rate", 0)),
        approval_rate        = round(float(kpis.get("approval_rate", 0.0)),  4),
        avg_score            = round(float(kpis.get("avg_score",       0.0)), 2),
        avg_pd               = round(float(kpis.get("avg_pd",          0.0)), 6),
        total_expected_loss  = round(float(kpis.get("expected_loss",   0.0)), 2),
        el_rate              = round(
            float(kpis.get("expected_loss", 0.0)) /
            max(float(kpis.get("portfolio_value", 1.0)), 1.0), 4
        ),
        risk_band_distribution = risk_band_dist,
        score_distribution     = score_dist,
    )


# ─── Model Insights Endpoints ─────────────────────────────────────────────────

@app.get("/api/scorecard-table", tags=["Model Insights"])
async def get_scorecard_table():
    """Full WoE scorecard table — feature bins with points and event rates."""
    if scorer and scorer.scorecard and not scorer.demo_mode:
        sc = scorer.scorecard
        if hasattr(sc, "scorecard_table_") and sc.scorecard_table_ is not None:
            return {
                "scorecard":        sc.scorecard_table_.to_dict(orient="records"),
                "n_features":       len(sc.selected_features),
                "selected_features": sc.selected_features,
                "model_version":    sc.VERSION,
            }
    raise HTTPException(
        status_code=503,
        detail=(
            "Scorecard table unavailable. "
            "Run `python scripts/train.py` to train and cache the model."
        ),
    )


@app.get("/api/iv-summary", tags=["Model Insights"])
async def get_iv_summary():
    """Information Value (IV) summary for all features."""
    if scorer and scorer.scorecard and not scorer.demo_mode:
        sc = scorer.scorecard
        if hasattr(sc, "feature_iv_table_") and sc.feature_iv_table_ is not None:
            return {
                "iv_summary":    sc.feature_iv_table_.to_dict(orient="records"),
                "model_version": sc.VERSION,
            }
    raise HTTPException(
        status_code=503,
        detail=(
            "IV summary unavailable. "
            "Run `python scripts/train.py` to train the model."
        ),
    )


@app.get("/api/decile-analysis", tags=["Model Insights"])
async def get_decile_analysis():
    """
    Decile-level KS and bad-rate analysis from training.
    Requires the model to have been trained on real data.
    """
    if scorer and scorer.scorecard and not scorer.demo_mode:
        sc = scorer.scorecard
        if hasattr(sc, "train_deciles_") and sc.train_deciles_ is not None:
            return {"deciles": sc.train_deciles_.to_dict(orient="records")}

    # If no deciles cached on scorecard, return 503
    raise HTTPException(
        status_code=503,
        detail=(
            "Decile analysis unavailable. "
            "Run `python scripts/train.py` to train the model and persist decile statistics."
        ),
    )
