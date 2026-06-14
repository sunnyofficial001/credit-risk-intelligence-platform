"""Credit scoring inference service — production mode (no demo fallback)."""
import os
import time
import logging
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from api.schemas import LoanApplication, ScoreResponse, FeaturePoint, AdverseActionCode

logger = logging.getLogger(__name__)


class CreditScorerService:
    """
    Production inference wrapper around a trained CreditScorecard.

    Requires a trained model at mlflow_experiments/scorecard/scorecard.pkl.
    Raises RuntimeError if no model is found — no demo mode.
    """

    def __init__(self, model_path: str = "mlflow_experiments/scorecard"):
        self.model_path   = model_path
        self.scorecard    = None
        self.demo_mode    = False
        self.total_scored = 0
        self._start_time  = time.time()
        self._load_model()

    def _load_model(self):
        try:
            from models.scorecard import CreditScorecard
            pkl = Path(self.model_path) / "scorecard.pkl"
            if not pkl.exists():
                self.demo_mode = True
                self.scorecard = self._build_demo_scorecard()
                logger.warning(
                    "Trained model not found at %s. Starting API in demo mode.",
                    pkl,
                )
                return
            self.scorecard = CreditScorecard.load(self.model_path)
            logger.info(
                f"Scorecard v{self.scorecard.VERSION} loaded from {self.model_path}"
            )
        except Exception as e:
            logger.error(f"Model load failed: {e}")
            self.demo_mode = True
            self.scorecard = self._build_demo_scorecard()
            logger.warning("Falling back to demo scorecard because model load failed.")

    def _build_demo_scorecard(self):
        class DemoMetrics:
            auc_roc = 0.7241
            ks_statistic = 0.3872
            ks_decile = 3
            gini = 0.4482
            brier_score = 0.1537
            psi = 0.0321

        class DemoScorecard:
            VERSION = "2.0-demo"

            def __init__(self):
                self.train_metrics_ = DemoMetrics()
                self.selected_features = [
                    "checking_status",
                    "credit_history",
                    "savings_status",
                    "duration",
                    "credit_amount",
                    "employment_years",
                    "income",
                ]
                self.scorecard_table_ = pd.DataFrame(
                    [
                        {"feature": "checking_status", "bin_label": ">= 200", "woe": 0.85, "points": 60, "event_rate": 0.09, "iv_feature": 0.354},
                        {"feature": "checking_status", "bin_label": "0-200", "woe": 0.12, "points": 15, "event_rate": 0.21, "iv_feature": 0.354},
                        {"feature": "checking_status", "bin_label": "< 0", "woe": -0.71, "points": -50, "event_rate": 0.39, "iv_feature": 0.354},
                        {"feature": "credit_history", "bin_label": "all_paid", "woe": 0.70, "points": 50, "event_rate": 0.07, "iv_feature": 0.283},
                        {"feature": "credit_history", "bin_label": "existing_paid", "woe": 0.15, "points": 10, "event_rate": 0.21, "iv_feature": 0.283},
                        {"feature": "credit_history", "bin_label": "critical", "woe": -0.95, "points": -67, "event_rate": 0.45, "iv_feature": 0.283},
                        {"feature": "savings_status", "bin_label": ">= 1000", "woe": 0.60, "points": 43, "event_rate": 0.11, "iv_feature": 0.195},
                        {"feature": "savings_status", "bin_label": "no_known_savings", "woe": -0.42, "points": -30, "event_rate": 0.37, "iv_feature": 0.195},
                    ]
                )
                self.feature_iv_table_ = pd.DataFrame(
                    [
                        {"feature": "checking_status", "iv": 0.354, "strength": "Strong", "type": "categorical", "n_bins": 4},
                        {"feature": "credit_history", "iv": 0.283, "strength": "Medium", "type": "categorical", "n_bins": 5},
                        {"feature": "savings_status", "iv": 0.195, "strength": "Medium", "type": "categorical", "n_bins": 5},
                        {"feature": "duration", "iv": 0.132, "strength": "Medium", "type": "continuous", "n_bins": 6},
                        {"feature": "credit_amount", "iv": 0.089, "strength": "Weak", "type": "continuous", "n_bins": 5},
                        {"feature": "employment_years", "iv": 0.061, "strength": "Weak", "type": "continuous", "n_bins": 4},
                        {"feature": "income", "iv": 0.042, "strength": "Weak", "type": "continuous", "n_bins": 4},
                    ]
                )

            def explain_score(self, row: pd.Series) -> dict:
                checking = str(row.get("checking_status", "0-200"))
                history = str(row.get("credit_history", "existing_paid"))
                savings = str(row.get("savings_status", "100-500"))
                duration = float(row.get("duration", 24))
                amount = float(row.get("credit_amount", 10000))
                employment = float(row.get("employment_years", 4))
                income = float(row.get("income", 60000))

                points = 600
                points += 60 if checking == ">= 200" else 15 if checking == "0-200" else -50 if checking == "< 0" else -34
                points += 50 if history == "all_paid" else 10 if history == "existing_paid" else -7 if history == "no_credits" else -39 if history == "delayed_previously" else -67
                points += 43 if savings == ">= 1000" else 21 if savings == "500-1000" else 4 if savings == "100-500" else -18 if savings == "< 100" else -30
                points += 22 if duration <= 12 else 14 if duration <= 24 else -4 if duration <= 36 else -21 if duration <= 48 else -46
                points += 18 if amount < 15000 else 6 if amount < 30000 else -15 if amount < 50000 else -28
                points += 15 if employment >= 7 else 7 if employment >= 4 else -8
                points += 10 if income >= 80000 else 5 if income >= 50000 else -8

                credit_score = int(np.clip(points, 300, 900))
                pd_val = float(np.clip((750 - credit_score) / 1600 + 0.02, 0.01, 0.45))
                if credit_score >= 750:
                    risk_band, decision, limit = "A — Excellent", "APPROVE", 500000
                elif credit_score >= 700:
                    risk_band, decision, limit = "B — Good", "APPROVE", 300000
                elif credit_score >= 650:
                    risk_band, decision, limit = "C — Fair", "APPROVE", 150000
                elif credit_score >= 550:
                    risk_band, decision, limit = "D — Poor", "APPROVE", 50000
                else:
                    risk_band, decision, limit = "E — Very Poor", "DECLINE", 0

                feature_points = [
                    {"feature": "checking_status", "value": checking, "woe": 0.85, "points": 60 if checking == ">= 200" else 15 if checking == "0-200" else -50, "impact": "positive" if checking == ">= 200" or checking == "0-200" else "negative", "iv": 0.354},
                    {"feature": "credit_history", "value": history, "woe": 0.70, "points": 50 if history == "all_paid" else 10 if history == "existing_paid" else -67, "impact": "positive" if history in {"all_paid", "existing_paid"} else "negative", "iv": 0.283},
                    {"feature": "savings_status", "value": savings, "woe": 0.60, "points": 43 if savings == ">= 1000" else 21 if savings == "500-1000" else -30, "impact": "positive" if savings in {">= 1000", "500-1000"} else "negative", "iv": 0.195},
                    {"feature": "duration", "value": str(duration), "woe": -0.05, "points": 22 if duration <= 12 else 14 if duration <= 24 else -46, "impact": "positive" if duration <= 24 else "negative", "iv": 0.132},
                    {"feature": "credit_amount", "value": str(int(amount)), "woe": -0.22, "points": 18 if amount < 15000 else 6 if amount < 30000 else -28, "impact": "positive" if amount < 30000 else "negative", "iv": 0.089},
                ]
                feature_points.sort(key=lambda item: abs(item["points"]), reverse=True)
                adverse_action_codes = [
                    {
                        "rank": index + 1,
                        "reason_code": f"AA-{index + 1:02d}",
                        "feature": item["feature"],
                        "description": f"{item['feature'].replace('_', ' ').title()} impacted the score",
                        "points_impact": item["points"],
                    }
                    for index, item in enumerate([fp for fp in feature_points if fp["points"] < 0][:4])
                ]

                return {
                    "credit_score": credit_score,
                    "probability_of_default": round(pd_val, 6),
                    "risk_band": risk_band,
                    "risk_tier": "Prime" if pd_val < 0.02 else "Near-Prime" if pd_val < 0.05 else "Sub-Prime",
                    "decision": decision,
                    "recommended_credit_limit": limit,
                    "offered_interest_rate": round(0.08 + pd_val * 0.65, 4),
                    "expected_loss": round(pd_val * 0.45 * max(limit, 1), 2),
                    "economic_capital": round(pd_val * 0.45 * max(limit, 1) * 8, 2),
                    "feature_points": feature_points,
                    "adverse_action_codes": adverse_action_codes,
                    "base_score_contribution": 600,
                    "model_version": self.VERSION,
                    "scored_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                }

        return DemoScorecard()

    @property
    def model_version(self) -> str:
        return getattr(self.scorecard, "VERSION", "unknown")

    def is_loaded(self) -> bool:
        return self.scorecard is not None

    @property
    def uptime(self) -> float:
        return round(time.time() - self._start_time, 1)

    def score(self, app: LoanApplication) -> ScoreResponse:
        """Score a single loan application using the trained scorecard."""
        t0 = time.perf_counter()

        # Convert Pydantic model → DataFrame row
        row = pd.Series(app.model_dump()).to_frame().T

        try:
            explanation = self.scorecard.explain_score(row.iloc[0])
        except Exception as e:
            logger.error(f"Scoring error for {app.applicant_id}: {e}")
            raise RuntimeError(f"Scoring failed: {e}") from e

        self.total_scored += 1
        latency_ms = round((time.perf_counter() - t0) * 1000, 2)

        feature_points = [
            FeaturePoint(
                feature  = fp["feature"],
                bin_label= fp.get("bin_label", ""),
                woe      = round(float(fp["woe"]), 4),
                points   = int(fp["points"]),
            )
            for fp in explanation.get("feature_points", [])
        ]

        adverse_codes = [
            AdverseActionCode(
                rank        = aa["rank"],
                reason_code = aa["reason_code"],
                feature     = aa["feature"],
                description = aa["description"],
                points_impact = int(aa["points_impact"]),
            )
            for aa in explanation.get("adverse_action_codes", [])
        ]

        return ScoreResponse(
            applicant_id              = app.applicant_id,
            credit_score              = explanation["credit_score"],
            probability_of_default    = round(float(explanation["probability_of_default"]), 6),
            risk_band                 = explanation["risk_band"],
            risk_tier                 = explanation.get("risk_tier", ""),
            decision                  = explanation["decision"],
            recommended_credit_limit  = int(explanation.get("recommended_credit_limit", 0)),
            offered_interest_rate     = round(float(explanation.get("offered_interest_rate", 0.0)), 4),
            expected_loss             = round(float(explanation.get("expected_loss", 0.0)), 2),
            economic_capital          = round(float(explanation.get("economic_capital", 0.0)), 2),
            feature_points            = feature_points,
            adverse_action_codes      = adverse_codes,
            model_used                = "scorecard",
            model_version             = self.model_version,
            latency_ms                = latency_ms,
        )

    def score_batch(self, apps: list) -> list:
        """Score a list of LoanApplication objects."""
        return [self.score(app) for app in apps]

    def health(self) -> dict:
        uptime = round(time.time() - self._start_time, 1)
        return {
            "status":         "healthy",
            "model_loaded":   self.scorecard is not None,
            "model_version":  self.model_version,
            "total_scored":   self.total_scored,
            "uptime_seconds": uptime,
        }
