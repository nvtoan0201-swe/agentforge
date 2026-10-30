import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { STATUS_TONE, statusLabel, type Status, type StatusTone } from "@/shared/lib/status";

const toneClass: Record<StatusTone, string> = {
  neutral: "bg-status-neutral-bg text-status-neutral-fg",
  info: "bg-status-info-bg text-status-info-fg",
  progress: "bg-status-progress-bg text-status-progress-fg",
  warning: "bg-status-warning-bg text-status-warning-fg",
  success: "bg-status-success-bg text-status-success-fg",
  danger: "bg-status-danger-bg text-status-danger-fg",
};

export interface StatusBadgeProps {
  /** API status value; label and tone are derived from it. */
  status: Status;
  /** Adds context, e.g. "Revision 1 of 2". */
  children?: ReactNode;
  className?: string;
}

export function StatusBadge({ status, children, className }: StatusBadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex h-[22px] w-fit items-center gap-1.5 whitespace-nowrap rounded-sm px-2 text-xs font-semibold",
        "before:size-1.5 before:rounded-full before:bg-current before:content-['']",
        toneClass[STATUS_TONE[status]],
        className,
      )}
    >
      {children ?? statusLabel(status)}
    </span>
  );
}
