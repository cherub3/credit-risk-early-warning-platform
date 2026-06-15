# Model Card — Credit Risk Early Warning & Risk-Based Pricing Platform

## 1. Project Overview
This project builds an end-to-end credit risk pipeline on the **Home Credit Default Risk** dataset (Kaggle): from raw application, bureau, and previous-application data through feature engineering, model training, explainability, and a business-facing risk intelligence layer (segmentation, early warning, risk-based pricing, expected loss). The output is a Streamlit dashboard that turns a single PD score per customer into a set of concrete business decisions.

This is a portfolio/educational project built by a final-year Data Science student, intended to demonstrate the full lifecycle a junior Data Scientist / Risk Analyst would be expected to understand — not a production banking system.

## 2. Intended Use
- **Primary use:** Demonstrate an end-to-end credit risk scoring and decisioning pipeline for educational / portfolio purposes.
- **Intended audience:** Recruiters and interviewers evaluating Data Science / Risk Analytics candidates; the student's own learning and interview preparation.
- **Out of scope:** Any real lending, underwriting, pricing, or regulatory decision. The model has not been validated, audited, or approved for production use by any financial institution.

## 3. Dataset Description
- **Source:** Home Credit Default Risk (Kaggle), `application_train/test`, `bureau`, `bureau_balance`, `previous_application` tables.
- **Population:** ~307K loan applications, each labeled `TARGET=1` (payment difficulties / default) or `TARGET=0`.
- **Class balance:** ~8.07% positive (default) rate — a realistic, imbalanced retail-credit scenario.
- **Train/test split:** 80/20 stratified split, `random_state=42`, identical across Notebooks 05-07 to ensure fair model comparison.

## 4. Features Used
125 features after preprocessing (Notebook 04), combining:
- **Application-level features** — demographics, income, credit amount, employment, family status, etc.
- **Bureau-aggregated features** — summaries of the applicant's credit history at other institutions (total credit, overdue amounts, utilization, bad-debt counts).
- **Previous-application-aggregated features** — the applicant's history of prior applications/refusals with Home Credit (refusal rate, average payment terms, credit gaps).
- **Engineered ratios** — `ANNUITY_TO_INCOME_RATIO`, `CREDIT_TO_INCOME_RATIO`, `CREDIT_TERM`, `EXT_SOURCE_MEAN`, `AGE_YEARS`, `EMPLOYED_YEARS`, and similar derived ratios.

## 5. Modeling Approach
- **Challenger model:** Logistic Regression with `class_weight='balanced'` and one-hot encoded categoricals (Notebook 05) — the transparent, coefficient-based benchmark.
- **Champion model:** XGBoost (`XGBClassifier`), ordinal-encoded categoricals, tuned via `RandomizedSearchCV` over `max_depth`, `learning_rate`, `n_estimators`, `subsample`, `min_child_weight` (Notebook 06). Class imbalance handled via `scale_pos_weight ≈ 11.4`.
- **Selection process:** Both models trained and evaluated on the identical train/test split for a fair head-to-head comparison, framed as a **Champion-Challenger** pair (Notebook 06, Sections 1 and 8) — XGBoost was selected as Champion based on ROC-AUC, with Logistic Regression retained as the documented benchmark and fallback.
- **Explainability:** SHAP (`TreeExplainer`) provides global feature importance and per-customer local explanations for the Champion model (Notebook 06, Sections 10-11).

## 6. Evaluation Metrics
Reported on the held-out test set (61,503 customers), see Notebook 06 Sections 7-8 for exact values:
- **ROC-AUC** — primary ranking metric; XGBoost outperforms Logistic Regression.
- **Precision / Recall / F1** — computed at the default 0.5 threshold (note: with an ~8% base rate and `scale_pos_weight`, this threshold is illustrative rather than operationally tuned).
- **Brier Score** — overall calibration quality for both models.
- **Calibration curve & decile reliability table** (Notebook 06, Section 9) — compares predicted PD vs. actual observed default rate across 10 quantile bins.

