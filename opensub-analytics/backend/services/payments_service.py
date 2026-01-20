from backend import db, queries


def fetch_payments_for_export(from_date, to_date, status):
    """Return payment records for export."""
    query, params = queries.get_payments_for_export(from_date, to_date, status)
    return db.fetch_all(query, params)
