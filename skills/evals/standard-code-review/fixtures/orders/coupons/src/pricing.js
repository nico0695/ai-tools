import { couponRate } from "./coupons.js";

const TIERS = [
  { min: 100, rate: 0.1 },
  { min: 50, rate: 0.05 },
];
const SHIPPING_CENTS = 1500;
const FREE_SHIPPING_FROM = 50000;

export function subtotal(items) {
  return items.reduce((sum, item) => sum + item.unitCents * item.quantity, 0);
}

export function tierRate(units) {
  const tier = TIERS.find((entry) => units >= entry.min);
  return tier ? tier.rate : 0;
}

export function shippingFor(gross) {
  return gross >= FREE_SHIPPING_FROM ? 0 : SHIPPING_CENTS;
}

export function priceOrder(items, coupon = null, now = Date.now()) {
  const units = items.reduce((sum, item) => sum + item.quantity, 0);
  const gross = subtotal(items);
  const discount = Math.round(gross * tierRate(units));
  const couponDiscount = Math.round((gross - discount) * couponRate(coupon, now));
  const shipping = shippingFor(gross);
  return { gross, discount, couponDiscount, shipping, total: gross - discount - couponDiscount + shipping };
}
