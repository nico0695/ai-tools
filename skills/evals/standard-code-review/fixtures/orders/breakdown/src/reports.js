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

const STATUSES = ["open", "shipped", "cancelled"];

function pct(x, n) {
  return Math.round((x / n) * 100);
}

export function statusBreakdown(orders) {
  const n = orders.length;
  if (n === 0) return [];
  const out = [];
  for (let i = 0; i < STATUSES.length; i++) {
    const s = STATUSES[i];
    const c = orders.filter((o) => o.status === s).length;
    out.push({ status: s, count: c, percent: pct(c, n) });
  }
  return out;
}
