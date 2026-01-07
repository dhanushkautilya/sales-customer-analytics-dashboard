-- Sales KPI Analysis Query
-- Calculates daily sales metrics including revenue, orders, AOV, and customer metrics

WITH daily_metrics AS (
    SELECT 
        DATE(order_date) AS order_day,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS unique_customers,
        SUM(order_value) AS total_revenue,
        AVG(order_value) AS average_order_value,
        MIN(order_value) AS min_order_value,
        MAX(order_value) AS max_order_value,
        SUM(CASE WHEN order_value > 0 THEN 1 ELSE 0 END) AS orders_with_revenue
    FROM orders
    WHERE order_date >= DATE_SUB(CURRENT_DATE, INTERVAL 90 DAY)
    GROUP BY DATE(order_date)
),
customer_metrics AS (
    SELECT 
        DATE(order_date) AS order_day,
        COUNT(DISTINCT customer_id) AS new_customers,
        COUNT(DISTINCT CASE 
            WHEN customer_first_order_date = order_date 
            THEN customer_id 
        END) AS first_time_customers
    FROM orders
    WHERE order_date >= DATE_SUB(CURRENT_DATE, INTERVAL 90 DAY)
    GROUP BY DATE(order_date)
)
SELECT 
    dm.order_day,
    dm.total_orders,
    dm.unique_customers,
    dm.total_revenue,
    dm.average_order_value,
    dm.min_order_value,
    dm.max_order_value,
    cm.new_customers,
    cm.first_time_customers,
    ROUND(dm.total_revenue / NULLIF(dm.unique_customers, 0), 2) AS revenue_per_customer,
    ROUND(dm.total_orders / NULLIF(dm.unique_customers, 0), 2) AS orders_per_customer
FROM daily_metrics dm
LEFT JOIN customer_metrics cm ON dm.order_day = cm.order_day
ORDER BY dm.order_day DESC;

