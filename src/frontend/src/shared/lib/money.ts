const usd = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  minimumFractionDigits: 2,
});

/** formatCents(150000) -> "$1,500.00". Amounts are integer cents everywhere (ADR on money). */
export function formatCents(cents: number): string {
  return usd.format(Math.abs(cents) / 100);
}

/** formatSignedCents(135000) -> "+$1,350.00", formatSignedCents(-1240) -> "−$12.40" */
export function formatSignedCents(cents: number): string {
  if (cents === 0) return formatCents(0);
  return (cents > 0 ? "+" : "−") + formatCents(cents);
}

/** Parses what a user typed in a MoneyInput ("1,500.5") into integer cents, or null if invalid. */
export function parseToCents(input: string): number | null {
  const clean = input.replace(/[$,\s]/g, "");
  if (!/^\d+(\.\d{0,2})?$/.test(clean)) return null;
  return Math.round(Number(clean) * 100);
}
