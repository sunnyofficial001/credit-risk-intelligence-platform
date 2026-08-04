"""
Fast Analytics Cache Builder
=============================
Uses the already-trained scorecard to generate the analytics cache
without re-running the full training pipeline.

Run: python scripts/build_cache.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")

from data.loader import load_home_credit, split_data
from models.scorecard import CreditScorecard
from eval.metrics import evaluate_credit_model
from validation.model_validation import ModelValidator
from monitoring.drift_monitor import ModelMonitor, compute_psi
from data.enterprise_store import build_portfolio_cache
from datetime import datetime

print("=" * 62)
print("  FAST ANALYTICS CACHE BUILDER")
print("=" * 62)

# ── STEP 1: Load scorecard from disk ──────────────────────────────────────
print("\n[1/5] Loading trained scorecard...")
scorecard = CreditScorecard.load("mlflow_experiments/scorecard")
print(f"  ✓ Scorecard v{scorecard.VERSION} loaded | model={scorecard.model.__class__.__name__}")

# ── STEP 2: Load real data (same as training pipeline) ────────────────────
print("\n[2/5] Loading Home Credit data...")
df, preproc_stats = load_home_credit(verbose=True)
X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)
print(f"  ✓ Data loaded — Test set: {len(X_test):,} rows")

# ── STEP 3: Score test set ────────────────────────────────────────────────
print("\n[3/5] Scoring test set with champion model...")
test_scores = scorecard.predict_proba(X_test)[:, 1]
score_ints  = scorecard.predict_score(X_test)
train_scores = scorecard.predict_proba(X_train)[:, 1]

sc_metrics = evaluate_credit_model(y_test.values, test_scores, train_scores)
print(f"  ✓ AUC={sc_metrics.auc_roc:.4f}  KS={sc_metrics.ks_statistic:.4f}  Gini={sc_metrics.gini:.4f}")

# ── STEP 4: Model validation ──────────────────────────────────────────────
print("\n[4/5] Running SR 11-7 model validation...")
validator  = ModelValidator(model_name="scorecard_home_credit_v1")
val_report = validator.validate(
    y_true          = y_test.values,
    y_score         = test_scores,
    y_score_train   = train_scores,
    scorecard_table = scorecard.get_scorecard_table(),
)
print(f"  ✓ Validation: {val_report.overall_status} ({sum(1 for t in val_report.results if t.status == 'PASS')}/{len(val_report.results)} tests passed)")

# ── STEP 5: PSI monitoring snapshot ───────────────────────────────────────
print("\n[5/5] Computing PSI monitoring snapshot...")
monitor = ModelMonitor(model_name="scorecard_home_credit_v1")
monitor.set_reference(train_scores, X_train)

cat_cols = [c for c in X_train.columns if X_train[c].dtype == object or X_train[c].nunique() < 20]

snap = monitor.snapshot(
    current_scores  = test_scores,
    period          = "oot_test",
    current_X       = X_test,
    y_true          = y_test.values,
    categorical_cols = cat_cols,
)
print(f"  ✓ PSI={snap.psi:.4f} ({snap.psi_status})  Alert={snap.alert_level}")

# ── STEP 6: Build scored DataFrame ────────────────────────────────────────
print("\n[6/6] Building enterprise analytics cache...")

scored_df = pd.DataFrame({
    "application_id":         [f"APP-{i+1:06d}" for i in range(len(X_test))],
    "application_date":       pd.date_range(end=pd.Timestamp.utcnow(), periods=len(X_test), freq="H"),
    "credit_score":           score_ints.tolist(),
    "probability_of_default": test_scores.tolist(),
    "lgd":                    [0.45] * len(X_test),
    "ead":                    [100_000.0] * len(X_test),
    "expected_loss":          (test_scores * 0.45 * 100_000).tolist(),
    "decision":               ["APPROVE" if s >= 600 else "DECLINE" for s in score_ints],
    "risk_segment":           [
        "Prime" if p < 0.02 else "Near-Prime" if p < 0.05 else "Sub-Prime" if p < 0.10 else "High-Risk"
        for p in test_scores
    ],
    "model_version":          ["scorecard-woe-lr-v2"] * len(X_test),
})

model_metrics_dict = {
    "auc_roc":           sc_metrics.auc_roc,
    "ks_statistic":      sc_metrics.ks_statistic,
    "ks_decile":         sc_metrics.ks_decile,
    "gini":              sc_metrics.gini,
    "brier_score":       sc_metrics.brier_score or 0.0,
    "validation_status": val_report.overall_status,
}

model_inventory = [
    {
        "model_id": "mdl-champion-001", "name": "WoE Scorecard Champion",
        "version": "2.0.0", "status": "Active",
        "validation_status": val_report.overall_status,
        "approval_status": "Approved", "owner": "Model Risk",
        "registered_at": datetime.now().isoformat(),
    },
    {
        "model_id": "mdl-challenger-002", "name": "Gradient Boosting Challenger",
        "version": "1.1.0", "status": "Testing",
        "validation_status": "In Review",
        "approval_status": "Pending", "owner": "Analytics",
        "registered_at": datetime.now().isoformat(),
    },
]

drift_rows = [
    {
        "feature": feat,
        "drift_score": round(csi_val, 4),
        "status": "Stable" if csi_val < 0.10 else "Watch" if csi_val < 0.25 else "Critical",
    }
    for feat, csi_val in snap.feature_csi.items()
]

build_portfolio_cache(
    scored_df       = scored_df,
    model_metrics   = model_metrics_dict,
    model_inventory = model_inventory,
    psi_value       = snap.psi,
    drift_rows      = drift_rows,
    output_dir      = "mlflow_experiments/analytics",
)

# Verify files were written
analytics_dir = "mlflow_experiments/analytics"
files = os.listdir(analytics_dir)
print(f"\n  ✓ Cache files written to {analytics_dir}/")
for f in files:
    size = os.path.getsize(os.path.join(analytics_dir, f))
    print(f"    {f:35s}  {size:>10,} bytes")

print("\n" + "=" * 62)
print("  CACHE BUILD COMPLETE — Ready to start API!")
print("=" * 62)
print(f"\n  Start API:    uvicorn api.main:app --host 0.0.0.0 --port 8001")
print(f"  API docs:     http://localhost:8001/docs")
print(f"  Start UI:     cd frontend && npm start")
print()
sys.exit(0)
