import { subtotal } from "./cart.js";

export function renderCart(cart) {
  return ["Your cart", `Subtotal: $${(subtotal(cart) / 100).toFixed(2)}`].join("\n");
}
