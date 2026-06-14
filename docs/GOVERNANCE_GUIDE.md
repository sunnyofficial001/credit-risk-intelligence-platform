# Model Risk Management & Governance Guide
**Aligned with OCC SR 11-7 Regulatory Standards**

This guide covers the platform's Model Risk Management (MRM) frameworks, validation checks, and operational change controls.

---

## 1. Regulatory Alignment (SR 11-7 & Basel II/III)

Under **SR 11-7 Guidance on Model Risk Management**, credit decision-making systems must maintain rigorous operational standards. The platform incorporates these mandates natively:

*   **Conceptual Soundness:** All models require distinct mathematical, business, and legal logic reviews (see [Model Documentation](MODEL_DOCUMENTATION.md)).
*   **Independent Validation:** Validation scripts run in separate, non-production namespaces (`validation/model_validation.py`) evaluating accuracy, discrimination limits, and mathematical stability indicators.
*   **Ongoing Monitoring:** Active monitoring boards trace system stability over time, providing warnings before critical drift disrupts lending targets (see [Monitoring Guide](MONITORING_GUIDE.md)).

---

## 2. Model Promotions & Champion-Challenger Rollouts

To deploy model updates safely, the platform supports side-by-side Champion-Challenger split testing. This ensures that new models are validated with actual operational data before promotion.

```mermaid
stateDiagram-v2
    [*] --> Inception: New Model Designed
    Inception --> Validation: Offline Statistical Audit
    Validation --> Registered: Locked in Model Registry
    Registered --> ChampionChallenger: Split Rollout (e.g. 90/10 split)
    ChampionChallenger --> Promoted: Formally Promoted to Champion
    ChampionChallenger --> Rejected: Rolled Back
    Promoted --> ActiveMonitoring: Active Production Run
```

---

## 3. Governance Artifact Checklists
Before a Model Promotion Request can be approved, compliance officers must lock the following auditable evidence:

- [ ] **Validation Scoreboard Verification:** Confirming AUC-ROC $> 0.70$ and Kolmogorov-Smirnov (KS) $> 0.35$.
- [ ] **Calibration Check:** Reviewing the Brier Score against the validation baseline.
- [ ] **Attribution Audit:** Verifying that adverse action reasons align with ECOA and FCRA rules.
- [ ] **Drift Baseline Configuration:** Confirming baseline score bins are loaded for ongoing PSI evaluations.
