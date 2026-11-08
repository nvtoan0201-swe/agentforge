import {
  Ban,
  CircleCheck,
  CircleDashed,
  CircleDot,
  Clock,
  Loader,
  type LucideIcon,
} from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { STATUS_TONE, statusLabel, type Status, type StatusTone } from "@/shared/lib/status";

const toneClass: Record<StatusTone, string> = {
  neutral: "bg-status-neutral-bg text-status-neutral-fg border-status-neutral-line",
  info: "bg-status-info-bg text-status-info-fg border-status-info-line",
  progress: "bg-status-progress-bg text-status-progress-fg border-status-progress-line",
  warning: "bg-status-warning-bg text-status-warning-fg border-status-warning-line",
  success: "bg-status-success-bg text-status-success-fg border-status-success-line",
  danger: "bg-status-danger-bg text-status-danger-fg border-status-danger-line",
};

/** The icon repeats the tone for people who cannot tell the colours apart. */
const toneIcon: Record<StatusTone, LucideIcon> = {
  neutral: CircleDashed,
  info: CircleDot,
  progress: Loader,
  warning: Clock,
  success: CircleCheck,
  danger: Ban,
};

export interface StatusBadgeProps {
  /** API status value; label and tone are derived from it. */
  status: Status;
  /** Adds context, e.g. "Revision 1 of 2". */
  children?: ReactNode;
  className?: string;
}

export function StatusBadge({ status, children, className }: StatusBadgeProps) {
  const tone = STATUS_TONE[status];
  const Icon = toneIcon[tone];
  return (
    <span
      className={cn(
        "inline-flex h-6 w-fit items-center gap-[5px] whitespace-nowrap rounded-[7px] border pl-[7px] pr-[9px]",
        "align-middle text-xs font-semibold tracking-[-0.005em] shadow-control",
        toneClass[tone],
        className,
      )}
    >
      <Icon aria-hidden className="size-3 shrink-0" strokeWidth={2.4} />
      {children ?? statusLabel(status)}
    </span>
  );
}
