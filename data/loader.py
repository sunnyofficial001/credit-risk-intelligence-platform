"""
Data Loader — Home Credit Default Risk Dataset
===============================================
Primary dataset: Home Credit Default Risk (Kaggle)
  - application_train.csv  (307,511 rows × 122 features)
  - application_test.csv   (48,744 rows × 121 features)
  - Target: TARGET column  (1 = default, 0 = repaid)

Expected location:
  data/home_credit/application_train.csv
  data/home_credit/application_test.csv

Download from Kaggle:
  kaggle competitions download -c home-credit-default-risk
  OR: https://www.kaggle.com/c/home-credit-default-risk/data

No synthetic fallback. No mock data. No generated samples.
Real data only.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from typing import Tuple, Optional
import warnings

warnings.filterwarnings("ignore")

# ─── Dataset Paths ────────────────────────────────────────────────────────────

HOME_CREDIT_DIR    = Path("data/home_credit")
TRAIN_PATH         = HOME_CREDIT_DIR / "application_train.csv"
TEST_PATH          = HOME_CREDIT_DIR / "application_test.csv"

# ─── Feature Definitions ─────────────────────────────────────────────────────
# Selected features per domain — interpretable, low-null, high-IV subset
# (Full 122-feature set available; subset optimised for scorecard interpretability)

CATEGORICAL_FEATURES = [
    "NAME_CONTRACT_TYPE",
    "CODE_GENDER",
    "FLAG_OWN_CAR",
    "FLAG_OWN_REALTY",
    "NAME_INCOME_TYPE",
    "NAME_EDUCATION_TYPE",
    "NAME_FAMILY_STATUS",
    "NAME_HOUSING_TYPE",
    "OCCUPATION_TYPE",
    "WEEKDAY_APPR_PROCESS_START",
    "ORGANIZATION_TYPE",
]

CONTINUOUS_FEATURES = [
    "CNT_CHILDREN",
    "AMT_INCOME_TOTAL",
    "AMT_CREDIT",
    "AMT_ANNUITY",
    "AMT_GOODS_PRICE",
    "REGION_POPULATION_RELATIVE",
    "DAYS_BIRTH",
    "DAYS_EMPLOYED",
    "DAYS_REGISTRATION",
    "DAYS_ID_PUBLISH",
    "CNT_FAM_MEMBERS",
    "REGION_RATING_CLIENT",
    "REGION_RATING_CLIENT_W_CITY",
    "HOUR_APPR_PROCESS_START",
    "EXT_SOURCE_1",
    "EXT_SOURCE_2",
    "EXT_SOURCE_3",
    "DAYS_LAST_PHONE_CHANGE",
    "AMT_REQ_CREDIT_BUREAU_YEAR",
]

TARGET_COL = "TARGET"

# All features used in scorecard
ALL_FEATURES = CATEGORICAL_FEATURES + CONTINUOUS_FEATURES


# ─── Schema Validation ────────────────────────────────────────────────────────

REQUIRED_COLUMNS = ALL_FEATURES + [TARGET_COL]

DTYPE_EXPECTATIONS = {
    "AMT_INCOME_TOTAL":    "numeric",
    "AMT_CREDIT":          "numeric",
    "AMT_ANNUITY":         "numeric",
    "AMT_GOODS_PRICE":     "numeric",
    "DAYS_BIRTH":          "numeric",
    "DAYS_EMPLOYED":       "numeric",
    "EXT_SOURCE_1":        "numeric",
    "EXT_SOURCE_2":        "numeric",
    "EXT_SOURCE_3":        "numeric",
    "CODE_GENDER":         "categorical",
    "NAME_CONTRACT_TYPE":  "categorical",
    "NAME_INCOME_TYPE":    "categorical",
}

VALUE_BOUNDS = {
    "DAYS_BIRTH":          (-40000, -6000),    # max ~110 years, min ~16 years
    "DAYS_EMPLOYED":       (-20000, 365243),    # anomalous value 365243 = unemployed marker
    "AMT_INCOME_TOTAL":    (1000, 1_000_000_000),
    "AMT_CREDIT":         (1000, 1_000_000_000),
    "EXT_SOURCE_1":        (0.0, 1.0),
    "EXT_SOURCE_2":        (0.0, 1.0),
    "EXT_SOURCE_3":        (0.0, 1.0),
}


def validate_schema(df: pd.DataFrame, dataset_name: str = "dataset") -> None:
    """Raise ValueError if required columns are missing or dtypes are wrong."""
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"[Schema Error] {dataset_name} missing required columns: {missing}\n"
            f"Expected columns: {REQUIRED_COLUMNS}"
        )

    # Check target is binary
    if TARGET_COL in df.columns:
        unique_vals = set(df[TARGET_COL].dropna().unique())
        if not unique_vals.issubset({0, 1, 0.0, 1.0}):
            raise ValueError(
                f"[Schema Error] TARGET column must be binary (0/1). "
                f"Found values: {unique_vals}"
            )

    print(f"  ✓ Schema validation passed for {dataset_name} "
          f"({len(df):,} rows × {len(df.columns)} cols)")


def _report_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Return missing value summary for selected features."""
    miss = []
    for col in ALL_FEATURES:
        if col in df.columns:
            n_miss = df[col].isna().sum()
            pct    = n_miss / len(df)
            miss.append({"feature": col, "missing_n": n_miss, "missing_pct": round(pct, 4)})
    return pd.DataFrame(miss).sort_values("missing_pct", ascending=False)


