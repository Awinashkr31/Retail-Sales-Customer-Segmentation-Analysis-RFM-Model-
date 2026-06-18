-- Compute Recency, Frequency, Monetary values per customer

DROP TABLE IF EXISTS rfm_metrics;

CREATE TABLE rfm_metrics AS
WITH max_date_cte AS (
    -- Get the maximum date in the dataset to calculate recency against
    SELECT MAX(invoicedate) as max_invoice_date 
    FROM cleaned_transactions
)
SELECT 
    c.customer_id,
    -- Recency: Days since last purchase
    CAST(julianday((SELECT max_invoice_date FROM max_date_cte)) - julianday(MAX(c.invoicedate)) AS INTEGER) AS recency,
    -- Frequency: Number of unique invoices
    COUNT(DISTINCT c.invoice) AS frequency,
    -- Monetary: Total revenue generated
    SUM(c.total_revenue) AS monetary
FROM cleaned_transactions c
GROUP BY c.customer_id;
