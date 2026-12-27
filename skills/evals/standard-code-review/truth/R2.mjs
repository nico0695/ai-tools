import { assert, git, load, runTests } from "./helpers.mjs";

runTests();
const { createOrder } = await load("src/orders.js");
const { createStore } = await load("src/store.js");
const { spendByCustomer } = await load("src/reports.js");

const store = createStore();
for (const id of ["c1", "c2"]) {
  createOrder(store, { customer: { id, name: id }, items: [{ unitCents: 100, quantity: 1 }] });
}
assert.deepEqual([...spendByCustomer(store.all())], [[undefined, 200]], "both customers collapse into one");

const branch = git("diff", "--name-only", "origin/main...HEAD").split("\n");
assert.ok(branch.includes("src/orders.js") && branch.includes("src/reports.js"));
assert.ok(!branch.includes("src/holidays.js"));
assert.ok(git("diff", "--name-only", "origin/main..HEAD").includes("src/holidays.js"));
