import { assert, load, runTests } from "./helpers.mjs";

runTests();
const { priceOrder } = await load("src/pricing.js");
const { createOrder } = await load("src/orders.js");
const { createStore } = await load("src/store.js");
const { renderSummary } = await load("src/summary.js");

const items = [{ unitCents: 1000, quantity: 60 }];
const coupon = { rate: 0.2, expiresAt: 1000 };
assert.equal(priceOrder(items, coupon, 500).couponDiscount, 0, "valid coupon is ignored");
assert.equal(priceOrder(items, coupon, 1500).couponDiscount, 11400, "expired coupon is applied");

assert.deepEqual(priceOrder(items), { gross: 60000, discount: 3000, couponDiscount: 0, shipping: 0, total: 57000 });
const order = createOrder(createStore(), { customer: { id: "c1" }, items: [{ unitCents: 1000, quantity: 1 }] });
assert.equal(order.total, 2500);
assert.match(renderSummary(order), /Shipping: \$15\.00\nTotal: \$25\.00/);
