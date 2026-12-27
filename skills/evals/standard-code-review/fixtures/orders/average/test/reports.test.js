import assert from "node:assert/strict";
import { test } from "node:test";
import { averageTicket, spendByCustomer } from "../src/reports.js";

test("adds up what each customer spent and skips cancelled orders", () => {
  const spend = spendByCustomer([
    { customerId: "c1", status: "open", total: 500 },
    { customerId: "c1", status: "shipped", total: 700 },
    { customerId: "c2", status: "cancelled", total: 900 },
  ]);
  assert.deepEqual([...spend], [["c1", 1200]]);
});

test("averages the orders that were not cancelled", () => {
  const orders = [
    { customerId: "c1", status: "open", total: 500 },
    { customerId: "c2", status: "shipped", total: 701 },
    { customerId: "c2", status: "cancelled", total: 9000 },
  ];
  assert.equal(averageTicket(orders), 601);
  assert.equal(averageTicket([]), 0);
});
