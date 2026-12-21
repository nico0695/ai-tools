import { total } from "../cart/cart.js";

export function chargeAmount(cart) {
  return total(cart);
}
