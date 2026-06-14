# Credit Risk Intelligence Platform

> Enterprise-Grade Decision Intelligence System for Credit Risk, Explainable AI, Portfolio Analytics, Monitoring, Governance, and Compliance.

---

<p align="center">
  <img src="docs/images/hero-banner.png" alt="Credit Risk Intelligence Platform Banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/credit-risk-scorecard-v3/credit-risk-scorecard/actions/workflows/ci.yml"><img src="https://github.com/credit-risk-scorecard-v3/credit-risk-scorecard/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI Status"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white" alt="FastAPI Version">
  <img src="https://img.shields.io/badge/React-18.0%2B-61dafb?logo=react&logoColor=black" alt="React Badge">
  <img src="https://img.shields.io/badge/TypeScript-5.0%2B-blue?logo=typescript&logoColor=white" alt="TypeScript Badge">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" alt="Docker Badge">
  <img src="https://img.shields.io/badge/Explainable%20AI-WoE%20%2F%20Attribution-ff69b4?logo=scikitlearn&logoColor=white" alt="Explainable AI Badge">
  <img src="https://img.shields.io/badge/ML%20Ops-Champion%2FChallenger-orange?logo=mlflow&logoColor=white" alt="ML Ops">
  <img src="https://img.shields.io/badge/Compliance-Basel%20II%20%2F%20SR%2011--7-purple" alt="Compliance Badge">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License Badge">
</p>

---

## 🌟 Executive Summary

### The Business Problem
Modern financial institutions lose millions annually due to fragmentation in the credit risk lifecycle. Underwriting models (Probability of Default) exist in isolated research environments; portfolio risk exposure is reported retroactively; model monitoring and statistical drift (PSI) are disconnected from real-time decision pipelines; and model governance evidence (regulatory compliance for Basel II/III and SR 11-7) is assembled manually through tedious, retrospective audits.

### The Solution
The **Credit Risk Intelligence Platform** solves this fragmentation by offering a single, high-performance operational workspace. It integrates a production-grade Weight of Evidence (WoE) Logistic Regression engine, a live executive dashboard, real-time portfolio analytics, statistical drift monitoring (Population Stability Index), and an auditable model governance framework.

### Business Value
*   **Operational Risk Reduction:** Automated drift monitoring detects underlying demographic or macroeconomic shifts before they trigger bad credit approvals.
*   **Regulatory Alignment:** Real-time adverse action attribution and feature scorecard breakdowns satisfy OCC, ECOA, FCRA, and SR 11-7 requirements natively.
*   **Accelerated Time-to-Market:** The champion-challenger architecture allows risk officers to deploy, split-test, and promote challenger models safely with full auditability.

### Target Users
*   **Chief Risk Officers (CROs):** Real-time visibility into portfolio exposure, Expected Loss (EL), and credit risk concentrations.
*   **Risk & Credit Underwriters:** Deep-dive applicant-level analysis with robust feature point attributions and explainable decision paths.
*   **Model Validation & Compliance Officers:** Automated regulatory report generation, model audit logs, and compliance evidence validation.

---

## 🚀 Key Platform Capabilities

*   📊 **Executive Dashboard:** Institutional-level tracking of exposure metrics, Expected Loss (EL), weighted default probability, and live alert tickers.
*   📈 **Credit Risk Scoring & PD Modeling:** Transparent and calibrated scoring maps (300-900 standard) computed from calibrated WoE scorecards.
*   📉 **Expected Loss (EL) Modeling:** Real-time calculation of EL based on Exposure at Default (EAD), Probability of Default (PD), and Loss Given Default (LGD).
*   🧠 **Explainable AI (XAI):** Detailed applicant scorecards exhibiting raw value, binned weight-of-evidence, points contribution, and adverse action reasons.
*   🌍 **Portfolio Analytics:** Dynamic decile analysis, score distributions, and concentration matrices for complete segmentation analysis.
*   🔔 **Active Drift Monitoring:** Real-time metrics reporting of Population Stability Index (PSI) and Characteristic Stability Index (CSI) with instant alert feeds.
*   ⚖️ **Model Governance:** Real-time simulation of champion-challenger traffic, model validation scoreboards, and compliance evidence locking.
*   🏛️ **Compliance Readiness:** Audit logs capture immutable activity records to fulfill OCC, FCRA, ECOA, and SR 11-7 rules.
*   ⚔️ **Champion-Challenger Framework:** Run active model split-testing side-by-side to ensure risk-free model rollouts.

---

## 🗺️ System Architecture

