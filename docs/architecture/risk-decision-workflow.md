# Risk Decision Workflow

```mermaid
flowchart LR
    A[Application Submitted] --> B[Data Validation]
    B --> C[Feature Engineering]
    C --> D[Risk Scoring]
    D --> E[Explainability]
    E --> F[Recommendation]
    F --> G{Final Decision}
    G -->|Approve| H[Booked]
    G -->|Review| I[Manual Underwriting]
    G -->|Reject| J[Adverse Action Notice]
```

