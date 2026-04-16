import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
from streamlit_autorefresh import st_autorefresh
from datetime import datetime

# Set page configuration
st.set_page_config(page_title="Traffic Accident Analytics Dashboard", page_icon="🚗", layout="wide")

# Auto-refresh every 5 seconds (5000 milliseconds)
# This will rerun the script automatically to catch new CSV updates
count = st_autorefresh(interval=5000, limit=None, key="data_refresh")

DATA_PATH = os.path.join('data', 'traffic_accidents.csv')

@st.cache_data(ttl=2) # Short TTL to allow refresh logic
def load_and_preprocess_data():
    if not os.path.exists(DATA_PATH):
        return pd.DataFrame()
    
    # Load data
    try:
        df = pd.read_csv(DATA_PATH)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()

    if df.empty:
        return df

    # Data Preprocessing
    # 1. Handle missing values
    df = df.dropna()

    # 2. Date column processing
    df['Date'] = pd.to_datetime(df['Date'])
    df['Day'] = df['Date'].dt.day_name()
    df['Month'] = df['Date'].dt.month_name()
    df['Year'] = df['Date'].dt.year
    df['Date_str'] = df['Date'].dt.strftime('%Y-%m-%d')
    
    # Map Severity for correlation analysis
    severity_map = {'Minor': 1, 'Moderate': 2, 'Severe': 3, 'Fatal': 4}
    df['Severity_Num'] = df['Severity'].map(severity_map)
    
    return df

def main():
    st.title("🚗 Traffic Accident Analytics Dashboard")
    st.markdown("Monitor real-time insights, analyze risk areas, and discover trends.")

    df = load_and_preprocess_data()

    if df.empty:
        st.warning("No data available yet! Waiting for data generator...")
        return

    # --- SIDEBAR: Filters ---
    st.sidebar.header("Filter Data")
    
    min_date_val = df['Date'].min().date()
    max_date_val = df['Date'].max().date()
    
    date_filter = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date_val, max_date_val),
        min_value=min_date_val,
        max_value=max_date_val
    )

    if len(date_filter) == 2:
        start_date, end_date = date_filter
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)
        mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
        filtered_df = df.loc[mask]
    else:
        filtered_df = df

    if filtered_df.empty:
        st.warning("No accidents found for the selected date range.")
        return

    # --- ALERTS: High-Risk Zones & Peak Hours ---
    # Identify high risk based on count of Severe/Fatal accidents in the recent subset
    severe_mask = filtered_df['Severity'].isin(['Severe', 'Fatal'])
    high_risk_locs = filtered_df[severe_mask]['Location'].value_counts()
    
    peak_hours = filtered_df['Hour'].value_counts().head(2)
    
    if not high_risk_locs.empty:
        top_risk_loc = high_risk_locs.index[0]
        st.error(f"🚨 **High-Risk Alert:** **{top_risk_loc}** has the highest number of severe/fatal accidents in this period. Recommend immediate traffic advisory.")

    st.info(f"⏰ **Peak Accident Hours:** {peak_hours.index[0]}:00 and {peak_hours.index[1]}:00. Avoid dense areas during these times.")

    st.markdown("---")

    # --- TOP METRICS ---
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Accidents", len(filtered_df))
    with col2:
        st.metric("Total Casualties", int(filtered_df['Casualties'].sum()))
    with col3:
        top_cause = filtered_df['Cause'].mode()[0]
        st.metric("Most Common Cause", top_cause)
    with col4:
        avg_veh = round(filtered_df['Vehicles_Involved'].mean(), 1)
        st.metric("Avg Vehicles Involved", avg_veh)

    st.markdown("---")

    # --- VISUALIZATIONS ---
    col_v1, col_v2 = st.columns(2)

    with col_v1:
        st.subheader("Accidents Over Time")
        # Aggregate by date
        time_df = filtered_df.groupby('Date_str').size().reset_index(name='Count')
        fig_line = px.line(time_df, x='Date_str', y='Count', markers=True, title="Trend of Accidents", hover_data=['Count'])
        fig_line.update_layout(xaxis_title="Date", yaxis_title="Number of Accidents")
        st.plotly_chart(fig_line, width='stretch')

    with col_v2:
        st.subheader("Accidents by Cause")
        cause_df = filtered_df['Cause'].value_counts().reset_index()
        cause_df.columns = ['Cause', 'Count']
        fig_bar = px.bar(cause_df, x='Cause', y='Count', title="Accident Causes", color='Count', color_continuous_scale=px.colors.sequential.Agsunset)
        st.plotly_chart(fig_bar, width='stretch')

    col_v3, col_v4 = st.columns(2)

    with col_v3:
        st.subheader("Accident Timing (Histogram)")
        fig_hist = px.histogram(filtered_df, x='Hour', nbins=24, title="Accidental Occurrences by Hour", color_discrete_sequence=['indianred'])
        fig_hist.update_layout(xaxis_title="Hour of Day (0-23)", yaxis_title="Count")
        st.plotly_chart(fig_hist, width='stretch')

    with col_v4:
        st.subheader("Location vs Time Risk (Heatmap)")
        # Heatmap of Location vs Hour to find accident-prone spots quickly
        heatmap_data = pd.crosstab(filtered_df['Location'], filtered_df['Hour'])
        fig_heat = px.imshow(heatmap_data, labels=dict(x="Hour of Day", y="Location", color="Accidents"), title="High-Risk Locales Heatmap", aspect="auto", color_continuous_scale=px.colors.sequential.Reds)
        st.plotly_chart(fig_heat, width='stretch')

    st.markdown("---")
    
    # --- CORRELATION ANALYSIS ---
    st.subheader("Correlation Analysis")
    
    # Weather vs Frequency
    st.write("Does the weather impact accident frequency? We can measure the count of accidents for each weather condition against total expected accidents.")
    weather_counts = filtered_df['Weather'].value_counts().reset_index()
    weather_counts.columns = ['Weather', 'Accidents']
    
    # Correlation numeric explicitly:
    # Let's show correlation matrix for numeric columns
    corr_cols = ['Hour', 'Vehicles_Involved', 'Casualties', 'Severity_Num']
    corr_matrix = filtered_df[corr_cols].corr()
    
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.write("**Numeric Correlations (Hour vs Severity etc)**")
        fig_corr = px.imshow(corr_matrix, text_auto=".2f", aspect="auto", color_continuous_scale=px.colors.diverging.Tealrose, zmin=-1, zmax=1)
        st.plotly_chart(fig_corr, width='stretch')
    with col_c2:
        st.write("**Weather Impact**")
        fig_weather = px.pie(weather_counts, names='Weather', values='Accidents', title="Accidents by Weather Condition", hole=0.3)
        st.plotly_chart(fig_weather, width='stretch')
        
if __name__ == "__main__":
    main()
