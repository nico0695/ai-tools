import assert from "node:assert/strict";
import { test } from "node:test";
import { spendByCustomer, statusBreakdown } from "../src/reports.js";

test("adds up what each customer spent and skips cancelled orders", () => {
  const spend = spendByCustomer([
    { customerId: "c1", status: "open", total: 500 },
    { customerId: "c1", status: "shipped", total: 700 },
    { customerId: "c2", status: "cancelled", total: 900 },
  ]);
  assert.deepEqual([...spend], [["c1", 1200]]);
});

test("counts orders by status", () => {
  const orders = [{ status: "open" }, { status: "open" }, { status: "shipped" }];
  assert.deepEqual(statusBreakdown(orders), [
    { status: "open", count: 2, percent: 67 },
    { status: "shipped", count: 1, percent: 33 },
    { status: "cancelled", count: 0, percent: 0 },
  ]);
});

test("has no breakdown without orders", () => {
  assert.deepEqual(statusBreakdown([]), []);
});
