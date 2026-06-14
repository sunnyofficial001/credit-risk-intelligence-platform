# System Architecture

```mermaid
flowchart TB
    subgraph Client [Enterprise React UI Layer]
        A[Executive Dashboard]
        B[Risk Assessment Center]
        C[Explainable AI Center]
        D[Portfolio Analytics]
        E[Monitoring Center]
        F[Governance Center]
        G[Compliance Center]
    end

    subgraph API [FastAPI Workspace API]
        H[Workspace Endpoints]
        I[Assessment Endpoint]
        J[Reporting Endpoint]
        K[Monitoring Endpoint]
    end

    subgraph Services [Risk Intelligence Services]
        L[Centralized Enterprise Store]
        M[Workflow Engine]
        N[Explainability Engine]
        O[Reporting Engine]
    end

    subgraph Data [Operational Data Layer]
        P[(Portfolio Dataset)]
        Q[(Audit Logs)]
        R[(Model Registry)]
        S[(Compliance Events)]
    end

    Client --> API
    API --> Services
    Services --> Data
    API --> Data
```

