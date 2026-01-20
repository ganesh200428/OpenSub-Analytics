import logging
import os
from datetime import date, timedelta

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from backend import db
from backend.config import EXPORT_DIR, LOG_LEVEL
from backend.exporters.excel_exporter import export_to_excel

# Example cron entry (Linux):
# 0 1 * * * /usr/bin/python3 -m backend.scheduler.refresh_metrics >> /var/log/opensub_scheduler.log 2>&1

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs")
LOG_FILE = os.path.join(LOG_DIR, "scheduler.log")

os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler(LOG_FILE)],
)
logger = logging.getLogger(__name__)

DAILY_REVENUE_QUERY = """
    SELECT
        paid_at::date AS revenue_date,
        COALESCE(SUM(amount), 0) AS total_revenue,
        COUNT(*) AS payments_count
    FROM payments
    WHERE status = 'success'
      AND paid_at::date = %s
    GROUP BY paid_at::date;
"""


def generate_daily_revenue_report():
    """Generate a daily revenue report for yesterday."""
    target_date = date.today() - timedelta(days=1)
    rows = db.fetch_all(DAILY_REVENUE_QUERY, (target_date,))
    if not rows:
        rows = [
            {
                "revenue_date": target_date,
                "total_revenue": 0,
                "payments_count": 0,
            }
        ]

    prefix = f"daily_revenue_{target_date}"
    file_path = export_to_excel(rows, prefix, EXPORT_DIR)
    logger.info("Daily revenue report generated: %s", file_path)


def log_unpaid_users_snapshot():
    """Log the current unpaid user count for monitoring."""
    row = db.fetch_one("SELECT COUNT(*) AS unpaid_users FROM v_unpaid_users;")
    unpaid_count = row["unpaid_users"] if row else 0
    logger.info("Unpaid users snapshot: %s", unpaid_count)


def start_scheduler():
    """Start APScheduler with daily jobs."""
    scheduler = BlockingScheduler(timezone="UTC")
    scheduler.add_job(generate_daily_revenue_report, CronTrigger(hour=1, minute=0))
    scheduler.add_job(log_unpaid_users_snapshot, CronTrigger(hour=1, minute=5))
    logger.info("Scheduler started")
    scheduler.start()


if __name__ == "__main__":
    # Run manually:
    # python -m backend.scheduler.refresh_metrics
    start_scheduler()
