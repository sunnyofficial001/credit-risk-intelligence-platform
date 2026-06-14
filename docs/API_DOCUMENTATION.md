# API Contract and Developer Documentation

This reference guide documents endpoints, authentication requirements, schemas, and usage examples for the platform's API gateway.

---

## 1. Authentication and Global Settings

Programmatic access to the Credit Risk scoring API is authenticated via a custom request header:

| Header Name | Type | Description |
|---|---|---|
| `X-API-Key` | String | Your sandbox or production API key. |

---

## 2. API Endpoint Matrix

### System and Administration
*   **`GET /health`**
    *   **Description:** Returns the current service status, active model version, and pipeline indicators.
    *   **Response:**
        ```json
        {
          "status": "healthy",
          "version": "1.4.2-stable",
          "active_model": "Champion_WoE_v3"
        }
        ```

*   **`GET /api/audit-log`**
    *   **Description:** Retrieves immutable scoring and system event logs (authorized users only).

---

### Credit Underwriting and Scoring

*   **`POST /api/score`**
    *   **Description:** Scores a single credit applicant and returns risk-band calibrations, PD metrics, and adverse action attributions.
    *   **Request Schema (`LoanApplication`):**
        ```json
        {
          "person_age": 30,
          "person_income": 65000,
          "person_home_ownership": "RENT",
          "person_emp_length": 5,
          "loan_intent": "PERSONAL",
          "loan_grade": "B",
          "loan_amnt": 12000,
          "loan_int_rate": 11.5,
          "loan_percent_income": 0.18,
          "cb_person_default_on_file": "N",
          "cb_person_cred_hist_length": 6
        }
        ```
    *   **Response Schema (`ScoreResponse`):**
        ```json
        {
          "score": 642,
          "probability_of_default": 0.1425,
          "risk_band": "Medium",
          "expected_loss": 1710.0,
          "limit_recommendation": 15000.0,
          "scorecard_attribution": [
            {
              "feature": "person_income",
              "value": "65000",
              "woe": 0.28,
              "points": 45
            }
          ],
          "adverse_action_reasons": []
        }
        ```

*   **`POST /api/batch-score`**
    *   **Description:** Process a batch array of `LoanApplication` records.