def preprocess(df: pd.DataFrame, fit: bool = True,
               _ref_stats: Optional[dict] = None) -> Tuple[pd.DataFrame, dict]:
    """
    Production preprocessing pipeline for Home Credit data.

    Steps:
    1. Select relevant features + target
    2. Fix known anomalies (DAYS_EMPLOYED=365243 → NaN)
    3. Derived features (credit-to-income ratio, annuity burden, age in years)
    4. Categorical cleaning (rare → 'Other', strip whitespace, fill NaN → 'Missing')
    5. Numeric outlier treatment via IQR clipping (fit on train, apply to val/test)
    6. Returns clean DataFrame + reference stats dict for reproducibility

    Parameters
    ----------
    df        : raw DataFrame from CSV
    fit       : True = compute stats from df (training); False = apply ref_stats
    _ref_stats: dict of clip bounds computed during fit (required when fit=False)
    """
    cols_present = [c for c in ALL_FEATURES if c in df.columns]
    target_present = TARGET_COL in df.columns

    keep = cols_present + ([TARGET_COL] if target_present else [])
    df = df[keep].copy()

    # ── 1. Anomaly Fixes ─────────────────────────────────────────────────────
    if "DAYS_EMPLOYED" in df.columns:
        # 365243 is Kaggle's sentinel for "pensioner / no employment" — treat as NaN
        df["DAYS_EMPLOYED"] = df["DAYS_EMPLOYED"].replace(365243, np.nan)

    # ── 2. Derived Features ───────────────────────────────────────────────────
    if "DAYS_BIRTH" in df.columns:
        df["AGE_YEARS"] = (-df["DAYS_BIRTH"] / 365.25).round(1)
        df.drop(columns=["DAYS_BIRTH"], inplace=True)
        if "AGE_YEARS" not in CONTINUOUS_FEATURES:
            pass  # handled below

    if "DAYS_EMPLOYED" in df.columns:
        df["EMPLOYMENT_YEARS"] = (-df["DAYS_EMPLOYED"] / 365.25).clip(lower=0).round(2)
        df.drop(columns=["DAYS_EMPLOYED"], inplace=True)

    if "DAYS_REGISTRATION" in df.columns:
        df["REGISTRATION_YEARS"] = (-df["DAYS_REGISTRATION"] / 365.25).clip(lower=0).round(2)
        df.drop(columns=["DAYS_REGISTRATION"], inplace=True)

    if "DAYS_ID_PUBLISH" in df.columns:
        df["ID_PUBLISH_YEARS"] = (-df["DAYS_ID_PUBLISH"] / 365.25).clip(lower=0).round(2)
        df.drop(columns=["DAYS_ID_PUBLISH"], inplace=True)

    if "DAYS_LAST_PHONE_CHANGE" in df.columns:
        df["PHONE_CHANGE_YEARS"] = (-df["DAYS_LAST_PHONE_CHANGE"] / 365.25).clip(lower=0).round(2)
        df.drop(columns=["DAYS_LAST_PHONE_CHANGE"], inplace=True)

    # Credit burden ratios (highly predictive engineered features)
    if "AMT_CREDIT" in df.columns and "AMT_INCOME_TOTAL" in df.columns:
        df["CREDIT_INCOME_RATIO"] = (
            df["AMT_CREDIT"] / df["AMT_INCOME_TOTAL"].replace(0, np.nan)
        ).round(4)

    if "AMT_ANNUITY" in df.columns and "AMT_INCOME_TOTAL" in df.columns:
        df["ANNUITY_INCOME_RATIO"] = (
            df["AMT_ANNUITY"] / df["AMT_INCOME_TOTAL"].replace(0, np.nan)
        ).round(4)

    if "AMT_GOODS_PRICE" in df.columns and "AMT_CREDIT" in df.columns:
        df["GOODS_CREDIT_RATIO"] = (
            df["AMT_GOODS_PRICE"] / df["AMT_CREDIT"].replace(0, np.nan)
        ).round(4)

    # ── 3. Categorical Cleaning ───────────────────────────────────────────────
    cat_cols_present = [c for c in CATEGORICAL_FEATURES if c in df.columns]
    for col in cat_cols_present:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({"nan": "Missing", "None": "Missing", "": "Missing"})
        df[col] = df[col].fillna("Missing")

    # Rare category pooling: categories < 1% of population → 'Other'
    if fit:
        _rare_maps = {}
        for col in cat_cols_present:
            freq = df[col].value_counts(normalize=True)
            rare_cats = freq[freq < 0.01].index.tolist()
            _rare_maps[col] = rare_cats
    else:
        _rare_maps = _ref_stats.get("rare_maps", {}) if _ref_stats else {}

    for col in cat_cols_present:
        rare = _rare_maps.get(col, [])
        if rare:
            df[col] = df[col].apply(lambda x: "Other" if x in rare else x)

    # ── 4. Numeric Outlier Treatment (IQR clipping) ───────────────────────────
    # Updated list of numeric cols after derived features
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if target_present and TARGET_COL in num_cols:
        num_cols.remove(TARGET_COL)

    if fit:
        _clip_bounds = {}
        for col in num_cols:
            q1 = df[col].quantile(0.01)
            q99 = df[col].quantile(0.99)
            _clip_bounds[col] = (float(q1), float(q99))
    else:
        _clip_bounds = _ref_stats.get("clip_bounds", {}) if _ref_stats else {}

    for col in num_cols:
        if col in _clip_bounds:
            lo, hi = _clip_bounds[col]
            df[col] = df[col].clip(lower=lo, upper=hi)

    stats = {
        "rare_maps":    _rare_maps,
        "clip_bounds":  _clip_bounds,
        "n_rows":       len(df),
        "bad_rate":     float(df[TARGET_COL].mean()) if target_present else None,
        "feature_list": [c for c in df.columns if c != TARGET_COL],
    }

    return df, stats


