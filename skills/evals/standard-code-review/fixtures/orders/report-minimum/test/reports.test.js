import assert from "node:assert/strict";
import { test } from "node:test";
import { spendByCustomer, topCustomers } from "../src/reports.js";

test("adds up what each customer spent and skips cancelled orders", () => {
  const spend = spendByCustomer([
    { customerId: "c1", status: "open", total: 500 },
    { customerId: "c1", status: "shipped", total: 700 },
    { customerId: "c2", status: "cancelled", total: 900 },
  ]);
  assert.deepEqual([...spend], [["c1", 1200]]);
});

test("leaves out customers below the minimum spend", () => {
  const orders = [
    { customerId: "c1", status: "open", total: 500 },
    { customerId: "c2", status: "open", total: 100 },
  ];
  assert.deepEqual(topCustomers(orders, 5, 200), [["c1", 500]]);
});
