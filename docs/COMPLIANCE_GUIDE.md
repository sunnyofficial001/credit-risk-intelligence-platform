# Regulatory Compliance and Consumer Protection Handbook

This document describes how the platform aligns with core lending regulatory regimes, with a focus on fair lending and model defensibility.

---

## 1. Regulatory Map & Framework Alignment

The Credit Risk Intelligence Platform meets consumer protection and model safety requirements across multiple regulatory jurisdictions:

| Act / Standard | Focus Area | Platform Control Mechanism |
|---|---|---|
| **Equal Credit Opportunity Act (ECOA)** | Anti-Discrimination & Fairness | Scoring inputs exclude protected classes. Attribution engines ensure consistent point deductions. |
| **Fair Credit Reporting Act (FCRA)** | Adverse Action Notification | Underwriting failures automatically generate clear, standardized decline reason codes. |
| **Federal Trade Commission (FTC)** | Transparency & Unfair Practices | Direct scorecard mapping and explainable attributions make decisions clear and auditable. |
| **Basel II / III Accord** | Capital Adequacy & Expected Loss | Risk engines compute Expected Loss (EL) based on Probability of Default (PD) and Loss Given Default (LGD). |

---

## 2. Explainable AI and Adverse Action Notices

Under the **Fair Credit Reporting Act (FCRA)** and **Equal Credit Opportunity Act (ECOA)**, lenders must provide clear, specific reasons when denying an application (Adverse Action Notice).

### Scoring Attribution and Reason Codes
The platform maps feature point contributions to standardized adverse action codes:

```mermaid
flowchart TD
    A[Scoring Payload Processed] --> B[Aggregate Scorecard Points]
    B --> C{Score >= Approval Cutoff?}
    C -->|Yes| D[Approve & Issue Credit Limit]
    C -->|No| E[Identify Lowest Point Contributors]
    E --> F[Extract standard adverse reason code e.g., 'INSUFFICIENT_INCOME_FOR_DEBT']
    F --> G[Generate Compliance-Ready Decline Notice Payload]
```

### Standardized Compliance Response Example
```json
{
  "score": 580,
  "decision": "DECLINED",
  "adverse_action_reasons": [
    {
      "code": "HIGH_DEBT_TO_INCOME",
      "feature": "loan_percent_income",
      "description": "The proportion of loan amount to personal income is too high."
    },
    {
      "code": "SHORT_CREDIT_HISTORY",
      "feature": "cb_person_cred_hist_length",
      "description": "The length of historical credit file is insufficient."
    }
  ]
}
```
---

## 3. Fair Lending and Bias Prevention Controls
*   **Variable Whitelisting:** Features such as race, color, religion, national origin, sex, marital status, or age are excluded from training inputs.
*   **Decile Monotonicity Verification:** Regular validation runs confirm that higher scores correlate consistently with lower default rates across deciles, preventing random discrimination.
