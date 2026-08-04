# Deployment Architecture

```mermaid
flowchart TB
    A[Developer Workstation] --> B[GitHub Repository]
    B --> C[GitHub Actions CI]
    C --> D[Frontend Build]
    C --> E[Backend Validation]
    D --> F[Static Web Hosting or Container]
    E --> G[FastAPI Service Container]
    F --> H[Enterprise Users]
    G --> H
```

