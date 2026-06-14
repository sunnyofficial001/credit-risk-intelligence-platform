# API Contract

## System

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Health and model status |
| GET | `/api/audit-log` | Request and activity history |

## Scoring

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/score` | Score a single application |
| POST | `/api/batch-score` | Score a batch of applications |

## Monitoring and analytics

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/metrics` | Model performance metrics |
| GET | `/api/portfolio-summary` | Portfolio snapshot |
| GET | `/api/population-stability` | PSI / drift summary |
| GET | `/api/iv-summary` | Information value summary |
| GET | `/api/scorecard-table` | Scorecard bins and points |
| GET | `/api/decile-analysis` | Decile analysis table |

## Notes

- The backend currently uses an API key header for authenticated environments.
- Response fields are designed for the enterprise dashboard and export flows.

