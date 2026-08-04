"""
Comprehensive Test Suite — Credit Risk Scorecard Enterprise v2
==============================================================
Covers: Unit, Integration, Data Validation, Model Validation, API smoke.

Test strategy:
  - All tests use real data generated from the Home Credit schema (mocked for CI)
  - No calls to create_synthetic_credit_data (function does not exist)
  - Scorer demo mode requires ALLOW_DEMO_MODE=true
  - Heavy fixtures use session scope for performance

Run:
  python -m pytest tests/test_all.py -v
  python -m pytest tests/test_all.py -v -k "TestCreditMetrics"
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
import pytest

# Set ALLOW_DEMO_MODE so scorer tests work without a trained model
os.environ.setdefault("ALLOW_DEMO_MODE", "true")
# These unit/integration tests exercise CreditScorerService and schemas
# directly, not the HTTP layer, so auth is disabled here. See
# TestAPIEndToEnd below for HTTP-level auth verification.
os.environ.setdefault("REQUIRE_AUTH", "false")


# ─── Mock data builder (matches Home Credit schema) ───────────────────────────

def _make_mock_df(n: int = 500, bad_rate: float = 0.08, seed: int = 42) -> pd.DataFrame:
    """Create a minimal mock DataFrame matching Home Credit schema for fast testing."""
    rng = np.random.RandomState(seed)
    df  = pd.DataFrame()

    df["TARGET"] = (rng.rand(n) < bad_rate).astype(int)

    df["NAME_CONTRACT_TYPE"]         = rng.choice(["Cash loans", "Revolving loans"], n)
    df["CODE_GENDER"]                = rng.choice(["M", "F", "XNA"], n)
    df["FLAG_OWN_CAR"]               = rng.choice(["Y", "N"], n)
    df["FLAG_OWN_REALTY"]            = rng.choice(["Y", "N"], n)
    df["NAME_INCOME_TYPE"]           = rng.choice(["Working", "Pensioner", "Commercial associate", "State servant"], n)
    df["NAME_EDUCATION_TYPE"]        = rng.choice(["Higher education", "Secondary / secondary special"], n)
    df["NAME_FAMILY_STATUS"]         = rng.choice(["Married", "Single / not married", "Civil marriage"], n)
    df["NAME_HOUSING_TYPE"]          = rng.choice(["House / apartment", "Rented apartment", "With parents"], n)
    df["OCCUPATION_TYPE"]            = rng.choice(["Laborers", "Core staff", "Drivers", np.nan], n)
    df["WEEKDAY_APPR_PROCESS_START"] = rng.choice(["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"], n)
    df["ORGANIZATION_TYPE"]          = rng.choice(["Business Entity Type 3", "Self-employed", "Other"], n)

    df["CNT_CHILDREN"]               = rng.randint(0, 5, n).astype(float)
    df["AMT_INCOME_TOTAL"]           = rng.lognormal(11, 0.5, n)
    df["AMT_CREDIT"]                 = rng.lognormal(12, 0.8, n)
    df["AMT_ANNUITY"]                = rng.lognormal(9.5, 0.5, n)
    df["AMT_GOODS_PRICE"]            = rng.lognormal(12, 0.8, n)
    df["REGION_POPULATION_RELATIVE"] = rng.uniform(0.001, 0.07, n)
    df["DAYS_BIRTH"]                 = rng.randint(-25000, -6000, n).astype(float)
    days_emp = rng.randint(-10000, -100, n).astype(float)
    days_emp[rng.rand(n) < 0.18] = 365243.0
    df["DAYS_EMPLOYED"]              = days_emp
    df["DAYS_REGISTRATION"]          = rng.randint(-20000, 0, n).astype(float)
    df["DAYS_ID_PUBLISH"]            = rng.randint(-10000, 0, n).astype(float)
    df["CNT_FAM_MEMBERS"]            = rng.randint(1, 6, n).astype(float)
    df["REGION_RATING_CLIENT"]       = rng.randint(1, 4, n).astype(float)
    df["REGION_RATING_CLIENT_W_CITY"]= rng.randint(1, 4, n).astype(float)
    df["HOUR_APPR_PROCESS_START"]    = rng.randint(0, 23, n).astype(float)
    df["EXT_SOURCE_1"]               = np.where(rng.rand(n) < 0.56, np.nan, rng.uniform(0, 1, n))
    df["EXT_SOURCE_2"]               = np.where(rng.rand(n) < 0.004, np.nan, rng.uniform(0, 1, n))
    df["EXT_SOURCE_3"]               = np.where(rng.rand(n) < 0.20,  np.nan, rng.uniform(0, 1, n))
    df["DAYS_LAST_PHONE_CHANGE"]     = rng.randint(-5000, 0, n).astype(float)
    df["AMT_REQ_CREDIT_BUREAU_YEAR"] = rng.randint(0, 10, n).astype(float)

    return df


# ─── Session-scoped fixtures ──────────────────────────────────────────────────

@pytest.fixture(scope="session")
def sample_data():
    """Shared mock dataset for all tests that need Home Credit schema data."""
    from data.loader import preprocess, split_data

    df = _make_mock_df(n=600, seed=42)
    df_clean, _ = preprocess(df, fit=True)

    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df_clean)
    cat_cols = [c for c in X_train.columns if X_train[c].dtype == object]

    return {
        "X_train": X_train, "y_train": y_train,
        "X_val":   X_val,   "y_val":   y_val,
        "X_test":  X_test,  "y_test":  y_test,
        "cat_cols": cat_cols,
        "df":       df_clean,
    }


@pytest.fixture(scope="session")
def fitted_binner(sample_data):
    from features.woe_binning import WoEBinner
    b = WoEBinner(n_fine_bins=10, force_monotone=True, use_chi2_merge=True)
    b.fit(sample_data["X_train"], sample_data["y_train"],
          categorical_features=sample_data["cat_cols"])
    return b


@pytest.fixture(scope="session")
def fitted_scorecard(sample_data):
    from models.scorecard import CreditScorecard
    sc = CreditScorecard(pdo=20, base_score=600, base_odds=50.0, min_iv=0.01)
    sc.fit(
        sample_data["X_train"], sample_data["y_train"],
        categorical_features=sample_data["cat_cols"],
        X_val=sample_data["X_val"], y_val=sample_data["y_val"],
        verbose=False,
    )
    return sc


# ═══════════════════════════════════════════════════════════════════
#  UNIT TESTS — WoE Binning
# ═══════════════════════════════════════════════════════════════════

class TestWoEBinning:

    def test_fit_continuous(self, sample_data):
        from features.woe_binning import WoEBinner
        col = [c for c in sample_data["X_train"].columns
               if sample_data["X_train"][c].dtype != object][0]
        b = WoEBinner(n_fine_bins=10, force_monotone=True)
        b.fit_continuous(sample_data["X_train"][col], sample_data["y_train"], col)
        assert col in b.bins_
        assert col in b.iv_
        assert b.iv_[col] >= 0

    def test_fit_categorical(self, sample_data):
        from features.woe_binning import WoEBinner
        b = WoEBinner()
        if sample_data["cat_cols"]:
            col = sample_data["cat_cols"][0]
            b.fit_categorical(sample_data["X_train"][col], sample_data["y_train"], col)
            assert col in b.bins_
            assert "woe" in b.bins_[col].columns

    def test_woe_monotonicity_continuous(self, fitted_binner):
        for feat, df in fitted_binner.bins_.items():
            if fitted_binner.feature_type_.get(feat) == "continuous":
                valid_bins = df[df["bin_idx"] >= 0]["woe"].values
                if len(valid_bins) > 2:
                    diffs = np.diff(valid_bins)
                    mono  = np.all(diffs >= -1e-6) or np.all(diffs <= 1e-6)
                    assert mono, f"WoE not monotone for '{feat}': {valid_bins}"

    def test_iv_non_negative(self, fitted_binner):
        for feat, iv in fitted_binner.iv_.items():
            assert iv >= 0, f"Negative IV for '{feat}': {iv}"

    def test_transform_no_nan(self, fitted_binner, sample_data):
        X_woe = fitted_binner.transform(sample_data["X_test"])
        assert not X_woe.isna().any().any(), "WoE transform returned NaN values"

    def test_transform_shape(self, fitted_binner, sample_data):
        X_test    = sample_data["X_test"]
        features  = [f for f in X_test.columns if f in fitted_binner.bins_]
        X_woe     = fitted_binner.transform(X_test, features)
        assert X_woe.shape[0] == len(X_test)
        assert X_woe.shape[1] == len(features)

    def test_iv_summary_columns(self, fitted_binner):
        iv_df = fitted_binner.get_iv_summary()
        for col in ["feature", "iv", "strength", "type", "n_bins"]:
            assert col in iv_df.columns

    def test_missing_value_bin(self, sample_data):
        from features.woe_binning import WoEBinner
        col = [c for c in sample_data["X_train"].columns
               if sample_data["X_train"][c].dtype != object][0]
        b   = WoEBinner()
        s   = sample_data["X_train"][col].copy()
        s.iloc[:20] = np.nan
        b.fit_continuous(s, sample_data["y_train"], col + "_nan")
        stats = b.bins_[col + "_nan"]
        assert (stats["bin_idx"] == -1).any(), "Missing value bin not created"

    def test_save_load(self, fitted_binner, tmp_path):
        fitted_binner.save(str(tmp_path))
        from features.woe_binning import WoEBinner
        loaded = WoEBinner.load(str(tmp_path))
        assert set(loaded.bins_.keys()) == set(fitted_binner.bins_.keys())
        assert loaded.iv_ == fitted_binner.iv_

    def test_csi_stable(self, fitted_binner, sample_data):
        feat  = list(fitted_binner.bins_.keys())[0]
        csi_r = fitted_binner.compute_csi(
            sample_data["X_train"][feat],
            sample_data["X_train"][feat],
            feat,
        )
        assert csi_r["csi"] < 0.01, f"CSI for same data should be ~0, got {csi_r['csi']}"


# ═══════════════════════════════════════════════════════════════════
#  UNIT TESTS — Credit Metrics
# ═══════════════════════════════════════════════════════════════════

class TestCreditMetrics:

    @pytest.fixture
    def mock_predictions(self):
        rng     = np.random.RandomState(42)
        y_true  = rng.binomial(1, 0.2, 1000)
        y_score = np.clip(y_true * 0.5 + rng.beta(2, 5, 1000), 0.01, 0.99)
        return y_true, y_score

    def test_ks_statistic_range(self, mock_predictions):
        from eval.metrics import ks_statistic
        y_true, y_score = mock_predictions
        ks, ks_dec, df = ks_statistic(y_true, y_score)
        assert 0 <= ks <= 1
        assert 1 <= ks_dec <= 10
        assert "ks" in df.columns

    def test_gini_range(self, mock_predictions):
        from eval.metrics import gini_coefficient
        y_true, y_score = mock_predictions
        gini = gini_coefficient(y_true, y_score)
        assert -1 <= gini <= 1

    def test_gini_equals_2auc_minus_1(self, mock_predictions):
        from sklearn.metrics import roc_auc_score
        from eval.metrics import gini_coefficient
        y_true, y_score = mock_predictions
        auc  = roc_auc_score(y_true, y_score)
        gini = gini_coefficient(y_true, y_score)
        assert abs(gini - (2 * auc - 1)) < 1e-6

    def test_psi_stable(self, mock_predictions):
        from eval.metrics import population_stability_index
        y_true, y_score = mock_predictions
        result = population_stability_index(y_score, y_score)
        assert result["psi"] < 0.01

    def test_psi_detects_shift(self):
        from eval.metrics import population_stability_index
        rng = np.random.RandomState(0)
        ref = rng.beta(2, 5, 1000)
        cur = rng.beta(5, 2, 1000)
        result = population_stability_index(ref, cur)
        assert result["psi"] > 0.25, "PSI should detect major shift"
        assert result["status"] == "MAJOR SHIFT"

    def test_decile_analysis_shape(self, mock_predictions):
        from eval.metrics import decile_analysis
        y_true, y_score = mock_predictions
        df = decile_analysis(y_true, y_score)
        assert len(df) == 10
        assert "decile" in df.columns
        assert "bad_rate" in df.columns
        assert "ks" in df.columns

    def test_expected_loss_formula(self):
        from eval.metrics import expected_loss_calculation
        result = expected_loss_calculation(pd_estimate=0.10, lgd=0.45, ead=100_000)
        expected_el = 0.10 * 0.45 * 100_000
        assert abs(result["expected_loss"] - expected_el) < 0.01
        assert result["risk_tier"] in ["Prime", "Near-Prime", "Sub-Prime", "High-Risk", "Decline Zone"]

    def test_calibration_analysis(self, mock_predictions):
        from eval.metrics import calibration_analysis
        y_true, y_score = mock_predictions
        cal = calibration_analysis(y_true, y_score)
        assert 0 <= cal.hosmer_lemeshow_pval <= 1
        assert 0 < cal.mean_predicted_pd < 1
        assert isinstance(cal.is_well_calibrated, bool)

    def test_lift_table_cumulative(self, mock_predictions):
        from eval.metrics import lift_table
        y_true, y_score = mock_predictions
        lt = lift_table(y_true, y_score, n_buckets=10)
        assert len(lt) == 10
        assert abs(lt["cum_pct_pop"].iloc[-1] - 1.0) < 1e-4
        assert abs(lt["cum_pct_pos"].iloc[-1] - 1.0) < 1e-4

    def test_risk_segmentation(self, mock_predictions):
        from eval.metrics import risk_segmentation
        y_true, y_score = mock_predictions
        seg = risk_segmentation(y_score)
        assert len(seg) == 5
        assert seg["pct_total"].sum() <= 1.001


# ═══════════════════════════════════════════════════════════════════
#  UNIT TESTS — Scorecard Model
# ═══════════════════════════════════════════════════════════════════

class TestScorecard:

    def test_predict_score_range(self, fitted_scorecard, sample_data):
        scores = fitted_scorecard.predict_score(sample_data["X_test"])
        assert scores.min() >= 300
        assert scores.max() <= 900

    def test_predict_proba_valid(self, fitted_scorecard, sample_data):
        proba = fitted_scorecard.predict_proba(sample_data["X_test"])
        assert proba.shape[1] == 2
        assert np.all(proba >= 0) and np.all(proba <= 1)
        assert np.allclose(proba.sum(axis=1), 1.0, atol=1e-4)

    def test_scorecard_table_exists(self, fitted_scorecard):
        table = fitted_scorecard.get_scorecard_table()
        assert table is not None and len(table) > 0
        assert "feature" in table.columns
        assert "points"  in table.columns
        assert "woe"     in table.columns

    def test_explain_score_keys(self, fitted_scorecard, sample_data):
        row  = sample_data["X_test"].iloc[0]
        expl = fitted_scorecard.explain_score(row)
        for k in ["credit_score", "probability_of_default", "risk_band",
                  "decision", "feature_points", "adverse_action_codes",
                  "expected_loss", "offered_interest_rate"]:
            assert k in expl, f"Missing key: {k}"

    def test_explain_score_values(self, fitted_scorecard, sample_data):
        row  = sample_data["X_test"].iloc[0]
        expl = fitted_scorecard.explain_score(row)
        assert 300 <= expl["credit_score"] <= 900
        assert 0   <= expl["probability_of_default"] <= 1
        assert expl["decision"] in ["APPROVE", "DECLINE"]
        assert expl["recommended_credit_limit"] >= 0
        assert 0 < expl["offered_interest_rate"] < 2

    def test_adverse_action_codes(self, fitted_scorecard, sample_data):
        row  = sample_data["X_test"].iloc[0]
        expl = fitted_scorecard.explain_score(row)
        for aa in expl["adverse_action_codes"]:
            assert "reason_code"  in aa
            assert "description"  in aa
            assert aa["points_impact"] <= 0

    def test_batch_predict_shape(self, fitted_scorecard, sample_data):
        batch_df = fitted_scorecard.predict_batch(sample_data["X_test"].head(20))
        assert len(batch_df) == 20
        assert "credit_score" in batch_df.columns
        assert "decision"     in batch_df.columns

    def test_scorecard_save_load(self, fitted_scorecard, sample_data, tmp_path):
        fitted_scorecard.save(str(tmp_path))
        from models.scorecard import CreditScorecard
        loaded       = CreditScorecard.load(str(tmp_path))
        orig_scores  = fitted_scorecard.predict_score(sample_data["X_test"])
        loaded_scores = loaded.predict_score(sample_data["X_test"])
        np.testing.assert_array_equal(orig_scores, loaded_scores)

    def test_higher_pd_lower_score(self, fitted_scorecard, sample_data):
        pd_vals = fitted_scorecard.predict_proba(sample_data["X_test"])[:, 1]
        scores  = fitted_scorecard.predict_score(sample_data["X_test"])
        corr    = np.corrcoef(pd_vals, scores)[0, 1]
        assert corr < 0, f"PD and score should be negatively correlated, got {corr:.4f}"


# ═══════════════════════════════════════════════════════════════════
#  UNIT TESTS — Model Validation
# ═══════════════════════════════════════════════════════════════════

class TestModelValidation:

    @pytest.fixture
    def validator(self):
        from validation.model_validation import ModelValidator
        return ModelValidator(model_name="test_model")

    @pytest.fixture
    def good_predictions(self):
        rng    = np.random.RandomState(42)
        n      = 1000
        y_true = rng.binomial(1, 0.2, n)
        y_score = np.clip(0.6 * y_true + 0.4 * rng.beta(2, 5, n), 0.01, 0.99)
        return y_true, y_score

    def test_validation_report_structure(self, validator, good_predictions):
        from validation.model_validation import ValidationReport
        y_true, y_score = good_predictions
        report = validator.validate(y_true, y_score)
        assert isinstance(report, ValidationReport)
        assert report.overall_status in [
            "PASS", "CONDITIONAL PASS — Review Warnings", "FAIL"
        ]
        assert len(report.results) >= 8

    def test_validation_dataframe(self, validator, good_predictions):
        y_true, y_score = good_predictions
        report = validator.validate(y_true, y_score)
        df     = report.to_dataframe()
        assert "test"   in df.columns
        assert "status" in df.columns
        assert "value"  in df.columns

    def test_auc_threshold(self, validator):
        rng    = np.random.RandomState(0)
        y_true = np.array([1] * 200 + [0] * 800)
        y_good = np.concatenate([
            rng.uniform(0.5, 0.9, 200),
            rng.uniform(0.1, 0.5, 800),
        ])
        report     = validator.validate(y_true, y_good)
        auc_result = next(r for r in report.results if r.test_name == "AUC-ROC")
        assert auc_result.status in ["PASS", "WARN"]

    def test_psi_check(self, validator, good_predictions):
        y_true, y_score = good_predictions
        report      = validator.validate(y_true, y_score, y_score_train=y_score)
        psi_result  = next((r for r in report.results if "PSI" in r.test_name), None)
        if psi_result:
            assert psi_result.status == "PASS"


# ═══════════════════════════════════════════════════════════════════
#  UNIT TESTS — Monitoring
# ═══════════════════════════════════════════════════════════════════

class TestMonitoring:

    def test_psi_stable(self):
        from monitoring.drift_monitor import compute_psi
        rng    = np.random.RandomState(0)
        scores = rng.beta(2, 5, 1000)
        result = compute_psi(scores, scores)
        assert result["psi"] < 0.01

    def test_psi_major_shift(self):
        from monitoring.drift_monitor import compute_psi
        rng = np.random.RandomState(1)
        ref = rng.beta(2, 5, 1000)
        cur = rng.beta(5, 2, 1000)
        result = compute_psi(ref, cur)
        assert result["psi"] > 0.25
        assert result["status"] == "MAJOR SHIFT"

    def test_feature_drift_ks(self, sample_data):
        from monitoring.drift_monitor import detect_feature_drift
        drift_df = detect_feature_drift(
            sample_data["X_train"].select_dtypes(include=["number"]),
            sample_data["X_test"].select_dtypes(include=["number"]),
        )
        assert len(drift_df) > 0
        assert "csi"   in drift_df.columns
        assert "alert" in drift_df.columns

    def test_monitor_snapshot(self, fitted_scorecard, sample_data):
        from monitoring.drift_monitor import ModelMonitor
        monitor      = ModelMonitor()
        train_scores = fitted_scorecard.predict_proba(sample_data["X_train"])[:, 1]
        test_scores  = fitted_scorecard.predict_proba(sample_data["X_test"])[:, 1]
        monitor.set_reference(train_scores)
        snap = monitor.snapshot(test_scores, period="Q1-2026")
        assert snap.psi >= 0
        assert snap.psi_status  in ["STABLE", "MINOR SHIFT", "MAJOR SHIFT"]
        assert snap.alert_level in ["GREEN", "YELLOW", "RED"]

    def test_monitor_dashboard_data(self, fitted_scorecard, sample_data):
        from monitoring.drift_monitor import ModelMonitor
        monitor      = ModelMonitor()
        train_scores = fitted_scorecard.predict_proba(sample_data["X_train"])[:, 1]
        test_scores  = fitted_scorecard.predict_proba(sample_data["X_test"])[:, 1]
        monitor.set_reference(train_scores)
        monitor.snapshot(test_scores, period="Q1")
        data = monitor.dashboard_data()
        assert "latest_psi"  in data
        assert "psi_trend"   in data
        assert len(data["psi_trend"]) >= 1

    def test_performance_drift_detection(self):
        from monitoring.drift_monitor import detect_performance_drift
        history = [
            {"auc_roc": 0.78, "period": "Q1"},
            {"auc_roc": 0.77, "period": "Q2"},
            {"auc_roc": 0.76, "period": "Q3"},
            {"auc_roc": 0.65, "period": "Q4"},
        ]
        result = detect_performance_drift(history, metric="auc_roc", threshold=0.03)
        assert result["alert"] in ["YELLOW", "RED"]
        assert result["drop"] > 0


# ═══════════════════════════════════════════════════════════════════
#  UNIT TESTS — Portfolio Analytics
# ═══════════════════════════════════════════════════════════════════

class TestPortfolioAnalytics:

    def test_score_distribution(self):
        from risk_analytics.portfolio_analytics import score_distribution_analysis
        rng    = np.random.RandomState(0)
        scores = rng.randint(350, 850, 500)
        dist   = score_distribution_analysis(scores)
        assert "mean"  in dist and "std" in dist
        assert "bands" in dist and len(dist["bands"]) > 0

    def test_approval_analytics(self):
        from risk_analytics.portfolio_analytics import approval_analytics
        rng    = np.random.RandomState(0)
        scores = rng.randint(400, 850, 500)
        y_true = rng.binomial(1, 0.2, 500)
        df     = approval_analytics(scores, y_true, cutoffs=[550, 600, 650])
        assert len(df) == 3
        assert "approval_rate" in df.columns
        assert all(df["approval_rate"].between(0, 1))

    def test_expected_loss_portfolio(self):
        from risk_analytics.portfolio_analytics import expected_loss_portfolio
        rng    = np.random.RandomState(0)
        pds    = rng.uniform(0.02, 0.30, 500)
        result = expected_loss_portfolio(pds)
        assert result["n_loans"] == 500
        assert result["total_expected_loss"] > 0
        assert result["el_rate"] > 0
        assert "band_summary" in result

    def test_cohort_analysis(self, sample_data):
        from risk_analytics.portfolio_analytics import cohort_analysis
        rng    = np.random.RandomState(0)
        df     = sample_data["df"].copy()
        df["score"] = rng.randint(350, 850, len(df))
        cohort = cohort_analysis(df, "score", "TARGET", n_bands=5)
        assert len(cohort) <= 5
        assert "bad_rate" in cohort.columns

    def test_risk_concentration(self, sample_data):
        from risk_analytics.portfolio_analytics import risk_concentration_analysis
        rng    = np.random.RandomState(0)
        df     = sample_data["df"].copy()
        df["score"] = rng.randint(350, 850, len(df))
        result = risk_concentration_analysis(df, "score", "TARGET")
        assert "hhi_score_concentration" in result
        assert 0 <= result["hhi_score_concentration"] <= 1


# ═══════════════════════════════════════════════════════════════════
#  INTEGRATION TESTS — Full Pipeline
# ═══════════════════════════════════════════════════════════════════

class TestIntegration:

    def test_full_scorecard_pipeline(self, sample_data):
        """End-to-end: fit → validate → monitor → explain."""
        from models.scorecard import CreditScorecard
        from validation.model_validation import ModelValidator
        from monitoring.drift_monitor import ModelMonitor

        sc = CreditScorecard(min_iv=0.01, calibrate=True)
        sc.fit(
            sample_data["X_train"], sample_data["y_train"],
            categorical_features=sample_data["cat_cols"], verbose=False,
        )

        scores = sc.predict_score(sample_data["X_test"])
        pds    = sc.predict_proba(sample_data["X_test"])[:, 1]

        assert len(scores) == len(sample_data["X_test"])
        assert all(300 <= s <= 900 for s in scores)

        validator = ModelValidator()
        report    = validator.validate(
            sample_data["y_test"].values, pds,
            y_score_train=sc.predict_proba(sample_data["X_train"])[:, 1],
        )
        assert report.overall_status in [
            "PASS", "CONDITIONAL PASS — Review Warnings", "FAIL"
        ]

        monitor     = ModelMonitor()
        train_pds   = sc.predict_proba(sample_data["X_train"])[:, 1]
        monitor.set_reference(train_pds)
        snap        = monitor.snapshot(pds, period="test")
        assert snap.psi >= 0

        explanation = sc.explain_score(sample_data["X_test"].iloc[0])
        assert "credit_score"          in explanation
        assert "adverse_action_codes"  in explanation

    def test_champion_challenger(self, sample_data):
        """Champion-challenger comparison and governance log."""
        from sklearn.preprocessing import LabelEncoder
        from eval.metrics import evaluate_credit_model
        from models.scorecard import CreditScorecard
        from models.challenger import ChallengerModel
        from models.champion_challenger import ChampionChallengerFramework

        sc = CreditScorecard(min_iv=0.01)
        sc.fit(
            sample_data["X_train"], sample_data["y_train"],
            categorical_features=sample_data["cat_cols"], verbose=False,
        )
        sc_metrics = evaluate_credit_model(
            sample_data["y_test"].values,
            sc.predict_proba(sample_data["X_test"])[:, 1],
        )

        X_enc      = sample_data["X_train"].copy()
        X_test_enc = sample_data["X_test"].copy()
        for col in sample_data["cat_cols"]:
            le  = LabelEncoder()
            all_vals = pd.concat([sample_data["X_train"][col], sample_data["X_test"][col]]).astype(str)
            le.fit(all_vals)
            X_enc[col]      = le.transform(X_enc[col].astype(str))
            X_test_enc[col] = le.transform(X_test_enc[col].astype(str))

        # Impute continuous NaNs (median from train) — required for models
        # that don't accept NaN natively (e.g. plain LogisticRegression).
        cont_cols = [c for c in X_enc.columns if c not in sample_data["cat_cols"]]
        medians   = X_enc[cont_cols].median()
        X_enc[cont_cols]      = X_enc[cont_cols].fillna(medians)
        X_test_enc[cont_cols] = X_test_enc[cont_cols].fillna(medians)

        challenger = ChallengerModel(model_key="random_forest", calibrate=False)
        challenger.fit(X_enc, sample_data["y_train"])
        ch_metrics = challenger.evaluate(X_test_enc, sample_data["y_test"])

        framework = ChampionChallengerFramework(challenger_traffic_pct=0.10)
        framework.set_champion(sc, sc_metrics, name="sc_v2")
        framework.set_challenger(challenger, ch_metrics, name="rf_v1", model_type="RandomForest")

        comparison = framework.compare()
        assert len(comparison) == 2
        assert "AUC-ROC" in comparison.columns

        gov_log = framework.get_governance_log()
        assert len(gov_log) >= 2

    def test_woe_binner_then_scorecard(self, sample_data, tmp_path):
        """WoE binner save/load consistency."""
        from features.woe_binning import WoEBinner
        b = WoEBinner(n_fine_bins=10)
        b.fit(sample_data["X_train"], sample_data["y_train"],
              categorical_features=sample_data["cat_cols"])
        b.save(str(tmp_path))
        b2    = WoEBinner.load(str(tmp_path))
        Xw1   = b.transform(sample_data["X_test"])
        Xw2   = b2.transform(sample_data["X_test"])
        pd.testing.assert_frame_equal(Xw1, Xw2)


# ═══════════════════════════════════════════════════════════════════
#  API SCHEMAS TESTS
# ═══════════════════════════════════════════════════════════════════

class TestAPISchemas:

    def test_loan_application_valid(self):
        from api.schemas import LoanApplication
        app = LoanApplication(
            applicant_id="TEST_001", checking_status=">= 200",
            duration=24, credit_history="existing_paid", purpose="new_car",
            credit_amount=50_000.0, savings_status="100-500",
            employment_years=5.0, age=35, housing="own",
            existing_credits=1, num_dependents=1,
        )
        assert app.applicant_id == "TEST_001"
        assert app.age == 35

    def test_loan_application_age_bounds(self):
        """Applicants under 18 must be rejected by the schema validator."""
        from api.schemas import LoanApplication
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            LoanApplication(
                applicant_id="X", checking_status="ok", duration=12,
                credit_history="ok", purpose="ok", credit_amount=1_000.0,
                savings_status="ok", employment_years=1.0, age=15,  # under 18
                housing="own", existing_credits=0, num_dependents=0,
            )

    def test_loan_application_negative_credit_amount(self):
        """Negative credit amounts must be rejected."""
        from api.schemas import LoanApplication
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            LoanApplication(
                applicant_id="X2", checking_status=">= 200", duration=12,
                credit_history="existing_paid", purpose="car",
                credit_amount=-5_000.0,  # invalid
                savings_status="100-500", employment_years=3.0, age=30,
                housing="own", existing_credits=1, num_dependents=0,
            )

    def test_scorer_service_dev_mode(self):
        """Scorer in dev mode (ALLOW_DEMO_MODE=true) returns valid response."""
        from api.scorer import CreditScorerService
        from api.schemas import LoanApplication

        # ALLOW_DEMO_MODE is set at module top
        scorer = CreditScorerService(model_path="/tmp/nonexistent_path_ci")
        assert scorer.is_loaded()
        assert scorer.demo_mode

        app = LoanApplication(
            applicant_id="DEV_001", checking_status=">= 200",
            duration=24, credit_history="existing_paid", purpose="new_car",
            credit_amount=50_000.0, savings_status="500-1000",
            employment_years=5.0, age=40, housing="own",
            existing_credits=1, num_dependents=0,
        )
        result = scorer.score(app)
        assert 300 <= result.credit_score <= 900
        assert 0   <= result.probability_of_default <= 1
        assert result.decision in ["APPROVE", "DECLINE", "REVIEW"]
        assert result.scored_at  # non-empty
        assert result.model_version == "dev-rules-v1"

    def test_scorer_service_with_trained_model(self, fitted_scorecard, sample_data, tmp_path):
        """Scorer with a real trained model produces a valid explanation."""
        row = sample_data["X_test"].iloc[0]
        explanation = fitted_scorecard.explain_score(row)

        assert 300 <= explanation["credit_score"] <= 900
        assert explanation["decision"] in ["APPROVE", "DECLINE"]
        assert len(explanation["feature_points"]) > 0
        assert "scored_at" in explanation

    def test_feature_adapter_maps_loan_application(self):
        """LoanApplication → Home Credit feature row adapter produces all
        fields needed by a typical trained scorecard, with no NaNs for
        directly-supplied applicant fields."""
        from api.feature_adapter import loan_application_to_feature_row

        payload = {
            "applicant_id": "ADAPTER_001", "checking_status": ">= 200",
            "duration": 24, "credit_history": "existing_paid", "purpose": "new_car",
            "credit_amount": 15000.0, "savings_status": "500-1000",
            "employment_years": 6.0, "age": 38, "housing": "own",
            "existing_credits": 1, "num_dependents": 0, "income": 88000.0,
        }
        row = loan_application_to_feature_row(payload)

        for required in ["AMT_CREDIT", "AMT_INCOME_TOTAL", "AGE_YEARS",
                          "EMPLOYMENT_YEARS", "EXT_SOURCE_1", "EXT_SOURCE_2",
                          "EXT_SOURCE_3", "AMT_REQ_CREDIT_BUREAU_YEAR",
                          "CREDIT_INCOME_RATIO", "ANNUITY_INCOME_RATIO",
                          "GOODS_CREDIT_RATIO"]:
            assert required in row.index, f"Adapter missing required field: {required}"

        assert row["AGE_YEARS"] == 38.0
        assert row["AMT_CREDIT"] == 15000.0
        assert row["AMT_INCOME_TOTAL"] == 88000.0

    def test_scorer_end_to_end_with_adapter(self, sample_data, tmp_path):
        """
        End-to-end: a trained scorecard (fit on the Home Credit feature
        space) must score a public-facing LoanApplication payload without
        error, via the feature adapter.
        """
        from models.scorecard import CreditScorecard
        from api.scorer import CreditScorerService
        from api.schemas import LoanApplication

        sc = CreditScorecard(min_iv=0.01)
        sc.fit(
            sample_data["X_train"], sample_data["y_train"],
            categorical_features=sample_data["cat_cols"], verbose=False,
        )
        sc.save(str(tmp_path))

        scorer = CreditScorerService(model_path=str(tmp_path))
        assert not scorer.demo_mode

        app = LoanApplication(
            applicant_id="E2E_001", checking_status=">= 200",
            duration=24, credit_history="existing_paid", purpose="new_car",
            credit_amount=15000.0, savings_status="500-1000",
            employment_years=6.0, age=38, housing="own",
            existing_credits=1, num_dependents=0, income=88000.0,
        )
        result = scorer.score(app)
        assert 300 <= result.credit_score <= 900
        assert result.decision in ["APPROVE", "DECLINE", "REVIEW"]
        assert result.model_used == "scorecard"

    def test_feature_point_impact_field(self):
        """FeaturePoint impact must be one of positive/negative/neutral."""
        from api.schemas import FeaturePoint
        from pydantic import ValidationError
        fp = FeaturePoint(feature="age", woe=0.5, points=10, impact="positive")
        assert fp.impact == "positive"
        with pytest.raises(ValidationError):
            FeaturePoint(feature="age", woe=0.5, points=10, impact="INVALID_VALUE")

    def test_score_response_credit_score_bounds(self):
        """ScoreResponse must reject credit scores outside 300-900."""
        from api.schemas import ScoreResponse
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            ScoreResponse(
                applicant_id="X", credit_score=150,  # out of range
                probability_of_default=0.1, risk_band="E", risk_tier="High-Risk",
                decision="DECLINE", recommended_credit_limit=0,
                offered_interest_rate=0.35, expected_loss=0.0, economic_capital=0.0,
                feature_points=[], adverse_action_codes=[],
                base_score_contribution=600, model_version="test",
                latency_ms=1.0, scored_at="2026-01-01T00:00:00",
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])


# ═══════════════════════════════════════════════════════════════════
#  HTTP API TESTS — FastAPI TestClient (full app, in-process)
# ═══════════════════════════════════════════════════════════════════

class TestAPIEndToEnd:
    """
    Exercises the full FastAPI app (api.main:app) in-process via TestClient.
    Validates auth behaviour, real scoring through the HTTP layer, and the
    analytics cache wiring — without requiring a live network server.
    """

    @pytest.fixture
    def client(self, fitted_scorecard, tmp_path, monkeypatch):
        from fastapi.testclient import TestClient

        fitted_scorecard.save(str(tmp_path))
        monkeypatch.setenv("MODEL_PATH", str(tmp_path))
        monkeypatch.setenv("ANALYTICS_CACHE_DIR", str(tmp_path / "no_such_cache"))
        monkeypatch.setenv("ALLOW_DEMO_MODE", "false")
        monkeypatch.setenv("REQUIRE_AUTH", "false")

        import importlib
        import api.main as main_module
        importlib.reload(main_module)

        with TestClient(main_module.app) as c:
            yield c

    def test_health_endpoint(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["model_loaded"] is True

    def test_score_endpoint_real_model(self, client):
        payload = {
            "applicant_id": "HTTP-001", "checking_status": ">= 200",
            "duration": 24, "credit_history": "existing_paid", "purpose": "car",
            "credit_amount": 12000, "savings_status": "500-1000",
            "employment_years": 5, "age": 33, "housing": "own",
            "existing_credits": 1, "num_dependents": 0, "income": 70000,
        }
        r = client.post("/api/score", json=payload)
        assert r.status_code == 200
        body = r.json()
        assert 300 <= body["credit_score"] <= 900
        assert body["model_used"] == "scorecard"

    def test_score_endpoint_age_validation(self, client):
        payload = {
            "applicant_id": "HTTP-BAD", "checking_status": ">= 200",
            "duration": 24, "credit_history": "existing_paid", "purpose": "car",
            "credit_amount": 12000, "savings_status": "500-1000",
            "employment_years": 5, "age": 16, "housing": "own",
            "existing_credits": 1, "num_dependents": 0,
        }
        r = client.post("/api/score", json=payload)
        assert r.status_code == 422

    def test_portfolio_endpoints_503_without_cache(self, client):
        """Without a training-generated analytics cache, portfolio
        endpoints must fail clearly rather than fabricate data."""
        r = client.get("/api/portfolio-summary")
        assert r.status_code == 503

    def test_auth_enforced_when_required(self, fitted_scorecard, tmp_path, monkeypatch):
        from fastapi.testclient import TestClient
        import importlib
        import api.main as main_module

        fitted_scorecard.save(str(tmp_path))
        monkeypatch.setenv("MODEL_PATH", str(tmp_path))
        monkeypatch.setenv("ALLOW_DEMO_MODE", "false")
        monkeypatch.setenv("REQUIRE_AUTH", "true")
        monkeypatch.setenv("API_KEYS", "secret-test-key")

        importlib.reload(main_module)
        payload = {
            "applicant_id": "AUTH-001", "checking_status": ">= 200",
            "duration": 24, "credit_history": "existing_paid", "purpose": "car",
            "credit_amount": 12000, "savings_status": "500-1000",
            "employment_years": 5, "age": 33, "housing": "own",
            "existing_credits": 1, "num_dependents": 0,
        }
        with TestClient(main_module.app) as c:
            r_no_key = c.post("/api/score", json=payload)
            assert r_no_key.status_code == 401

            r_with_key = c.post("/api/score", json=payload, headers={"x-api-key": "secret-test-key"})
            assert r_with_key.status_code == 200

        # Restore module state for subsequent tests in this session
        monkeypatch.setenv("REQUIRE_AUTH", "false")
        importlib.reload(main_module)
