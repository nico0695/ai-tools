# API

| Function | Returns |
|---|---|
| `subtotal(items)` | Sum of the items, in cents |
| `tierRate(units)` | Volume discount rate |
| `priceOrder(items)` | `gross`, `discount` and `total` |
| `createOrder(store, { customer, items })` | The saved order |
| `shipOrder(store, id)` | The updated order |
| `cancelOrder(store, id)` | The updated order |
| `createStore()` | An empty store |
| `formatCents(cents)` | Text such as `$12.50` |
| `renderSummary(order)` | The order as plain text |
| `spendByCustomer(orders)` | Map from customer to cents |
| `topCustomers(orders, limit)` | `[customerId, cents]` pairs, highest first |
