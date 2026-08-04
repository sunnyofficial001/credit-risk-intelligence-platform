# System Design Document

This design layout serves as the technical handbook for the operational implementation of the Credit Risk Intelligence Platform.

## Core Design Philosophy

```mermaid
flowchart LR
    A[Deterministic Pipeline] --> B[Auditable State]
    B --> C[Explainable Decision]
    C --> D[Continuous Monitoring]
```

Our system prioritizes three main pillars:
1.  **Repeatability:** Predictable mathematical outputs for scorecards.
2.  **Traceability:** Fully transparent logging for validation and compliance auditing.
3.  **Extensibility:** Ease of swapping underlying regression tables or model variants.

---

## Component Designs

### 1. Frontend Client
*   **Tech Stack:** React 18, TypeScript, TailwindCSS, Chart.js / Shadcn style frameworks.
*   **Key Modules:**
    *   `Executive View`: Key risk index metrics (Expected Loss, Default Probability).
    *   `Application Portal`: Scoring interface with detailed visual explanations.
    *   `Drift Board`: Live tables tracking statistical feature indices.

### 2. Operational API Gateway
*   **Tech Stack:** Python 3.10+, FastAPI, Pydantic.
*   **Key Functions:**
    *   Strict parameter mapping and data parsing limits.
    *   Request auditing via persistent structures.
    *   Custom rate-limiting and authorization modules.

### 3. ML Scoring and Calibration Engine
*   **Tech Stack:** NumPy, SciPy, Scikit-learn.
*   **Key Operations:**
    *   *Weight of Evidence (WoE) transformation:* Numerical values are translated into distinct bins.
    *   *Logistic Regression Scorecard:* Scoring variables are scaled explicitly to model standard point scores.
    *   *Adverse Action Rationale:* Attribution formulas parse bottom-scoring weights to compile legally compliant notification records.
