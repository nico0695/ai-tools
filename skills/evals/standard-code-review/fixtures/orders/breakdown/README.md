# orders-service

Creates and prices wholesale orders. Amounts are integers in cents. Orders live in memory while the
process runs, there is no database behind it.

## Pricing

- 50 units or more get 5% off, 100 or more get 10% off.

## Reports

- `topCustomers(orders, limit)` returns the `limit` customers who spent the most, highest first.
- `statusBreakdown(orders)` returns how many orders are in each status and their percentage. Percentages
  are rounded, so they may not add up to 100. Without orders it returns an empty list.
