import * as React from "react";
import { cn } from "@/shared/lib/utils";
import { Field, describedBy, inputClass, useFieldIds, type FieldBaseProps } from "./field";

/** Calendar date as YYYY-MM-DD (value, min, max). Show it back with formatDate() from shared/lib/dates. */
export type DateInputProps = FieldBaseProps &
  Omit<React.InputHTMLAttributes<HTMLInputElement>, "className" | "type">;

export const DateInput = React.forwardRef<HTMLInputElement, DateInputProps>(
  ({ label, help, error, optional, className, id, ...input }, ref) => {
    const { fieldId, helpId } = useFieldIds(id);
    return (
      <Field {...{ label, help, error, optional, className, fieldId, helpId }}>
        <input
          ref={ref}
          id={fieldId}
          type="date"
          className={cn(inputClass)}
          {...describedBy({ label, help, error }, helpId)}
          {...input}
        />
      </Field>
    );
  },
);
DateInput.displayName = "DateInput";
