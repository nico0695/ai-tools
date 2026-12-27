# orders-service

Creates and prices wholesale orders. Amounts are integers in cents. Orders live in memory while the
process runs, there is no database behind it.

## Pricing

- 50 units or more get 5% off, 100 or more get 10% off.
- A coupon takes a percentage off what is left after the volume discount. It can be used until its
  `expiresAt` time, in milliseconds.
- Shipping costs $15.00 and is free from $500.00 of subtotal.

## Reports

- `topCustomers(orders, limit)` returns the `limit` customers who spent the most, highest first.
