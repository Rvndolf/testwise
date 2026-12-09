export function calculateDiscount(subtotalCents) {
  if (subtotalCents >= 10000) {
    return Math.round(subtotalCents * 0.10);
  }
  return 0;
}

export function calculateTotal(subtotalCents) {
  return subtotalCents - calculateDiscount(subtotalCents);
}
