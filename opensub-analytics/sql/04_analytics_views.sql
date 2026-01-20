-- Analytics views for OpenSub Analytics

CREATE OR REPLACE VIEW v_paid_users AS
SELECT
    u.user_id,
    u.email,
    u.full_name,
    u.status AS user_status,
    s.subscription_id,
    s.status AS subscription_status,
    pl.plan_id,
    pl.plan_name,
    pl.plan_interval,
    p.payment_id,
    p.amount,
    p.currency,
    p.paid_at::date AS paid_date,
    p.paid_at
FROM payments p
JOIN subscriptions s ON s.subscription_id = p.subscription_id
JOIN users u ON u.user_id = s.user_id
JOIN plans pl ON pl.plan_id = s.plan_id
WHERE p.status = 'success';

COMMENT ON VIEW v_paid_users IS 'Successful payments joined to user and plan context.';

CREATE OR REPLACE VIEW v_unpaid_users AS
WITH last_payment AS (
    SELECT
        p.subscription_id,
        MAX(p.attempted_at) AS last_attempted_at
    FROM payments p
    GROUP BY p.subscription_id
),
last_payment_status AS (
    SELECT
        p.subscription_id,
        p.status AS last_payment_status,
        p.attempted_at
    FROM payments p
    JOIN last_payment lp
        ON lp.subscription_id = p.subscription_id
       AND lp.last_attempted_at = p.attempted_at
)
SELECT
    u.user_id,
    u.email,
    u.full_name,
    s.subscription_id,
    s.status AS subscription_status,
    s.next_billing_date,
    lps.last_payment_status,
    lps.attempted_at AS last_attempted_at,
    (CURRENT_DATE - s.next_billing_date) AS past_due_days
FROM subscriptions s
JOIN users u ON u.user_id = s.user_id
LEFT JOIN last_payment_status lps ON lps.subscription_id = s.subscription_id
WHERE s.status = 'past_due'
   OR (s.next_billing_date < CURRENT_DATE AND lps.last_payment_status IN ('failed', 'pending'));

COMMENT ON VIEW v_unpaid_users IS 'Users with past-due subscriptions or last payment failed/pending.';

CREATE OR REPLACE VIEW v_dropout_users AS
WITH last_activity AS (
    SELECT user_id, MAX(event_time) AS last_event_time
    FROM user_events
    GROUP BY user_id
),
last_payment AS (
    SELECT s.user_id, MAX(p.paid_at) AS last_paid_at
    FROM subscriptions s
    JOIN payments p ON p.subscription_id = s.subscription_id
    WHERE p.status = 'success'
    GROUP BY s.user_id
),
subscription_state AS (
    SELECT
        user_id,
        SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) AS active_subscriptions,
        SUM(CASE WHEN status IN ('cancelled', 'expired') THEN 1 ELSE 0 END) AS ended_subscriptions
    FROM subscriptions
    GROUP BY user_id
)
SELECT
    u.user_id,
    u.email,
    u.full_name,
    u.status AS user_status,
    la.last_event_time,
    lp.last_paid_at,
    COALESCE(ss.active_subscriptions, 0) AS active_subscriptions,
    COALESCE(ss.ended_subscriptions, 0) AS ended_subscriptions,
    CASE
        WHEN COALESCE(ss.active_subscriptions, 0) = 0 AND COALESCE(ss.ended_subscriptions, 0) > 0
            THEN 'subscription_ended'
        WHEN la.last_event_time IS NULL THEN 'no_activity'
        WHEN la.last_event_time < NOW() - INTERVAL '30 days' THEN 'inactive'
        ELSE 'unknown'
    END AS dropout_reason
FROM users u
LEFT JOIN last_activity la ON la.user_id = u.user_id
LEFT JOIN last_payment lp ON lp.user_id = u.user_id
LEFT JOIN subscription_state ss ON ss.user_id = u.user_id
WHERE COALESCE(ss.active_subscriptions, 0) = 0
  AND (
    la.last_event_time IS NULL
    OR la.last_event_time < NOW() - INTERVAL '30 days'
    OR COALESCE(ss.ended_subscriptions, 0) > 0
  );

COMMENT ON VIEW v_dropout_users IS 'Users with no recent activity or ended subscriptions (30-day default).';

CREATE OR REPLACE VIEW v_monthly_revenue AS
SELECT
    date_trunc('month', paid_at)::date AS revenue_month,
    COALESCE(SUM(amount), 0) AS total_revenue,
    COUNT(*) AS payments_count
FROM payments
WHERE status = 'success'
GROUP BY date_trunc('month', paid_at)
ORDER BY revenue_month;

COMMENT ON VIEW v_monthly_revenue IS 'Revenue aggregated by payment month.';

CREATE OR REPLACE VIEW v_retention_cohorts AS
WITH cohort AS (
    SELECT
        s.user_id,
        date_trunc('month', MIN(s.start_date))::date AS cohort_month
    FROM subscriptions s
    GROUP BY s.user_id
),
activity AS (
    SELECT
        c.user_id,
        c.cohort_month,
        date_trunc('month', p.paid_at)::date AS activity_month
    FROM cohort c
    JOIN subscriptions s ON s.user_id = c.user_id
    JOIN payments p ON p.subscription_id = s.subscription_id
    WHERE p.status = 'success'
),
cohort_size AS (
    SELECT cohort_month, COUNT(*) AS cohort_size
    FROM cohort
    GROUP BY cohort_month
)
SELECT
    a.cohort_month,
    (
        EXTRACT(YEAR FROM age(a.activity_month, a.cohort_month)) * 12
        + EXTRACT(MONTH FROM age(a.activity_month, a.cohort_month))
    )::int AS months_since_cohort,
    COUNT(DISTINCT a.user_id) AS active_users,
    cs.cohort_size,
    ROUND(COUNT(DISTINCT a.user_id)::numeric / cs.cohort_size, 4) AS retention_rate
FROM activity a
JOIN cohort_size cs ON cs.cohort_month = a.cohort_month
GROUP BY a.cohort_month, months_since_cohort, cs.cohort_size
ORDER BY a.cohort_month, months_since_cohort;

COMMENT ON VIEW v_retention_cohorts IS 'Cohort retention by months since first subscription.';
