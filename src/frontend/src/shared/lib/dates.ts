const dateFormat = new Intl.DateTimeFormat("en-US", { dateStyle: "medium" });
const dateTimeFormat = new Intl.DateTimeFormat("en-US", {
  dateStyle: "medium",
  timeStyle: "short",
});

/** formatDate("2026-11-30") -> "Nov 30, 2026". Date-only values are not shifted by time zone. */
export function formatDate(value: string): string {
  const dateOnly = /^\d{4}-\d{2}-\d{2}$/.exec(value);
  if (dateOnly) {
    const [year, month, day] = value.split("-").map(Number) as [number, number, number];
    return dateFormat.format(new Date(year, month - 1, day));
  }
  return dateFormat.format(new Date(value));
}

/** formatDateTime("2026-10-23T08:00:00Z") -> "Oct 23, 2026, 3:00 PM" in the user's time zone. */
export function formatDateTime(value: string): string {
  return dateTimeFormat.format(new Date(value));
}

const shortFormat = new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric" });

/** formatShortDate("2026-11-14") -> "Nov 14". For lists, where the year is obvious. */
export function formatShortDate(value: string): string {
  const dateOnly = /^\d{4}-\d{2}-\d{2}$/.exec(value);
  if (dateOnly) {
    const [year, month, day] = value.split("-").map(Number) as [number, number, number];
    return shortFormat.format(new Date(year, month - 1, day));
  }
  return shortFormat.format(new Date(value));
}
