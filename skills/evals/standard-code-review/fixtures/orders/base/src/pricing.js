const TIERS = [
  { min: 100, rate: 0.1 },
  { min: 50, rate: 0.05 },
];

export function subtotal(items) {
  return items.reduce((sum, item) => sum + item.unitCents * item.quantity, 0);
}

export function tierRate(units) {
  const tier = TIERS.find((entry) => units >= entry.min);
  return tier ? tier.rate : 0;
}

export function priceOrder(items) {
  const units = items.reduce((sum, item) => sum + item.quantity, 0);
  const gross = subtotal(items);
  const discount = Math.round(gross * tierRate(units));
  return { gross, discount, total: gross - discount };
}
