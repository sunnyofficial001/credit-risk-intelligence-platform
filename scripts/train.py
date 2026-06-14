"""
Enterprise Training Pipeline — Credit Risk Scorecard
=====================================================
Dataset: Home Credit Default Risk (Kaggle, 307K rows)
Run:     python scripts/train.py

Pipeline:
  1.  Load & validate Home Credit data
  2.  WoE binning (fine classing → chi² merge → monotone)
  3.  Feature selection (IV + correlation + VIF)
  4.  Scorecard training (WoE + LR + Platt calibration)
  5.  Multi-model challenger zoo (LR, RF, GBM, ExtraTrees)
  6.  Hyperparameter optimisation (Optuna)
  7.  Champion-Challenger comparison & governance
  8.  Model validation (12-test SR 11-7 suite)
  9.  Portfolio analytics (EL, vintage, approval curves)
  10. Monitoring setup (PSI / CSI baseline)
  11. MLflow artifact logging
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
from models.challenger import ChallengerModel, ModelZoo
from models.champion_challenger import ChampionChallengerFramework
from eval.metrics import (
    evaluate_credit_model, decile_analysis, lift_table,
    calibration_analysis, expected_loss_calculation, risk_segmentation,
)
from validation.model_validation import ModelValidator
from monitoring.drift_monitor import ModelMonitor, compute_psi
from risk_analytics.portfolio_analytics import (
    score_distribution_analysis, approval_analytics, expected_loss_portfolio,
)

# ─── Optional rich console ────────────────────────────────────────────────────
try:
    from rich.console import Console
    console = Console()
    HAS_RICH = True
except ImportError:
    HAS_RICH = False
    class Console:
        def print(self, *a, **k): print(*a)
    console = Console()

# ─── Optional MLflow ─────────────────────────────────────────────────────────
try:
    import mlflow
    mlflow.set_tracking_uri("sqlite:///mlflow_experiments/mlruns.db")
    mlflow.set_experiment("credit-risk-scorecard-home-credit")
    USE_MLFLOW = True
except ImportError:
    USE_MLFLOW = False
    class _mlflow:
        def start_run(self, **kw): return self
        def log_metrics(self, *a, **k): pass
        def log_params(self, *a, **k): pass
        def log_param(self, *a, **k): pass
        def log_metric(self, *a, **k): pass
        def end_run(self): pass
        def __enter__(self): return self
        def __exit__(self, *a): pass
    mlflow = _mlflow()


def section(title):
    console.print(f"\n{'─' * 62}")
    console.print(f"  {title}")
    console.print(f"{'─' * 62}")


def main():
    os.makedirs("mlflow_experiments/scorecard",  exist_ok=True)
    os.makedirs("mlflow_experiments/challenger", exist_ok=True)
    os.makedirs("mlflow_experiments/monitor",    exist_ok=True)

    # ── STEP 1: DATA ──────────────────────────────────────────────────────────
    section("STEP 1: LOAD HOME CREDIT DATA")
    df, preproc_stats = load_home_credit(verbose=True)
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)

    cat_cols  = [c for c in X_train.columns
                 if X_train[c].dtype == object or X_train[c].nunique() < 20]
    cont_cols = [c for c in X_train.columns if c not in cat_cols]
    print(f"  Categorical features : {len(cat_cols)}")
    print(f"  Continuous features  : {len(cont_cols)}")

    # Label-encode for tree-based challengers
    from sklearn.preprocessing import LabelEncoder
    X_train_enc = X_train.copy()
    X_val_enc   = X_val.copy()
    X_test_enc  = X_test.copy()
    encoders = {}
    for col in cat_cols:
        le = LabelEncoder()
        all_vals = pd.concat([X_train[col], X_val[col], X_test[col]]).astype(str)
        le.fit(all_vals)
        encoders[col] = le
        for df_ in [X_train_enc, X_val_enc, X_test_enc]:
            df_[col] = le.transform(df_[col].astype(str))

    # ── STEP 2 & 3: SCORECARD (CHAMPION) ────────────────────────────────────
    section("STEP 2-3: SCORECARD — WoE BINNING + FEATURE SELECTION")
    scorecard = CreditScorecard(
        pdo=20, base_score=600, base_odds=50.0,
        min_iv=0.02, max_vif=5.0, corr_threshold=0.85, calibrate=True,
    )
    scorecard.fit(
        X_train, y_train,
        categorical_features=cat_cols,
        X_val=X_val, y_val=y_val,
        verbose=True,
    )

    train_scores = scorecard.predict_proba(X_train)[:, 1]
    test_scores  = scorecard.predict_proba(X_test)[:, 1]
    sc_metrics   = evaluate_credit_model(y_test.values, test_scores, train_scores)

    print(f"\n  Scorecard metrics (hold-out test set):")
    print(f"    AUC   = {sc_metrics.auc_roc:.4f}")
    print(f"    KS    = {sc_metrics.ks_statistic:.4f}")
    print(f"    Gini  = {sc_metrics.gini:.4f}")
    print(f"    Grade = {sc_metrics.grade()}")

    iv_df = scorecard.get_iv_summary()
    print(f"\n  Feature IV (top 10):")
    print(iv_df.head(10).to_string(index=False))

    scorecard.save("mlflow_experiments/scorecard")

    # ── STEP 4: CHALLENGER ZOO ────────────────────────────────────────────────
    section("STEP 4: CHALLENGER MODEL ZOO")
    zoo = ModelZoo(
        model_keys=["logistic_regression", "random_forest",
                    "gradient_boosting", "extra_trees"]
    )
    zoo.fit_all(X_train_enc, y_train, X_val_enc, y_val, run_cv=True)
    comparison_df = zoo.evaluate_all(X_test_enc, y_test, X_train_enc)

    print("\n  Multi-model comparison:")
    print(comparison_df[
        ["model", "auc_roc", "ks_statistic", "gini", "cv_auc_mean", "grade"]
    ].to_string(index=False))
    zoo.save_all("mlflow_experiments/challenger")

    # ── STEP 5: HYPERPARAMETER OPTIMISATION ──────────────────────────────────
    section("STEP 5: HYPERPARAMETER OPTIMISATION (Optuna)")
    best_key = max(zoo.test_metrics, key=lambda k: zoo.test_metrics[k].auc_roc)
    print(f"  Optimising: {best_key}")
    hp_result = zoo.hyperparameter_search(best_key, X_train_enc, y_train, n_trials=20)
    print(f"  Best params : {hp_result['best_params']}")
    print(f"  Best CV AUC : {hp_result['best_auc']:.4f}")

    # ── STEP 6: CHAMPION-CHALLENGER ───────────────────────────────────────────
    section("STEP 6: CHAMPION-CHALLENGER GOVERNANCE")
    best_challenger     = zoo.best_model("auc_roc")
    best_ch_metrics     = zoo.test_metrics[
        max(zoo.test_metrics, key=lambda k: zoo.test_metrics[k].auc_roc)
    ]
    framework = ChampionChallengerFramework(challenger_traffic_pct=0.10)
    framework.set_champion(scorecard, sc_metrics, name="scorecard_home_credit_v1")
    framework.set_challenger(best_challenger, best_ch_metrics, name=f"{best_key}_v1")
    cmp = framework.compare()
    print("\n  Champion vs Challenger:")
    print(cmp.to_string(index=False))
    promote, reason = framework.should_promote_challenger()
    print(f"\n  Decision: {'PROMOTE' if promote else 'RETAIN CHAMPION'} — {reason}")

    # ── STEP 7: MODEL VALIDATION (SR 11-7) ───────────────────────────────────
    section("STEP 7: MODEL VALIDATION — SR 11-7 (12-test suite)")
    validator  = ModelValidator(model_name="scorecard_home_credit_v1")
    val_report = validator.validate(
        y_true          = y_test.values,
        y_score         = test_scores,
        y_score_train   = train_scores,
        scorecard_table = scorecard.get_scorecard_table(),
    )
    val_report.print_report()

    oot_result = validator.oot_validation(scorecard, X_test, y_test, X_train, y_train)
    print(f"\n  OOT validation:")
    print(f"    Status  : {oot_result['oot_status']}")
    print(f"    AUC drop: {oot_result['auc_drop']:.4f}")
    print(f"    KS drop : {oot_result['ks_drop']:.4f}")
    print(f"    OOT PSI : {oot_result['psi_oot']:.4f}")

    # ── STEP 8: PORTFOLIO ANALYTICS ──────────────────────────────────────────
    section("STEP 8: PORTFOLIO ANALYTICS")
    score_ints = scorecard.predict_score(X_test)
    pd_vals    = scorecard.predict_proba(X_test)[:, 1]

    dist       = score_distribution_analysis(score_ints)
    print(f"  Score distribution: mean={dist['mean']:.0f}  "
          f"median={dist['median']:.0f}  std={dist['std']:.1f}")

    approval_df = approval_analytics(score_ints, y_test.values)
    cutoffs     = [540, 550, 580, 600]
    print(f"\n  Approval analytics (key cutoffs):")
    print(approval_df[approval_df["cutoff"].isin(cutoffs)][
        ["cutoff", "approval_rate", "bad_rate_approved", "false_decline_rate"]
    ].to_string(index=False))

    el_portfolio = expected_loss_portfolio(pd_vals)
    print(f"\n  Portfolio Expected Loss:")
    print(f"    Total EL        : {el_portfolio['total_expected_loss']:>15,.0f}")
    print(f"    EL Rate         : {el_portfolio['el_rate']:>15.2%}")
    print(f"    Economic Capital: {el_portfolio['total_economic_capital']:>15,.0f}")

    # ── STEP 9: MONITORING BASELINE ──────────────────────────────────────────
    section("STEP 9: MONITORING — PSI / CSI BASELINE")
    monitor = ModelMonitor(model_name="scorecard_home_credit_v1")
    monitor.set_reference(train_scores, X_train)

    snap = monitor.snapshot(
        current_scores  = test_scores,
        period          = "oot_test",
        current_X       = X_test,
        y_true          = y_test.values,
        categorical_cols = cat_cols,
    )
    print(f"  PSI          : {snap.psi:.4f}  ({snap.psi_status})")
    print(f"  Alert level  : {snap.alert_level}")
    if snap.alerts:
        for a in snap.alerts:
            print(f"    ⚠ {a}")
    else:
        print("  ✓ No drift detected — model stable")
    monitor.save("mlflow_experiments/monitor")

    # ── STEP 10: DECILE ANALYSIS ──────────────────────────────────────────────
    section("STEP 10: DECILE ANALYSIS")
    deciles = decile_analysis(y_test.values, test_scores)
    print(deciles[[
        "decile", "count", "bads", "bad_rate", "cum_bads_pct", "ks", "lift"
    ]].to_string(index=False))

    # ── STEP 11: SAMPLE EXPLANATION ──────────────────────────────────────────
    section("STEP 11: SCORE EXPLANATION (sample applicant)")
    sample      = X_test.iloc[0]
    explanation = scorecard.explain_score(sample)
    print(f"  Credit Score  : {explanation['credit_score']}")
    print(f"  PD            : {explanation['probability_of_default']:.4f}")
    print(f"  Risk Band     : {explanation['risk_band']}")
    print(f"  Decision      : {explanation['decision']}")
    print(f"  Credit Limit  : {explanation['recommended_credit_limit']:,}")
    print(f"  Offered Rate  : {explanation['offered_interest_rate']:.2%}")
    print(f"  Expected Loss : {explanation['expected_loss']:,.2f}")
    print(f"\n  Feature contributions (top 6):")
    for fp in explanation["feature_points"][:6]:
        sign = "+" if fp["points"] >= 0 else ""
        print(f"    {fp['feature']:35s} {sign}{fp['points']:+d} pts  (WoE={fp['woe']:.4f})")
    print(f"\n  Adverse action codes (FCRA):")
    for aa in explanation["adverse_action_codes"]:
        print(f"    [{aa['reason_code']}] {aa['description']}  ({aa['points_impact']:+d} pts)")

    # ── STEP 12: MLFLOW LOGGING ───────────────────────────────────────────────
    if USE_MLFLOW:
        section("STEP 12: MLFLOW ARTIFACT LOGGING")
        try:
            with mlflow.start_run(run_name="home_credit_scorecard_v1"):
                mlflow.log_params({
                    "dataset":       "home_credit_default_risk",
                    "n_train":       len(X_train),
                    "n_test":        len(X_test),
                    "pdo":           20,
                    "base_score":    600,
                    "min_iv":        0.02,
                    "n_features_selected": len(scorecard.selected_features),
                })
                mlflow.log_metrics({
                    "test_auc":      sc_metrics.auc_roc,
                    "test_ks":       sc_metrics.ks_statistic,
                    "test_gini":     sc_metrics.gini,
                    "oot_psi":       oot_result["psi_oot"],
                    "oot_auc_drop":  oot_result["auc_drop"],
                    "validation_pass": int(val_report.overall_status == "PASS"),
                })
            print("  ✓ MLflow run logged")
        except Exception as e:
            print(f"  MLflow logging skipped: {e}")

    # ── SUMMARY ───────────────────────────────────────────────────────────────
    section("TRAINING COMPLETE")
    print(f"  Dataset   : Home Credit Default Risk  ({len(df):,} rows)")
    print(f"  Champion  : Scorecard v1  |  AUC={sc_metrics.auc_roc:.4f}  "
          f"KS={sc_metrics.ks_statistic:.4f}  |  {sc_metrics.grade()}")
    print(f"  Validation: {val_report.overall_status}  "
          f"({sum(1 for t in val_report.tests if t.status == 'PASS')}/12 tests passed)")
    print(f"  Monitoring: PSI={snap.psi:.4f}  ({snap.alert_level})")
    print(f"\n  Artifacts saved to:")
    print(f"    mlflow_experiments/scorecard/scorecard.pkl")
    print(f"    mlflow_experiments/challenger/challenger_*.pkl")
    print(f"    mlflow_experiments/monitor/monitor.pkl")
    print(f"\n  Start API:       uvicorn api.main:app --reload --port 8001")
    print(f"  API docs:         http://localhost:8001/docs")
    print(f"  Start dashboard:  cd frontend && npm start")


if __name__ == "__main__":
    main()
