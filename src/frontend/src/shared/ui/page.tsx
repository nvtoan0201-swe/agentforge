import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { StatusBadge } from "./status-badge";
import type { Status } from "@/shared/lib/status";

export interface PageProps {
  /** narrow 720px (forms) · default 1120px (lists, projects) · wide 1440px (agent editor, admin) */
  width?: "narrow" | "default" | "wide";
  children: ReactNode;
  className?: string;
}

/** The content area of a screen (`.pc` in the design boards). `width` caps forms and articles. */
export function Page({ width = "default", children, className }: PageProps) {
  return (
    <main className={cn("pc", width === "narrow" && "w-full max-w-narrow", className)}>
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
    <header className="pgh">
      <div className="flex min-w-0 flex-[1_1_320px] flex-col gap-2.5">
        {breadcrumb && breadcrumb.length > 0 && (
          <nav aria-label="Breadcrumb">
            <ol className="crumb2 flex-wrap [&_a:hover]:text-ink [&_a]:no-underline">
              {breadcrumb.map((item, i) => {
                const last = i === breadcrumb.length - 1;
                return (
                  <li key={i} className="flex gap-2" aria-current={last ? "page" : undefined}>
                    {last ? <b>{item}</b> : <span>{item}</span>}
                    {!last && <span aria-hidden>/</span>}
                  </li>
                );
              })}
            </ol>
          </nav>
        )}
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="h1">{title}</h1>
          {status && <StatusBadge status={status} />}
        </div>
        {description && (
          <p className="max-w-[640px] text-[15px] leading-[22px] text-ink-muted">{description}</p>
        )}
      </div>
      {actions && <div className="acts flex-wrap">{actions}</div>}
    </header>
  );
}
