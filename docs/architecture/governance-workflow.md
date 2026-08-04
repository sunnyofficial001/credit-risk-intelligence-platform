# Governance Workflow

```mermaid
stateDiagram-v2
    [*] --> Registered
    Registered --> Validating: Model submitted
    Validating --> Approved: Validation passed
    Validating --> Rejected: Validation failed
    Approved --> Active: Promote to production
    Active --> Monitored: Operational oversight
    Monitored --> Archived: Retired or replaced
    Archived --> [*]
```

