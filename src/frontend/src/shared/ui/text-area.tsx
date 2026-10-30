import * as React from "react";
import { Counter, Field, describedBy, inputClass, useFieldIds, type FieldBaseProps } from "./field";
import { cn } from "@/shared/lib/utils";

export type TextAreaProps = FieldBaseProps &
  Omit<React.TextareaHTMLAttributes<HTMLTextAreaElement>, "className" | "maxLength"> & {
    /** Shows a live `n / max` counter; the form schema enforces the limit. */
    maxLength?: number;
  };

export const TextArea = React.forwardRef<HTMLTextAreaElement, TextAreaProps>(
  (
    { label, help, error, optional, className, id, maxLength, rows = 4, onChange, ...textarea },
    ref,
  ) => {
    const { fieldId, helpId } = useFieldIds(id);
    const initial = String(textarea.value ?? textarea.defaultValue ?? "").length;
    const [count, setCount] = React.useState(initial);
    return (
      <Field
        {...{ label, help, error, optional, className, fieldId, helpId }}
        aside={
          maxLength ? (
            <Counter
              value={textarea.value != null ? String(textarea.value).length : count}
              max={maxLength}
            />
          ) : undefined
        }
      >
        <textarea
          ref={ref}
          id={fieldId}
          rows={rows}
          className={cn(inputClass, "h-auto min-h-24 resize-y py-2")}
          onChange={(e) => {
            setCount(e.target.value.length);
            onChange?.(e);
          }}
          {...describedBy({ label, help, error }, helpId)}
          {...textarea}
        />
      </Field>
    );
  },
);
TextArea.displayName = "TextArea";
