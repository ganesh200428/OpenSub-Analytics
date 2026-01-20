from backend import db, queries


def fetch_revenue(from_date, to_date):
    """Return revenue summary for the given date range."""
    query, params = queries.get_revenue(from_date, to_date)
    return db.fetch_one(query, params)


def fetch_monthly_revenue():
    """Return revenue aggregated by month."""
    query, params = queries.get_monthly_revenue()
    return db.fetch_all(query, params)
