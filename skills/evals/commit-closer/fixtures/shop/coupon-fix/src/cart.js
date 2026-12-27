export function addItem(cart, item) {
  return { ...cart, items: [...cart.items, item] };
}

export function subtotal(cart) {
  return cart.items.reduce((sum, item) => sum + item.unitCents * item.quantity, 0);
}

export function couponDiscount(cart, percent) {
  return Math.round((subtotal(cart) * percent) / 100);
}
