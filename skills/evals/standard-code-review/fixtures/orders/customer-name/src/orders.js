import { priceOrder } from "./pricing.js";

export function createOrder(store, { customer, items }) {
  if (items.length === 0) {
    throw new Error("An order needs at least one item");
  }
  const order = {
    id: store.nextId(),
    customer: { id: customer.id, name: customer.name },
    items,
    status: "open",
    ...priceOrder(items),
  };
  store.save(order);
  return order;
}

function changeStatus(store, id, status) {
  const order = store.get(id);
  if (!order) {
    throw new Error(`Order ${id} not found`);
  }
  if (order.status !== "open") {
    throw new Error(`Order ${id} is already ${order.status}`);
  }
  const updated = { ...order, status };
  store.save(updated);
  return updated;
}

export function shipOrder(store, id) {
  return changeStatus(store, id, "shipped");
}

export function cancelOrder(store, id) {
  return changeStatus(store, id, "cancelled");
}
