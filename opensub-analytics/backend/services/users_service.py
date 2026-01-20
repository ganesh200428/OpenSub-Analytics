from backend import db, queries


def fetch_paid_users(from_date, to_date):
    """Return paid users in the given date range."""
    query, params = queries.get_paid_users(from_date, to_date)
    return db.fetch_all(query, params)


def fetch_unpaid_users():
    """Return users with unpaid or past-due subscriptions."""
    query, params = queries.get_unpaid_users()
    return db.fetch_all(query, params)


def fetch_dropout_users(inactivity_days):
    """Return users with no recent activity or ended subscriptions."""
    query, params = queries.get_dropout_users(inactivity_days)
    return db.fetch_all(query, params)
