export function spendByCustomer(orders) {
  const spend = new Map();
  for (const order of orders) {
    if (order.status === "cancelled") continue;
    spend.set(order.customerId, (spend.get(order.customerId) ?? 0) + order.total);
  }
  return spend;
}

export function topCustomers(orders, limit) {
  return [...spendByCustomer(orders)]
    .sort((a, b) => b[1] - a[1])
    .slice(0, limit);
}

export function repeatCustomers(orders) {
  const counts = new Map();
  for (const order of orders) {
    if (order.status === "cancelled") continue;
    counts.set(order.customerId, (counts.get(order.customerId) ?? 0) + 1);
  }
  return [...counts].filter(([, count]) => count > 1).map(([customerId]) => customerId);
}
