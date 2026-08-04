"""
Credit Scoring Inference Service — Production
==============================================
Wraps a trained CreditScorecard for real-time inference.

Model loading policy:
  - Loads the trained scorecard from mlflow_experiments/scorecard/scorecard.pkl
  - If model is absent, raises RuntimeError — no demo fallback in production
  - A lightweight rule-based fallback is provided ONLY for development/testing
    when ALLOW_DEMO_MODE=true is explicitly set in the environment.

The demo fallback is clearly labelled and must never be used in production.
"""
from __future__ import annotations

import logging
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from api.schemas import (
    AdverseActionCode,
    FeaturePoint,
    LoanApplication,
    ScoreResponse,
)

logger = logging.getLogger(__name__)

# Explicitly opt-in to demo mode for local development / CI
_ALLOW_DEMO = os.getenv("ALLOW_DEMO_MODE", "false").lower() == "true"


# ─── Risk band / PD tier tables ──────────────────────────────────────────────

_RISK_BANDS = [
    (750, 900, "A — Excellent",  "APPROVE",  500_000),
    (700, 750, "B — Good",       "APPROVE",  300_000),
    (650, 700, "C — Fair",       "APPROVE",  150_000),
    (550, 650, "D — Poor",       "APPROVE",   50_000),
    (300, 550, "E — Very Poor",  "DECLINE",        0),
]

_PD_TIERS = [
    (0.00, 0.02, "Prime"),
    (0.02, 0.05, "Near-Prime"),
    (0.05, 0.10, "Sub-Prime"),
    (0.10, 0.20, "High-Risk"),
    (0.20, 1.00, "Decline"),
]


def _get_band(score: int):
    for lo, hi, band, decision, limit in _RISK_BANDS:
        if lo <= score <= hi:
            return band, decision, limit
    return "E — Very Poor", "DECLINE", 0


def _get_pd_tier(pd_val: float) -> str:
    for lo, hi, tier in _PD_TIERS:
        if lo <= pd_val < hi:
            return tier
    return "Decline"


# ─── Development-only rule-based scorecard ────────────────────────────────────

