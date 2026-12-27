import { formatCents } from "./format.js";

export function renderSummary(order) {
  const lines = [
    `Order ${order.id} (${order.status})`,
    `Customer: ${order.customer.name}`,
    `Subtotal: ${formatCents(order.gross)}`,
  ];
  if (order.discount > 0) {
    lines.push(`Volume discount: -${formatCents(order.discount)}`);
  }
  lines.push(`Total: ${formatCents(order.total)}`);
  return lines.join("\n");
}
