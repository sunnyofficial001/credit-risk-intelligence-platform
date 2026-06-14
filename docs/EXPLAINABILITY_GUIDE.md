# Explainable AI and Adverse Action Attribution Guide

This guide covers the methodologies and implementation details behind the explainability engine of the Credit Risk Intelligence Platform.

---

## 1. Credit Scoring Interpretability: WoE vs. Black-Box Models

While complex ensemble models (such as XGBoost or Deep Neural Networks) often capture non-linear interactions effectively, they function as black boxes. In consumer credit underwriting, this lack of transparency presents severe operational and regulatory challenges. 

This platform uses a **Weight of Evidence (WoE) Logistic Regression Scorecard** to achieve a balance of performance and explainability:
*   **Complete Traceability:** Every decision maps directly to an additive, transparent point scorecard.
*   **Regulatory Compliance:** Meets FCRA and ECOA mandates by providing immediate adverse action attribution codes when credit is denied.
*   **Intuitive Score Breakdown:** Analysts can easily inspect and explain why a borrower received a specific credit score.

---

## 2. Scorecard Points Attribution Algorithm

The total credit score is the sum of points assigned to each applicant feature based on its respective value range:

```mermaid
flowchart LR
    Input[Applicant Features] --> Binning[WoE Binning Engine]
    Binning --> PointMapping[Point Allocation Table]
    PointMapping --> Accumulate[Aggregate Points]
    Accumulate --> FinalScore[Final Credit Score: 300 - 900]
```

### Attribution Formulas
Let $x_i$ be the raw input value of feature $i$. The binning engine assigns $x_i$ to a distinct bin $j$, which corresponds to a pre-calculated Weight of Evidence value $\text{WoE}_{ij}$.

The point allocation for this specific feature is calculated as:

$$\text{Points}_{i} = \left( \beta_i \times \text{WoE}_{ij} + \frac{\alpha}{n} \right) \times \text{Factor}$$

Where:
*   $\beta_i$: Logistic regression coefficient for feature $i$.
*   $\text{WoE}_{ij}$: WoE value for bin $j$ of feature $i$.
*   $\alpha$: Model intercept constant.
*   $n$: Total number of variables in the model scorecard.
*   $\text{Factor}$: Scaling multiplier derived from Points to Double the Odds (PDO).

---

## 3. Real-Time Adverse Action Code Generation

When an application's final credit score falls below the required threshold, the platform's attribution engine automatically generates adverse action reasons:

1.  **Calculate Maximum Potential Points:** For each scorecard feature, determine the maximum points achievable ($Points_i^{max}$).
2.  **Compute Feature Deficit (Loss):** Calculate the difference between the maximum points and the points actually awarded to the applicant:
    $$\text{Deficit}_i = \text{Points}_i^{max} - \text{Points}_i^{actual}$$
3.  **Sort Deficits:** Rank features based on their point deficits in descending order.
4.  **Map to Adverse Codes:** Map the top features contributing to the deficit to standardized regulatory reason codes (e.g., `HIGH_DEBT_TO_INCOME`, `SHORT_CREDIT_HISTORY`).
