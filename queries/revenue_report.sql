WITH order_summary AS (
    SELECT
        o.order_id,
        o.customer_id,
        o.order_date,
        SUM(oi.quantity) AS item_count,
        SUM(oi.line_total) AS merchandise_total
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY o.order_id, o.customer_id, o.order_date
),
payment_summary AS (
    SELECT
        order_id,
        SUM(amount) AS total_paid
    FROM payments
    WHERE payment_status IN ('paid', 'partial')
    GROUP BY order_id
)
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(os.item_count) AS total_items,
    ROUND(SUM(os.merchandise_total), 2) AS gross_sales,
    ROUND(SUM(ps.total_paid), 2) AS net_paid,
    MIN(o.order_date) AS first_order_date,
    MAX(o.order_date) AS last_order_date
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_summary os ON os.order_id = o.order_id
LEFT JOIN payment_summary ps ON ps.order_id = o.order_id
GROUP BY c.customer_id, customer_name
HAVING net_paid > 0
ORDER BY gross_sales DESC
LIMIT 25;

