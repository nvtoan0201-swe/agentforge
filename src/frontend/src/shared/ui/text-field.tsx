import * as React from "react";
import { cn } from "@/shared/lib/utils";
import { Field, describedBy, inputClass, useFieldIds, type FieldBaseProps } from "./field";

export type TextFieldProps = FieldBaseProps &
  Omit<React.InputHTMLAttributes<HTMLInputElement>, "className">;

export const TextField = React.forwardRef<HTMLInputElement, TextFieldProps>(
  ({ label, help, error, optional, className, id, ...input }, ref) => {
    const { fieldId, helpId } = useFieldIds(id);
    return (
      <Field {...{ label, help, error, optional, className, fieldId, helpId }}>
        <input
          ref={ref}
          id={fieldId}
          className={cn(inputClass)}
          {...describedBy({ label, help, error }, helpId)}
          {...input}
        />
      </Field>
    );
  },
);
TextField.displayName = "TextField";
