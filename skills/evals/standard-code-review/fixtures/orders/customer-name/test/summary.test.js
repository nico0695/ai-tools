import assert from "node:assert/strict";
import { test } from "node:test";
import { createOrder } from "../src/orders.js";
import { createStore } from "../src/store.js";
import { renderSummary } from "../src/summary.js";

test("the summary names the customer", () => {
  const order = createOrder(createStore(), {
    customer: { id: "c1", name: "Almacén Sur" },
    items: [{ unitCents: 250, quantity: 4 }],
  });
  assert.match(renderSummary(order), /^Customer: Almacén Sur$/m);
});
