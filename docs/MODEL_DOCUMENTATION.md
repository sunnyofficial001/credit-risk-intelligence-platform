# Model Documentation and Mathematical Specifications

This guide outlines the mathematical background and algorithmic implementations behind the Credit Risk Intelligence Platform scoring engine.

---

## 1. Weight of Evidence (WoE) and Information Value (IV)

To convert raw numerical and categorical credit indicators into robust, linear scorecard variables, the platform implements Weight of Evidence (WoE) mapping. This prevents outliers from causing unexpected variance in predictions and models non-linear relationships natively.

### WoE Mathematical Formulation
The Weight of Evidence for a specific feature bin $i$ is calculated as:

$$\text{WoE}_i = \ln \left( \frac{\% \text{ Non-Defaults}_i}{\% \text{ Defaults}_i} \right) = \ln \left( \frac{N_i / N_T}{D_i / D_T} \right)$$

Where:
*   $N_i$: Count of non-defaulting records in bin $i$.
*   $N_T$: Total non-defaulting records across all samples.
*   $D_i$: Count of defaulting records in bin $i$.
*   $D_T$: Total defaulting records across all samples.

### Information Value (IV)
To select only features with significant predictive power, Information Value (IV) is calculated for each variable:

$$\text{IV} = \sum_{i=1}^{k} \left( \frac{N_i}{N_T} - \frac{D_i}{D_T} \right) \times \text{WoE}_i$$

The predictive strength is evaluated using industry-standard rules:
*   **< 0.02**: Unpredictable (Not used)
*   **0.02 to 0.1**: Weak signal
*   **0.1 to 0.3**: Medium signal
*   **0.3 to 0.5**: Strong signal
*   **> 0.5**: Highly strong signal (Requires inspection for leakage)

---

## 2. Scorecard Scaling and Point Allocations

After fitting a logistic regression model on the WoE-transformed features, raw probabilities of default (PD) are scaled into a standard credit score representation (usually 300 to 900 points).

### Scaling Formulas
Points are calculated using target metrics: a specified **Base Score** at a target **Odds** ratio, and a **Points to Double the Odds (PDO)** value.

$$\text{Factor} = \frac{\text{PDO}}{\ln(2)}$$
$$\text{Offset} = \text{Base Score} - (\text{Factor} \times \ln(\text{Odds}))$$

The cumulative score is then:

$$\text{Score} = \text{Offset} + \text{Factor} \times \ln \left( \frac{1 - \text{PD}}{\text{PD}} \right)$$

For individual features, the point contribution $Points_{ij}$ for bin $j$ of feature $i$ is:

$$\text{Points}_{ij} = (\beta_i \times \text{WoE}_{ij} + \frac{\alpha}{n}) \times \text{Factor}$$

Where:
*   $\beta_i$: Logistic regression coefficient for feature $i$.
*   $\text{WoE}_{ij}$: WoE value for bin $j$ of feature $i$.
*   $\alpha$: Logistic regression intercept constant.
*   $n$: Total number of variables in the model.

---

## 3. Expected Loss (EL) Calculation
The portfolio's expected financial exposure is monitored dynamically based on the Expected Loss equation:

$$\text{Expected Loss (EL)} = \text{Probability of Default (PD)} \times \text{Loss Given Default (LGD)} \times \text{Exposure at Default (EAD)}$$

Where:
*   **PD (Probability of Default):** Model-derived hazard rate.
*   **LGD (Loss Given Default):** Estimated financial loss percentage if default occurs (fixed or modeled based on collateral).
*   **EAD (Exposure at Default):** Total balance or limit extended to the borrower.