Our multi-layered enterprise architecture separates responsibilities into clean, deterministic execution environments:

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

The Mermaid source for each diagram is also available in [`docs/architecture/`](docs/architecture/README.md) for maintainability and reviewability.

---

## 🧬 Machine Learning Pipeline

Our machine learning pipeline establishes a reliable, reproducible flow from raw data ingestion to production model retraining:

```mermaid
flowchart LR
    A[Raw Ingestion] --> B[WoE Calibration]
    B --> C[Logistic Regression]
    C --> D[Calibrate PD / Scoring]
    D --> E[Challenger Evaluation]
    E -->|Champion-Challenger| F[Production Scorecard]
    F --> G[Real-Time Scoring]
    G --> H[PSI Drift Tracking]
    H -->|Breaches Trigger| I[Auto-Retrain Queue]
    I --> B
```

---

## 🔄 Real-Time Data Flow

```mermaid
sequenceDiagram
    participant Analyst as Risk Analyst / Client
    participant UI as React UI Dashboard
    participant API as FastAPI Gateway
    participant Engine as WoE ML Engine
    participant Audit as Audit Ledger

    Analyst->>UI: Submit Loan Application Data
    UI->>API: POST /api/score (Payload JSON)
    API->>API: Authenticate & Validate Schema
    API->>Engine: Run Inference & Compute WoE Points
    Engine-->>API: Returns Score (300-900), PD, LGD, EL & Attributions
    API->>Audit: Append Scored Request (Immutable Event)
    Audit-->>API: Event Persisted
    API-->>UI: Return Response JSON (Score, PD, Adverse Reasons)
    UI->>Analyst: Render Rich Scorecard with Reasons & Limits
```

---

## 🔔 Monitoring Architecture

The monitoring pipeline enforces systematic guards to block model decay and feature drift in production:

```mermaid
flowchart TD
    A[Incoming Request Stream] --> B[Extract Features & Scores]
    B --> C[Compute Daily Score Distribution]
    D[Baseline Training Distribution] --> E[PSI & CSI Drift Evaluator]
    C --> E
    E --> F{PSI > 0.10?}
    F -->|No| G[Status: Stable]
    F -->|Yes: PSI > 0.10| H[Status: Watch / Alert Triggered]
    F -->|Yes: PSI > 0.25| I[Status: Critical / Retrain Hook]
    H --> J[Operational Notification Center]
    I --> J
    I --> K[Trigger Challenger Model Review]
```

---

## ⚖️ Governance Lifecycle

Aligned with **SR 11-7 Guidance on Model Risk Management**, the platform governs the entire model lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Inception: Define Model Business Needs
    Inception --> Validation: Independent Offline Validation
    Validation --> ChampionChallenger: Champion-Challenger Traffic Splitting
    ChampionChallenger --> Production: Promote to Active Champion
    Production --> Monitoring: Real-Time Drift & Decile Integrity Monitoring
    Monitoring --> Retraining: Drift Threshold Breached / Performance Degradation
    Retraining --> Validation: New Candidate Champion Validated
    Production --> Retired: Retire Model Version
    Retired --> [*]
```

---

## 📸 Screenshots Gallery

Explore our rich interactive user experience designed for professional risk analysts:

| Workspace Dashboard | Documentation / Preview |
| --- | --- |
| **Executive Command Center** <br> Institutional portfolio oversight and model metrics dashboard. | <img src="docs/images/dashboard-preview.png" width="100%" alt="Executive Command Center"> |
| **Credit Assessment Center** <br> Interactive underwriting, feature scorecards, and adverse reasons. | <img src="docs/images/risk-assessment.png" width="100%" alt="Credit Assessment Center"> |
| **Portfolio Analytics** <br> Concentration analysis, exposure distribution, and decile performance. | <img src="docs/images/portfolio-analytics.png" width="100%" alt="Portfolio Analytics"> |
| **Risk Monitoring Center** <br> Real-time statistical drift (PSI/CSI) and active model status tickers. | <img src="docs/images/monitoring-center.png" width="100%" alt="Risk Monitoring Center"> |
| **Governance Center** <br> Model registries, champion-challenger split metrics, and validation logs. | <img src="docs/images/governance-center.png" width="100%" alt="Governance Center"> |
| **Compliance Center** <br> Regulatory alignment checklist and exportable audit trail ledgers. | <img src="docs/images/compliance-center.png" width="100%" alt="Compliance Center"> |

---

## 🛠️ Installation & Setup

### Prerequisites
*   Python 3.10 or higher
*   Node.js 18.x and npm 9.x or higher
*   Docker (Optional for Containerized Deployment)

### 1. Repository Setup
```bash
git clone https://github.com/credit-risk-scorecard-v3/credit-risk-scorecard.git
cd credit-risk-scorecard
```

### 2. Backend Setup
```bash
# Create a virtual environment
python -m venv venv
source venv/Scripts/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup
```bash
cd frontend
npm install
cd ..
```

