export function formatCents(cents) {
  const sign = cents < 0 ? "-" : "";
  const abs = Math.abs(cents);
  const units = Math.floor(abs / 100).toLocaleString("es-AR");
  const rest = String(abs % 100).padStart(2, "0");
  return `${sign}$${units},${rest}`;
}
