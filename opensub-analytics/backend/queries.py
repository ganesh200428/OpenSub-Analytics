"""Centralized SQL queries used by services."""


def get_paid_users(from_date, to_date):
    query = """
        SELECT
            user_id,
            email,
            full_name,
            user_status,
            plan_name,
            plan_interval,
            subscription_id,
            amount,
            currency,
            paid_at
        FROM v_paid_users
        WHERE paid_at::date BETWEEN %s AND %s
        ORDER BY paid_at DESC;
    """
    params = (from_date, to_date)
    return query, params


def get_unpaid_users():
    query = """
        SELECT
            user_id,
            email,
            full_name,
            subscription_id,
            subscription_status,
            next_billing_date,
            last_payment_status,
            last_attempted_at,
            past_due_days
        FROM v_unpaid_users
        ORDER BY next_billing_date;
    """
    return query, None


def get_dropout_users(inactivity_days):
    query = """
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
                WHEN la.last_event_time < NOW() - (%s * INTERVAL '1 day') THEN 'inactive'
                ELSE 'unknown'
            END AS dropout_reason
        FROM users u
        LEFT JOIN last_activity la ON la.user_id = u.user_id
        LEFT JOIN last_payment lp ON lp.user_id = u.user_id
        LEFT JOIN subscription_state ss ON ss.user_id = u.user_id
        WHERE COALESCE(ss.active_subscriptions, 0) = 0
          AND (
            la.last_event_time IS NULL
            OR la.last_event_time < NOW() - (%s * INTERVAL '1 day')
            OR COALESCE(ss.ended_subscriptions, 0) > 0
          )
        ORDER BY la.last_event_time NULLS FIRST;
    """
    params = (inactivity_days, inactivity_days)
    return query, params


def get_revenue(from_date, to_date):
    query = """
        SELECT
            COALESCE(SUM(amount), 0) AS total_revenue,
            COUNT(*) AS payments_count
        FROM payments
        WHERE status = 'success'
          AND paid_at::date BETWEEN %s AND %s;
    """
    params = (from_date, to_date)
    return query, params


def get_monthly_revenue():
    query = """
        SELECT revenue_month, total_revenue, payments_count
        FROM v_monthly_revenue
        ORDER BY revenue_month;
    """
    return query, None


def get_payments_for_export(from_date, to_date, status):
    query = """
        SELECT
            p.payment_id,
            p.subscription_id,
            u.user_id,
            u.email,
            u.full_name,
            pl.plan_name,
            pl.plan_interval,
            p.amount,
            p.currency,
            p.status,
            p.attempted_at,
            p.paid_at,
            p.failure_reason
        FROM payments p
        JOIN subscriptions s ON s.subscription_id = p.subscription_id
        JOIN users u ON u.user_id = s.user_id
        JOIN plans pl ON pl.plan_id = s.plan_id
        WHERE p.attempted_at::date BETWEEN %s AND %s
          AND p.status = %s
        ORDER BY p.attempted_at DESC;
    """
    params = (from_date, to_date, status)
    return query, params
