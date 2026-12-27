# orders-service

Creates and prices wholesale orders. Amounts are integers in cents. Orders live in memory while the
process runs, there is no database behind it.

## Pricing

- 50 units or more get 5% off, 100 or more get 10% off.

## Reports

- `topCustomers(orders, limit, minSpend)` returns the `limit` customers who spent the most, highest first,
  leaving out those below `minSpend`.
