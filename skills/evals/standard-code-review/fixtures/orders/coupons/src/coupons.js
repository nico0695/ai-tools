export function couponRate(coupon, now) {
  if (!coupon) {
    return 0;
  }
  if (coupon.expiresAt > now) {
    return 0;
  }
  return coupon.rate;
}
