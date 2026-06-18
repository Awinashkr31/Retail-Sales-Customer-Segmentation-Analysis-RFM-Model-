# Retail Sales & Customer Segmentation Analysis (RFM Model)

This project implements an end-to-end data analytics pipeline to identify valuable customers, churn risks, and actionable marketing segments using RFM (Recency, Frequency, Monetary) modeling and K-Means clustering.

## Architecture

1. **Data Ingestion**: Downloads the UCI Online Retail II dataset and loads it into a local SQLite database.
2. **SQL Processing**: Cleans the data and computes RFM metrics using SQL aggregations.
3. **Python ML**: Scores the RFM metrics, performs K-Means clustering to create customer segments, and conducts cohort retention analysis.
4. **Dashboarding**: A Streamlit interactive dashboard visualizes the customer segments, revenue metrics, and cohort retention.

## Setup & Installation

1. Create a virtual environment and install requirements:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Run the Data Pipeline sequentially:
   ```bash
   python scripts/01_load_data.py
   python scripts/run_sql.py
   python scripts/02_rfm_clustering.py
   python scripts/03_cohort_analysis.py
   ```

3. Launch the Dashboard:
   ```bash
   streamlit run dashboard/app.py
   ```

## Key Technologies
- **Python**: Pandas, Scikit-learn
- **SQL**: SQLite (Window functions, CTEs)
- **Visualization**: Streamlit, Plotly, Seaborn
