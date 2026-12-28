import assert from "node:assert/strict";
import { test } from "node:test";

import { receive, ship } from "../src/stock.js";

const items = [
  { sku: "bolt-m4", quantity: 12, unitCost: 15 },
  { sku: "nut-m4", quantity: 3, unitCost: 9 },
];

test("receive adds to the quantity of a known sku", () => {
  assert.equal(receive(items, "nut-m4", 7)[1].quantity, 10);
  assert.equal(items[1].quantity, 3);
});

test("receive rejects an unknown sku", () => {
  assert.throws(() => receive(items, "washer-m4", 1), /unknown sku/);
});

test("ship lowers the quantity", () => {
  assert.equal(ship(items, "bolt-m4", 2)[0].quantity, 10);
});

test("ship rejects more than what is in stock", () => {
  assert.throws(() => ship(items, "nut-m4", 4), RangeError);
});
