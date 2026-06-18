import sqlite3
import pandas as pd
import numpy as np
import os
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import warnings

warnings.filterwarnings('ignore')

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "retail.db")
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def calculate_rfm_scores(df):
    try:
        r_labels = range(5, 0, -1)
        f_labels = range(1, 6)
        m_labels = range(1, 6)
        
        df['R_Score'] = pd.qcut(df['recency'], q=5, labels=r_labels, duplicates='drop')
        df['F_Score'] = pd.qcut(df['frequency'].rank(method='first'), q=5, labels=f_labels)
        df['M_Score'] = pd.qcut(df['monetary'], q=5, labels=m_labels, duplicates='drop')
    except Exception as e:
        print(f"Error in scoring: {e}")
        df['R_Score'] = pd.qcut(df['recency'], q=3, labels=[3,2,1], duplicates='drop')
        df['F_Score'] = pd.qcut(df['frequency'].rank(method='first'), q=3, labels=[1,2,3])
        df['M_Score'] = pd.qcut(df['monetary'], q=3, labels=[1,2,3], duplicates='drop')
        
    df['RFM_Segment'] = df['R_Score'].astype(str) + df['F_Score'].astype(str) + df['M_Score'].astype(str)
    
    # Cast scores to numeric for summation
    df['RFM_Score'] = df['R_Score'].astype(int) + df['F_Score'].astype(int) + df['M_Score'].astype(int)
    
    def rfm_level(df):
        if df['RFM_Score'] >= 13: return 'Champions'
        elif (df['RFM_Score'] >= 10) and (df['RFM_Score'] < 13): return 'Loyal Customers'
        elif (df['RFM_Score'] >= 7) and (df['RFM_Score'] < 10): return 'Potential'
        elif (df['RFM_Score'] >= 5) and (df['RFM_Score'] < 7): return 'At Risk'
        else: return 'Lost'
        
    df['Segment_Name'] = df.apply(rfm_level, axis=1)
    return df

def run_kmeans(df):
    rfm_log = df[['recency', 'frequency', 'monetary']].copy()
    
    rfm_log['recency'] = np.log1p(rfm_log['recency'])
    rfm_log['frequency'] = np.log1p(rfm_log['frequency'])
    rfm_log['monetary'] = np.log1p(np.maximum(rfm_log['monetary'], 0))
    
    scaler = StandardScaler()
    rfm_normalized = scaler.fit_transform(rfm_log)
    
    kmeans = KMeans(n_clusters=4, random_state=42)
    kmeans.fit(rfm_normalized)
    
    df['Cluster'] = kmeans.labels_
    return df

def main():
    print("Loading RFM metrics from SQLite...")
    conn = sqlite3.connect(DB_PATH)
    df_rfm = pd.read_sql("SELECT * FROM rfm_metrics", conn)
    conn.close()
    
    print(f"Loaded {len(df_rfm)} customers.")
    
    print("Calculating RFM Scores...")
    df_rfm = calculate_rfm_scores(df_rfm)
    
    print("Running K-Means Clustering...")
    df_rfm = run_kmeans(df_rfm)
    
    output_path = os.path.join(DATA_DIR, "rfm_segments.csv")
    df_rfm.to_csv(output_path, index=False)
    print(f"RFM Segmentation saved to {output_path}")

if __name__ == "__main__":
    main()
