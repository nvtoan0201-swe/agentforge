import { cn } from "@/shared/lib/utils";
import { formatCents, formatSignedCents } from "@/shared/lib/money";

export interface MoneyTextProps {
  /** Integer cents, as the API returns them. */
  cents: number;
  /** Show + / − and colour credits teal-ink (wallet history, escrow breakdowns). */
  signed?: boolean;
  size?: "md" | "lg";
  className?: string;
}

export function MoneyText({ cents, signed = false, size = "md", className }: MoneyTextProps) {
  return (
    <span
      className={cn(
        "font-mono font-medium tabular-nums text-ink",
        signed && cents > 0 && "text-teal-ink",
        size === "lg" && "text-money-lg",
        className,
      )}
    >
      {signed ? formatSignedCents(cents) : formatCents(cents)}
    </span>
  );
}
