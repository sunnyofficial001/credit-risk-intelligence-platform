# Troubleshooting Guide

Common issues and their resolutions.

### 1. API returns `503 Service Unavailable` on startup
**Error:** `Scorer not initialised` or `Portfolio analytics cache not available`.
**Cause:** The FastAPI application cannot find the trained `.pkl` files or the analytics cache in the `mlflow_experiments/` folder.
**Solution:** Stop the API server and run `python scripts/train.py`. Verify that `mlflow_experiments/scorecard/scorecard.pkl` was created. Restart the API.

### 2. Frontend shows blank widgets or `Network Error`
**Cause:** The React frontend cannot reach the FastAPI backend, or the backend is failing CORS checks.
**Solution:** 
* Ensure the backend is running on `http://localhost:8001`.
* Check `ALLOWED_ORIGINS` in your `.env` file (it should include `http://localhost:3000`).
* Check the browser console network tab.

### 3. API rejects requests with `401 Unauthorized`
**Cause:** `REQUIRE_AUTH` is set to `true` but you are not providing an API key.
**Solution:**
* For local development, set `REQUIRE_AUTH=false` in your `.env` file and restart the API server.
* For production, ensure the `X-API-Key` header is present and matches a key in the `API_KEYS` environment variable.

### 4. `npm install` fails in the frontend directory
**Cause:** Node.js version mismatch or corrupted `package-lock.json`.
**Solution:** 
* Ensure you are using Node.js v18+.
* Delete `node_modules` and `package-lock.json`, then run `npm install --legacy-peer-deps` or `npm install --force`.
