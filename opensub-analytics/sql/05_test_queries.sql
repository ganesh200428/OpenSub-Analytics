-- Test queries for OpenSub Analytics

-- Top 10 paid users in the last 90 days
SELECT
    user_id,
    email,
    full_name,
    plan_name,
    amount,
    paid_at
FROM v_paid_users
WHERE paid_at >= NOW() - INTERVAL '90 days'
ORDER BY paid_at DESC
LIMIT 10;

-- Count unpaid users
SELECT COUNT(*) AS unpaid_users
FROM v_unpaid_users;

-- Dropout users detected in the last 30 days
SELECT
    user_id,
    email,
    full_name,
    dropout_reason,
    last_event_time
FROM v_dropout_users
WHERE last_event_time >= NOW() - INTERVAL '30 days'
   OR last_event_time IS NULL
ORDER BY last_event_time NULLS FIRST
LIMIT 20;

-- Revenue by month
SELECT revenue_month, total_revenue, payments_count
FROM v_monthly_revenue
ORDER BY revenue_month;

-- Cohort retention percentages
SELECT cohort_month, months_since_cohort, retention_rate
FROM v_retention_cohorts
ORDER BY cohort_month, months_since_cohort;
