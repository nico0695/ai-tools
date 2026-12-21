export function subtotal(items) {
  return items.reduce((sum, item) => sum + item.priceCents * item.quantity, 0);
}

export function total(cart) {
  return subtotal(cart.items);
}
