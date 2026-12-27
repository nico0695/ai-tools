import assert from "node:assert/strict";
import { test } from "node:test";
import { priceOrder } from "../src/pricing.js";

test("small orders pay the full price", () => {
  const price = priceOrder([{ unitCents: 250, quantity: 4 }]);
  assert.equal(price.gross, 1000);
  assert.equal(price.discount, 0);
});

test("volume discount starts at 50 units", () => {
  assert.equal(priceOrder([{ unitCents: 100, quantity: 50 }]).discount, 250);
  assert.equal(priceOrder([{ unitCents: 100, quantity: 100 }]).discount, 1000);
});

test("shipping is free from 500 dollars", () => {
  assert.equal(priceOrder([{ unitCents: 49999, quantity: 1 }]).shipping, 1500);
  assert.equal(priceOrder([{ unitCents: 50000, quantity: 1 }]).shipping, 0);
});

test("orders without a coupon get no coupon discount", () => {
  assert.equal(priceOrder([{ unitCents: 1000, quantity: 1 }]).couponDiscount, 0);
});
