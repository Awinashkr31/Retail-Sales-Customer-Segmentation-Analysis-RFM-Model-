import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
import os

st.set_page_config(page_title="Retail Customer Segmentation", layout="wide")

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

@st.cache_data
def load_data():
    rfm_path = os.path.join(DATA_DIR, "rfm_segments.csv")
    retention_path = os.path.join(DATA_DIR, "cohort_retention.csv")
    
    if os.path.exists(rfm_path) and os.path.exists(retention_path):
        df_rfm = pd.read_csv(rfm_path)
        df_retention = pd.read_csv(retention_path, index_col=0)
        return df_rfm, df_retention
    else:
        return None, None

st.title("🛒 Retail Sales & Customer Segmentation Dashboard")

df_rfm, df_retention = load_data()

if df_rfm is None:
    st.warning("Data not found. Please run the data pipelines (scripts 01, 02, 03) first.")
else:
    st.sidebar.header("Dashboard Controls")
    
    # KPIs
    st.subheader("Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Customers", f"{len(df_rfm):,}")
    col2.metric("Total Revenue", f"${df_rfm['monetary'].sum():,.2f}")
    col3.metric("Avg Orders per Customer", f"{df_rfm['frequency'].mean():.1f}")
    col4.metric("Avg Value per Customer", f"${df_rfm['monetary'].mean():,.2f}")
    
    st.markdown("---")
    
    # Segmentation
    st.subheader("Customer Segments (RFM Model)")
    
    segment_counts = df_rfm['Segment_Name'].value_counts().reset_index()
    segment_counts.columns = ['Segment', 'Count']
    
    segment_revenue = df_rfm.groupby('Segment_Name')['monetary'].sum().reset_index()
    segment_revenue.columns = ['Segment', 'Revenue']
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        fig1 = px.pie(segment_counts, values='Count', names='Segment', title='Customer Distribution by Segment', hole=0.4)
        st.plotly_chart(fig1, use_container_width=True)
        
    with col_chart2:
        fig2 = px.bar(segment_revenue, x='Segment', y='Revenue', title='Total Revenue by Segment', text='Revenue')
        fig2.update_traces(texttemplate='$%{text:.2s}', textposition='outside')
        st.plotly_chart(fig2, use_container_width=True)
        
    # Scatter 3D
    st.subheader("RFM Clustering 3D View")
    fig3 = px.scatter_3d(df_rfm, x='recency', y='frequency', z='monetary',
                         color='Segment_Name', opacity=0.7, 
                         title='3D Scatter of RFM Features',
                         log_x=True, log_y=True, log_z=True)
    st.plotly_chart(fig3, use_container_width=True)
    
    st.markdown("---")
    
    # Cohort Retention
    st.subheader("Cohort Retention Analysis")
    st.markdown("The heatmap below shows the percentage of customers from each monthly cohort that returned to make a purchase in subsequent months.")
    
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(df_retention, annot=True, fmt='.0%', cmap='YlGnBu', vmin=0.0, vmax=0.5, ax=ax)
    plt.title('Monthly Cohort Retention Rate')
    plt.ylabel('Cohort Month')
    plt.xlabel('Cohort Index (Months)')
    st.pyplot(fig)
    
    st.markdown("---")
    st.subheader("Customer Details")
    st.dataframe(df_rfm.head(50))
