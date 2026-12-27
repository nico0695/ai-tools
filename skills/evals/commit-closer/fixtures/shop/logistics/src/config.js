export function loadConfig(env = process.env) {
  if (!env.LOGISTICS_API_URL) {
    throw new Error("LOGISTICS_API_URL is required");
  }
  return { logisticsUrl: env.LOGISTICS_API_URL };
}
