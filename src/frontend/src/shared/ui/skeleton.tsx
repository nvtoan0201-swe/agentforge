import { cn } from "@/shared/lib/utils";

export interface SkeletonProps {
  className?: string;
  /** Paragraph placeholder; the last line is shorter. */
  lines?: number;
}

/** Shape it with size classes: <Skeleton className="h-4 w-1/2" />, <Skeleton className="size-10 rounded-full" />. */
export function Skeleton({ className, lines }: SkeletonProps) {
  if (lines) {
    return (
      <div aria-hidden className="flex flex-col gap-2">
        {Array.from({ length: lines }, (_, i) => (
          <span
            key={i}
            className={cn(
              "block h-3 animate-pulse rounded-sm bg-surface-sunken motion-reduce:animate-none",
              i === lines - 1 ? "w-3/5" : "w-full",
            )}
          />
        ))}
      </div>
    );
  }
  return (
    <span
      aria-hidden
      className={cn(
        "block h-4 w-full animate-pulse rounded-sm bg-surface-sunken motion-reduce:animate-none",
        className,
      )}
    />
  );
}