## 7. Risk Segmentation Logic
Customers are assigned to **Risk Tiers A-E** and **Early Warning alerts (Green/Yellow/Red)** using **portfolio-relative (quantile) cutoffs** on the model's PD score, computed dynamically from the scored population (Notebook 07, Section 4-5):

| Tier | Population Share |
|---|---|
| A | Bottom 40% |
| B | Next 25% |
| C | Next 20% |
| D | Next 10% |
| E | Top 5% |

| Alert | Population Share |
|---|---|
| Green | Bottom 50% |
| Yellow | Next 35% |
| Red | Top 15% |

This approach was chosen over fixed PD bands (e.g. "PD < 2% = Tier A") because the Champion model's raw PD output is **uncalibrated** (a consequence of `scale_pos_weight`, see Section 9 below) — fixed bands would place ~80% of the portfolio in Tier E, which is not business-realistic.

## 8. Pricing Logic
```
Recommended Rate = Base Rate (8%) + Risk Premium(Tier)
```
| Tier | Risk Premium | Recommended Rate |
|---|---|---|
| A | +0.0% | 8.0% |
| B | +1.0% | 9.0% |
| C | +2.5% | 10.5% |
| D | +4.0% | 12.0% |
| E | +6.0% | 14.0% |

A simplified, illustrative pricing model. Real-world pricing also incorporates cost of funds, competitive positioning, customer relationship value, and regulatory constraints (e.g., usury caps).

## 9. Assumptions
- `AMT_CREDIT` is used as a proxy for **Exposure at Default (EAD)**.
- **Loss Given Default (LGD)** is fixed at **45%**, a commonly cited industry rule-of-thumb for unsecured retail credit.
- Expected Loss is computed as `EL = PD x EAD x LGD`.
- Risk tiers and alert bands are **portfolio-relative**, recomputed from the current scored population — not fixed regulatory thresholds.

## 10. Limitations
- The Champion model's raw PD score is **uncalibrated** — `scale_pos_weight` (used to address the ~8% class imbalance) shifts the predicted probability distribution upward (median raw PD ≈ 37% vs. true ≈ 8%). The model is a strong **risk ranker** but not yet a calibrated probability estimator.
- Risk tiers, alert bands, and EL shares are therefore **relative to this scored portfolio** and would need to be recomputed if the model is retrained or the applicant population shifts.
- The dataset is a static historical snapshot from a single lender — no time dimension, no macroeconomic variables, and no guarantee of generalization to other lenders, products, or economic regimes.
- See Notebook 07, Section 15 ("Limitations & Risk Discussion") for the full discussion, including data drift, retraining cadence, and pricing/EL assumptions.

## 11. Monitoring Recommendations
- **Score distribution monitoring** — track the PD score distribution (and resulting tier/alert cutoffs) over time; a shift indicates the population or model behavior has changed and cutoffs may need recomputation.
- **Champion-Challenger correlation** — monitor agreement between XGBoost and Logistic Regression scores on new applicants; a sudden divergence is an early drift signal (Notebook 06, Section 8).
- **Periodic re-evaluation** — re-run ROC-AUC, calibration (Brier score, decile analysis), and tier distribution checks on a rolling basis; define a retraining cadence (e.g., quarterly) and a promotion process for any retrained Champion.
- **Calibration follow-up** — if absolute PD values (not just rankings) become necessary, apply `CalibratedClassifierCV` (isotonic or sigmoid) as a post-processing step and re-validate against the decile reliability table.

## 12. Ethical Considerations
- The model uses demographic features (e.g., gender, family status, education) that are present in the Home Credit dataset; in a real deployment these would require a **fairness/disparate-impact review** (e.g., comparing approval/pricing outcomes across protected groups) before use, which is out of scope for this educational project.
- Credit scoring models can encode and reinforce historical biases present in the training data (e.g., if certain groups were historically under-served and therefore under-represented among "good" outcomes). Any production use would require bias testing, an explainability requirement for adverse-action notices, and human review of automated decisions for high-impact cases (the "Manual Review Required" alert tier in this project is a simplified nod to that requirement).
- All data used is anonymized, publicly available Kaggle data — no real customer data is used.
