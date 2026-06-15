# Credit Risk Early Warning & Risk-Based Pricing Platform

An end-to-end credit risk pipeline built on the **Home Credit Default Risk** dataset (Kaggle) — from raw application/bureau/previous-application data, through feature engineering and model training (Logistic Regression Challenger vs. XGBoost Champion), to an explainable, business-facing **Risk Intelligence Layer** (segmentation, early warning, risk-based pricing, expected loss) and a Streamlit dashboard.

📄 See also: [`docs/model_card.md`](docs/model_card.md) (technical model documentation) and [`docs/business_summary.md`](docs/business_summary.md) (plain-language summary for business stakeholders).

---

## 1. Business Problem

Banks need to decide, for every loan applicant: *how likely are they to default, and how should that risk shape the bank's decision?* Treating every applicant the same — same approval bar, same interest rate, same monitoring — either overcharges safe customers or underprices risky ones. This project builds a pipeline that turns raw application data into a **risk score, a risk tier, an early-warning alert, a recommended interest rate, and an expected-loss estimate** for every customer — each with a plain-language explanation of *why*.

## 2. Solution Architecture

```mermaid
flowchart LR
    A[Raw Data\napplication / bureau / previous_application] --> B[Notebooks 02-04\nFeature Engineering & Aggregation]
    B --> C[master_dataset.csv\n307K rows x 127 cols]
    C --> D[Notebook 05\nLogistic Regression\nChallenger]
    C --> E[Notebook 06\nXGBoost + SHAP\nChampion]
    D --> F[Notebook 07\nRisk Intelligence Layer]
    E --> F
    F --> G[outputs/*.csv\ncustomer_risk_scores,\nrisk_tier_summary,\nportfolio_risk_summary,\nexpected_loss_summary]
    G --> H[Streamlit Dashboard]
```

## 3. Modeling Pipeline

```mermaid
flowchart TD
    subgraph Data Prep
        A1[01: EDA] --> A2[02: Bureau Aggregation]
        A2 --> A3[03: Previous Application Aggregation]
        A3 --> A4[04: Master Dataset Creation]
    end
    subgraph Modeling
        A4 --> B1[05: Logistic Regression\nChallenger / Benchmark]
        A4 --> B2[06: XGBoost\nChampion + SHAP Explainability]
        B1 --> B3[Champion-Challenger\nComparison]
        B2 --> B3
    end
    B3 --> C1[07: Risk Intelligence Layer]
```

Both models are trained and evaluated on an **identical 80/20 stratified split** (`random_state=42`), so the comparison in Notebook 06 (Section 8) is a fair head-to-head. XGBoost was selected as the **Champion** (production scoring model) based on ROC-AUC; Logistic Regression is retained as the **Challenger** — a transparent benchmark, fallback, and drift sentinel (see [`docs/model_card.md`](docs/model_card.md), Section 5).

SHAP (`TreeExplainer`) provides both global feature importance and per-customer local explanations for the Champion model.

## 4. Risk Intelligence Layer

Notebook 07 converts the Champion model's PD scores into business decisions:

```mermaid
flowchart LR
    P[PD Score\nper customer] --> T[Risk Tier A-E\nquantile-based]
    P --> AL[Early Warning Alert\nGreen / Yellow / Red\nquantile-based]
    T --> PR[Recommended Interest Rate\nBase Rate + Tier Premium]
    P --> EL[Expected Loss\nPD x EAD x LGD]
    AL --> ACT[Recommended Action\nStandard / Enhanced / Manual Review]
```

