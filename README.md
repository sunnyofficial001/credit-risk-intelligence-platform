# Credit Risk Intelligence Platform

> Enterprise-Grade Decision Intelligence System for Credit Risk Scoring, Explainable AI, Portfolio Analytics, Drift Monitoring, Model Governance, and Regulatory Compliance.

---

<p align="center">
  <img src="docs/images/hero-banner.png" alt="Credit Risk Intelligence Platform Banner" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/FastAPI-0.110%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI Version">
  <img src="https://img.shields.io/badge/React-18.0%2B-61dafb?style=for-the-badge&logo=react&logoColor=black" alt="React Badge">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker Badge">
  <img src="https://img.shields.io/badge/Explainable%20AI-WoE%20%2F%20Attribution-ff69b4?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Explainable AI">
  <img src="https://img.shields.io/badge/ML%20Ops-Champion%2FChallenger-orange?style=for-the-badge&logo=mlflow&logoColor=white" alt="ML Ops">
  <img src="https://img.shields.io/badge/Compliance-Basel%20II%20%2F%20SR%2011--7-purple?style=for-the-badge" alt="Compliance Badge">
  <img src="https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge" alt="License Badge">
</p>

---

## 🌟 Executive Summary

### The Business Challenge
Modern financial institutions lose millions annually due to fragmentation in the credit risk lifecycle:
- Underwriting models (Probability of Default) exist in isolated research environments.
- Portfolio risk exposure is reported retroactively rather than in real-time.
- Model degradation and population drift (PSI) are disconnected from scoring gateways.
- Model governance compliance (Basel II/III and OCC SR 11-7) relies on slow, manual audit procedures.

### The Solution
The **Credit Risk Intelligence Platform** integrates production-grade Weight of Evidence (WoE) Logistic Regression modeling, real-time portfolio analytics, continuous statistical drift tracking (PSI/CSI), FCRA Adverse Action attribution, and an auditable champion-challenger model governance framework into a unified enterprise workspace.

---

## 🛠️ System Architecture

```mermaid
flowchart TB
    subgraph Client [Enterprise React UI Layer]
        A[Executive Command Center]
        B[Underwriting Terminal]
        C[Governance Console]
        D[Drift & Alert Hub]
    end

    subgraph API [FastAPI Gateway]
        E[API Key Auth & Rate Limiter] --> F[Scoring Endpoint Router]
        E --> G[Monitoring & Analytics API]
        E --> H[Audit Ledger & Governance API]
    end

    subgraph ML_Core [ML Decision Intelligence Engine]
        I[WoE Feature Binning Engine] --> J[Calibrated Scorecard Scorer]
        J --> K[Adverse Action Attribution Engine]
        J --> L[Champion-Challenger Splitter]
    end

    subgraph Storage [Persistence Layer]
        M[(Analytics Metrics Store)]
        N[(Immutable Audit Ledger)]
    end

    Client -->|REST API| API
    API -->|Inference| ML_Core
    ML_Core -->|Metrics State| Storage
    API -->|Query Metrics & Logs| Storage
```

---

## 🧠 Machine Learning & Governance Pipeline

```mermaid
flowchart LR
    A[Raw Ingestion] --> B[WoE Fine-Classing]
    B --> C[Monotone Binning]
    C --> D[Logistic Regression]
    D --> E[Platt Calibration]
    E --> F[Validation Suite (SR 11-7)]
    F -->|Pass| G[Champion Model]
    G --> H[Real-Time Scoring]
    H --> I[PSI Drift Trackers]
```

---

## 📸 Screenshots Gallery

| Command Center | Underwriting & Assessment |
| --- | --- |
| **Executive Dashboard** <br> Real-time portfolio exposure, Expected Loss (EL), and score distributions. | <img src="docs/images/dashboard-preview.png" width="100%" alt="Executive Dashboard"> |
| **Credit Assessment Center** <br> Deep applicant-level scoring, WoE attributions, and Adverse Action codes. | <img src="docs/images/risk-assessment.png" width="100%" alt="Credit Assessment Center"> |
| **Portfolio Analytics** <br> Concentration analysis, decile performance, and bad-rate tracking. | <img src="docs/images/portfolio-analytics.png" width="100%" alt="Portfolio Analytics"> |
| **Risk Monitoring Center** <br> Population Stability Index (PSI) and Characteristic Stability Index (CSI) tracking. | <img src="docs/images/monitoring-center.png" width="100%" alt="Monitoring Center"> |

---

## ⚡ Quick Start

### 1. Prerequisites
- Python 3.10+
- Node.js 18+
- Docker & Docker Compose (Optional)

### 2. Running Locally

**Train Models & Build Cache:**
```bash
python scripts/train.py
```

**Start FastAPI Backend (Port 8001):**
```bash
uvicorn api.main:app --reload --port 8001
```

**Start React Frontend (Port 3000):**
```bash
cd frontend
npm start
```

Open `http://localhost:3000` in your browser.

---

## 💻 API Usage Example

```bash
curl -X 'POST' \
  'http://localhost:8001/api/score' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: dev-key-001' \
  -d '{
    "applicant_id": "APP-9982",
    "checking_status": ">= 200",
    "duration": 24,
    "credit_history": "existing_paid",
    "purpose": "personal",
    "credit_amount": 15000,
    "savings_status": "500-1000",
    "employment_years": 6.0,
    "age": 38,
    "housing": "own",
    "existing_credits": 1,
    "num_dependents": 0,
    "income": 88000
  }'
```

---

## 📑 Core Documentation Index

- [🏛️ Architecture Overview](ARCHITECTURE.md)
- [📋 Model Card](MODEL_CARD.md)
- [🗃️ Data Card](DATA_CARD.md)
- [📚 API Reference](docs/APIReference.md)
- [📖 Model Documentation](docs/MODEL_DOCUMENTATION.md)
- [🛡️ Security Policy](docs/SECURITY.md)
- [🛠️ Developer Guide](docs/DeveloperGuide.md)
- [🤝 Contributing Guidelines](CONTRIBUTING.md)

---

## 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for details.
