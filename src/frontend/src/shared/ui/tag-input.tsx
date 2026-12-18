import { X } from "lucide-react";
import * as React from "react";
import { cn } from "@/shared/lib/utils";
import { Counter, Field, describedBy, useFieldIds, type FieldBaseProps } from "./field";

export interface TagInputProps extends FieldBaseProps {
  id?: string;
  value: string[];
  onChange: (tags: string[]) => void;
  max?: number;
  placeholder?: string;
}

export function TagInput({
  label,
  help,
  error,
  optional,
  className,
  id,
  value,
  onChange,
  max,
  placeholder,
}: TagInputProps) {
  const { fieldId, helpId } = useFieldIds(id);
  const [draft, setDraft] = React.useState("");
  const full = max != null && value.length >= max;

  function commit() {
    const tag = draft.trim();
    if (!tag || full || value.includes(tag)) return;
    onChange([...value, tag]);
    setDraft("");
  }

  return (
    <Field
      {...{ label, help, error, optional, className, fieldId, helpId }}
      aside={max != null ? <Counter value={value.length} max={max} /> : undefined}
    >
      <div
        className={cn(
          "flex min-h-9 w-full flex-wrap items-center gap-1.5 rounded-md border border-line-control bg-surface-raised px-2 py-[5px]",
          "focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-focus-ring",
          error && "border-danger",
        )}
      >
        {value.map((tag) => (
          <span
            key={tag}
            className="inline-flex min-h-6 max-w-full items-center gap-0.5 rounded-sm border border-line bg-surface-sunken py-px pl-2 pr-0.5 text-body-sm font-medium text-ink"
          >
            <span className="min-w-0 [overflow-wrap:anywhere]">{tag}</span>
            <button
              type="button"
              aria-label={`Remove ${tag}`}
              onClick={() => onChange(value.filter((t) => t !== tag))}
              className="grid size-5 shrink-0 place-items-center rounded-sm text-ink-muted hover:bg-line hover:text-ink"
            >
              <X className="size-3" aria-hidden />
            </button>
          </span>
        ))}
        <input
          id={fieldId}
          value={draft}
          disabled={full}
          placeholder={full ? "" : (placeholder ?? "Type and press Enter")}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === ",") {
              e.preventDefault();
              commit();
            } else if (e.key === "Backspace" && !draft && value.length) {
              onChange(value.slice(0, -1));
            }
          }}
          onBlur={commit}
          className="min-w-[120px] flex-1 bg-transparent px-1 text-body text-ink outline-none placeholder:text-ink-muted"
          {...describedBy({ label, help, error }, helpId)}
        />
      </div>
    </Field>
  );
}
