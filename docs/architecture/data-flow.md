# Data Flow

```mermaid
sequenceDiagram
    participant User as Risk Analyst
    participant UI as React Workspace
    participant API as FastAPI API
    participant Store as Enterprise Store
    participant Reports as Reporting Engine

    User->>UI: Filter portfolio or submit application
    UI->>API: Request workspace data or assessment workflow
    API->>Store: Read portfolio, governance, compliance, or monitoring state
    Store-->>API: Return normalized enterprise payloads
    API-->>UI: Render KPIs, charts, tables, and workflow stages
    UI->>API: Request report export
    API->>Reports: Generate JSON, CSV, Excel, or PDF output
    Reports-->>UI: Return downloadable file
```

