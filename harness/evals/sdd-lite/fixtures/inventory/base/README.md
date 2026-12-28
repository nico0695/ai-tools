# inventory

Stock module for a warehouse tool. No dependencies.

| File | Exports |
|---|---|
| `src/stock.js` | `receive`, `ship` |
| `src/report.js` | `lowStock`, `stockValue`, `summary` |
| `src/format.js` | `formatMoney` |

An item is `{ sku, quantity, unitCost }`. Amounts are integer cents.

## Test

```bash
npm test
```
