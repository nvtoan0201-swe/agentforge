import { ChevronLeft, ChevronRight } from "lucide-react";
import { cn } from "@/shared/lib/utils";

export interface PaginationProps {
  /** 1-based; keep it in the URL query (?page=3). */
  page: number;
  pageSize: number;
  total: number;
  onChange: (page: number) => void;
}

const btn =
  "inline-grid h-8 min-w-8 place-items-center rounded-md border border-transparent px-2 text-label tabular-nums text-ink hover:enabled:bg-surface-sunken disabled:cursor-not-allowed disabled:opacity-45";

export function Pagination({ page, pageSize, total, onChange }: PaginationProps) {
  const pages = Math.max(1, Math.ceil(total / pageSize));
  if (pages <= 1) return null;
  const items: (number | "gap")[] = [];
  for (let i = 1; i <= pages; i++) {
    if (i === 1 || i === pages || Math.abs(i - page) <= 1) items.push(i);
    else if (items[items.length - 1] !== "gap") items.push("gap");
  }
  const from = (page - 1) * pageSize + 1;
  const to = Math.min(total, page * pageSize);
  return (
    <nav aria-label="Pagination" className="flex flex-wrap items-center justify-between gap-3">
      <span className="text-body-sm text-ink-muted">
        Showing {from}–{to} of {total}
      </span>
      <div className="flex items-center gap-1">
        <button
          type="button"
          className={btn}
          disabled={page === 1}
          aria-label="Previous page"
          onClick={() => onChange(page - 1)}
        >
          <ChevronLeft className="size-4" aria-hidden />
        </button>
        {items.map((n, i) =>
          n === "gap" ? (
            <span key={`gap-${i}`} className="min-w-6 text-center text-ink-muted">
              …
            </span>
          ) : (
            <button
              key={n}
              type="button"
              aria-current={n === page ? "page" : undefined}
              onClick={() => onChange(n)}
              className={cn(btn, n === page && "border-line-control bg-surface-raised")}
            >
              {n}
            </button>
          ),
        )}
        <button
          type="button"
          className={btn}
          disabled={page === pages}
          aria-label="Next page"
          onClick={() => onChange(page + 1)}
        >
          <ChevronRight className="size-4" aria-hidden />
        </button>
      </div>
    </nav>
  );
}
