import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

export interface EmptyStateProps {
  /** A lucide icon at 20px. */
  icon?: ReactNode;
  /** States the fact: "No proposals yet". */
  title: string;
  /** What happens next. */
  description?: string;
  action?: ReactNode;
  className?: string;
}

export function EmptyState({ icon, title, description, action, className }: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center gap-2 rounded-lg border border-dashed border-line-control bg-surface-sunken px-6 py-12 text-center",
        className,
      )}
    >
      {icon && (
        <div
          aria-hidden
          className="grid size-10 place-items-center rounded-full bg-forge-tint text-forge-ink [&_svg]:size-5"
        >
          {icon}
        </div>
      )}
      <h3 className="text-heading text-ink">{title}</h3>
      {description && (
        <p className="mb-2 max-w-[360px] text-body-sm text-ink-muted">{description}</p>
      )}
      {action}
    </div>
  );
}
