# Merchant Copilot — Autonomous Inventory & Margin Optimization Agent

> *"Predicting what happened is analytics. Deciding what to do next is intelligence."*

## What This Is

Most small and medium e-commerce businesses are losing money in places they are not looking. They over-order slow-moving products, run out of fast-moving ones, and have no systematic way to connect their transaction history to next week's procurement decisions.

**Merchant Copilot** is a decision intelligence system — not a dashboard, not a chatbot wrapper — that converts raw retail transaction data into a weekly action brief. It tells a business owner:

- Which SKUs to reorder now, in what quantity, and why
- Which products are tying up cash and need to be marked down
- Where margin is leaking (returns, dead stock, concentration risk)
- What demand looks like over the next 4 weeks, by product

It is narrow enough to be credible and specific enough to be useful.

---

## Live Demo

🔗 **[Open Merchant Copilot →](https://8501-i1h0wrattd8v857au58t0-c81df28e.sandbox.novita.ai)**

---

## The Data

**Source:** [UCI Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online+retail) — CC BY 4.0  
**Size:** 541,909 transactions | 4,025 unique SKUs | Dec 2010 – Dec 2011  
**After cleaning:** 527,729 transactions | £10.3M gross revenue | 8% return rate  

This is real transactional data from a UK-based non-store online retailer. It has genuine noise, cancellations, irregular demand, and the patterns you would expect from a wholesale/gift business — which makes it a useful stress test for any inventory system.

---

## What It Does

### Five analytical layers:

| Layer | What it computes |
|-------|-----------------|
| **ABC Segmentation** | Classifies all 4,025 SKUs into A/B/C by revenue contribution (Pareto) |
| **Demand Forecasting** | Prophet for aggregate trend; LightGBM for SKU-level 4-week demand forecast |
| **Safety Stock & ROP** | Per-SKU safety stock (95% service level) and reorder point using demand volatility |
| **Decision Engine** | Tags every SKU: REORDER / MARK DOWN / WATCH / HOLD |
| **Action Brief** | Plain-English weekly summary — the thing you actually act on |

### And one optimization layer:

**Budget-constrained reorder prioritization** — if procurement budget is £5,000 this week, which SKUs should you buy, in what order, to minimize stockout risk per pound spent?

---

## Notebooks

| Notebook | Content |
|---------|---------|
| `1_Theory_and_Problem_Statement.ipynb` | Problem framing, data sources, core inventory theory (EOQ, safety stock, ABC), project objectives |
| `2_Data_Understanding_and_Cleaning.ipynb` | Load raw data, full audit, cleaning decisions with rationale, SKU aggregation |
| `3_EDA_and_Visualizations.ipynb` | Revenue trends, day-of-week patterns, ABC Pareto, return analysis, RFM snapshot, demand volatility |
| `4_Feature_Engineering_and_Forecasting.ipynb` | Prophet aggregate model, LightGBM SKU-level model, feature importance, 4-week forward forecasts |
| `5_Decision_Engine_and_Action_Brief.ipynb` | Inventory position estimation, safety stock, EOQ, decision tagging, budget optimizer, weekly brief |

---

## Project Structure

```
merchant-copilot/
│
├── app/
│   └── streamlit_app.py          # Interactive dashboard (7 pages)
│
├── data/
│   ├── raw/
│   │   └── online_retail.csv     # Source: UCI (CC BY 4.0), 541,909 rows
│   └── processed/
│       ├── cleaned_transactions.csv   # 527,729 rows after cleaning
│       ├── sku_summary.csv            # Per-SKU aggregated stats
│       ├── sku_abc.csv                # ABC classification + Pareto
│       ├── sku_demand_cv.csv          # Demand volatility (CV) per SKU
│       ├── rfm_customers.csv          # Customer RFM table
│       ├── sku_forecasts.csv          # 4-week demand forecasts (LightGBM)
│       ├── reorder_decisions.csv      # Full decision table (1,489 SKUs)
│       └── weekly_action_brief.txt    # Generated action brief
│
├── models/
│   ├── prophet_aggregate_model.pkl
│   └── lgbm_demand_model.pkl
│
├── notebooks/
│   ├── 1_Theory_and_Problem_Statement.ipynb
│   ├── 2_Data_Understanding_and_Cleaning.ipynb
│   ├── 3_EDA_and_Visualizations.ipynb
│   ├── 4_Feature_Engineering_and_Forecasting.ipynb
│   └── 5_Decision_Engine_and_Action_Brief.ipynb
│
├── assets/                       # Generated visualization PNGs
├── requirements.txt
└── README.md
```

---

## Key Findings

| Insight | Number |
|---------|--------|
| A-class SKUs (top 14% by count) | Drive 70% of revenue |
| High-volatility SKUs (CV > 1) | 1,728 of 3,422 SKUs — need safety stock buffers |
| Return leakage rate (by value) | ~8% of gross revenue |
| High-return SKUs (>15% rate) | 36 SKUs flagged for quality/listing review |
| Peak trading period | Q4 (Sep–Nov) — 40%+ above monthly average |
| Busiest day | Thursday; quietest is Sunday (consistent with UK B2B wholesale pattern) |

---

## Tech Stack

| Component | Tool |
|-----------|------|
| Data processing | pandas, numpy |
| Visualization | matplotlib, seaborn, plotly |
| Aggregate forecasting | Facebook Prophet |
| SKU-level forecasting | LightGBM (gradient boosting) |
| Optimization | EOQ + greedy budget knapsack |
| App / dashboard | Streamlit |
| Data source | UCI Machine Learning Repository (CC BY 4.0) |

---

## Honest Notes on the Model

The LightGBM MAPE on the test set is high (~235%) — this is expected and documented. The main reason is zero-demand weeks for intermittent SKUs being predicted as low-but-nonzero values, which inflates MAPE mathematically. The model is still directionally correct: it ranks high-demand SKUs above low-demand ones, which is what matters for the decision engine. For production, you would use Croston's method or a negative binomial model for genuinely intermittent SKUs, and reserve LightGBM for continuous-demand items.

The inventory stock levels are estimated proxies, not real WMS data. In a live system, you replace the estimation logic with a direct feed from your warehouse management or ERP system.

---

## Author

**Stephen Muema** — Data Scientist & ML Engineer  
🌐 [Portfolio](https://muemastephenportfolio.netlify.app) | 💼 [GitHub](https://github.com/Kaks753) | 🔗 [LinkedIn](https://www.linkedin.com/in/stephen-muema)

---

*Built as a portfolio project to demonstrate decision intelligence — the gap between predicting what happened and deciding what to do next.*
