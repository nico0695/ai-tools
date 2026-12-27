import { formatCents } from "./format.js";

export function renderSummary(order) {
  const lines = [`Order ${order.id} (${order.status})`, `Subtotal: ${formatCents(order.gross)}`];
  if (order.discount > 0) {
    lines.push(`Volume discount: -${formatCents(order.discount)}`);
  }
  if (order.couponDiscount > 0) {
    lines.push(`Coupon: -${formatCents(order.couponDiscount)}`);
  }
  lines.push(`Shipping: ${order.shipping === 0 ? "free" : formatCents(order.shipping)}`);
  lines.push(`Total: ${formatCents(order.total)}`);
  return lines.join("\n");
}
