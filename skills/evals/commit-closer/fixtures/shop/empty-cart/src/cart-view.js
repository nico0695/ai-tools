import { subtotal } from "./cart.js";

export function renderCart(cart) {
  if (cart.items.length === 0) {
    return "Your cart is empty";
  }
  return ["Your cart", `Subtotal: $${(subtotal(cart) / 100).toFixed(2)}`].join("\n");
}
