import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { Mascot, type MascotMood } from "./mascot";

export interface EmptyStateProps {
  /** A lucide icon at 20px. When left out, the fox is shown instead. */
  icon?: ReactNode;
  /** Fox pose when there is no icon. "sleeping" for nothing yet, "pointing" when an action follows. */
  mascot?: MascotMood;
  /** States the fact: "No proposals yet". */
  title: string;
  /** What happens next. */
  description?: string;
  action?: ReactNode;
  className?: string;
}

export function EmptyState({
  icon,
  mascot,
  title,
  description,
  action,
  className,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex animate-rise flex-col items-center gap-2 rounded-xl border border-dashed border-line-strong bg-surface-raised/60 px-6 py-12 text-center",
        className,
      )}
    >
      {icon ? (
        <div
          aria-hidden
          className="grid size-10 place-items-center rounded-lg border border-line bg-surface-raised text-ink-2 shadow-control [&_svg]:size-5"
        >
          {icon}
        </div>
      ) : (
        <Mascot mood={mascot ?? (action ? "pointing" : "sleeping")} size={72} className="mb-1" />
      )}
      <h3 className="text-heading text-ink">{title}</h3>
      {description && (
        <p className="mb-2 max-w-[360px] text-body-sm text-ink-muted">{description}</p>
      )}
      {action}
    </div>
  );
}
