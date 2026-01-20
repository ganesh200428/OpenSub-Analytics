# API Reference

Base URL (local): http://localhost:5000

## Health

GET /health

Response:
```
{"status":"ok"}
```

## Paid users

GET /users/paid?from=YYYY-MM-DD&to=YYYY-MM-DD

Response (array):
```
[{"user_id":1,"email":"user1@example.com","full_name":"User 1","plan_name":"Starter Monthly","amount":"19.00","paid_at":"2024-02-01T10:15:00Z"}]
```

## Unpaid users

GET /users/unpaid

Response (array):
```
[{"user_id":5,"email":"user5@example.com","subscription_id":12,"subscription_status":"past_due","next_billing_date":"2024-05-01","last_payment_status":"failed"}]
```

## Dropout users

GET /users/dropouts?inactive_days=30

Response (array):
```
[{"user_id":9,"email":"user9@example.com","dropout_reason":"inactive","last_event_time":"2024-01-10T08:00:00Z"}]
```

## Revenue metrics

GET /metrics/revenue?from=YYYY-MM-DD&to=YYYY-MM-DD

Response:
```
{"total_revenue":"12990.00","payments_count":120}
```

## Monthly revenue

GET /metrics/monthly-revenue

Response (array):
```
[{"revenue_month":"2024-01-01","total_revenue":"5990.00","payments_count":45}]
```

## Export payments

GET /export/payments?from=YYYY-MM-DD&to=YYYY-MM-DD&status=success

Returns an Excel file download.
