# Monitoring Workflow

```mermaid
flowchart TD
    A[Portfolio Snapshot] --> B[Score Distribution]
    B --> C[PSI Calculation]
    A --> D[Performance Tracking]
    D --> E[Model Health Assessment]
    C --> F{Threshold Breach?}
    E --> F
    F -->|No| G[Low or Medium Alert]
    F -->|Yes| H[High or Critical Alert]
    H --> I[Notify Risk Owners]
    I --> J[Review Model and Portfolio Changes]
```

