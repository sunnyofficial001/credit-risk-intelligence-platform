# 🏛️ Enterprise System Architecture

The **Credit Risk Intelligence Platform** is structured into strict, decoupled layers separating inference runtimes, client presentation, model validation, and governance persistence.

---

## 📐 High-Level System Architecture

```mermaid
flowchart TB
    subgraph Client [Enterprise React UI Layer]
        A[Executive Dashboard]
        B[Underwriting Terminal]
        C[Governance Console]
        D[Drift & Alert Hub]
    end

    subgraph API [FastAPI Operational Gateway]
        E[API Key Auth & Rate Limiter] --> F[Scoring Endpoint Router]
        E --> G[Monitoring & Analytics API]
        E --> H[Audit Ledger & Governance API]
    end

    subgraph ML_Core [ML Decision Intelligence Engine]
        I[WoE Feature Binning Engine] --> J[Calibrated Logistic Regression Scorer]
        J --> K[Adverse Action Attribution Engine]
        J --> L[Champion-Challenger Splitter]
    end

    subgraph Storage [Persistence & Audit State]
        M[(System Metrics Cache)]
        N[(Immutable Audit Ledger)]
    end

    Client -->|HTTPS / REST| API
    API -->|Inference Pipelines| ML_Core
    ML_Core -->|Metrics State| Storage
    API -->|Query Metrics & Logs| Storage
```

---

## 🔄 Sequence Flow: Real-Time Application Scoring

```mermaid
sequenceDiagram
    participant Analyst as Risk Analyst / Client
    participant UI as React UI Dashboard
    participant API as FastAPI Gateway
    participant Engine as WoE ML Engine
    participant Audit as Audit Ledger

    Analyst->>UI: Submit Loan Application Data
    UI->>API: POST /api/score (Payload JSON)
    API->>API: Authenticate & Validate Pydantic Schema
    API->>Engine: Run Inference & Compute WoE Points
    Engine-->>API: Returns Score (300-900), PD, LGD, EL & Attributions
    API->>Audit: Append Scored Request (Immutable Event)
    Audit-->>API: Event Persisted
    API-->>UI: Return Response JSON (Score, PD, Adverse Reasons)
    UI->>Analyst: Render Rich Scorecard with Reasons & Limits
```

---

## 🛡️ Key Components & Responsibilities

1. **FastAPI Operational Gateway (`api/main.py`):**
   - Implements async request handling, request-ID tracking, rate limiting, and CORS security.
   - Decoupled middleware layer maintains in-memory audit logs and access history.

2. **Weight of Evidence Scorecard Engine (`models/scorecard.py` & `features/woe_binning.py`):**
   - Fine-classing continuous and categorical features.
   - Monotone WoE transformations ensuring linear score scaling ($Score = A - B \cdot \ln(Odds)$).
   - Platt sigmoid calibration for exact Probability of Default (PD) matching empirical bad rates.

3. **Champion-Challenger Framework (`models/champion_challenger.py` & `models/challenger.py`):**
   - Manages model split-testing traffic (10% challenger shadow traffic).
   - Enforces SR 11-7 validation benchmarks before model promotion.

4. **Monitoring & Drift Tracking (`monitoring/drift_monitor.py`):**
   - Calculates Population Stability Index (PSI) and Characteristic Stability Index (CSI).
   - Alerts risk managers when score distribution drift breaches $PSI > 0.10$ (Watch) or $PSI > 0.25$ (Action Required).
