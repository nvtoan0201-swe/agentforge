import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

export interface CardProps {
  title?: ReactNode;
  /** One line of facts in body-sm, e.g. "Budget $1,500.00 · Due 14 Nov 2026". */
  meta?: ReactNode;
  /** Top-right slot, usually a StatusBadge. */
  action?: ReactNode;
  /** Buttons, right-aligned under a hairline. */
  footer?: ReactNode;
  children?: ReactNode;
  className?: string;
  as?: "section" | "article" | "div";
}

export function Card({
  title,
  meta,
  action,
  footer,
  children,
  className,
  as: Tag = "section",
}: CardProps) {
  return (
    <Tag
      className={cn(
        "flex animate-rise flex-col gap-3 rounded-lg border border-line bg-surface-raised p-4 shadow-raised sm:p-6",
        className,
      )}
    >
      {(title || action) && (
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            {title && <h3 className="text-title text-ink">{title}</h3>}
            {meta && <div className="mt-0.5 text-body-sm text-ink-muted">{meta}</div>}
          </div>
          {action}
        </div>
      )}
      {children}
      {footer && (
        <div className="flex flex-wrap justify-end gap-2 border-t border-line pt-3">{footer}</div>
      )}
    </Tag>
  );
}
