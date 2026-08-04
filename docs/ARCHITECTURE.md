# System Architecture

## Overview
This platform separates responsibilities into three logical zones: React client interfaces, FastAPI application gates, and dedicated ML/Risk execution layers.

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
        M[(System Metrics Store)]
        N[(Immutable Audit Log)]
    end

    Client -->|HTTPS / REST| API
    API -->|Inference Pipelines| ML_Core
    ML_Core -->|Metrics State| Storage
    API -->|Query Metrics & Logs| Storage
```

## Architectural Design Principles

### 1. Separation of Responsibilities
The backend and frontend are entirely decoupled. Business logic, mathematical calibrations, and raw predictive functions are isolated on the backend to facilitate model portability and API reuse.

### 2. High Density and High Performance
The API layer leverages `FastAPI` built on ASGI (uvicorn), allowing high-concurrency request processing. Scoring calculations run on vectorized arithmetic to ensure fast sub-second inference speeds.

### 3. Immutable Audits
All scoring decisions trace directly to our auditing engine. This guarantees that model performance, user decisions, and regulatory checks are easily auditable.

## Network Architecture & API Operations
Communication between UI interfaces and backends is strictly over REST endpoints. Security configurations prevent cross-site scripting (CORS/CSRF defense blocks). Programmatic integration routes run behind API keys.
