import { formatMoney } from "./format.js";

export function lowStock(items, threshold) {
  return items
    .filter((item) => item.quantity <= threshold)
    .sort((a, b) => a.quantity - b.quantity || a.sku.localeCompare(b.sku));
}

export function stockValue(items) {
  return items.reduce((total, item) => total + item.quantity * item.unitCost, 0);
}

export function summary(items, threshold) {
  const low = lowStock(items, threshold).map((item) => item.sku);
  return [`Stock value: ${formatMoney(stockValue(items))}`, `Low stock: ${low.join(", ") || "none"}`].join("\n");
}
