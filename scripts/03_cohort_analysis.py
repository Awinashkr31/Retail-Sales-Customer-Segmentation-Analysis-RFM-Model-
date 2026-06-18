import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "retail.db")
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def main():
    print("Loading cleaned transactions from SQLite...")
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT customer_id, invoicedate, invoice FROM cleaned_transactions", conn)
    conn.close()
    
    df['invoicedate'] = pd.to_datetime(df['invoicedate'])
    
    # Create InvoiceMonth and CohortMonth
    df['InvoiceMonth'] = df['invoicedate'].dt.to_period('M')
    df['CohortMonth'] = df.groupby('customer_id')['InvoiceMonth'].transform('min')
    
    # Calculate Cohort Index
    def get_date_int(df, column):
        year = df[column].dt.year
        month = df[column].dt.month
        return year, month

    invoice_year, invoice_month = get_date_int(df, 'InvoiceMonth')
    cohort_year, cohort_month = get_date_int(df, 'CohortMonth')

    years_diff = invoice_year - cohort_year
    months_diff = invoice_month - cohort_month

    df['CohortIndex'] = years_diff * 12 + months_diff + 1
    
    # Count unique customers per CohortMonth and CohortIndex
    cohort_data = df.groupby(['CohortMonth', 'CohortIndex'])['customer_id'].nunique().reset_index()
    
    # Create pivot table
    cohort_counts = cohort_data.pivot(index='CohortMonth', columns='CohortIndex', values='customer_id')
    
    # Retention rate
    cohort_sizes = cohort_counts.iloc[:, 0]
    retention = cohort_counts.divide(cohort_sizes, axis=0)
    
    # Save outputs
    # Converting PeriodIndex to string for saving
    cohort_counts.index = cohort_counts.index.astype(str)
    retention.index = retention.index.astype(str)
    
    counts_path = os.path.join(DATA_DIR, "cohort_counts.csv")
    retention_path = os.path.join(DATA_DIR, "cohort_retention.csv")
    
    cohort_counts.to_csv(counts_path)
    retention.to_csv(retention_path)
    print(f"Cohort counts saved to {counts_path}")
    print(f"Cohort retention saved to {retention_path}")

if __name__ == "__main__":
    main()
