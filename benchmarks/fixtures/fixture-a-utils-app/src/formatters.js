export function formatCurrency(cents) {
  const dollars = (cents / 100).toFixed(2);
  return `$${dollars}`;
}

export function formatIsoDate(date) {
  const d = date instanceof Date ? date : new Date(date);
  const y = d.getUTCFullYear();
  const m = String(d.getUTCMonth() + 1).padStart(2, '0');
  const day = String(d.getUTCDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

export function formatPercent(ratio) {
  return `${Math.round(ratio * 100)}%`;
}
