function find(items, sku) {
  const item = items.find((candidate) => candidate.sku === sku);
  if (!item) throw new Error(`unknown sku: ${sku}`);
  return item;
}

function assertQuantity(quantity) {
  if (!Number.isInteger(quantity) || quantity <= 0) {
    throw new RangeError("quantity must be a positive integer");
  }
}

function withQuantity(items, sku, quantity) {
  return items.map((item) => (item.sku === sku ? { ...item, quantity } : item));
}

export function receive(items, sku, quantity) {
  assertQuantity(quantity);
  return withQuantity(items, sku, find(items, sku).quantity + quantity);
}

export function ship(items, sku, quantity) {
  assertQuantity(quantity);
  const item = find(items, sku);
  if (item.quantity < quantity) throw new RangeError(`not enough stock for ${sku}`);
  return withQuantity(items, sku, item.quantity - quantity);
}
