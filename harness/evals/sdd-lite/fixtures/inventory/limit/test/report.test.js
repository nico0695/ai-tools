import assert from "node:assert/strict";
import { test } from "node:test";

import { lowStock, stockValue, summary } from "../src/report.js";

const items = [
  { sku: "bolt-m4", quantity: 12, unitCost: 15 },
  { sku: "nut-m4", quantity: 3, unitCost: 9 },
  { sku: "washer-m4", quantity: 5, unitCost: 4 },
  { sku: "anchor-m6", quantity: 3, unitCost: 40 },
];

const skus = (list) => list.map((item) => item.sku);

test("lowStock includes items at the threshold", () => {
  assert.deepEqual(skus(lowStock(items, 5)), ["anchor-m6", "nut-m4", "washer-m4"]);
});

test("lowStock sorts by quantity, then sku", () => {
  assert.deepEqual(skus(lowStock(items, 20)), ["anchor-m6", "nut-m4", "washer-m4", "bolt-m4"]);
});

test("stockValue multiplies quantity by unit cost", () => {
  assert.equal(stockValue(items), 347);
});

test("summary lists the low stock skus", () => {
  assert.equal(summary(items, 4), "Stock value: $3.47\nLow stock: anchor-m6, nut-m4");
});

test("lowStock keeps every match without a limit", () => {
  assert.equal(lowStock(items, 20).length, 4);
});

test("lowStock returns at most limit items, lowest quantity first", () => {
  assert.deepEqual(skus(lowStock(items, 20, { limit: 2 })), ["anchor-m6", "nut-m4"]);
});
