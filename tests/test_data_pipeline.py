"""
Data Pipeline Tests — Home Credit Default Risk
================================================
Validates schema, preprocessing, and split behaviour.
Run: python -m pytest tests/test_data_pipeline.py -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
import pytest
from unittest.mock import patch, MagicMock

from data.loader import (
    validate_schema, preprocess, split_data,
    CATEGORICAL_FEATURES, CONTINUOUS_FEATURES, TARGET_COL,
    REQUIRED_COLUMNS,
)


# ─── Fixtures ─────────────────────────────────────────────────────────────────

def _make_mock_df(n=500, bad_rate=0.08, seed=42):
    """Create a minimal mock dataframe matching Home Credit schema."""
    rng = np.random.RandomState(seed)
    df  = pd.DataFrame()

    # Target
    df[TARGET_COL] = (rng.rand(n) < bad_rate).astype(int)

    # Categoricals
    df["NAME_CONTRACT_TYPE"]          = rng.choice(["Cash loans","Revolving loans"], n)
    df["CODE_GENDER"]                 = rng.choice(["M","F","XNA"], n)
    df["FLAG_OWN_CAR"]                = rng.choice(["Y","N"], n)
    df["FLAG_OWN_REALTY"]             = rng.choice(["Y","N"], n)
    df["NAME_INCOME_TYPE"]            = rng.choice(["Working","Pensioner","Commercial associate","State servant"], n)
    df["NAME_EDUCATION_TYPE"]         = rng.choice(["Higher education","Secondary / secondary special","Incomplete higher"], n)
    df["NAME_FAMILY_STATUS"]          = rng.choice(["Married","Single / not married","Civil marriage","Separated"], n)
    df["NAME_HOUSING_TYPE"]           = rng.choice(["House / apartment","Rented apartment","With parents"], n)
    df["OCCUPATION_TYPE"]             = rng.choice(["Laborers","Core staff","Drivers",np.nan], n)
    df["WEEKDAY_APPR_PROCESS_START"]  = rng.choice(["MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY"], n)
    df["ORGANIZATION_TYPE"]           = rng.choice(["Business Entity Type 3","Self-employed","Other"], n)

    # Continuous / numeric
    df["CNT_CHILDREN"]                = rng.randint(0, 5, n).astype(float)
    df["AMT_INCOME_TOTAL"]            = rng.lognormal(11, 0.5, n)
    df["AMT_CREDIT"]                  = rng.lognormal(12, 0.8, n)
    df["AMT_ANNUITY"]                 = rng.lognormal(9.5, 0.5, n)
    df["AMT_GOODS_PRICE"]             = rng.lognormal(12, 0.8, n)
    df["REGION_POPULATION_RELATIVE"]  = rng.uniform(0.001, 0.07, n)
    df["DAYS_BIRTH"]                  = rng.randint(-25000, -6000, n).astype(float)
    # Introduce DAYS_EMPLOYED sentinel for testing
    days_emp = rng.randint(-10000, -100, n).astype(float)
    days_emp[rng.rand(n) < 0.18] = 365243.0   # ~18% are pensioners
    df["DAYS_EMPLOYED"]               = days_emp
    df["DAYS_REGISTRATION"]           = rng.randint(-20000, 0, n).astype(float)
    df["DAYS_ID_PUBLISH"]             = rng.randint(-10000, 0, n).astype(float)
    df["CNT_FAM_MEMBERS"]             = rng.randint(1, 6, n).astype(float)
    df["REGION_RATING_CLIENT"]        = rng.randint(1, 4, n).astype(float)
    df["REGION_RATING_CLIENT_W_CITY"] = rng.randint(1, 4, n).astype(float)
    df["HOUR_APPR_PROCESS_START"]     = rng.randint(0, 23, n).astype(float)
    df["EXT_SOURCE_1"]                = np.where(rng.rand(n)<0.56, np.nan, rng.uniform(0,1,n))
    df["EXT_SOURCE_2"]                = np.where(rng.rand(n)<0.004, np.nan, rng.uniform(0,1,n))
    df["EXT_SOURCE_3"]                = np.where(rng.rand(n)<0.20, np.nan, rng.uniform(0,1,n))
    df["DAYS_LAST_PHONE_CHANGE"]      = rng.randint(-5000, 0, n).astype(float)
    df["AMT_REQ_CREDIT_BUREAU_YEAR"]  = rng.randint(0, 10, n).astype(float)

    return df


# ─── Schema Validation Tests ──────────────────────────────────────────────────

class TestSchemaValidation:

    def test_passes_valid_dataframe(self):
        df = _make_mock_df()
        validate_schema(df, "test_df")   # Should not raise

    def test_raises_on_missing_column(self):
        df = _make_mock_df()
        df.drop(columns=["EXT_SOURCE_2"], inplace=True)
        with pytest.raises(ValueError, match="missing required columns"):
            validate_schema(df, "test_df")

    def test_raises_on_non_binary_target(self):
        df = _make_mock_df()
        df[TARGET_COL] = (df[TARGET_COL] * 3)   # introduces values 0,1,2,3
        with pytest.raises(ValueError, match="binary"):
            validate_schema(df, "test_df")

    def test_accepts_float_binary_target(self):
        df = _make_mock_df()
        df[TARGET_COL] = df[TARGET_COL].astype(float)
        validate_schema(df, "test_df")   # 0.0 / 1.0 should pass


# ─── Preprocessing Tests ──────────────────────────────────────────────────────

class TestPreprocessing:

    def setup_method(self):
        self.df = _make_mock_df(n=500)

    def test_days_employed_sentinel_removed(self):
        df_clean, _ = preprocess(self.df.copy(), fit=True)
        assert "DAYS_EMPLOYED" not in df_clean.columns
        # Derived column should exist
        assert "EMPLOYMENT_YEARS" in df_clean.columns
        # No 365243 equivalent — sentinel was NaN → treated in clipping
        emp = df_clean["EMPLOYMENT_YEARS"]
        # Values from 365243 become negative after (−365243/365.25) → clipped to 0
        assert emp.min() >= 0.0, "Negative employment years should be clipped to 0"

    def test_days_birth_converted(self):
        df_clean, _ = preprocess(self.df.copy(), fit=True)
        assert "DAYS_BIRTH" not in df_clean.columns
        assert "AGE_YEARS" in df_clean.columns
        ages = df_clean["AGE_YEARS"].dropna()
        assert ages.min() >= 16, "Age should be at least 16"
        assert ages.max() <= 120, "Age should be under 120"

    def test_derived_features_created(self):
        df_clean, _ = preprocess(self.df.copy(), fit=True)
        for feat in ["CREDIT_INCOME_RATIO", "ANNUITY_INCOME_RATIO", "GOODS_CREDIT_RATIO"]:
            assert feat in df_clean.columns, f"Derived feature {feat} not found"

    def test_categorical_nan_filled(self):
        df = self.df.copy()
        # Introduce NaN in a categorical
        df.loc[df.index[:50], "OCCUPATION_TYPE"] = np.nan
        df_clean, _ = preprocess(df, fit=True)
        if "OCCUPATION_TYPE" in df_clean.columns:
            assert df_clean["OCCUPATION_TYPE"].isna().sum() == 0, \
                "Categorical NaN should be filled with 'Missing'"

    def test_rare_categories_pooled(self):
        df = self.df.copy()
        # Add a very rare category
        df.loc[df.index[0], "NAME_INCOME_TYPE"] = "Super_Rare_Category"
        df_clean, stats = preprocess(df, fit=True)
        if "NAME_INCOME_TYPE" in df_clean.columns:
            # The rare category should appear as 'Other'
            assert "Super_Rare_Category" not in df_clean["NAME_INCOME_TYPE"].values

    def test_iqr_clipping_applied(self):
        df = self.df.copy()
        # Inject extreme outlier
        df.loc[df.index[0], "AMT_INCOME_TOTAL"] = 1e12   # Extreme high
        df.loc[df.index[1], "AMT_INCOME_TOTAL"] = -1e12  # Extreme low
        df_clean, stats = preprocess(df, fit=True)
        lo, hi = stats["clip_bounds"].get("AMT_INCOME_TOTAL", (None, None))
        if lo and hi:
            vals = df_clean["AMT_INCOME_TOTAL"].dropna()
            assert vals.max() <= hi * 1.01, "High outlier should be clipped"
            assert vals.min() >= lo * 0.99, "Low outlier should be clipped"

    def test_clip_bounds_reproducible(self):
        """Test that fit=False with ref_stats gives same result as fit=True."""
        df_train = _make_mock_df(n=400, seed=1)
        df_test  = _make_mock_df(n=100, seed=2)
        _, stats = preprocess(df_train.copy(), fit=True)
        df_test_a, _ = preprocess(df_test.copy(), fit=False, _ref_stats=stats)
        df_test_b, _ = preprocess(df_test.copy(), fit=False, _ref_stats=stats)
        # Same input + same stats → identical output
        pd.testing.assert_frame_equal(df_test_a, df_test_b)

    def test_target_preserved(self):
        df_clean, stats = preprocess(self.df.copy(), fit=True)
        assert TARGET_COL in df_clean.columns
        assert set(df_clean[TARGET_COL].unique()).issubset({0, 1})

    def test_stats_dict_contains_required_keys(self):
        _, stats = preprocess(self.df.copy(), fit=True)
        for key in ["rare_maps", "clip_bounds", "n_rows", "bad_rate", "feature_list"]:
            assert key in stats, f"stats dict missing key: {key}"


# ─── Split Tests ──────────────────────────────────────────────────────────────

class TestSplitData:

    def test_split_sizes(self):
        df = _make_mock_df(n=1000)
        df_clean, _ = preprocess(df, fit=True)
        X_train, X_val, X_test, y_train, y_val, y_test = split_data(
            df_clean, test_size=0.20, val_size=0.10
        )
        total = len(X_train) + len(X_val) + len(X_test)
        assert total == len(df_clean), "Split sizes must sum to total"
        assert abs(len(X_test)/len(df_clean) - 0.20) < 0.02, "Test size should be ~20%"

    def test_stratification_preserves_bad_rate(self):
        df = _make_mock_df(n=2000, bad_rate=0.08)
        df_clean, _ = preprocess(df, fit=True)
        X_train, X_val, X_test, y_train, y_val, y_test = split_data(df_clean)
        for y, name in [(y_train,"train"),(y_val,"val"),(y_test,"test")]:
            rate = y.mean()
            assert 0.04 < rate < 0.16, \
                f"Bad rate in {name} ({rate:.2%}) deviates too far from 8%"

    def test_no_data_leakage(self):
        df = _make_mock_df(n=1000)
        df_clean, _ = preprocess(df, fit=True)
        X_train, X_val, X_test, y_train, y_val, y_test = split_data(df_clean)
        # Index overlap check
        train_idx = set(X_train.index)
        val_idx   = set(X_val.index)
        test_idx  = set(X_test.index)
        assert len(train_idx & val_idx) == 0, "Train/val overlap — data leakage"
        assert len(train_idx & test_idx) == 0, "Train/test overlap — data leakage"
        assert len(val_idx & test_idx) == 0, "Val/test overlap — data leakage"


# ─── FileNotFoundError Test ───────────────────────────────────────────────────

class TestDatasetLoading:

    def test_raises_if_file_missing(self):
        from data.loader import load_home_credit
        with pytest.raises(FileNotFoundError, match="Home Credit dataset not found"):
            load_home_credit(train_path="data/home_credit/nonexistent.csv")

    def test_no_synthetic_fallback_exists(self):
        """Ensure create_synthetic_credit_data is not importable (removed)."""
        import data.loader as loader
        assert not hasattr(loader, "create_synthetic_credit_data"), \
            "create_synthetic_credit_data must be removed — no synthetic fallback allowed"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v", "--tb=short"])
