import { CircleAlert } from "lucide-react";
import * as React from "react";

export interface FormErrorProps {
  title?: string;
  /** `field` is the input id the message links to. Plain strings for errors that belong to no field. */
  errors: ({ field?: string; message: string } | string)[];
}

/** Summary above a form after a failed submit. Receives focus when it appears. */
export function FormError({ title, errors }: FormErrorProps) {
  const ref = React.useRef<HTMLDivElement>(null);
  React.useEffect(() => {
    if (errors.length) ref.current?.focus();
  }, [errors]);
  if (!errors.length) return null;
  const heading =
    title ??
    `Fix ${errors.length === 1 ? "this problem" : `these ${errors.length} problems`} to continue`;
  return (
    <div
      ref={ref}
      role="alert"
      tabIndex={-1}
      className="flex gap-3 rounded-lg border border-danger bg-status-danger-bg px-4 py-3 text-status-danger-fg"
    >
      <CircleAlert className="mt-px size-5 shrink-0" aria-hidden />
      <div>
        <p className="text-sm font-semibold">{heading}</p>
        <ul className="mt-1 list-disc pl-[18px] text-body-sm">
          {errors.map((e, i) =>
            typeof e === "string" ? (
              <li key={i}>{e}</li>
            ) : (
              <li key={i}>
                {e.field ? (
                  <a href={`#${e.field}`} className="underline underline-offset-2">
                    {e.message}
                  </a>
                ) : (
                  e.message
                )}
              </li>
            ),
          )}
        </ul>
      </div>
    </div>
  );
}
