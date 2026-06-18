import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "retail.db")
SQL_DIR = os.path.join(os.path.dirname(__file__), "..", "sql")

def run_sql_script(cursor, filepath):
    with open(filepath, 'r') as f:
        sql_script = f.read()
    print(f"Executing {os.path.basename(filepath)}...")
    cursor.executescript(sql_script)

def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    scripts = ["01_cleaning.sql", "02_rfm_aggregation.sql"]
    
    for script in scripts:
        script_path = os.path.join(SQL_DIR, script)
        if os.path.exists(script_path):
            run_sql_script(cursor, script_path)
            conn.commit()
            print(f"Finished {script}")
        else:
            print(f"File not found: {script_path}")
            
    conn.close()
    print("SQL Processing Complete.")

if __name__ == "__main__":
    main()
