"""
Unit tests for credit risk metrics and WoE binning.
Run: pytest tests/ -v
"""
import numpy as np
import pandas as pd
import pytest

from eval.metrics import ks_statistic, gini_coefficient, population_stability_index, evaluate_credit_model
from features.woe_binning import WoEBinner


class TestKSStatistic:
    def test_perfect_separation(self):
        y_true  = np.array([1, 1, 1, 0, 0, 0])
        y_score = np.array([0.9, 0.8, 0.7, 0.3, 0.2, 0.1])
        ks, _, _ = ks_statistic(y_true, y_score)
        assert ks == pytest.approx(1.0)

    def test_random_model(self):
        rng = np.random.RandomState(42)
        y_true  = rng.randint(0, 2, 1000)
        y_score = rng.rand(1000)
        ks, _, _ = ks_statistic(y_true, y_score)
        assert 0.0 <= ks <= 1.0

    def test_returns_decile(self):
        y_true  = np.array([1, 1, 0, 0, 1, 0])
        y_score = np.array([0.9, 0.8, 0.6, 0.4, 0.3, 0.1])
        _, decile, _ = ks_statistic(y_true, y_score)
        assert 1 <= decile <= 10


class TestGini:
    def test_perfect_model(self):
        y_true  = np.array([1, 1, 0, 0])
        y_score = np.array([0.9, 0.8, 0.2, 0.1])
        gini = gini_coefficient(y_true, y_score)
        assert gini == pytest.approx(1.0)

    def test_random_model(self):
        rng = np.random.RandomState(42)
        y_true  = rng.randint(0, 2, 1000)
        y_score = rng.rand(1000)
        gini = gini_coefficient(y_true, y_score)
        assert -1.0 <= gini <= 1.0


class TestPSI:
    def test_identical_distributions(self):
        scores = np.random.rand(1000)
        result = population_stability_index(scores, scores)
        assert result["psi"] < 0.01, f"Expected PSI < 0.01 for identical distributions, got {result['psi']}"

    def test_very_different_distributions(self):
        expected = np.random.rand(1000)
        actual   = np.random.rand(1000) + 1.0  # shifted distribution
        result = population_stability_index(expected, actual)
        assert result["psi"] > 0.2, f"Expected PSI > 0.2 for shifted distributions, got {result['psi']}"
        assert result["status"] in {"MINOR SHIFT", "MAJOR SHIFT"}


class TestWoEBinner:
    def make_data(self, n=500):
        rng = np.random.RandomState(42)
        X = pd.Series(rng.randn(n), name="feature")
        y = pd.Series((X > 0).astype(int))
        return X, y

    def test_fit_continuous(self):
        X, y = self.make_data()
        binner = WoEBinner(n_bins=5)
        binner.fit_continuous(X, y, "feature")
        assert "feature" in binner.bins_
        assert "feature" in binner.iv_
        assert binner.iv_["feature"] >= 0

    def test_transform_returns_series(self):
        X, y = self.make_data()
        binner = WoEBinner(n_bins=5)
        binner.fit_continuous(X, y, "feature")
        transformed = binner.transform_feature(X, "feature")
        assert len(transformed) == len(X)
        assert transformed.dtype == float

    def test_iv_summary(self):
        X, y = self.make_data()
        binner = WoEBinner()
        binner.fit_continuous(X, y, "feature")
        summary = binner.get_iv_summary()
        assert "feature" in summary["feature"].values
        assert "strength" in summary.columns

    def test_categorical_fit(self):
        rng = np.random.RandomState(42)
        X = pd.Series(rng.choice(["A", "B", "C"], 300), name="cat_feat")
        y = pd.Series(rng.randint(0, 2, 300))
        binner = WoEBinner()
        binner.fit_categorical(X, y, "cat_feat")
        assert "cat_feat" in binner.bins_


class TestEvaluateCreditModel:
    def test_returns_metrics(self):
        rng = np.random.RandomState(42)
        y_true  = rng.randint(0, 2, 500)
        y_score = rng.rand(500)
        metrics = evaluate_credit_model(y_true, y_score)
        assert hasattr(metrics, "auc_roc")
        assert hasattr(metrics, "ks_statistic")
        assert hasattr(metrics, "gini")

    def test_metrics_in_valid_range(self):
        rng = np.random.RandomState(0)
        y_true  = rng.randint(0, 2, 1000)
        y_score = rng.rand(1000)
        metrics = evaluate_credit_model(y_true, y_score)
        assert 0.0 <= metrics.auc_roc <= 1.0
        assert 0.0 <= metrics.ks_statistic <= 1.0
        assert -1.0 <= metrics.gini <= 1.0
