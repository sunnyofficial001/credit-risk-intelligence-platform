# API Reference

The Credit Risk Intelligence Platform uses a FastAPI backend. All endpoints respond with standard JSON.

## Authentication
By default, the platform requires an API key for scoring operations. Provide the API key in the `X-API-Key` header.
In local development, you can disable authentication by setting `REQUIRE_AUTH=false` in your `.env` file.

## 1. Scoring Operations

### `POST /api/score`
Scores a single loan application.

**Headers:**
* `Content-Type: application/json`
* `X-API-Key: <your_api_key>`

**Request Body:**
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

**Response (200 OK):**
```json
{
  "score": 642,
  "probability_of_default": 0.1425,
  "risk_band": "Medium",
  "expected_loss": 1710.0,
  "limit_recommendation": 15000.0,
  "decision": "APPROVE",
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

---

### `POST /api/batch-score`
Scores up to 1,000 applications in a single request.

**Request Body:**
```json
{
  "applications": [
    { /* Application 1 */ },
    { /* Application 2 */ }
  ]
}
```

**Response (200 OK):**
```json
{
  "results": [ /* Array of Score Responses */ ],
  "total": 2,
  "approved": 1,
  "declined": 1,
  "avg_score": 640.5,
  "avg_pd": 0.1502,
  "total_el": 3500.0,
  "latency_ms": 45.2
}
```

---

## 2. Monitoring & Metrics

### `GET /api/metrics`
Returns global model metrics (AUC-ROC, KS Statistic, Gini, Brier Score) computed on the test set during training.

### `GET /api/population-stability`
Returns the current Population Stability Index (PSI) and an alert level indicating whether significant drift has occurred.

---

## 3. Workspace Analytics

### `GET /api/workspace`
Returns aggregated analytical metrics for the frontend executive dashboard, including overall KPIs, recent applications, and system state.

### `GET /api/workspace/portfolio-analytics`
Returns decile distributions and risk concentration heatmaps.

---

## Error Handling
Standard HTTP Status Codes are used:
* **400 Bad Request:** Validation error (e.g., missing fields in request body).
* **401 Unauthorized:** Missing or invalid `X-API-Key`.
* **429 Too Many Requests:** Rate limit exceeded.
* **500 Internal Server Error:** Unexpected server-side failure.
* **503 Service Unavailable:** The ML model is not yet loaded or initialized (run `python scripts/train.py` first).
