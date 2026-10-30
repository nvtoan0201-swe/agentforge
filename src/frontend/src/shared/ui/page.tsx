import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { StatusBadge } from "./status-badge";
import type { Status } from "@/shared/lib/status";

const widthClass = { narrow: "max-w-narrow", default: "max-w-page", wide: "max-w-wide" } as const;

export interface PageProps {
  /** narrow 720px (forms) · default 1120px (lists, projects) · wide 1440px (agent editor, admin) */
  width?: keyof typeof widthClass;
  children: ReactNode;
  className?: string;
}

export function Page({ width = "default", children, className }: PageProps) {
  return (
    <main
      className={cn(
        "mx-auto flex w-full flex-col gap-4 px-4 pb-8 pt-4 sm:gap-6 sm:px-6 sm:pb-12 sm:pt-8",
        widthClass[width],
        className,
      )}
    >
      {children}
    </main>
  );
}

export interface PageHeaderProps {
  title: ReactNode;
  /** One sentence telling the user what to do here. */
  description?: ReactNode;
  status?: Status;
  /** Render router links yourself; the last item is the current page. */
  breadcrumb?: ReactNode[];
  /** At most one primary or money Button plus secondaries. */
  actions?: ReactNode;
}

export function PageHeader({ title, description, status, breadcrumb, actions }: PageHeaderProps) {
  return (
    <header className="flex flex-col gap-2">
      {breadcrumb && breadcrumb.length > 0 && (
        <nav aria-label="Breadcrumb">
          <ol className="flex flex-wrap gap-2 text-body-sm text-ink-muted [&_a:hover]:text-forge-ink [&_a:hover]:underline">
            {breadcrumb.map((item, i) => {
              const last = i === breadcrumb.length - 1;
              return (
                <li key={i} className="flex gap-2" aria-current={last ? "page" : undefined}>
                  <span className={last ? "text-ink" : undefined}>{item}</span>
                  {!last && <span aria-hidden>/</span>}
                </li>
              );
            })}
          </ol>
        </nav>
      )}
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="flex min-w-0 flex-[1_1_320px] flex-col gap-1">
          <div className="flex flex-wrap items-center gap-3">
            <h1 className="font-display text-display-lg text-ink">{title}</h1>
            {status && <StatusBadge status={status} />}
          </div>
          {description && <p className="max-w-[640px] text-body text-ink-muted">{description}</p>}
        </div>
        {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
      </div>
    </header>
  );
}
