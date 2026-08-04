# Operations Runbook

This runbook outlines standard operating procedures for maintaining the **Credit Risk Intelligence Platform** in a production environment.

## 1. Handling Model Drift Alerts

The platform continuously monitors **Population Stability Index (PSI)**. If PSI exceeds `0.10`, the platform enters a `Warning` state. If PSI exceeds `0.25`, the platform enters a `Critical` state.

**Procedure for Critical Drift:**
1. Check the **Monitoring Dashboard** to identify the specific feature(s) causing the Characteristic Stability Index (CSI) breach.
2. If the drift is expected (e.g., launching into a new demographic), evaluate the Challenger model against the new population.
3. If the Champion model performance has degraded, initiate a Champion-Challenger promotion.

## 2. Champion-Challenger Promotion

To replace the Champion model with a Challenger model:
1. Navigate to the **Governance Dashboard**.
2. Review the side-by-side metric comparison (AUC, KS, Gini).
3. If the Challenger outperforms the Champion on the out-of-time (OOT) dataset, click **Promote**.
4. The system will log the promotion event to the immutable audit ledger.
5. Retrain the system to set a new PSI baseline:
   ```bash
   python scripts/train.py
   ```

## 3. API Key Management
* API keys are managed via the `API_KEYS` environment variable.
* To rotate a key, update the environment variable and restart the FastAPI service.
* Legacy keys should be removed from the list to instantly revoke access.

## 4. Analytics Cache Rebuild
If the API returns a `503 Service Unavailable` error regarding the analytics cache, it means the `mlflow_experiments/analytics` folder is missing.
**Fix:** Run `python scripts/train.py` or `python scripts/build_cache.py`.
