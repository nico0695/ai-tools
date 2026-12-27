import assert from "node:assert/strict";
import { test } from "node:test";
import { repeatCustomers, spendByCustomer } from "../src/reports.js";

test("adds up what each customer spent and skips cancelled orders", () => {
  const spend = spendByCustomer([
    { customerId: "c1", status: "open", total: 500 },
    { customerId: "c1", status: "shipped", total: 700 },
    { customerId: "c2", status: "cancelled", total: 900 },
  ]);
  assert.deepEqual([...spend], [["c1", 1200]]);
});

test("finds customers with more than one active order", () => {
  const orders = [
    { customerId: "c1", status: "open", total: 500 },
    { customerId: "c1", status: "shipped", total: 700 },
    { customerId: "c2", status: "open", total: 300 },
    { customerId: "c2", status: "cancelled", total: 900 },
  ];
  assert.deepEqual(repeatCustomers(orders), ["c1"]);
});