---

## 🚀 Quick Start

Run both frontend and backend services easily with a single terminal or using Docker:

### Option A: Local Development Run
**Terminal 1 (Backend FastAPI Service):**
```bash
# Ensure virtualenv is active
uvicorn api.main:app --reload --port 8001
```

**Terminal 2 (React Enterprise Frontend):**
```bash
cd frontend
npm start
```
The application will automatically open at `http://localhost:3000`, communicating with backend endpoints at `http://localhost:8001`.

### Option B: Docker Compose Run
For a fully containerized deployment representing professional orchestration:
```bash
docker compose up --build
```

---

## 💻 Usage Examples

### 1. Programmatic Single Applicant Scoring
You can score applications programmatically using any standard HTTP library:

```bash
curl -X 'POST' \
  'http://localhost:8001/api/score' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: sandbox_secret_key' \
  -d '{
    "person_age": 30,
    "person_income": 65000,
    "person_home_ownership": "RENT",
    "person_emp_length": 5,
    "loan_intent": "PERSONAL",
    "loan_grade": "B",
    "loan_amnt": 12000,
    "loan_int_rate": 11.5,
    "loan_percent_income": 0.18,
    "cb_person_default_on_file": "N",
    "cb_person_cred_hist_length": 6
  }'
```

### 2. Parsing Response Output
The response returns a rich, explainable decision package, detailing scores, PD, loss projections, and adverse action attributions:

```json
{
  "score": 642,
  "probability_of_default": 0.1425,
  "risk_band": "Medium",
  "expected_loss": 1710.0,
  "limit_recommendation": 15000.0,
  "scorecard_attribution": [
    {
      "feature": "person_income",
      "value": "65000",
      "woe": 0.28,
      "points": 45
    },
    {
      "feature": "cb_person_default_on_file",
      "value": "N",
      "woe": 0.42,
      "points": 65
    }
  ],
  "adverse_action_reasons": []
}
```

---

## 🏛️ Why This Project Stands Out

This repository is built to represent the peak of production-grade software engineering, standing miles apart from standard educational or student-level machine learning scripts:

*   **Enterprise Architecture:** Designed with clear physical separation between programmatic inference runtimes, React client operations, and underlying model validation components.
*   **Explainable AI Framework:** Leverages a Weight of Evidence (WoE) Logistic Regression scorecard to assign exact point attribution deficits and output legally compliant Adverse Action Reason Codes (ECOA/FCRA compliant), rather than uninterpretable black-box predictions.
*   **Real-Time Operational Monitoring:** Features integrated calculation engines for continuous tracking of Population Stability Index (PSI) and Characteristic Stability Index (CSI), preventing silent model degradation in production.
*   **Structured Governance Framework:** Implements formal Model Risk Management (MRM) workflows aligned directly with OCC SR 11-7 guidelines, showcasing champion-challenger split testing and audit trails.
*   **Production-Grade Engineering:** Implements strict data contracts using Pydantic schemas, robust rate-limiting, secure Docker multi-stage configurations, and automated CI/CD checks.

---

## 🛡️ Security Considerations

*   **API Verification:** Operational routes are protected via configurable API-key headers.
*   **Rate Limiting:** Request throttling limits traffic burst vectors to prevent scoring service resource starvation.
*   **Data Minimization:** No PII is logged or serialized, adhering to strict GDPR, CCPA, and GLBA guidelines.
*   **Secure Pipelines:** Docker layers are built with non-root security contexts to defend against runtime privilege escalations.

---

## 🗺️ Future Roadmap

*   [ ] **Auto-Escalation Engine:** Add Slack/PagerDuty webhooks for instant critical drift routing.
*   [ ] **Model Registry Hook:** Integrate MLflow model registries directly to archive historical challenger configurations.
*   [ ] **Scenario Simulation Workspace:** Introduce interactive stress-testing tools to simulate macroeconomic shifts and portfolio degradation.
*   [ ] **Distributed Monitoring:** Configure Kafka integrations to process streaming drift analytics asynchronously.

---

## 📄 License & Standards

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details. Built to satisfy standard guidelines including OCC SR 11-7, Basel II, ECOA, and the Fair Credit Reporting Act (FCRA).
