import { useId, type FormEventHandler, type ReactNode } from "react";

import { cn } from "@/shared/lib/utils";

import { FormError, type FormErrorProps } from "./form-error";

export interface FormProps {
  /** Pass React Hook Form's handleSubmit(save). */
  onSubmit: FormEventHandler<HTMLFormElement>;
  /** Problems that stop the form being sent; shown as a FormError summary at the top. */
  errors?: FormErrorProps["errors"];
  /** Buttons, right-aligned: the submit Button (type="submit") last. */
  actions: ReactNode;
  /** Keep the actions visible at the bottom of the screen on long forms (agent editor, brief). */
  stickyActions?: boolean;
  children: ReactNode;
  className?: string;
  "aria-label"?: string;
}

/** A complete form: error summary, sections of fields and an actions bar. */
export function Form({
  onSubmit,
  errors = [],
  actions,
  stickyActions = false,
  children,
  className,
  "aria-label": ariaLabel,
}: FormProps) {
  return (
    <form
      noValidate
      onSubmit={onSubmit}
      aria-label={ariaLabel}
      className={cn("flex flex-col gap-6", className)}
    >
      <FormError errors={errors} />
      <div className="flex flex-col">{children}</div>
      <div
        className={cn(
          "flex flex-wrap justify-end gap-2 border-t border-line pt-4",
          stickyActions && "sticky bottom-0 z-10 -mx-4 bg-surface px-4 pb-4 sm:mx-0 sm:px-0",
        )}
      >
        {actions}
      </div>
    </form>
  );
}

export interface FormSectionProps {
  title: string;
  /** One sentence on what this group of fields is for. */
  description?: string;
  children: ReactNode;
}

/** A titled group of fields. The title sits beside the fields from 768px, above them on phones. */
export function FormSection({ title, description, children }: FormSectionProps) {
  const headingId = useId();
  return (
    <section
      aria-labelledby={headingId}
      className="grid gap-4 border-t border-line py-6 first:border-t-0 first:pt-0 md:grid-cols-[220px_minmax(0,1fr)] md:gap-8"
    >
      <div className="flex flex-col gap-1">
        <h2 id={headingId} className="text-heading text-ink">
          {title}
        </h2>
        {description && <p className="text-body-sm text-ink-muted">{description}</p>}
      </div>
      <div className="flex min-w-0 flex-col gap-4">{children}</div>
    </section>
  );
}

/** Two short fields side by side from 640px, such as budget and deadline. */
export function FormRow({ children }: { children: ReactNode }) {
  return <div className="grid gap-4 sm:grid-cols-2">{children}</div>;
}
