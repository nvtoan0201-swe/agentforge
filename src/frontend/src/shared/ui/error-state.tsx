import { CircleAlert } from "lucide-react";
import { cn } from "@/shared/lib/utils";
import { Button } from "./button";

export interface ErrorStateProps {
  /** Names what failed: "We could not load your proposals". */
  title?: string;
  /** The neutral message from api-conventions.md for the error code. */
  description?: string;
  onRetry?: () => void;
  retryLabel?: string;
  /** ApiError.traceId, so users can quote it. */
  traceId?: string;
  className?: string;
}

export function ErrorState({
  title = "Something went wrong",
  description = "We could not load this page. Check your connection and try again.",
  onRetry,
  retryLabel = "Try again",
  traceId,
  className,
}: ErrorStateProps) {
  return (
    <div
      role="alert"
      className={cn(
        "flex flex-col items-center gap-2 rounded-lg border border-line bg-surface-raised px-6 py-12 text-center",
        className,
      )}
    >
      <div className="grid size-10 place-items-center rounded-full bg-status-danger-bg text-status-danger-fg">
        <CircleAlert className="size-5" aria-hidden />
      </div>
      <h3 className="text-heading text-ink">{title}</h3>
      <p className="mb-2 max-w-[360px] text-body-sm text-ink-muted">{description}</p>
      {onRetry && (
        <Button variant="secondary" size="sm" onClick={onRetry}>
          {retryLabel}
        </Button>
      )}
      {traceId && (
        <span className="mt-2 text-xs text-ink-muted">
          Reference <code className="font-mono">{traceId}</code>
        </span>
      )}
    </div>
  );
}
