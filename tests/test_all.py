"""
Comprehensive test suite — Credit Risk Scorecard Enterprise v2
==============================================================
Covers: Unit, Integration, Data Validation, Model Validation, API smoke.
Run: cd credit-risk-scorecard && python -m pytest tests/test_all.py -v
"""
import sys, os

from data.loader import load_home_credit
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
import pytest

# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def sample_data():
    """Shared small dataset for fast tests."""
    from data.loader import load_home_credit, split_data

    df, _ = load_home_credit(verbose=False)
    df = df.sample(n=500, random_state=42)

    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)

    cat_cols = [
        c for c in X_train.columns
        if c not in X_train.select_dtypes(include=["number"]).columns
    ]

    return {
        "X_train": X_train,
        "y_train": y_train,
        "X_val": X_val,
        "y_val": y_val,
        "X_test": X_test,
        "y_test": y_test,
        "cat_cols": cat_cols,
        "df": df,
    }

@pytest.fixture(scope="session")
def fitted_binner(sample_data):
    from features.woe_binning import WoEBinner
    binner = WoEBinner(n_fine_bins=10, force_monotone=True, use_chi2_merge=True)
    binner.fit(sample_data["X_train"], sample_data["y_train"],
               categorical_features=sample_data["cat_cols"])
    return binner


@pytest.fixture(scope="session")
def fitted_scorecard(sample_data):
    from models.scorecard import CreditScorecard
    sc = CreditScorecard(pdo=20, base_score=600, base_odds=50.0, min_iv=0.01)
    sc.fit(sample_data["X_train"], sample_data["y_train"],
           categorical_features=sample_data["cat_cols"], verbose=False)
    return sc


# ═══════════════════════════════════════════════════════════════════
#  UNIT TESTS — WoE Binning
# ═══════════════════════════════════════════════════════════════════

