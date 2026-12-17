import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import joblib

st.set_page_config(
    page_title="Customer Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

# Load customer data
df = pd.read_csv("customer_segments.csv")

# Segment names mapping
segment_names = {
    0: "Occasional Moderate Spenders",
    1: "Inactive / At-Risk Customers",
    2: "Loyal and Valuable Customers",
    3: "Recent Low-Spending Customers",
    4: "High-Value Customers"
}
df["Segment"] = df["Cluster"].map(segment_names)

# ------------------ Model Predictor Sidebar ------------------
st.sidebar.title("🔮 Real-Time Segment Predictor")
st.sidebar.write("Enter a customer's RFM metrics to predict their segment group using your saved ML model.")

# User Inputs
input_recency = st.sidebar.number_input("Recency (Days since last purchase)", min_value=1, max_value=365, value=30)
input_frequency = st.sidebar.number_input("Frequency (Total number of orders)", min_value=1, max_value=500, value=5)
input_monetary = st.sidebar.number_input("Monetary Value (Total spent in $)", min_value=1.0, max_value=100000.0, value=500.0)

if st.sidebar.button("Predict Segment"):
    try:
        # Load saved model
        model = joblib.load('customer_segmentation_model.pkl')

        # Standardize inputs: model expects log-transformed, scaled values.
        # Calculate log-transforms
        log_r = np.log1p(input_recency)
        log_f = np.log1p(input_frequency)
        log_m = np.log1p(input_monetary)

        # Prepare input matrix
        raw_inputs = np.array([[log_r, log_f, log_m]])

        # Predict cluster
        predicted_cluster = model.predict(raw_inputs)[0]
        predicted_segment = segment_names.get(predicted_cluster, "Unknown Segment")

        st.sidebar.success(f"**Predicted Segment:** {predicted_segment} (Cluster {predicted_cluster})")
    except Exception as e:
        st.sidebar.error(f"Inference Error: {e}")

# ------------------ Main Dashboard Filters ------------------
st.sidebar.title("Dashboard Filters")
selected_segments = st.sidebar.multiselect(
    "Select Customer Segments",
    options=df["Segment"].unique(),
    default=df["Segment"].unique()
)

filtered_df = df[df["Segment"].isin(selected_segments)]

# Header
st.title("Customer Segmentation & Business Intelligence")
st.markdown("Analyze customer behaviour, purchasing patterns, and predict segmentation groupings.")

# KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Customers", f"{len(filtered_df):,}")
col2.metric("Customer Segments", filtered_df["Cluster"].nunique())
col3.metric("Average Frequency", f"{filtered_df['Frequency'].mean():.2f}")
col4.metric("Average Spending", f"{filtered_df['Monetary'].mean():,.2f}")

st.divider()

# Customer distribution charts
st.subheader("Customer Segment Distribution")
col1, col2 = st.columns(2)

cluster_counts = filtered_df["Segment"].value_counts().reset_index()
cluster_counts.columns = ["Segment", "Customers"]

with col1:
    fig = px.pie(
        cluster_counts,
        names="Segment",
        values="Customers",
        hole=0.4,
        title="Customer Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        cluster_counts,
        x="Segment",
        y="Customers",
        title="Customers by Segment",
        color="Segment"
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# RFM Profiling charts
st.subheader("RFM Analysis Across Customer Segments")
rfm_profile = filtered_df.groupby("Segment")[["Recency", "Frequency", "Monetary"]].mean().reset_index()

col1, col2, col3 = st.columns(3)
with col1:
    fig = px.bar(rfm_profile, x="Segment", y="Recency", title="Average Recency", color="Segment")
    st.plotly_chart(fig, use_container_width=True)
with col2:
    fig = px.bar(rfm_profile, x="Segment", y="Frequency", title="Average Frequency", color="Segment")
    st.plotly_chart(fig, use_container_width=True)
with col3:
    fig = px.bar(rfm_profile, x="Segment", y="Monetary", title="Average Monetary Value", color="Segment")
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# Profiles table
st.subheader("Customer Segment Profiles Table")
st.dataframe(rfm_profile, use_container_width=True)
