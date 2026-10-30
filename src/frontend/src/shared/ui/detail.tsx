import { useId, type ReactNode } from "react";

import { cn } from "@/shared/lib/utils";

export interface Fact {
  label: string;
  value: ReactNode;
}

/** Key facts of one record as a definition list: budget, deadline, builder, version. */
export function FactList({ facts, className }: { facts: Fact[]; className?: string }) {
  return (
    <dl
      className={cn(
        "grid grid-cols-2 gap-x-6 gap-y-4 rounded-lg border border-line bg-surface-raised p-4 sm:grid-cols-4 sm:p-6",
        className,
      )}
    >
      {facts.map((f) => (
        <div key={f.label} className="flex min-w-0 flex-col gap-1">
          <dt className="text-body-sm text-ink-muted">{f.label}</dt>
          <dd className="text-body font-medium text-ink [overflow-wrap:anywhere]">{f.value}</dd>
        </div>
      ))}
    </dl>
  );
}

export interface DetailSectionProps {
  title: string;
  /** Top-right slot: an edit link or a small button. */
  action?: ReactNode;
  children: ReactNode;
  className?: string;
}

/** One titled block of a detail page, such as "Project brief" or "Escrow". */
export function DetailSection({ title, action, children, className }: DetailSectionProps) {
  const headingId = useId();
  return (
    <section
      aria-labelledby={headingId}
      className={cn(
        "flex flex-col gap-3 rounded-lg border border-line bg-surface-raised p-4 shadow-raised sm:p-6",
        className,
      )}
    >
      <div className="flex items-center justify-between gap-3">
        <h2 id={headingId} className="text-title text-ink">
          {title}
        </h2>
        {action}
      </div>
      {children}
    </section>
  );
}

export interface DetailProps {
  /** Shown first, across the main column. */
  facts?: Fact[];
  /** DetailSections, in reading order. */
  children: ReactNode;
  /** Side column on wide screens (from 1024px), below the main column on smaller ones: escrow, next step, people. */
  aside?: ReactNode;
  className?: string;
}

/** Body of a detail page under its PageHeader: facts, sections and an optional side column. */
export function Detail({ facts, children, aside, className }: DetailProps) {
  return (
    <div
      className={cn(
        "grid items-start gap-6",
        aside && "lg:grid-cols-[minmax(0,1fr)_320px]",
        className,
      )}
    >
      <div className="flex min-w-0 flex-col gap-6">
        {facts && facts.length > 0 && <FactList facts={facts} />}
        {children}
      </div>
      {aside && <aside className="flex min-w-0 flex-col gap-4 lg:sticky lg:top-6">{aside}</aside>}
    </div>
  );
}
