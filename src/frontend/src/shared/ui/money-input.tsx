import * as React from "react";
import { parseToCents } from "@/shared/lib/money";
import { cn } from "@/shared/lib/utils";
import { Field, describedBy, useFieldIds, type FieldBaseProps } from "./field";

export interface MoneyInputProps extends FieldBaseProps {
  id?: string;
  name?: string;
  /** Integer cents; null when empty or not a valid amount. */
  valueCents: number | null;
  onChangeCents: (cents: number | null) => void;
  disabled?: boolean;
}

/** Dollar amount in, integer cents out. Never send floats to the API. */
export function MoneyInput({
  label,
  help,
  error,
  optional,
  className,
  id,
  name,
  valueCents,
  onChangeCents,
  disabled,
}: MoneyInputProps) {
  const { fieldId, helpId } = useFieldIds(id);
  const [text, setText] = React.useState(valueCents != null ? (valueCents / 100).toFixed(2) : "");

  React.useEffect(() => {
    if (valueCents !== parseToCents(text))
      setText(valueCents != null ? (valueCents / 100).toFixed(2) : "");
    // Sync only when the parent changes the value.
  }, [valueCents]);

  return (
    <Field {...{ label, help, error, optional, className, fieldId, helpId }}>
      <div
        className={cn(
          "flex h-9 items-stretch overflow-hidden rounded-md border border-line-control bg-surface-raised",
          "focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-focus-ring",
          error && "border-danger",
          disabled && "opacity-45",
        )}
      >
        <span
          aria-hidden
          className="flex items-center border-r border-line bg-surface-sunken px-3 font-mono text-mono text-ink-muted"
        >
          $
        </span>
        <input
          id={fieldId}
          name={name}
          inputMode="decimal"
          placeholder="0.00"
          disabled={disabled}
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            onChangeCents(parseToCents(e.target.value));
          }}
          onBlur={() => {
            const cents = parseToCents(text);
            if (cents != null) setText((cents / 100).toFixed(2));
          }}
          className="min-w-0 flex-1 bg-transparent px-3 text-right font-mono text-body tabular-nums text-ink outline-none placeholder:text-ink-muted"
          {...describedBy({ label, help, error }, helpId)}
        />
        <span className="flex items-center border-l border-line bg-surface-sunken px-3 font-mono text-mono text-ink-muted">
          USD
        </span>
      </div>
    </Field>
  );
}
