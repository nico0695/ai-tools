const HOLIDAYS = new Set(["2026-12-25", "2027-01-01"]);

export function isHoliday(isoDate) {
  return HOLIDAYS.has(isoDate);
}
