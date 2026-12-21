import { formatCents } from "../money/format.js";
import { total } from "./cart.js";

export function renderCart(cart) {
  const lines = cart.items.map((item) => `${item.name} x${item.quantity}`);
  lines.push(`Total: ${formatCents(total(cart))}`);
  return lines.join("\n");
}