class _DevScorecard:
    """
    Deterministic rule-based scorecard for development / CI use only.
    Activated only when ALLOW_DEMO_MODE=true.
    NOT suitable for production — outputs are approximate heuristics.
    """

    VERSION = "dev-rules-v1"

    # WoE lookup tables (approximate values matching German Credit dataset)
    _CHECKING = {">= 200": 60, "0-200": 15, "< 0": -50, "no_checking": -34}
    _HISTORY  = {"all_paid": 50, "existing_paid": 10, "no_credits": -7,
                 "delayed_previously": -39, "critical": -67}
    _SAVINGS  = {">= 1000": 43, "500-1000": 21, "100-500": 4, "< 100": -18,
                 "no_known_savings": -30}

    def explain_score(self, row: pd.Series) -> dict:
        checking   = str(row.get("checking_status", "0-200"))
        history    = str(row.get("credit_history",  "existing_paid"))
        savings    = str(row.get("savings_status",  "100-500"))
        duration   = float(row.get("duration", 24))
        amount     = float(row.get("credit_amount", 10_000))
        employment = float(row.get("employment_years", 4))
        income     = float(row.get("income") or 60_000)

        pts = 600
        pts += self._CHECKING.get(checking, -34)
        pts += self._HISTORY.get(history, -7)
        pts += self._SAVINGS.get(savings, 4)
        pts += 22 if duration <= 12 else 14 if duration <= 24 else -4 if duration <= 36 else -21 if duration <= 48 else -46
        pts += 18 if amount < 15_000 else 6 if amount < 30_000 else -15 if amount < 50_000 else -28
        pts += 15 if employment >= 7 else 7 if employment >= 4 else -8
        pts += 10 if income >= 80_000 else 5 if income >= 50_000 else -8

        score   = int(np.clip(pts, 300, 900))
        pd_val  = float(np.clip((750 - score) / 1_600 + 0.02, 0.01, 0.45))
        band, decision, limit = _get_band(score)
        tier    = _get_pd_tier(pd_val)
        el      = pd_val * 0.45 * max(limit, 50_000)
        rate    = round({"Prime": 0.08, "Near-Prime": 0.12, "Sub-Prime": 0.18,
                          "High-Risk": 0.24}.get(tier, 0.35) + el / max(limit, 50_000), 4)

        feature_points = [
            {"feature": "checking_status", "value": checking, "woe": 0.85,
             "points": self._CHECKING.get(checking, -34),
             "impact": "positive" if self._CHECKING.get(checking, -34) >= 0 else "negative",
             "iv": 0.354, "bin_label": checking},
            {"feature": "credit_history",  "value": history,  "woe": 0.70,
             "points": self._HISTORY.get(history, -7),
             "impact": "positive" if self._HISTORY.get(history, -7) >= 0 else "negative",
             "iv": 0.283, "bin_label": history},
            {"feature": "savings_status",  "value": savings,  "woe": 0.60,
             "points": self._SAVINGS.get(savings, 4),
             "impact": "positive" if self._SAVINGS.get(savings, 4) >= 0 else "negative",
             "iv": 0.195, "bin_label": savings},
            {"feature": "duration",        "value": str(duration),
             "woe": -0.05,
             "points": 22 if duration <= 12 else 14 if duration <= 24 else -46,
             "impact": "positive" if duration <= 24 else "negative",
             "iv": 0.132, "bin_label": str(int(duration))},
            {"feature": "credit_amount",   "value": str(int(amount)),
             "woe": -0.22,
             "points": 18 if amount < 15_000 else 6 if amount < 30_000 else -28,
             "impact": "positive" if amount < 30_000 else "negative",
             "iv": 0.089, "bin_label": str(int(amount))},
        ]
        feature_points.sort(key=lambda x: abs(x["points"]), reverse=True)

        adverse = [
            {"rank": i + 1, "reason_code": f"AA-{i+1:02d}",
             "feature": fp["feature"],
             "description": f"{fp['feature'].replace('_', ' ').title()} adversely impacted score",
             "points_impact": fp["points"]}
            for i, fp in enumerate([x for x in feature_points if x["points"] < 0][:4])
        ]

        return {
            "credit_score":             score,
            "probability_of_default":   round(pd_val, 6),
            "risk_band":                band,
            "risk_tier":                tier,
            "decision":                 decision,
            "recommended_credit_limit": limit,
            "offered_interest_rate":    rate,
            "expected_loss":            round(el, 2),
            "economic_capital":         round(el * 8, 2),
            "feature_points":           feature_points,
            "adverse_action_codes":     adverse,
            "base_score_contribution":  600,
            "model_version":            self.VERSION,
            "scored_at":                datetime.now().isoformat(),
        }


# ─── Production scorer service ────────────────────────────────────────────────

