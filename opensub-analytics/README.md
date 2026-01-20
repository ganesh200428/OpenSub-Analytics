# OpenSub Analytics

OpenSub Analytics is a production-style, real-time subscription analytics platform built entirely with open-source tools. It covers data modeling, ETL-style SQL views, a Flask API, scheduled metrics jobs, Excel exports, and Metabase dashboards.

## Tech stack

- PostgreSQL (data store + analytics views)
- Python 3 + Flask (API)
- psycopg2 (DB connectivity)
- APScheduler (scheduled jobs)
- pandas + XlsxWriter (Excel exports)
- Metabase (BI layer)

## Features

- Paid, unpaid, and dropout user tracking
- Revenue metrics and monthly revenue trends
- Retention cohort analytics
- Excel exports for payment data
- Scheduler for daily revenue reports
- Metabase-ready views for dashboards

## Architecture

```
+------------------+       +------------------+       +------------------+
|  API / Clients   |  -->  |    Flask API     |  -->  |   PostgreSQL     |
+------------------+       +------------------+       +------------------+
           |                         |                         |
           |                         |                         +--> Core tables
           |                         |                         +--> Analytics views
           |                         |
           |                         +--> Excel exports
           |
           +--> Metabase (direct DB connection)

Scheduler (APScheduler) runs daily jobs for reports and metrics.
```

## Setup

### 1) PostgreSQL

- Install PostgreSQL locally
- Create a database, for example:

```bash
createdb opensub_analytics
```

### 2) Load schema + sample data

Run the SQL scripts in order:

```bash
psql -d opensub_analytics -f sql/01_schema.sql
psql -d opensub_analytics -f sql/02_sample_data.sql
psql -d opensub_analytics -f sql/03_indexes.sql
psql -d opensub_analytics -f sql/04_analytics_views.sql
psql -d opensub_analytics -f sql/05_test_queries.sql
```

### 3) Python virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 4) Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 5) Environment variables

Set these in your shell or create a `.env` file:

```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=opensub_analytics
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
APP_HOST=0.0.0.0
APP_PORT=5000
APP_DEBUG=false
```

### 6) Run the Flask API

```bash
python -m backend.app
```

### 7) Test the API

```bash
curl "http://localhost:5000/health"
curl "http://localhost:5000/users/paid?from=2024-01-01&to=2024-12-31"
curl "http://localhost:5000/users/unpaid"
curl "http://localhost:5000/users/dropouts?inactive_days=30"
curl "http://localhost:5000/metrics/revenue?from=2024-01-01&to=2024-12-31"
curl "http://localhost:5000/metrics/monthly-revenue"
curl -o payments.xlsx "http://localhost:5000/export/payments?from=2024-01-01&to=2024-12-31&status=success"
```

### 8) Start the scheduler

```bash
python -m backend.scheduler.refresh_metrics
```

The scheduler writes logs to `backend/logs/scheduler.log` and generates daily revenue reports in `backend/exports`.

### 9) Connect Metabase

- Start Metabase (Docker recommended)
- Add a new database connection
- Use the PostgreSQL credentials above
- Use analytics views: `v_paid_users`, `v_unpaid_users`, `v_dropout_users`, `v_monthly_revenue`, `v_retention_cohorts`

## Example API responses

### GET /users/paid

```
[
  {
    "user_id": 1,
    "email": "user1@example.com",
    "full_name": "User 1",
    "plan_name": "Starter Monthly",
    "amount": "19.00",
    "paid_at": "2024-01-10T10:00:00Z"
  }
]
```

### GET /metrics/revenue

```
{
  "total_revenue": "12990.00",
  "payments_count": 120
}
```

## Folder structure

```
opensub-analytics/
  backend/
    app.py
    config.py
    db.py
    queries.py
    requirements.txt
    services/
      analytics_service.py
      payments_service.py
      users_service.py
    exporters/
      excel_exporter.py
    scheduler/
      refresh_metrics.py
    exports/
    logs/
  sql/
    01_schema.sql
    02_sample_data.sql
    03_indexes.sql
    04_analytics_views.sql
    05_test_queries.sql
  docs/
    architecture.md
    api_reference.md
  README.md
```

## Metabase dashboards (ideas)

- Revenue Overview Dashboard
  - KPI: total revenue (last 30 days) from `v_monthly_revenue`
  - KPI: active subscribers from `subscriptions`
  - Line chart: revenue over time from `v_monthly_revenue`
  - Table: top paying users from `v_paid_users`

- Payment & Risk Dashboard
  - Bar chart: successful vs failed payments by month from `payments`
  - Table: unpaid users from `v_unpaid_users`
  - Filter by plan and date range

- Retention & Dropout Dashboard
  - Line chart: dropout count over time from `v_dropout_users`
  - Cohort chart: retention rates from `v_retention_cohorts`
  - Table: no-activity users from `v_dropout_users`

## Extend the project

- Add churn prediction models using scikit-learn
- Add SCD tables for historical plan changes
- Integrate a streaming ingestion tool for real-time event capture
- Add alerting for spikes in unpaid users
