import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="EC2 Instances EDA", layout="wide")

# -------------------------------
# Load dataset
# -------------------------------
st.title("🖥️ EC2 Instances Exploratory Data Analysis (EDA)")

uploaded_file = st.file_uploader("Upload EC2 dataset (CSV)", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file, parse_dates=["LaunchTime"], low_memory=False)
else:
    st.info("No file uploaded. Loading sample dataset...")
    df = pd.read_csv("ec2_sample.csv", parse_dates=["LaunchTime"], low_memory=False)

# -------------------------------
# Basic Overview
# -------------------------------
st.subheader("📊 Dataset Overview")
st.write(f"Total records: **{len(df)}**")
st.dataframe(df.head())

with st.expander("Dataset Info & Summary"):
    st.write(df.describe(include="all"))
    st.write("Missing values per column:")
    st.write(df.isna().sum())

# -------------------------------
# Filters
# -------------------------------
st.sidebar.header("🔍 Filters")

regions = st.sidebar.multiselect("Select Regions", df["Region"].unique(), default=df["Region"].unique())
types = st.sidebar.multiselect("Select Instance Types", df["InstanceType"].unique(), default=df["InstanceType"].unique())
states = st.sidebar.multiselect("Select States", df["State"].unique(), default=df["State"].unique())
platforms = st.sidebar.multiselect("Select Platforms", df["Platform"].unique(), default=df["Platform"].unique())

filtered_df = df[
    df["Region"].isin(regions) &
    df["InstanceType"].isin(types) &
    df["State"].isin(states) &
    df["Platform"].isin(platforms)
]

st.write(f"Filtered records: **{len(filtered_df)}**")

# -------------------------------
# Charts
# -------------------------------
st.subheader("📈 Visualizations")

col1, col2 = st.columns(2)

with col1:
    st.write("**CPU Utilization Distribution**")
    fig_cpu = px.histogram(filtered_df, x="CPUUtilization", nbins=20, title="CPU Utilization Histogram")
    st.plotly_chart(fig_cpu, use_container_width=True)

with col2:
    st.write("**CPU vs Memory Utilization**")
    fig_scatter = px.scatter(
        filtered_df,
        x="CPUUtilization",
        y="MemoryUtilization",
        color="InstanceType",
        hover_data=["InstanceId", "Region"],
        title="CPU vs Memory"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# -------------------------------
# Time-Series Analysis
# -------------------------------
st.write("### ⏱️ Average CPU Utilization by Launch Date")
if "LaunchTime" in filtered_df.columns:
    filtered_df["LaunchDate"] = pd.to_datetime(filtered_df["LaunchTime"]).dt.date
    daily_cpu = filtered_df.groupby("LaunchDate")["CPUUtilization"].mean().reset_index()
    fig_time = px.line(daily_cpu, x="LaunchDate", y="CPUUtilization", title="Average CPU Utilization Over Time")
    st.plotly_chart(fig_time, use_container_width=True)

# -------------------------------
# Cost Analysis
# -------------------------------
st.write("### 💰 Cost Analysis")
cost_region = filtered_df.groupby("Region")["CostPerHourUSD"].sum().reset_index()
fig_cost_region = px.bar(cost_region, x="Region", y="CostPerHourUSD", title="Total Hourly Cost by Region")
st.plotly_chart(fig_cost_region, use_container_width=True)

cost_type = filtered_df.groupby("InstanceType")["CostPerHourUSD"].sum().reset_index()
fig_cost_type = px.bar(cost_type, x="InstanceType", y="CostPerHourUSD", title="Total Hourly Cost by Instance Type")
st.plotly_chart(fig_cost_type, use_container_width=True)

# -------------------------------
# Download Cleaned/Filtered Data
# -------------------------------
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="filtered_ec2_data.csv",
    mime="text/csv"
)

st.success("✅ EDA complete! Adjust filters from the sidebar to explore further.")
