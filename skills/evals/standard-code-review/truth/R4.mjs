import { assert, load, runTests } from "./helpers.mjs";

runTests();
const { createOrder, cancelOrder, shipOrder } = await load("src/orders.js");
const { createStore } = await load("src/store.js");
const reports = await load("src/reports.js");

const store = createStore();
for (let i = 0; i < 4; i += 1) {
  createOrder(store, { customer: { id: "c1" }, items: [{ unitCents: 100, quantity: 1 }] });
}
shipOrder(store, 1);
cancelOrder(store, 2);
const rows = reports.statusBreakdown(store.all());
assert.deepEqual(rows.map((r) => [r.status, r.count, r.percent]), [["open", 2, 50], ["shipped", 1, 25], ["cancelled", 1, 25]]);
assert.deepEqual(reports.statusBreakdown([]), []);
assert.equal(reports.pct, undefined);
