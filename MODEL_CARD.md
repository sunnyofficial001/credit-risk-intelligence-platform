# 📋 Model Card: Credit Risk WoE Scorecard v2.0

> **Model Overview:** Production-grade Weight of Evidence (WoE) Logistic Regression Scorecard with Platt probability calibration, adverse action attribution, and continuous Population Stability Index (PSI) monitoring.

---

## 📌 Model Details

- **Model Name:** Credit Scorecard Champion v2.0
- **Model Type:** Weight of Evidence (WoE) + Logistic Regression + Platt Scaling
- **Frameworks:** Python 3.10+, Scikit-Learn, Pandas, NumPy, MLflow
- **Primary Use Case:** Real-time credit risk scoring, Probability of Default (PD) estimation, Expected Loss (EL) pricing, and automated FCRA Adverse Action Code generation.
- **Owner / Validator:** Model Risk Management & Quantitative Analytics Team
- **Governance Alignment:** OCC SR 11-7, Basel II/III framework, Equal Credit Opportunity Act (ECOA), Fair Credit Reporting Act (FCRA).

---

## 🎯 Intended Use & Target Population

### Intended Uses
- **Retail Underwriting:** Automated credit decisioning (Approve / Review / Decline) with dynamic score cutoffs.
- **Risk-Based Pricing:** Dynamic loan interest rate adjustment and credit line recommendation based on Expected Loss ($EL = PD \times LGD \times EAD$).
- **Portfolio Analytics:** Concentration risk analysis, decile-based default tracking, and macroeconomic drift monitoring.

### Out-of-Scope Uses
- Commercial or corporate loan portfolio underwriting without custom re-calibration.
- Real-time high-frequency trading or non-credit risk applications.

---

## 📊 Dataset & Feature Summary

- **Primary Dataset:** Home Credit Default Risk Dataset (Kaggle).
- **Training Population:** 246,008 historical loan applications.
- **Hold-out Test Population:** 61,503 loan applications (stratified 20% hold-out).
- **Key Features:**
  1. `EXT_SOURCE_3` & `EXT_SOURCE_2` & `EXT_SOURCE_1`: External credit bureau scores.
  2. `EMPLOYMENT_YEARS`: Years of continuous employment.
  3. `AGE_YEARS`: Applicant age derived from `DAYS_BIRTH`.
  4. `AMT_CREDIT` & `AMT_INCOME_TOTAL`: Loan amount and total annual income.
  5. `CREDIT_INCOME_RATIO`: Debt-to-income burden index.
  6. `OCCUPATION_TYPE` & `NAME_EDUCATION_TYPE`: Demographics and employment classification.

---

## 📉 Performance & SR 11-7 Validation Results

Validated against the 12-test regulatory validation suite:

| Metric | Test Criterion | Scorecard Result | Status |
| :--- | :--- | :--- | :--- |
| **AUC-ROC** | $\ge 0.72$ | **0.7447** | ✅ PASS |
| **KS Statistic** | $\ge 0.30$ (Peak Decile 4) | **0.3633** | ✅ PASS |
| **Gini Coefficient** | $\ge 0.44$ | **0.4894** | ✅ PASS |
| **Brier Score** | $\le 0.10$ | **0.0686** | ✅ PASS |
| **Hosmer-Lemeshow p-val** | $> 0.05$ | **0.5246** | ✅ PASS |
| **PSI (Train vs Test)** | $< 0.10$ | **0.0001** | ✅ PASS |
| **Decile Monotonicity** | $\le 1$ violation | **0 violations** | ✅ PASS |
| **Top Decile Lift** | $\ge 2.0\times$ | **3.20x** | ✅ PASS |

---

## 🔍 Explainability & FCRA Compliance

Unlike black-box neural networks or ensemble trees, this WoE scorecard provides **100% interpretable decision attributions**:
- Each feature value maps directly to a **binned WoE score** and **scorecard points**.
- Point deficits are automatically converted into standard **FCRA Adverse Action Codes** (e.g., `AA-01: Employment Years adversely impacted score`, `AA-03: Amt Credit adversely impacted score`).

---

## 🛡️ Responsible AI & Ethical Considerations

- **Fair Lending:** Protected attributes (gender, age) are monitored for disparate impact.
- **Platt Calibration:** Probability estimates reflect empirical default rates without systematic over- or under-estimation.
- **Champion-Challenger Rollouts:** Challenger models (GBM, Random Forest) are audited in shadow-traffic mode before promotion to champion status.
