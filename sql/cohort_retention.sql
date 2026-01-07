-- Cohort Retention Analysis
-- Analyzes customer retention by acquisition cohort over time periods

WITH first_orders AS (
    -- Get the first order date for each customer (cohort)
    SELECT 
        customer_id,
        MIN(order_date) AS cohort_date,
        DATE_FORMAT(MIN(order_date), '%Y-%m') AS cohort_month
    FROM orders
    GROUP BY customer_id
),
cohort_periods AS (
    -- Calculate the period number for each customer's orders
    SELECT 
        o.customer_id,
        o.order_id,
        o.order_date,
        o.order_value,
        fo.cohort_date,
        fo.cohort_month,
        DATEDIFF(o.order_date, fo.cohort_date) AS days_since_first_order,
        FLOOR(DATEDIFF(o.order_date, fo.cohort_date) / 30) AS period_number
    FROM orders o
    INNER JOIN first_orders fo ON o.customer_id = fo.customer_id
),
cohort_size AS (
    -- Calculate the size of each cohort
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_size
    FROM first_orders
    GROUP BY cohort_month
),
period_counts AS (
    -- Count customers active in each period for each cohort
    SELECT 
        cohort_month,
        period_number,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM cohort_periods
    GROUP BY cohort_month, period_number
)
SELECT 
    pc.cohort_month,
    cs.cohort_size,
    pc.period_number,
    pc.active_customers,
    ROUND((pc.active_customers / NULLIF(cs.cohort_size, 0)) * 100, 2) AS retention_rate_pct,
    CASE 
        WHEN pc.period_number = 0 THEN 'Period 0 (Acquisition)'
        WHEN pc.period_number = 1 THEN 'Period 1 (0-30 days)'
        WHEN pc.period_number = 2 THEN 'Period 2 (31-60 days)'
        WHEN pc.period_number = 3 THEN 'Period 3 (61-90 days)'
        ELSE CONCAT('Period ', pc.period_number, ' (', (pc.period_number * 30), '-', ((pc.period_number + 1) * 30), ' days)')
    END AS period_description
FROM period_counts pc
LEFT JOIN cohort_size cs ON pc.cohort_month = cs.cohort_month
ORDER BY pc.cohort_month DESC, pc.period_number ASC;

