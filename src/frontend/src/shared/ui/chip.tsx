import type { ButtonHTMLAttributes, ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

export interface ChipProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, "children"> {
  /** Selected filter. Sets aria-pressed. */
  selected?: boolean;
  /** Optional count after the label. */
  count?: number;
  children: ReactNode;
}

/** Toggle filter, e.g. "Customer support (12)". Use in a row above a list. */
export function Chip({ selected = false, count, className, children, ...props }: ChipProps) {
  return (
    <button
      type="button"
      aria-pressed={selected}
      className={cn(
        "inline-flex h-[34px] items-center gap-1.5 rounded-md border px-3 text-[13px] font-medium",
        "transition-colors duration-150 ease-out [&_svg]:size-3.5 [&_svg]:shrink-0",
        selected
          ? "border-ink bg-ink text-surface"
          : "border-line bg-surface-raised text-ink-2 hover:border-line-strong hover:text-ink",
        className,
      )}
      {...props}
    >
      {children}
      {count !== undefined && (
        <span className={cn("tabular text-xs", selected ? "opacity-70" : "text-ink-muted")}>
          {count}
        </span>
      )}
    </button>
  );
}

export interface FactChipProps {
  /** A lucide icon at 14px, or an avatar. */
  icon?: ReactNode;
  children: ReactNode;
  className?: string;
}

/** One short fact in a row, e.g. [calendar] Due 14 Nov. Replaces "Budget … · Due …" sentences. */
export function FactChip({ icon, children, className }: FactChipProps) {
  return (
    <span
      className={cn(
        "tabular inline-flex h-[30px] items-center gap-[7px] whitespace-nowrap rounded-[9px] border border-line bg-surface-raised pl-[9px] pr-[11px]",
        "text-[13px] font-medium text-ink shadow-control [&_svg]:size-3.5 [&_svg]:shrink-0 [&_svg]:text-ink-muted",
        className,
      )}
    >
      {icon}
      {children}
    </span>
  );
}

/** Wraps FactChips with consistent spacing. */
export function FactRow({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={cn("flex flex-wrap gap-2", className)}>{children}</div>;
}