class TestWoEBinning:

    def test_fit_continuous(self, sample_data):
        from features.woe_binning import WoEBinner
        b = WoEBinner(n_fine_bins=10, force_monotone=True)
        b.fit_continuous(sample_data["X_train"]["age"], sample_data["y_train"], "age")
        assert "age" in b.bins_
        assert "age" in b.iv_
        assert b.iv_["age"] >= 0
        assert len(b.bins_["age"]) >= 2

    def test_fit_categorical(self, sample_data):
        from features.woe_binning import WoEBinner
        b = WoEBinner()
        col = sample_data["cat_cols"][0] if sample_data["cat_cols"] else "housing"
        if col in sample_data["X_train"].columns:
            b.fit_categorical(sample_data["X_train"][col], sample_data["y_train"], col)
            assert col in b.bins_
            stats = b.bins_[col]
            assert "woe" in stats.columns
            assert "iv" in stats.columns

    def test_woe_monotonicity_continuous(self, fitted_binner):
        """WoE values for continuous features should be monotone."""
        for feat, df in fitted_binner.bins_.items():
            if fitted_binner.feature_type_.get(feat) == "continuous":
                valid_bins = df[df["bin_idx"] >= 0]["woe"].values
                if len(valid_bins) > 2:
                    diffs = np.diff(valid_bins)
                    mono = np.all(diffs >= -1e-6) or np.all(diffs <= 1e-6)
                    assert mono, f"Feature '{feat}' WoE not monotone: {valid_bins}"

    def test_iv_non_negative(self, fitted_binner):
        """All IV values must be non-negative."""
        for feat, iv in fitted_binner.iv_.items():
            assert iv >= 0, f"Negative IV for feature '{feat}': {iv}"

    def test_transform_no_nan(self, fitted_binner, sample_data):
        """WoE transform must not return NaN."""
        X_woe = fitted_binner.transform(sample_data["X_test"])
        assert not X_woe.isna().any().any(), "WoE transform returned NaN values"

    def test_transform_shape(self, fitted_binner, sample_data):
        X_test = sample_data["X_test"]
        features = [f for f in X_test.columns if f in fitted_binner.bins_]
        X_woe = fitted_binner.transform(X_test, features)
        assert X_woe.shape[0] == len(X_test)
        assert X_woe.shape[1] == len(features)

    def test_iv_summary_columns(self, fitted_binner):
        iv_df = fitted_binner.get_iv_summary()
        for col in ["feature", "iv", "strength", "type", "n_bins"]:
            assert col in iv_df.columns

    def test_missing_value_bin(self, sample_data):
        from features.woe_binning import WoEBinner
        b = WoEBinner()
        series_with_nan = sample_data["X_train"]["age"].copy()
        series_with_nan.iloc[:20] = np.nan
        b.fit_continuous(series_with_nan, sample_data["y_train"], "age_nan")
        stats = b.bins_["age_nan"]
        has_missing_bin = (stats["bin_idx"] == -1).any()
        assert has_missing_bin, "Missing value bin not created"

    def test_save_load(self, fitted_binner, tmp_path):
        fitted_binner.save(str(tmp_path))
        from features.woe_binning import WoEBinner
        loaded = WoEBinner.load(str(tmp_path))
        assert set(loaded.bins_.keys()) == set(fitted_binner.bins_.keys())
        assert loaded.iv_ == fitted_binner.iv_

    def test_csi_stable(self, fitted_binner, sample_data):
        """CSI between same dataset should be near 0."""
        feat = list(fitted_binner.bins_.keys())[0]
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
        np.random.seed(42)
        y_true  = np.random.binomial(1, 0.2, 1000)
        # Make scores correlated with truth for realistic metrics
        y_score = np.clip(y_true * 0.5 + np.random.beta(2, 5, 1000), 0.01, 0.99)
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
        # PSI of distribution vs itself should be near 0
        psi_r = population_stability_index(y_score, y_score)
        assert psi_r["psi"] < 0.01

    def test_psi_detects_shift(self):
        from eval.metrics import population_stability_index
        np.random.seed(0)
        ref = np.random.beta(2, 5, 1000)
        cur = np.random.beta(5, 2, 1000)   # very different distribution
        psi_r = population_stability_index(ref, cur)
        assert psi_r["psi"] > 0.25, "PSI should detect major shift"
        assert psi_r["status"] == "MAJOR SHIFT"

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
        assert result["risk_tier"] in ["Prime","Near-Prime","Sub-Prime","High-Risk","Decline"]

    def test_calibration_analysis(self, mock_predictions):
        from eval.metrics import calibration_analysis
        y_true, y_score = mock_predictions
        cal = calibration_analysis(y_true, y_score)
        assert 0 <= cal.hosmer_lemeshow_pval <= 1
        assert 0 < cal.mean_predicted_pd < 1
        assert isinstance(cal.is_well_calibrated, bool)

    def test_hosmer_lemeshow_well_calibrated(self):
        """A perfectly calibrated model should have high p-value."""
        from eval.metrics import hosmer_lemeshow_test
        np.random.seed(0)
        n = 500
        y_score = np.random.uniform(0.05, 0.40, n)
        y_true  = np.random.binomial(1, y_score)
        hl_stat, p_val = hosmer_lemeshow_test(y_true, y_score)
        assert p_val > 0.01, f"H-L p-value too low: {p_val}"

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
        assert table is not None
        assert len(table) > 0
        assert "feature" in table.columns
        assert "points" in table.columns
        assert "woe" in table.columns

    def test_explain_score_keys(self, fitted_scorecard, sample_data):
        row = sample_data["X_test"].iloc[0]
        expl = fitted_scorecard.explain_score(row)
        required = ["credit_score","probability_of_default","risk_band",
                    "decision","feature_points","adverse_action_codes",
                    "expected_loss","offered_interest_rate"]
        for k in required:
            assert k in expl, f"Missing key: {k}"

    def test_explain_score_values(self, fitted_scorecard, sample_data):
        row = sample_data["X_test"].iloc[0]
        expl = fitted_scorecard.explain_score(row)
        assert 300 <= expl["credit_score"] <= 900
        assert 0 <= expl["probability_of_default"] <= 1
        assert expl["decision"] in ["APPROVE", "DECLINE"]
        assert expl["recommended_credit_limit"] >= 0
        assert 0 < expl["offered_interest_rate"] < 2

    def test_adverse_action_codes(self, fitted_scorecard, sample_data):
        row = sample_data["X_test"].iloc[0]
        expl = fitted_scorecard.explain_score(row)
        for aa in expl["adverse_action_codes"]:
            assert "reason_code" in aa
            assert "description" in aa
            assert aa["points_impact"] <= 0

    def test_batch_predict_shape(self, fitted_scorecard, sample_data):
        batch_df = fitted_scorecard.predict_batch(sample_data["X_test"].head(20))
        assert len(batch_df) == 20
        assert "credit_score" in batch_df.columns
        assert "decision" in batch_df.columns

    def test_scorecard_save_load(self, fitted_scorecard, sample_data, tmp_path):
        fitted_scorecard.save(str(tmp_path))
        from models.scorecard import CreditScorecard
        loaded = CreditScorecard.load(str(tmp_path))
        orig_scores  = fitted_scorecard.predict_score(sample_data["X_test"])
        loaded_scores = loaded.predict_score(sample_data["X_test"])
        np.testing.assert_array_equal(orig_scores, loaded_scores)

    def test_higher_pd_lower_score(self, fitted_scorecard, sample_data):
        """Monotonicity: higher PD → lower credit score."""
        pd_vals = fitted_scorecard.predict_proba(sample_data["X_test"])[:, 1]
        scores  = fitted_scorecard.predict_score(sample_data["X_test"])
        corr = np.corrcoef(pd_vals, scores)[0, 1]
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
        np.random.seed(42)
        n = 1000
        y_true  = np.random.binomial(1, 0.2, n)
        y_score = np.clip(
            0.6 * y_true + 0.4 * np.random.beta(2, 5, n), 0.01, 0.99
        )
        return y_true, y_score

    def test_validation_report_structure(self, validator, good_predictions):
        from validation.model_validation import ValidationReport
        y_true, y_score = good_predictions
        report = validator.validate(y_true, y_score)
        assert isinstance(report, ValidationReport)
        assert report.overall_status in ["PASS", "CONDITIONAL PASS — Review Warnings", "FAIL"]
        assert len(report.results) >= 8

    def test_validation_dataframe(self, validator, good_predictions):
        y_true, y_score = good_predictions
        report = validator.validate(y_true, y_score)
        df = report.to_dataframe()
        assert "test" in df.columns
        assert "status" in df.columns
        assert "value" in df.columns

    def test_auc_threshold(self, validator):
        np.random.seed(0)
        y_true  = np.array([1]*200 + [0]*800)
        y_score_good = np.concatenate([
            np.random.uniform(0.5, 0.9, 200),
            np.random.uniform(0.1, 0.5, 800)
        ])
        report = validator.validate(y_true, y_score_good)
        auc_result = next(r for r in report.results if r.test_name == "AUC-ROC")
        assert auc_result.status in ["PASS", "WARN"]

    def test_psi_check(self, validator, good_predictions):
        y_true, y_score = good_predictions
        # Same train/test → PSI should be low → PASS
        report = validator.validate(y_true, y_score, y_score_train=y_score)
        psi_result = next((r for r in report.results if "PSI" in r.test_name), None)
        if psi_result:
            assert psi_result.status == "PASS"


