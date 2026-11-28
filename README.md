# 🚕 NYC Financial Mobility Warehouse & ML Fare Predictor (35.54M Rows | $761.5M USD)
**Modern Data Stack:** Google BigQuery (`35.54M+ Rows`) | `dbt` (Medallion Architecture & Automated Schema Tests) | SQL (CTEs, Window Functions) | Python (`Scikit-Learn` Regression ML `93.25% R²`, `Pandas`, `Plotly`, `Streamlit`)

### 🚀 [Click Here to Launch the Live 35.54M-Row BI & ML Fare Predictor Web App!](https://nyc-taxi-35m-bigquery-dbt-regression-ml-ldvtsngpryusqzfgvusqut.streamlit.app/)

---

## 🏗️ Enterprise Data & ML Architecture
```text
Raw Cloud Ledger (Google BigQuery: bigquery-public-data.new_york_taxi_trips)
  └── tlc_yellow_trips_2022 (35,541,197 Cleaned NYC Trips | $761,509,278.56 USD)
          │
          ▼
dbt Staging Layer (models/staging/ — Materialized as Views)
  └── stg_nyc_yellow_trips.sql (Outlier removal, payment mapping, duration calculation)
          │
          ▼
dbt Gold Financial Marts (models/marts/ — Materialized as Tables + schema.yml Tests)
  ├── mart_hourly_revenue_36m.sql   (24-Hour surge curve, revenue/mile, RANK() OVER)
  └── mart_payment_audit_36m.sql    (Payment channel revenue share %, tip audit)
          │
          ▼
Predictive Machine Learning & Live Executive BI Layer
  ├── Scikit-Learn RandomForestRegressor (20,000 real BigQuery trips | 93.25% R² | ±$1.61 MAE)
  └── Interactive Plotly + Streamlit Cloud Web Application