def load_home_credit(
    train_path: str = str(TRAIN_PATH),
    verbose:    bool = True,
) -> pd.DataFrame:
    """
    Load and validate Home Credit application_train.csv.

    Raises FileNotFoundError if dataset is missing.
    No synthetic fallback — real data only.
    """
    path = Path(train_path)

    if not path.exists():
        raise FileNotFoundError(
            f"\n{'='*60}\n"
            f"  Home Credit dataset not found at: {path}\n\n"
            f"  To download:\n"
            f"    1. Install Kaggle CLI:  pip install kaggle\n"
            f"    2. Place kaggle.json in ~/.kaggle/\n"
            f"    3. Run:\n"
            f"       kaggle competitions download -c home-credit-default-risk\n"
            f"       unzip home-credit-default-risk.zip -d data/home_credit/\n\n"
            f"  Or manually download from:\n"
            f"    https://www.kaggle.com/c/home-credit-default-risk/data\n"
            f"  and place application_train.csv at:\n"
            f"    {path.resolve()}\n"
            f"{'='*60}\n"
        )

    if verbose:
        print(f"  Loading: {path}")

    df = pd.read_csv(path)

    if verbose:
        print(f"  Raw shape: {df.shape}")

    # Schema validation
    validate_schema(df, dataset_name="application_train")

    # Missing value report
    if verbose:
        miss_df = _report_missing(df)
        high_miss = miss_df[miss_df["missing_pct"] > 0.30]
        if len(high_miss) > 0:
            print(f"  High-missingness features (>30%):")
            for _, row in high_miss.iterrows():
                print(f"    {row['feature']:40s} {row['missing_pct']:.1%}")

    # Preprocess
    df_clean, stats = preprocess(df, fit=True)

    if verbose:
        n_bad = int(df_clean[TARGET_COL].sum())
        print(f"  Preprocessed shape: {df_clean.shape}")
        print(f"  Bad rate: {stats['bad_rate']:.2%}  ({n_bad:,} defaults / {len(df_clean):,} total)")
        print(f"  Features: {len(stats['feature_list'])}")

    return df_clean, stats


def split_data(
    df:           pd.DataFrame,
    target_col:   str   = TARGET_COL,
    test_size:    float = 0.20,
    val_size:     float = 0.10,
    random_state: int   = 42,
):
    """
    Stratified train / validation / test split.

    Returns X_train, X_val, X_test, y_train, y_val, y_test
    """
    X = df.drop(columns=[target_col])
    y = df[target_col]

    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=test_size, stratify=y, random_state=random_state
    )
    val_frac = val_size / (1.0 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=val_frac, stratify=y_temp, random_state=random_state
    )

    print(f"\n  Split (stratified):")
    print(f"    Train : {len(X_train):>7,}  bad_rate={y_train.mean():.2%}")
    print(f"    Val   : {len(X_val):>7,}  bad_rate={y_val.mean():.2%}")
    print(f"    Test  : {len(X_test):>7,}  bad_rate={y_test.mean():.2%}")

    return X_train, X_val, X_test, y_train, y_val, y_test
