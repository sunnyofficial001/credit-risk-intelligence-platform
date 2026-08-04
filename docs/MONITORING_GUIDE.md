# Real-Time Operational Drift Monitoring Guide

This guide describes how to configure, monitor, and triage model drift, data distribution decay, and scoring alerts.

---

## 1. Metric Specifications

The platform computes statistical drift using two industry-standard indicators:

### Population Stability Index (PSI)
Used to measure the shift in distribution of a model's predicted credit scores or probability of default over time against a fixed validation baseline.

$$\text{PSI} = \sum_{i=1}^{k} \left( \text{Actual}_i - \text{Expected}_i \right) \times \ln \left( \frac{\text{Actual}_i}{\text{Expected}_i} \right)$$

Where:
*   $\text{Actual}_i$: Proportion of loan applications scored in score bin $i$ during the current monitoring window.
*   $\text{Expected}_i$: Proportion of applications in the same score bin $i$ during the baseline (validation/training) timeframe.

### Characteristic Stability Index (CSI)
Measures distribution changes within specific input features (e.g., shifts in borrower income, loan grade distributions) to isolate the root cause of scorecard drift.

---

## 2. Actionable Alert Thresholds

| Metric | Range | Alert Severity | Prescribed Action |
|---|---|---|---|
| **PSI** | $< 0.10$ | 🟢 Stable | No action required. General operational equilibrium. |
| **PSI** | $0.10 \le \text{PSI} < 0.25$ | 🟡 Watch / Warning | Trigger diagnostic report. Assess Characteristic Stability Indices (CSI). |
| **PSI** | $\ge 0.25$ | 🔴 Critical Drift | Flag scoring engine. Initiate validation of the latest Challenger model. |

---

## 3. Drift Remediation Protocol

```mermaid
flowchart TD
    A[PSI Breach Detected] --> B[Generate Feature CSI Report]
    B --> C[Isolate Drifting Features]
    C --> D{Is change economic or data quality?}
    D -->|Data Quality| E[Correct Data Pipe / Schema Error]
    D -->|Macroeconomic| F[Initiate Challenger Model Retraining]
    F --> G[Run Independent Model Validation]
    G --> H[Promote Challenger through Governance Portal]
```
