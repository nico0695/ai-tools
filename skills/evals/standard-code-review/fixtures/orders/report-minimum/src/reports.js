export function spendByCustomer(orders) {
  const spend = new Map();
  for (const order of orders) {
    if (order.status === "cancelled") continue;
    spend.set(order.customerId, (spend.get(order.customerId) ?? 0) + order.total);
  }
  return spend;
}

export function topCustomers(orders, limit, minSpend = 0) {
  return [...spendByCustomer(orders)]
    .filter(([, total]) => total >= minSpend)
    .sort((a, b) => b[1] - a[1])
    .slice(0, limit);
}