class CreditScorerService:
    """
    Production inference wrapper around a trained CreditScorecard.

    Lifecycle:
      1. Attempts to load trained model from model_path.
      2. If model is absent AND ALLOW_DEMO_MODE=true → uses _DevScorecard.
      3. If model is absent AND ALLOW_DEMO_MODE=false → raises RuntimeError.

    The demo scorecard is clearly flagged in all responses via model_version.
    """

    def __init__(self, model_path: str = "mlflow_experiments/scorecard"):
        self.model_path    = model_path
        self.scorecard     = None
        self.demo_mode     = False
        self.total_scored  = 0
        self._start_time   = time.time()
        self._load_model()

    # ── Model loading ─────────────────────────────────────────────────────

    def _load_model(self) -> None:
        pkl = Path(self.model_path) / "scorecard.pkl"

        if pkl.exists():
            try:
                from models.scorecard import CreditScorecard
                self.scorecard = CreditScorecard.load(self.model_path)
                logger.info(
                    "Scorecard v%s loaded from %s",
                    self.scorecard.VERSION, self.model_path,
                )
                return
            except Exception as exc:
                logger.error("Model load failed: %s", exc, exc_info=True)
                if not _ALLOW_DEMO:
                    raise RuntimeError(
                        f"Failed to load trained scorecard from {pkl}: {exc}\n"
                        "Set ALLOW_DEMO_MODE=true to use the development fallback."
                    ) from exc
                logger.warning(
                    "Model load failed — falling back to dev scorecard "
                    "(ALLOW_DEMO_MODE=true). NOT suitable for production."
                )
        else:
            if not _ALLOW_DEMO:
                raise RuntimeError(
                    f"Trained scorecard not found at {pkl}.\n"
                    "Run: python scripts/train.py\n"
                    "Or set ALLOW_DEMO_MODE=true to use the development fallback."
                )
            logger.warning(
                "Trained model not found at %s. Starting in dev mode "
                "(ALLOW_DEMO_MODE=true). NOT suitable for production.",
                pkl,
            )

        # Reached only when ALLOW_DEMO_MODE=true
        self.demo_mode = True
        self.scorecard = _DevScorecard()

    # ── Public interface ──────────────────────────────────────────────────

    @property
    def model_version(self) -> str:
        return getattr(self.scorecard, "VERSION", "unknown")

    def is_loaded(self) -> bool:
        return self.scorecard is not None

    @property
    def uptime(self) -> float:
        return round(time.time() - self._start_time, 1)

    # ── Scoring ───────────────────────────────────────────────────────────

    def score(self, app: LoanApplication) -> ScoreResponse:
        """Score a single loan application using the trained (or dev) scorecard."""
        t0 = time.perf_counter()

        if self.demo_mode:
            # Dev fallback operates directly on LoanApplication fields.
            row = pd.Series(app.model_dump())
        else:
            # Trained CreditScorecard expects the raw Home Credit feature
            # space. Translate the public API schema into that space.
            from api.feature_adapter import loan_application_to_feature_row
            row = loan_application_to_feature_row(app.model_dump())

        try:
            explanation = self.scorecard.explain_score(row)
        except Exception as exc:
            logger.error("Scoring error for %s: %s", app.applicant_id, exc, exc_info=True)
            raise RuntimeError(f"Scoring failed for {app.applicant_id}: {exc}") from exc

        self.total_scored += 1
        latency_ms = round((time.perf_counter() - t0) * 1_000, 2)

        feature_points = [
            FeaturePoint(
                feature   = fp["feature"],
                value     = str(fp.get("value", "")),
                bin_label = str(fp.get("bin_label", "")),
                woe       = round(float(fp.get("woe", 0.0)), 4),
                points    = int(fp.get("points", 0)),
                impact    = fp.get("impact", "neutral"),
                iv        = float(fp["iv"]) if fp.get("iv") is not None else None,
            )
            for fp in explanation.get("feature_points", [])
        ]

        adverse_codes = [
            AdverseActionCode(
                rank          = int(aa.get("rank", i + 1)),
                reason_code   = str(aa.get("reason_code", f"AA-{i+1:02d}")),
                feature       = str(aa.get("feature", "")),
                description   = str(aa.get("description", "")),
                points_impact = int(aa.get("points_impact", 0)),
            )
            for i, aa in enumerate(explanation.get("adverse_action_codes", []))
        ]

        return ScoreResponse(
            applicant_id             = app.applicant_id,
            credit_score             = int(explanation["credit_score"]),
            probability_of_default   = round(float(explanation["probability_of_default"]), 6),
            risk_band                = str(explanation["risk_band"]),
            risk_tier                = str(explanation.get("risk_tier", "")),
            decision                 = str(explanation["decision"]),
            recommended_credit_limit = int(explanation.get("recommended_credit_limit", 0)),
            offered_interest_rate    = round(float(explanation.get("offered_interest_rate", 0.0)), 4),
            expected_loss            = round(float(explanation.get("expected_loss", 0.0)), 2),
            economic_capital         = round(float(explanation.get("economic_capital", 0.0)), 2),
            feature_points           = feature_points,
            adverse_action_codes     = adverse_codes,
            base_score_contribution  = int(explanation.get("base_score_contribution", 600)),
            model_used               = "dev-scorecard" if self.demo_mode else "scorecard",
            model_version            = self.model_version,
            latency_ms               = latency_ms,
            scored_at                = datetime.now().isoformat(),
        )

    def score_batch(self, apps: list) -> list:
        return [self.score(app) for app in apps]

    def health(self) -> dict:
        return {
            "status":         "healthy",
            "model_loaded":   self.scorecard is not None,
            "demo_mode":      self.demo_mode,
            "model_version":  self.model_version,
            "total_scored":   self.total_scored,
            "uptime_seconds": self.uptime,
        }
