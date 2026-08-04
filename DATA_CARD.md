# 🗃️ Data Card: Home Credit Risk Dataset

> **Data Overview:** Detailed specifications of the raw and preprocessed dataset used to train, validate, and monitor the Credit Risk Intelligence Platform.

---

## 📌 Data Provenance & Governance

- **Data Source:** Home Credit Default Risk (Kaggle Competition Dataset).
- **Domain:** Consumer Unsecured Lending & Personal Credit Scorecards.
- **Record Count:** 307,511 primary application records.
- **Feature Dimensionality:** 122 raw features reduced to an interpretable subset of high-Information Value (IV) continuous and categorical variables.
- **License:** Open Competition / Educational & Institutional Portfolio Use.

---

## 📐 Data Schema & Feature Catalog

### Primary Features Used in Champion Model

| Feature Name | Type | Description | IQR Bounds / Categories |
| :--- | :--- | :--- | :--- |
| `TARGET` | Binary | 1 = Applicant defaulted; 0 = Loan repaid | {0, 1} |
| `EXT_SOURCE_1` | Continuous | Normalized external credit score source 1 | [0.0, 1.0] |
| `EXT_SOURCE_2` | Continuous | Normalized external credit score source 2 | [0.0, 1.0] |
| `EXT_SOURCE_3` | Continuous | Normalized external credit score source 3 | [0.0, 1.0] |
| `AMT_INCOME_TOTAL` | Continuous | Total annual income of applicant ($) | IQR Clipped [0.01%, 99.99%] |
| `AMT_CREDIT` | Continuous | Total requested loan amount ($) | IQR Clipped [0.01%, 99.99%] |
| `AGE_YEARS` | Continuous | Applicant age derived from `DAYS_BIRTH` | [18.0, 70.0] |
| `EMPLOYMENT_YEARS` | Continuous | Duration of current employment | [0.0, 50.0] (365243 mapped to NaN) |
| `NAME_EDUCATION_TYPE` | Categorical | Highest level of education attained | Higher ed, Secondary, etc. |
| `NAME_INCOME_TYPE` | Categorical | Primary income origin (Working, Commercial) | Working, Pensioner, State, etc. |

---

## 🧹 Preprocessing & Quality Engineering

1. **Anomaly Resolution:** Kaggle sentinel value `DAYS_EMPLOYED = 365243` (indicating pensioner / unemployed) is automatically converted to `NaN` and binned explicitly into a dedicated WoE missingness bin.
2. **Feature Engineering:**
   - `CREDIT_INCOME_RATIO` = $\frac{\text{AMT\_CREDIT}}{\text{AMT\_INCOME\_TOTAL}}$
   - `ANNUITY_INCOME_RATIO` = $\frac{\text{AMT\_ANNUITY}}{\text{AMT\_INCOME\_TOTAL}}$
   - `GOODS_CREDIT_RATIO` = $\frac{\text{AMT\_GOODS\_PRICE}}{\text{AMT\_CREDIT}}$
3. **Outlier Treatment:** Continuous variables undergo 1st/99th percentile IQR clipping fitted exclusively on training splits to eliminate extreme leverage points without target leakage.
4. **Missing Value Binning:** WoE binning creates an explicit missingness bin (`bin_idx = -1`) for every feature, ensuring non-destructive missing data handling during inference.

---

## 🔒 Privacy, Security & PII Compliance

- **No Raw PII:** Dataset contains zero Direct Personally Identifiable Information (Names, SSNs, phone numbers, email addresses).
- **Data Minimization:** Scoring payloads log only non-PII risk indicators, keeping audit ledgers compliant with GDPR, CCPA, and GLBA standards.
