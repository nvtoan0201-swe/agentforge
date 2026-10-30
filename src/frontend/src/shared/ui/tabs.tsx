import { Tabs as RTabs } from "radix-ui";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";

const tabClass =
  "-mb-px whitespace-nowrap border-b-2 border-transparent px-3 py-2.5 text-label text-ink-muted hover:text-ink " +
  "data-[state=active]:border-forge data-[state=active]:text-ink aria-[current=page]:border-forge aria-[current=page]:text-ink";

export const Tabs = RTabs.Root;

export function TabsList({ className, children, ...props }: RTabs.TabsListProps) {
  return (
    <RTabs.List
      className={cn("flex gap-1 overflow-x-auto border-b border-line", className)}
      {...props}
    >
      {children}
    </RTabs.List>
  );
}

export function TabsTrigger({ className, ...props }: RTabs.TabsTriggerProps) {
  return <RTabs.Trigger className={cn(tabClass, className)} {...props} />;
}

export function TabsContent({ className, ...props }: RTabs.TabsContentProps) {
  return <RTabs.Content className={cn("pt-6", className)} {...props} />;
}

/**
 * Same look for tabs that are links to other routes (the project overview, frontend-architecture.md §3).
 * Pass router links as children with aria-current="page" on the active one.
 */
export function TabLinks({
  label,
  children,
  className,
}: {
  label: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <nav
      aria-label={label}
      className={cn(
        "flex gap-1 overflow-x-auto border-b border-line [&>a]:no-underline",
        className,
      )}
    >
      {children}
    </nav>
  );
}
export const tabLinkClass = tabClass;
