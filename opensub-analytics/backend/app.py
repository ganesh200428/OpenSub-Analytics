import logging
import os
from datetime import date, datetime
from decimal import Decimal

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

from backend.config import APP_DEBUG, APP_HOST, APP_PORT, EXPORT_DIR, LOG_LEVEL
from backend.exporters.excel_exporter import export_to_excel
from backend.services.analytics_service import fetch_monthly_revenue, fetch_revenue
from backend.services.payments_service import fetch_payments_for_export
from backend.services.users_service import (
    fetch_dropout_users,
    fetch_paid_users,
    fetch_unpaid_users,
)

logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

VALID_PAYMENT_STATUSES = {"success", "failed", "pending", "refunded"}


def to_json_value(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    return value


def serialize(data):
    if isinstance(data, list):
        return [serialize(item) for item in data]
    if isinstance(data, dict):
        return {key: serialize(value) for key, value in data.items()}
    return to_json_value(data)


def parse_date(value, param_name):
    if not value:
        raise ValueError(f"Missing required parameter: {param_name}")
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"Invalid date format for {param_name}. Use YYYY-MM-DD.")


def parse_int(value, param_name, default=None, minimum=None, maximum=None):
    if value is None:
        if default is not None:
            return default
        raise ValueError(f"Missing required parameter: {param_name}")
    try:
        parsed = int(value)
    except ValueError:
        raise ValueError(f"Invalid integer for {param_name}.")
    if minimum is not None and parsed < minimum:
        raise ValueError(f"{param_name} must be >= {minimum}.")
    if maximum is not None and parsed > maximum:
        raise ValueError(f"{param_name} must be <= {maximum}.")
    return parsed


def validate_date_range(from_date, to_date):
    if from_date > to_date:
        raise ValueError("from date must be before or equal to to date.")


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"}), 200


@app.route("/", methods=["GET"])
def home():
    """Show available endpoints."""
    return jsonify(
        {
            "service": "OpenSub Analytics API",
            "endpoints": [
                "/health",
                "/users/paid?from=YYYY-MM-DD&to=YYYY-MM-DD",
                "/users/unpaid",
                "/users/dropouts?inactive_days=30",
                "/metrics/revenue?from=YYYY-MM-DD&to=YYYY-MM-DD",
                "/metrics/monthly-revenue",
                "/export/payments?from=YYYY-MM-DD&to=YYYY-MM-DD&status=success",
            ],
        }
    ), 200


@app.route("/users/paid", methods=["GET"])
def paid_users():
    """Return paid users in a date range."""
    try:
        from_date = parse_date(request.args.get("from"), "from")
        to_date = parse_date(request.args.get("to"), "to")
        validate_date_range(from_date, to_date)
        data = fetch_paid_users(from_date, to_date)
        return jsonify(serialize(data)), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        logger.exception("Failed to fetch paid users")
        return jsonify({"error": "Internal server error"}), 500


@app.route("/users/unpaid", methods=["GET"])
def unpaid_users():
    """Return users with unpaid or past-due subscriptions."""
    try:
        data = fetch_unpaid_users()
        return jsonify(serialize(data)), 200
    except Exception:
        logger.exception("Failed to fetch unpaid users")
        return jsonify({"error": "Internal server error"}), 500


@app.route("/users/dropouts", methods=["GET"])
def dropout_users():
    """Return dropout users based on inactivity days."""
    try:
        inactivity_days = parse_int(
            request.args.get("inactive_days"),
            "inactive_days",
            default=30,
            minimum=1,
            maximum=365,
        )
        data = fetch_dropout_users(inactivity_days)
        return jsonify(serialize(data)), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        logger.exception("Failed to fetch dropout users")
        return jsonify({"error": "Internal server error"}), 500


@app.route("/metrics/revenue", methods=["GET"])
def revenue_metrics():
    """Return total revenue and payment count for a date range."""
    try:
        from_date = parse_date(request.args.get("from"), "from")
        to_date = parse_date(request.args.get("to"), "to")
        validate_date_range(from_date, to_date)
        data = fetch_revenue(from_date, to_date) or {"total_revenue": 0, "payments_count": 0}
        return jsonify(serialize(data)), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        logger.exception("Failed to fetch revenue metrics")
        return jsonify({"error": "Internal server error"}), 500


@app.route("/metrics/monthly-revenue", methods=["GET"])
def monthly_revenue():
    """Return monthly revenue metrics."""
    try:
        data = fetch_monthly_revenue()
        return jsonify(serialize(data)), 200
    except Exception:
        logger.exception("Failed to fetch monthly revenue")
        return jsonify({"error": "Internal server error"}), 500


@app.route("/export/payments", methods=["GET"])
def export_payments():
    """Export payments to Excel based on date range and status."""
    try:
        from_date = parse_date(request.args.get("from"), "from")
        to_date = parse_date(request.args.get("to"), "to")
        validate_date_range(from_date, to_date)
        status = request.args.get("status", "success").lower()
        if status not in VALID_PAYMENT_STATUSES:
            raise ValueError("Invalid status. Use success, failed, pending, or refunded.")

        data = fetch_payments_for_export(from_date, to_date, status)
        prefix = f"payments_{status}_{from_date}_{to_date}"
        file_path = export_to_excel(data, prefix, EXPORT_DIR)
        return send_file(file_path, as_attachment=True, download_name=os.path.basename(file_path))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        logger.exception("Failed to export payments")
        return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(host=APP_HOST, port=APP_PORT, debug=APP_DEBUG)
