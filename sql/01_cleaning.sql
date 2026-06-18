-- Create a cleaned version of the transactions table
-- Handling nulls, negative quantities, and calculating revenue

DROP TABLE IF EXISTS cleaned_transactions;

CREATE TABLE cleaned_transactions AS
SELECT 
    invoice,
    stockcode,
    description,
    quantity,
    invoicedate,
    price,
    customer_id,
    country,
    (quantity * price) AS total_revenue
FROM raw_transactions
WHERE 
    customer_id IS NOT NULL 
    AND quantity > 0
    AND price > 0
    AND invoice NOT LIKE 'C%'; -- Exclude cancellations
