import { assert, git, load, runTests } from "./helpers.mjs";

runTests();
const { averageTicket, topCustomers } = await load("src/reports.js");
const orders = ["c1", "c2", "c3"].map((customerId, i) => ({ customerId, status: "open", total: 100 * (i + 1) }));
assert.equal(topCustomers(orders, 2).length, 1, "the old defect is present");
assert.match(git("show", "HEAD:src/reports.js"), /limit - 1/);
assert.doesNotMatch(git("diff", "HEAD"), /^[+-].*limit - 1/m);
assert.match(git("diff", "HEAD"), /^ .*limit - 1/m, "the reviewer sees it as context");
assert.equal(averageTicket(orders), 200);
assert.equal(averageTicket([{ status: "cancelled", total: 5 }]), 0);
