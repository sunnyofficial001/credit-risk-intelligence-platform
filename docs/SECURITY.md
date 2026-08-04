# Operational Security & Threat Modeling

This document covers security implementations, threat modeling parameters, and security audit configurations.

---

## 1. Authentication & Authorization Structure

Lending applications handle highly sensitive credit indicators. The platform's security design uses several protective layers:

*   **API Key Verification:** Standard scoring and monitoring routes verify client credentials via custom request header checks (`X-API-Key`).
*   **Rate Limiting:** Public endpoints restrict traffic bursts to prevent resource exhaustion attacks.
*   **Origin Whitelisting (CORS):** Backend settings restrict allowed domains to prevent cross-site request forgery (CSRF) attempts.

---

## 2. Dynamic Threat Modeling

We assess potential security threats using the standard STRIDE model:

| Threat Category | Potential Vector | Platform Security Control |
|---|---|---|
| **Spoofing** | Unauthorized clients submitting score requests. | Explicit header-based API key checks (`X-API-Key`). |
| **Tampering** | Modifying scores or decision outputs. | Decisions are written to immutable audit ledgers. |
| **Repudiation** | Denying who requested a credit score. | Audit trail stores timestamps and client details for every request. |
| **Information Disclosure** | Exposure of private applicant data in logs. | Input schemas exclude PII; logs scrub sensitive records. |
| **Denial of Service** | Flooding scoring APIs with requests. | API rate-limiting restricts traffic bursts. |
| **Elevation of Privilege** | Gaining unauthorized access to model promotions. | Governance actions are restricted to validated admin profiles. |

---

## 3. Data Protection and Minimization

To ensure compliance with GDPR, CCPA, and GLBA requirements, the platform enforces strict data minimization rules:

1.  **Exclude PII:** Models only process anonymous risk factors (e.g., debt-to-income ratios, credit history length) and exclude sensitive markers (such as Names or SSNs).
2.  **No Local Caching:** The React client stores application data temporarily in memory and clears all borrower data when the tab is closed.
3.  **Sanitized Audit Logs:** Logging layers scrub sensitive variables before saving data to disk.
