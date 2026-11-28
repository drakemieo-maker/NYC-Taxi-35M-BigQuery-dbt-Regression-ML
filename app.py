import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

st.set_page_config(page_title="NYC Mobility Financial Warehouse (35.5M Rows | BigQuery, dbt & ML)", page_icon="🚕", layout="wide")

st.title("🚕 NYC Financial Mobility Warehouse & ML Fare Predictor (35.54M Rows | $ USD)")
st.markdown("**Architecture:** Google BigQuery (`35.54M+ Cleaned Trips`) → `dbt` Medallion Warehouse (`Staging` → `Gold Marts` + Automated Tests) → `Scikit-Learn` Regression ML & Executive BI")
st.caption("Built by **Oghenemarho Ojagbedavwe** | Analytics Engineer & Data Analyst (`BigQuery`, `dbt`, `SQL`, `Python`, `Scikit-Learn`, `Plotly`, `Streamlit`)")

@st.cache_data
def load_data():
    hourly = pd.read_csv("mart_hourly_revenue_36m.csv")
    payment = pd.read_csv("mart_payment_audit_36m.csv")
    ml_sample = pd.read_csv("ml_taxi_fare_sample_20k.csv").dropna()
    return hourly, payment, ml_sample

hourly_df, payment_df, ml_df = load_data()

@st.cache_resource
def train_regression_model(data):
    features = ['pickup_hour', 'is_weekend', 'passenger_count', 'trip_distance_miles', 'trip_duration_mins', 'is_credit_card']
    X = data[features]
    y = data['total_amount_usd']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
    model = RandomForestRegressor(n_estimators=80, max_depth=10, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    return model, mean_absolute_error(y_test, preds), r2_score(y_test, preds) * 100

model, mae_val, r2_val = train_regression_model(ml_df)

# Top KPI Cards
total_trips = payment_df['total_trips'].sum()
total_rev = payment_df['total_revenue_usd'].sum()
cc_tips = payment_df.loc[payment_df['payment_method'] == 'Credit Card', 'total_tips_usd'].values[0]
cash_trips = payment_df.loc[payment_df['payment_method'] == 'Cash', 'total_trips'].values[0]
est_unreported_cash_tips = cash_trips * 3.39

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Cleaned Trips Audited", f"{total_trips/1e6:.2f}M Rows")
k2.metric("Total Revenue ($ USD)", f"${total_rev/1e6:.1f}M")
k3.metric("Credit Card Tips ($)", f"${cc_tips/1e6:.1f}M")
k4.metric("Est. Unreported Cash Tips", f"${est_unreported_cash_tips/1e6:.1f}M")
k5.metric("ML Regression Accuracy (R²)", f"{r2_val:.2f}%")

st.divider()

# Charts Row
c1, c2 = st.columns(2)
with c1:
    st.subheader("⏱️ 24-Hour Surge Revenue Curve ($ USD across 35.54M Trips)")
    fig_hr = px.area(
        hourly_df, x='pickup_hour', y='total_revenue_usd',
        markers=True, color_discrete_sequence=['#f4a261'],
        labels={'pickup_hour': 'Hour of Day (0-23)', 'total_revenue_usd': 'Total Revenue ($ USD)'}
    )
    st.plotly_chart(fig_hr, use_container_width=True)

with c2:
    st.subheader("💳 Payment Channel Audit: Credit Card vs. Cash Tipping Anomaly")
    fig_pay = px.bar(
        payment_df, x='payment_method', y='total_revenue_usd',
        text='revenue_share_pct', color='avg_tip_usd',
        color_continuous_scale='Tealgrn',
        labels={'payment_method': 'Payment Method', 'total_revenue_usd': 'Total Revenue ($ USD)', 'avg_tip_usd': 'Avg Tip ($)'}
    )
    fig_pay.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    st.plotly_chart(fig_pay, use_container_width=True)

st.divider()

# LIVE MACHINE LEARNING REGRESSION SIMULATOR
st.header("🤖 Live Scikit-Learn Regression Fare Predictor ($ USD)")
st.markdown(f"Trained on **20,000 real NYC BigQuery trip records** (`RandomForestRegressor` | **R² = {r2_val:.2f}%** | **MAE = ±${mae_val:.2f} USD**). Adjust trip parameters below to predict exact total fare:")

s1, s2, s3, s4, s5, s6 = st.columns(6)
dist = s1.slider("Distance (Miles)", 0.5, 25.0, 4.5)
dur = s2.slider("Duration (Minutes)", 3.0, 75.0, 18.0)
hr = s3.slider("Pickup Hour (0-23)", 0, 23, 18)
pax = s4.selectbox("Passengers", [1, 2, 3, 4, 5, 6], index=0)
wknd = s5.selectbox("Weekend Trip?", ["No (Weekday)", "Yes (Weekend)"])
card = s6.selectbox("Payment Method", ["Credit Card (Includes Tip)", "Cash (No Meter Tip)"])

is_wknd = 1 if "Yes" in wknd else 0
is_card = 1 if "Credit" in card else 0

pred_input = pd.DataFrame([[hr, is_wknd, pax, dist, dur, is_card]],
                          columns=['pickup_hour', 'is_weekend', 'passenger_count', 'trip_distance_miles', 'trip_duration_mins', 'is_credit_card'])
predicted_fare = model.predict(pred_input)[0]

st.success(f"💵 **Predicted Total NYC Trip Fare:** **${predicted_fare:.2f} USD**  *(Expected Range: ${max(3.0, predicted_fare - mae_val):.2f} – ${predicted_fare + mae_val:.2f} USD)*")

st.divider()
tab1, tab2 = st.tabs(["Hourly Surge Mart (35.54M Rows)", "Payment Audit Mart ($761.4M USD)"])
tab1.dataframe(hourly_df, use_container_width=True, hide_index=True)
tab2.dataframe(payment_df, use_container_width=True, hide_index=True)
