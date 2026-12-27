export function createStore() {
  const orders = new Map();
  let lastId = 0;

  return {
    nextId: () => ++lastId,
    save: (order) => orders.set(order.id, order),
    get: (id) => orders.get(id),
    all: () => [...orders.values()],
  };
}
