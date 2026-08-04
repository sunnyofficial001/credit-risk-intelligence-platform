# Release Notes - v2.0.0 Enterprise Edition

**Release Date:** June 2026
**Product Name:** Credit Risk Intelligence Platform

## Overview
Version 2.0.0 marks the transition from a research-grade "Credit Risk Scorecard" to a fully operational, enterprise-ready **Credit Risk Intelligence Platform**. This major release introduces robust Model Risk Management (MRM) aligned with OCC SR 11-7, automated Population Stability Index (PSI) drift monitoring, and an interactive executive React dashboard.

## Key Features & Upgrades

### Machine Learning & MLOps
* **Explainable AI (XAI) Attribution:** Replaced black-box probability scores with Weight of Evidence (WoE) calibrated point scorecards. Rejections now map directly to ECOA/FCRA-compliant Adverse Action codes.
* **Continuous Monitoring:** Implemented real-time tracking of Population Stability Index (PSI) and Characteristic Stability Index (CSI) for early detection of feature drift.
* **Champion-Challenger Rollouts:** Added an automated framework to evaluate Challenger models (e.g., Random Forest, ExtraTrees) against the Champion WoE Scorecard using out-of-time datasets.

### Backend Engineering
* **FastAPI Performance:** Transitioned to a high-concurrency FastAPI gateway.
* **Data Contracts:** All payloads are now strictly validated against Pydantic v2 schemas.
* **Audit Logging:** Introduced an immutable audit ledger middleware tracking every scoring decision for regulatory compliance.

### Frontend Engineering
* **Enterprise Command Center:** Replaced standard visualizations with a comprehensive React + TypeScript application tailored for Chief Risk Officers and underwriters.
* **Portfolio Analytics:** Real-time calculation of Expected Loss (EL) based on PD, LGD, and EAD.

### Documentation & Developer Experience
* Introduced a complete documentation suite: `DeveloperGuide.md`, `OperationsRunbook.md`, `TroubleshootingGuide.md`, and `APIReference.md`.
* Added a `RECRUITER_GUIDE.md` to map technical architecture to industry job requirements.
* Deployed high-fidelity UI mockups to showcase the visual aesthetics of the platform.

## Deprecations
* The legacy `credit-risk-scorecard` name has been fully deprecated in favor of `credit-risk-intelligence-platform`.
* Legacy Jupyter Notebook exploration workflows have been replaced by the automated `scripts/train.py` MLOps pipeline.
