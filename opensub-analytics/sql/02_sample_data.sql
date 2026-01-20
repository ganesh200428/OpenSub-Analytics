-- Sample data for OpenSub Analytics

BEGIN;

SELECT setseed(0.42);

INSERT INTO plans (plan_name, plan_interval, price, currency, status)
VALUES
    ('Starter Monthly', 'monthly', 19.00, 'USD', 'active'),
    ('Pro Monthly', 'monthly', 39.00, 'USD', 'active'),
    ('Pro Annual', 'yearly', 399.00, 'USD', 'active'),
    ('Enterprise Annual', 'yearly', 999.00, 'USD', 'active'),
    ('Student Monthly', 'monthly', 9.00, 'USD', 'active');

INSERT INTO users (email, full_name, country_code, status, signup_date, created_at, updated_at)
SELECT
    'user' || g || '@example.com' AS email,
    'User ' || g AS full_name,
    (ARRAY['US', 'GB', 'IN', 'CA', 'AU', 'DE', 'BR', 'ZA'])[1 + (g % 8)] AS country_code,
    CASE
        WHEN g % 10 = 0 THEN 'blocked'
        WHEN g % 7 = 0 THEN 'churned'
        WHEN g % 5 = 0 THEN 'inactive'
        ELSE 'active'
    END AS status,
    (DATE '2023-01-01' + (g * INTERVAL '7 days'))::date AS signup_date,
    TIMESTAMPTZ '2023-01-01' + (g * INTERVAL '7 days') AS created_at,
    TIMESTAMPTZ '2023-01-01' + (g * INTERVAL '7 days') AS updated_at
FROM generate_series(1, 25) AS g;

INSERT INTO subscriptions (
    user_id,
    plan_id,
    status,
    start_date,
    current_period_start,
    current_period_end,
    next_billing_date,
    auto_renew,
    cancelled_at,
    created_at,
    updated_at
)
SELECT
    (g % 25) + 1 AS user_id,
    (g % 5) + 1 AS plan_id,
    CASE
        WHEN g % 12 = 0 THEN 'cancelled'
        WHEN g % 10 = 0 THEN 'expired'
        WHEN g % 8 = 0 THEN 'past_due'
        WHEN g % 6 = 0 THEN 'trialing'
        ELSE 'active'
    END AS status,
    (DATE '2023-01-01' + (g * INTERVAL '10 days'))::date AS start_date,
    (DATE '2024-01-01' + (g * INTERVAL '10 days'))::date AS current_period_start,
    (DATE '2024-02-01' + (g * INTERVAL '10 days'))::date AS current_period_end,
    (DATE '2024-02-01' + (g * INTERVAL '10 days'))::date AS next_billing_date,
    CASE WHEN g % 4 = 0 THEN FALSE ELSE TRUE END AS auto_renew,
    CASE WHEN g % 12 = 0 THEN TIMESTAMPTZ '2024-03-15' + (g * INTERVAL '1 day') ELSE NULL END AS cancelled_at,
    TIMESTAMPTZ '2023-01-01' + (g * INTERVAL '10 days') AS created_at,
    TIMESTAMPTZ '2023-01-01' + (g * INTERVAL '10 days') AS updated_at
FROM generate_series(1, 60) AS g;

INSERT INTO payments (
    subscription_id,
    amount,
    currency,
    status,
    attempted_at,
    paid_at,
    failure_reason,
    created_at,
    updated_at
)
SELECT
    s.subscription_id,
    pl.price,
    pl.currency,
    CASE
        WHEN g % 15 = 0 THEN 'failed'
        WHEN g % 13 = 0 THEN 'pending'
        WHEN g % 17 = 0 THEN 'refunded'
        ELSE 'success'
    END AS status,
    TIMESTAMPTZ '2024-01-01' + (g * INTERVAL '1 day') AS attempted_at,
    CASE
        WHEN g % 15 = 0 THEN NULL
        WHEN g % 13 = 0 THEN NULL
        ELSE TIMESTAMPTZ '2024-01-01' + (g * INTERVAL '1 day') + INTERVAL '2 hours'
    END AS paid_at,
    CASE
        WHEN g % 15 = 0 THEN 'insufficient_funds'
        WHEN g % 13 = 0 THEN 'payment_pending'
        ELSE NULL
    END AS failure_reason,
    TIMESTAMPTZ '2024-01-01' + (g * INTERVAL '1 day') AS created_at,
    TIMESTAMPTZ '2024-01-01' + (g * INTERVAL '1 day') AS updated_at
FROM generate_series(1, 220) AS g
JOIN subscriptions s ON s.subscription_id = ((g - 1) % 60) + 1
JOIN plans pl ON pl.plan_id = s.plan_id;

INSERT INTO user_events (user_id, event_type, event_time, metadata, created_at)
SELECT
    ((g - 1) % 25) + 1 AS user_id,
    (ARRAY[
        'login',
        'app_open',
        'watch',
        'logout',
        'purchase',
        'payment_failed',
        'support_ticket',
        'profile_update'
    ])[1 + (g % 8)] AS event_type,
    TIMESTAMPTZ '2024-01-01' + (g * INTERVAL '12 hours') AS event_time,
    jsonb_build_object(
        'source',
        (ARRAY['web', 'mobile', 'tv'])[1 + (g % 3)],
        'session_id',
        g
    ) AS metadata,
    TIMESTAMPTZ '2024-01-01' + (g * INTERVAL '12 hours') AS created_at
FROM generate_series(1, 240) AS g;

COMMIT;