# ═══════════════════════════════════════════════════════════════════
#  UNIT TESTS — Monitoring
# ═══════════════════════════════════════════════════════════════════

class TestMonitoring:

    def test_psi_stable(self):
        from monitoring.drift_monitor import compute_psi
        np.random.seed(0)
        scores = np.random.beta(2, 5, 1000)
        psi_r  = compute_psi(scores, scores)
        assert psi_r["psi"] < 0.01

    def test_psi_major_shift(self):
        from monitoring.drift_monitor import compute_psi
        ref = np.random.beta(2, 5, 1000)
        cur = np.random.beta(5, 2, 1000)
        psi_r = compute_psi(ref, cur)
        assert psi_r["psi"] > 0.25
        assert psi_r["status"] == "MAJOR SHIFT"

    def test_feature_drift_ks(self, sample_data):
        from monitoring.drift_monitor import detect_feature_drift
        drift_df = detect_feature_drift(
            sample_data["X_train"].select_dtypes(include=["number"]),
            sample_data["X_test"].select_dtypes(include=["number"]),
        )
        assert len(drift_df) > 0
        assert "csi" in drift_df.columns
        assert "alert" in drift_df.columns

    def test_monitor_snapshot(self, fitted_scorecard, sample_data):
        from monitoring.drift_monitor import ModelMonitor
        monitor = ModelMonitor()
        train_scores = fitted_scorecard.predict_proba(sample_data["X_train"])[:, 1]
        test_scores  = fitted_scorecard.predict_proba(sample_data["X_test"])[:, 1]
        monitor.set_reference(train_scores)
        snap = monitor.snapshot(test_scores, period="Q1-2026")
        assert snap.psi >= 0
        assert snap.psi_status in ["STABLE", "MINOR SHIFT", "MAJOR SHIFT"]
        assert snap.alert_level in ["GREEN", "YELLOW", "RED"]

    def test_monitor_dashboard_data(self, fitted_scorecard, sample_data):
        from monitoring.drift_monitor import ModelMonitor
        monitor = ModelMonitor()
        train_scores = fitted_scorecard.predict_proba(sample_data["X_train"])[:, 1]
        test_scores  = fitted_scorecard.predict_proba(sample_data["X_test"])[:, 1]
        monitor.set_reference(train_scores)
        monitor.snapshot(test_scores, period="Q1")
        data = monitor.dashboard_data()
        assert "latest_psi" in data
        assert "psi_trend" in data
        assert len(data["psi_trend"]) >= 1

    def test_performance_drift_detection(self):
        from monitoring.drift_monitor import detect_performance_drift
        history = [
            {"auc_roc": 0.78, "period": "Q1"},
            {"auc_roc": 0.77, "period": "Q2"},
            {"auc_roc": 0.76, "period": "Q3"},
            {"auc_roc": 0.65, "period": "Q4"},   # big drop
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
        np.random.seed(0)
        scores = np.random.randint(350, 850, 500)
        dist = score_distribution_analysis(scores)
        assert "mean" in dist and "std" in dist
        assert "bands" in dist
        assert len(dist["bands"]) > 0

    def test_approval_analytics(self):
        from risk_analytics.portfolio_analytics import approval_analytics
        np.random.seed(0)
        scores  = np.random.randint(400, 850, 500)
        y_true  = np.random.binomial(1, 0.2, 500)
        df = approval_analytics(scores, y_true, cutoffs=[550, 600, 650])
        assert len(df) == 3
        assert "approval_rate" in df.columns
        assert all(df["approval_rate"].between(0, 1))

    def test_expected_loss_portfolio(self):
        from risk_analytics.portfolio_analytics import expected_loss_portfolio
        np.random.seed(0)
        pds = np.random.uniform(0.02, 0.30, 500)
        result = expected_loss_portfolio(pds)
        assert result["n_loans"] == 500
        assert result["total_expected_loss"] > 0
        assert result["el_rate"] > 0
        assert "band_summary" in result

    def test_cohort_analysis(self, sample_data):
        from risk_analytics.portfolio_analytics import cohort_analysis
        np.random.seed(0)
        df = sample_data["df"].copy()
        df["score"] = np.random.randint(350, 850, len(df))
        cohort = cohort_analysis(df, "score", "target", n_bands=5)
        assert len(cohort) <= 5
        assert "bad_rate" in cohort.columns

    def test_risk_concentration(self, sample_data):
        from risk_analytics.portfolio_analytics import risk_concentration_analysis
        np.random.seed(0)
        df = sample_data["df"].copy()
        df["score"] = np.random.randint(350, 850, len(df))
        result = risk_concentration_analysis(df, "score", "target")
        assert "hhi_score_concentration" in result
        assert 0 <= result["hhi_score_concentration"] <= 1


# ═══════════════════════════════════════════════════════════════════
#  INTEGRATION TESTS — Full Pipeline
# ═══════════════════════════════════════════════════════════════════

class TestIntegration:

    def test_full_scorecard_pipeline(self, sample_data):
        """End-to-end: fit scorecard → validate → monitor → explain."""
        from models.scorecard import CreditScorecard
        from validation.model_validation import ModelValidator
        from monitoring.drift_monitor import ModelMonitor

        sc = CreditScorecard(min_iv=0.01, calibrate=True)
        sc.fit(sample_data["X_train"], sample_data["y_train"],
               categorical_features=sample_data["cat_cols"], verbose=False)

        # Predict
        scores = sc.predict_score(sample_data["X_test"])
        pds    = sc.predict_proba(sample_data["X_test"])[:, 1]

        assert len(scores) == len(sample_data["X_test"])
        assert all(300 <= s <= 900 for s in scores)

        # Validate
        validator = ModelValidator()
        report = validator.validate(
            sample_data["y_test"].values,
            pds,
            y_score_train=sc.predict_proba(sample_data["X_train"])[:, 1],
        )
        assert report.overall_status in ["PASS","CONDITIONAL PASS — Review Warnings","FAIL"]

        # Monitor
        monitor = ModelMonitor()
        train_pds = sc.predict_proba(sample_data["X_train"])[:, 1]
        monitor.set_reference(train_pds)
        snap = monitor.snapshot(pds, period="test")
        assert snap.psi >= 0

        # Explain
        explanation = sc.explain_score(sample_data["X_test"].iloc[0])
        assert "credit_score" in explanation
        assert "adverse_action_codes" in explanation

    def test_champion_challenger(self, sample_data):
        """Champion-challenger comparison and governance log."""
        from models.scorecard import CreditScorecard
        from models.challenger import ChallengerModel
        from models.champion_challenger import ChampionChallengerFramework
        from eval.metrics import evaluate_credit_model

        sc = CreditScorecard(min_iv=0.01)
        sc.fit(sample_data["X_train"], sample_data["y_train"],
               categorical_features=sample_data["cat_cols"], verbose=False)
        sc_metrics = evaluate_credit_model(
            sample_data["y_test"].values,
            sc.predict_proba(sample_data["X_test"])[:, 1]
        )

        # Challenger on encoded data
        from sklearn.preprocessing import LabelEncoder
        X_enc = sample_data["X_train"].copy()
        X_test_enc = sample_data["X_test"].copy()
        for col in sample_data["cat_cols"]:
            le = LabelEncoder()
            all_vals = pd.concat([sample_data["X_train"][col], sample_data["X_test"][col]]).astype(str)
            le.fit(all_vals)
            X_enc[col]     = le.transform(X_enc[col].astype(str))
            X_test_enc[col] = le.transform(X_test_enc[col].astype(str))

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
        """WoE binner save/load then scorecard is consistent."""
        from features.woe_binning import WoEBinner
        b = WoEBinner(n_fine_bins=10)
        b.fit(sample_data["X_train"], sample_data["y_train"],
              categorical_features=sample_data["cat_cols"])
        b.save(str(tmp_path))
        b2 = WoEBinner.load(str(tmp_path))
        X_woe1 = b.transform(sample_data["X_test"])
        X_woe2 = b2.transform(sample_data["X_test"])
        pd.testing.assert_frame_equal(X_woe1, X_woe2)


# ═══════════════════════════════════════════════════════════════════
#  DATA VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════

class TestDataValidation:

    def test_synthetic_data_schema(self):
        from data.loader import create_synthetic_credit_data
        df = create_synthetic_credit_data(200)
        expected_cols = {"checking_status","duration","credit_history","credit_amount",
                         "savings_status","employment_years","age","housing",
                         "existing_credits","num_dependents","income","target"}
        assert expected_cols.issubset(set(df.columns))

    def test_target_binary(self):
        from data.loader import create_synthetic_credit_data
        df = create_synthetic_credit_data(200)
        assert set(df["target"].unique()).issubset({0, 1})

    def test_no_all_null_columns(self):
        from data.loader import create_synthetic_credit_data
        df = create_synthetic_credit_data(200)
        null_fracs = df.isnull().mean()
        all_null = null_fracs[null_fracs == 1.0]
        assert len(all_null) == 0, f"Columns with all nulls: {list(all_null.index)}"

    def test_bad_rate_reasonable(self):
        from data.loader import create_synthetic_credit_data
        df = create_synthetic_credit_data(500)
        bad_rate = df["target"].mean()
        assert 0.05 <= bad_rate <= 0.40, f"Bad rate {bad_rate:.2%} out of range"

    def test_split_stratified(self):
        from data.loader import create_synthetic_credit_data, split_data
        df = create_synthetic_credit_data(500)
        X_tr, X_v, X_te, y_tr, y_v, y_te = split_data(df)
        # Each split should have similar bad rate
        for y, name in [(y_tr,"train"),(y_v,"val"),(y_te,"test")]:
            br = y.mean()
            overall = df["target"].mean()
            assert abs(br - overall) < 0.08, f"{name} bad rate {br:.2%} deviates from {overall:.2%}"

    def test_age_positive(self):
        from data.loader import create_synthetic_credit_data
        df = create_synthetic_credit_data(200)
        assert (df["age"] >= 18).all()
        assert (df["age"] <= 80).all()

    def test_credit_amount_positive(self):
        from data.loader import create_synthetic_credit_data
        df = create_synthetic_credit_data(200)
        assert (df["credit_amount"] > 0).all()

    def test_no_duplicate_ids(self):
        from data.loader import create_synthetic_credit_data
        df = create_synthetic_credit_data(500)
        assert df.index.is_unique


# ═══════════════════════════════════════════════════════════════════
#  API SMOKE TESTS (no server required — uses schemas directly)
# ═══════════════════════════════════════════════════════════════════

class TestAPISchemas:

    def test_loan_application_valid(self):
        from api.schemas import LoanApplication
        app = LoanApplication(
            applicant_id="TEST_001", checking_status=">= 200",
            duration=24, credit_history="existing_paid", purpose="new_car",
            credit_amount=50000.0, savings_status="100-500",
            employment_years=5.0, age=35, housing="own",
            existing_credits=1, num_dependents=1,
        )
        assert app.applicant_id == "TEST_001"
        assert app.age == 35

    def test_loan_application_age_bounds(self):
        from api.schemas import LoanApplication
        import pydantic
        with pytest.raises((pydantic.ValidationError, ValueError)):
            LoanApplication(
                applicant_id="X", checking_status="ok", duration=12,
                credit_history="ok", purpose="ok", credit_amount=1000,
                savings_status="ok", employment_years=1, age=15,  # under 18
                housing="own", existing_credits=0, num_dependents=0,
            )

    def test_scorer_service_demo_mode(self):
        """Scorer should work in demo mode without a trained model."""
        from api.scorer import CreditScorerService
        from api.schemas import LoanApplication
        scorer = CreditScorerService(model_path="/tmp/nonexistent_path")
        app = LoanApplication(
            applicant_id="DEMO_001", checking_status=">= 200",
            duration=24, credit_history="existing_paid", purpose="new_car",
            credit_amount=50000, savings_status="500-1000",
            employment_years=5, age=40, housing="own",
            existing_credits=1, num_dependents=0,
        )
        result = scorer.score(app)
        assert 300 <= result.credit_score <= 900
        assert 0 <= result.probability_of_default <= 1
        assert result.decision in ["APPROVE", "DECLINE"]

    def test_scorer_service_with_trained_model(self, fitted_scorecard, sample_data, tmp_path):
        """Scorer with real trained model."""
        from api.scorer import CreditScorerService
        from api.schemas import LoanApplication

        fitted_scorecard.save(str(tmp_path))
        scorer = CreditScorerService(model_path=str(tmp_path))
        assert scorer.scorecard is not None

        app = LoanApplication(
            applicant_id="REAL_001", checking_status="< 0",
            duration=36, credit_history="critical", purpose="car",
            credit_amount=80000, savings_status="< 100",
            employment_years=1, age=25, housing="rent",
            existing_credits=2, num_dependents=2,
        )
        result = scorer.score(app)
        assert 300 <= result.credit_score <= 900
        assert result.decision in ["APPROVE", "DECLINE"]
        assert len(result.feature_points) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
