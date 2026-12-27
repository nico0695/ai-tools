import { subtotal, unitCount } from "./cart.js";

export function renderCart(cart) {
  return [`Your cart (${unitCount(cart)})`, `Subtotal: $${(subtotal(cart) / 100).toFixed(2)}`].join("\n");
}
