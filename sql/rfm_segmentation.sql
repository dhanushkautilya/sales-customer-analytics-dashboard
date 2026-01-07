-- RFM Segmentation (SQL example)
WITH base AS (
  SELECT
    customer_id,
    MAX(order_date) AS last_order_date,
    COUNT(*) AS frequency,
    SUM(amount) AS monetary
  FROM sales
  GROUP BY customer_id
),
rfm AS (
  SELECT
    customer_id,
    DATE_DIFF(CURRENT_DATE(), DATE(last_order_date), DAY) AS recency,
    frequency,
    monetary
  FROM base
)
SELECT *
FROM rfm;
