-- Indexes for OpenSub Analytics

CREATE INDEX IF NOT EXISTS idx_payments_status_paid_at
    ON payments (status, paid_at DESC);
COMMENT ON INDEX idx_payments_status_paid_at IS
    'Supports revenue queries filtering by status and time range.';

CREATE INDEX IF NOT EXISTS idx_payments_subscription_id
    ON payments (subscription_id);
COMMENT ON INDEX idx_payments_subscription_id IS
    'Speeds up joins from subscriptions to payments.';

CREATE INDEX IF NOT EXISTS idx_payments_attempted_at
    ON payments (attempted_at DESC);
COMMENT ON INDEX idx_payments_attempted_at IS
    'Accelerates payment export filtering by attempt date.';

CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id
    ON subscriptions (user_id);
COMMENT ON INDEX idx_subscriptions_user_id IS
    'Speeds up user to subscription lookups.';

CREATE INDEX IF NOT EXISTS idx_subscriptions_status_next_billing
    ON subscriptions (status, next_billing_date);
COMMENT ON INDEX idx_subscriptions_status_next_billing IS
    'Improves past-due subscription detection by status and billing date.';

CREATE INDEX IF NOT EXISTS idx_user_events_user_time
    ON user_events (user_id, event_time DESC);
COMMENT ON INDEX idx_user_events_user_time IS
    'Supports last-activity lookups for dropout detection.';
