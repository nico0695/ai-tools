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
    .slice(0, limit - 1);
}

export function averageTicket(orders) {
  const active = orders.filter((order) => order.status !== "cancelled");
  if (active.length === 0) {
    return 0;
  }
  const spent = active.reduce((sum, order) => sum + order.total, 0);
  return Math.round(spent / active.length);
}
