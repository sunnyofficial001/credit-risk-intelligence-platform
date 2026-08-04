# Contributing Guidelines

Thank you for contributing to the Credit Risk Intelligence Platform. We welcome contributions to improve credit underwriting accuracy, operational stability, and risk governance.

---

## Code of Conduct
By participating in this project, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md). Please report any unacceptable behavior to the project maintainers.

---

## 🛠️ Development Setup & Workflow

1.  **Fork and Clone the Repository**
    ```bash
    git clone https://github.com/sunnyofficial001/credit-risk-intelligence-platform.git
    cd credit-risk-intelligence-platform
    ```

2.  **Backend Environment Setup**
    ```bash
    python -m venv venv
    source venv/Scripts/activate # On Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```

3.  **Frontend Environment Setup**
    ```bash
    cd frontend
    npm install
    ```

4.  **Create a Feature Branch**
    ```bash
    git checkout -b feat/your-feature-name
    ```

---

## 🧪 Testing and Quality Standards

Before submitting a Pull Request, please ensure your changes pass all local validation checks:

*   **Python Test Suite:** Ensure all backend and logic checks pass cleanly:
    ```bash
    pytest tests/ -v
    ```
*   **Static Checks:** Check that all Pydantic schemas serialize correctly:
    ```bash
    python -c "from api.schemas import LoanApplication, ScoreResponse; print('Schemas OK')"
    ```
*   **Frontend Verification:** Ensure there are no broken modules or static placeholders in user workflows:
    ```bash
    cd frontend && npm run build
    ```

---

## 📥 Pull Request (PR) Requirements
*   Include a clear explanation of the changes and their impact on model behavior or platform performance.
*   Keep commits organized and follow clean styling standards.
*   Provide updated documentation if modifying backend endpoints or model configurations.
