# ML Pipeline

```mermaid
flowchart LR
    A[Application Data] --> B[Validation]
    B --> C[Feature Engineering]
    C --> D[WoE Binning]
    D --> E[Scorecard Model]
    E --> F[Probability of Default]
    E --> G[Loss Given Default]
    E --> H[Exposure at Default]
    F --> I[Expected Loss]
    G --> I
    H --> I
    E --> J[Explainability]
    J --> K[Adverse Action Reasons]
    E --> L[Final Recommendation]
```

