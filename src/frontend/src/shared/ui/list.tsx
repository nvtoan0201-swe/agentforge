import type { ReactNode } from "react";

import { cn } from "@/shared/lib/utils";

import { EmptyState, type EmptyStateProps } from "./empty-state";
import { ErrorState } from "./error-state";
import { Pagination, type PaginationProps } from "./pagination";
import { Skeleton } from "./skeleton";

export interface ListError {
  title?: string;
  description?: string;
  traceId?: string;
}

export interface ListProps<T> {
  /** `undefined` while the first load is pending. */
  items: T[] | undefined;
  getKey: (item: T) => string | number;
  /** Usually a Card. */
  renderItem: (item: T) => ReactNode;
  /** Names the list for screen readers: "Published requests". */
  label: string;
  isLoading?: boolean;
  /** Set when the query failed; replaces the list with an ErrorState. */
  error?: ListError | null;
  onRetry?: () => void;
  /** Shown when the query returned nothing. With active filters, the action should clear them. */
  empty: EmptyStateProps;
  /** Search, filters and sort above the list. Keep their values in the URL query. */
  toolbar?: ReactNode;
  /** Omit when everything fits on one page. */
  pagination?: PaginationProps;
  /** stack: one card per row (requests, proposals) · grid: 1–3 columns (skills, templates) */
  layout?: "stack" | "grid";
  skeletonCount?: number;
  className?: string;
}

const layoutClass = {
  stack: "flex flex-col gap-3",
  grid: "grid gap-4 sm:grid-cols-2 xl:grid-cols-3",
} as const;

/** A page's list of records with its toolbar and all four states: loading, error, empty, data. */
export function List<T>({
  items,
  getKey,
  renderItem,
  label,
  isLoading,
  error,
  onRetry,
  empty,
  toolbar,
  pagination,
  layout = "stack",
  skeletonCount = 3,
  className,
}: ListProps<T>) {
  let body: ReactNode;
  if (error) {
    body = <ErrorState {...error} onRetry={onRetry} />;
  } else if (items === undefined) {
    body = (
      <div className={layoutClass[layout]}>
        {Array.from({ length: skeletonCount }, (_, i) => (
          <div
            key={i}
            className="flex flex-col gap-3 rounded-lg border border-line bg-surface-raised p-4 sm:p-6"
          >
            <Skeleton className="h-5 w-1/2" />
            <Skeleton lines={2} />
          </div>
        ))}
      </div>
    );
  } else if (items.length === 0) {
    body = <EmptyState {...empty} />;
  } else {
    body = (
      <ul aria-label={label} className={layoutClass[layout]}>
        {items.map((item) => (
          <li key={getKey(item)} className="min-w-0">
            {renderItem(item)}
          </li>
        ))}
      </ul>
    );
  }

  return (
    <div
      aria-busy={isLoading || items === undefined}
      className={cn("flex flex-col gap-4", className)}
    >
      {toolbar && <div className="flex flex-wrap items-end gap-3">{toolbar}</div>}
      {body}
      {pagination && !error && items && items.length > 0 && <Pagination {...pagination} />}
    </div>
  );
}
