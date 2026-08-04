# Operational Deployment & Infrastructure Guide

This guide covers deployment targets, Docker configurations, and configuration checklists for the Credit Risk Intelligence Platform.

---

## 1. Local and Containerized Environments

The platform supports both bare-metal and containerized environments.

### Local Development Setup

#### Backend (FastAPI)
```bash
# Verify Python version >= 3.10
python --version

# Install dependecy specifications
pip install -r requirements.txt

# Start local server instance
uvicorn api.main:app --reload --port 8001
```

#### Frontend (React)
```bash
cd frontend
npm install
npm start
```

### Containerized Sandbox (Docker Compose)
To run both backend and frontend services inside isolated Docker containers:
```bash
docker compose up --build
```
This builds:
*   The API service from `Dockerfile`, exposed at `http://localhost:8001`
*   The React dashboard using `frontend/Dockerfile` and Nginx, exposed at `http://localhost:3000`

---

## 2. Production Security and Deployment Checklist

Before deploying this platform to public cloud environments (AWS, GCP, Azure, or Kubernetes), complete the following configuration steps:

- [ ] **Enforce HTTPS/TLS:** Configure TLS termination at your load balancer or reverse proxy (e.g., Nginx, Traefik).
- [ ] **API Keys Hardening:** Replace default API keys (`sandbox_secret_key`) with production-grade credentials stored in a secret manager (such as HashiCorp Vault or AWS Secrets Manager).
- [ ] **Configure CORS Rules:** Update backend settings to allow API access only from verified domain names.
- [ ] **Rate Limiting Checks:** Verify that IP-based rate limiting is enabled on public scoring endpoints.
- [ ] **Log Scrubbing:** Ensure logging configurations do not write borrower details or sensitive payload parameters to disk.
