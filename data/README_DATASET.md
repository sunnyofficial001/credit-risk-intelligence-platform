# Dataset Setup — Home Credit Default Risk

This project uses the **Home Credit Default Risk** dataset from Kaggle.

## Download Instructions

### Option A — Kaggle CLI (recommended)
```bash
# 1. Install
pip install kaggle

# 2. Configure credentials
#    Go to: kaggle.com → Account → API → Create New API Token
#    This downloads kaggle.json
mkdir -p ~/.kaggle
cp ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json

# 3. Download (~700 MB)
kaggle competitions download -c home-credit-default-risk

# 4. Extract
unzip home-credit-default-risk.zip -d data/home_credit/
```

### Option B — Manual Download
1. Go to https://www.kaggle.com/c/home-credit-default-risk/data
2. Sign in to Kaggle
3. Download `application_train.csv` and `application_test.csv`
4. Place them at:
   - `data/home_credit/application_train.csv`
   - `data/home_credit/application_test.csv`

## Expected File Layout

```
data/home_credit/
├── application_train.csv   ← 307,511 rows × 122 columns (REQUIRED for training)
└── application_test.csv    ← 48,744 rows × 121 columns (optional)
```

## Dataset Statistics

| Property | Value |
|----------|-------|
| Total rows (train) | 307,511 |
| Features | 122 |
| Default rate | ~8.1% |
| Target | TARGET (1=default, 0=repaid) |
| Source | Kaggle — Home Credit Group |

## No Synthetic Data Policy

This project enforces a **no synthetic data** policy.

- No mock datasets
- No generated applicants
- No fallback data

If `application_train.csv` is not present at the expected path, `load_home_credit()` raises `FileNotFoundError` with setup instructions.

## After Download

```bash
python scripts/train.py
```

Expected output:
```
  Loading: data/home_credit/application_train.csv
  Raw shape: (307511, 122)
  ✓ Schema validation passed for application_train (307,511 rows × 122 cols)
  Preprocessed shape: (307511, 30)
  Bad rate: 8.07%  (24,825 defaults / 307,511 total)

  Split (stratified):
    Train :  215,258  bad_rate=8.07%
    Val   :   30,751  bad_rate=8.08%
    Test  :   61,502  bad_rate=8.07%
```