**Why quantile-based segmentation?** The Champion model's raw PD output is **uncalibrated** — `scale_pos_weight` (used to handle the dataset's ~8% class imbalance) shifts the predicted-probability distribution upward (median raw PD ≈ 37%, vs. a true population default rate of ≈ 8%, see Notebook 06 Section 9's calibration/decile analysis). Fixed PD bands (e.g. "PD < 2% = Tier A") would place ~80% of customers in Tier E — not a realistic portfolio shape.

Instead, **Risk Tiers and Early Warning alerts are defined by a customer's rank within the scored portfolio**:

| Tier | Population Share | Alert | Population Share |
|---|---|---|---|
| A | Bottom 40% | Green | Bottom 50% |
| B | Next 25% | Yellow | Next 35% |
| C | Next 20% | Red | Top 15% |
| D | Next 10% | | |
| E | Top 5% | | |

This produces a business-realistic distribution and remains valid as a **ranking-based** approach even though the absolute PD values are shifted — see Notebook 07, Section 4 for the full discussion.

## 5. Expected Loss Framework

```
Expected Loss (EL) = PD x EAD x LGD
```
- **PD** — the Champion model's predicted probability of default.
- **EAD (Exposure at Default)** — approximated as `AMT_CREDIT` (the loan amount).
- **LGD (Loss Given Default)** — fixed at **45%**, a commonly cited industry rule-of-thumb for unsecured retail credit.

EL converts an abstract probability into a monetary figure used throughout the dashboard's Portfolio Analytics and Executive Dashboard pages. Because the underlying PD is uncalibrated, EL figures should be read as **relative risk rankings across tiers**, not precise loss forecasts (see Limitations).

## 6. Dashboard

A multi-page Streamlit app (`streamlit_app/`):

| Page | Purpose |
|---|---|
| Executive Dashboard | Portfolio-level KPIs, risk mix, expected loss overview |
| Customer Risk Explorer | Per-customer PD, tier, alert, and SHAP-based explanation |
| Early Warning Monitor | Green/Yellow/Red worklist for the risk/collections team |
| Risk-Based Pricing | Pricing framework table + interactive PD → tier → rate simulator |
| Portfolio Analytics | Exposure and expected loss breakdowns by tier |
| Explainability Center | Global SHAP feature importance and model comparison |
| About the Model | Plain-language documentation of every framework used |

Run it with:
```bash
cd streamlit_app
streamlit run app.py
```

## 7. Limitations

- **Uncalibrated PD:** the Champion model is a strong risk *ranker* but not yet a calibrated probability estimator (Notebook 06, Section 9). Risk tiers and EL figures are portfolio-relative as a result.
- **Static dataset:** a single historical snapshot from one lender — no time dimension, no macroeconomic variables, no guarantee of generalizing to other lenders, products, or economic conditions.
- **Portfolio-relative tiers:** tier and alert cutoffs are recomputed from the current scored population and would need refreshing if the model is retrained or the applicant mix shifts.
- **Simplified pricing & EL assumptions:** fixed 45% LGD, `AMT_CREDIT` as EAD proxy, and an illustrative additive pricing premium — real-world pricing also reflects funding costs, competition, and regulation.

Full discussion: Notebook 07, Section 15 ("Limitations & Risk Discussion") and [`docs/model_card.md`](docs/model_card.md).

## 8. Future Work

- **Probability calibration:** apply `CalibratedClassifierCV` (isotonic/sigmoid) to the Champion model so absolute PD bands and EL figures become directly usable, removing the need for portfolio-relative tiers.
- **Drift monitoring:** track PD score distributions and Champion-Challenger score correlation over time to detect data drift (Notebook 06, Section 8).
- **Retraining pipeline:** define a retraining cadence and a documented promotion process for any retrained Champion model.
- **Fairness review:** assess model outcomes across demographic groups before any real-world use, as flagged in [`docs/model_card.md`](docs/model_card.md), Section 12.

## Project Structure

```
data/                    Raw and processed datasets
models/                  Trained model pipelines (.pkl)
notebooks/               01-07: EDA through Risk Intelligence Layer
outputs/                 Generated CSVs consumed by the dashboard
streamlit_app/           Multi-page Streamlit dashboard
docs/                     model_card.md, business_summary.md
```
