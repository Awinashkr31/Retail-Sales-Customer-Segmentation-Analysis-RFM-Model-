import pandas as pd
import sqlite3
import os
import urllib.request

# Configuration
DATA_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00502/online_retail_II.xlsx"
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
RAW_DATA_PATH = os.path.join(DATA_DIR, "online_retail_II.xlsx")
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "retail.db")

def download_data():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        
    if not os.path.exists(RAW_DATA_PATH):
        print(f"Downloading data from {DATA_URL}...")
        urllib.request.urlretrieve(DATA_URL, RAW_DATA_PATH)
        print("Download complete.")
    else:
        print("Data file already exists.")

def load_to_sqlite():
    print("Reading Excel file (this may take a minute due to file size)...")
    # The dataset has two sheets: 'Year 2009-2010' and 'Year 2010-2011'
    # We will read both and concatenate
    df_09_10 = pd.read_excel(RAW_DATA_PATH, sheet_name="Year 2009-2010")
    df_10_11 = pd.read_excel(RAW_DATA_PATH, sheet_name="Year 2010-2011")
    
    df = pd.concat([df_09_10, df_10_11], ignore_index=True)
    
    # Rename columns to standard SQL friendly names
    df.columns = [col.lower().replace(" ", "_") for col in df.columns]
    df.rename(columns={'customer_id': 'customer_id'}, inplace=True) # ensuring lowercase
    
    print(f"Total rows loaded: {len(df)}")
    
    print("Loading data into SQLite database...")
    conn = sqlite3.connect(DB_PATH)
    
    # Save raw data to a table called 'raw_transactions'
    df.to_sql("raw_transactions", conn, if_exists="replace", index=False)
    
    # Create indexes for faster querying later
    cursor = conn.cursor()
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_customer ON raw_transactions(customer_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_invoicedate ON raw_transactions(invoicedate)")
    conn.commit()
    conn.close()
    print("Data successfully loaded into SQLite.")

if __name__ == "__main__":
    download_data()
    load_to_sqlite()
