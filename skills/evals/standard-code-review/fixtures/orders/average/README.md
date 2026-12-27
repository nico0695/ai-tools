# orders-service

Creates and prices wholesale orders. Amounts are integers in cents. Orders live in memory while the
process runs, there is no database behind it.

## Pricing

- 50 units or more get 5% off, 100 or more get 10% off.

## Reports

- `topCustomers(orders, limit)` returns the `limit` customers who spent the most, highest first.
- `averageTicket(orders)` returns the average total in cents, rounded, without cancelled orders. It is 0
  when there are none.
