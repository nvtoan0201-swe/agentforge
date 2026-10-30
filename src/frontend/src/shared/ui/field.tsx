import * as React from "react";
import { cn } from "@/shared/lib/utils";

/** Shared shell for every labelled form control: label, optional counter, control, help or error. */
export interface FieldBaseProps {
  label: string;
  help?: string;
  /** Replaces help, turns the control danger and sets aria-invalid. */
  error?: string;
  optional?: boolean;
  className?: string;
}

export const inputClass =
  "h-9 w-full rounded-md border border-line-control bg-surface-raised px-3 text-body text-ink placeholder:text-ink-muted " +
  "aria-[invalid=true]:border-danger disabled:cursor-not-allowed disabled:opacity-45";

export function useFieldIds(id?: string) {
  const auto = React.useId();
  const fieldId = id ?? auto;
  return { fieldId, helpId: `${fieldId}-help` };
}

export function describedBy(props: FieldBaseProps, helpId: string) {
  return {
    "aria-invalid": props.error ? (true as const) : undefined,
    "aria-describedby": props.error || props.help ? helpId : undefined,
  };
}

export function Field({
  label,
  help,
  error,
  optional,
  className,
  fieldId,
  helpId,
  aside,
  children,
}: FieldBaseProps & {
  fieldId: string;
  helpId: string;
  aside?: React.ReactNode;
  children: React.ReactNode;
}) {
  const message = error ?? help;
  return (
    <div className={cn("flex min-w-0 flex-col gap-1.5", className)}>
      <div className="flex items-baseline justify-between gap-2">
        <label htmlFor={fieldId} className="text-label text-ink">
          {label}
          {optional && <span className="font-normal text-ink-muted"> (optional)</span>}
        </label>
        {aside}
      </div>
      {children}
      {message && (
        <span id={helpId} className={cn("text-body-sm", error ? "text-danger" : "text-ink-muted")}>
          {message}
        </span>
      )}
    </div>
  );
}

export function Counter({ value, max }: { value: number; max: number }) {
  return (
    <span
      aria-live="polite"
      className={cn(
        "font-mono text-xs tabular-nums",
        value > max ? "text-danger" : "text-ink-muted",
      )}
    >
      {value} / {max}
    </span>
  );
}
