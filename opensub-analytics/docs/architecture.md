# Architecture

OpenSub Analytics is a lightweight, real-time subscription analytics platform built on PostgreSQL + Flask.
It combines transactional subscription data with analytics views for revenue, retention, and churn monitoring.

## High-level flow

[Client/API] -> [Flask API] -> [PostgreSQL]
                       |             |
                       |             +-- Tables (users, plans, subscriptions, payments, events)
                       |             +-- Analytics views (paid, unpaid, dropout, revenue, cohorts)
                       |
                       +-- Excel exporter (pandas + xlsxwriter)
                       +-- Scheduler (APScheduler) for daily metrics

## Components

- PostgreSQL: single source of truth for subscriptions, payments, and events
- Analytics views: pre-join core data for fast BI queries
- Flask API: exposes paid/unpaid/dropout user lists and revenue metrics
- Scheduler: generates daily revenue snapshots and unpaid user logs
- Metabase: connects directly to PostgreSQL for dashboards
