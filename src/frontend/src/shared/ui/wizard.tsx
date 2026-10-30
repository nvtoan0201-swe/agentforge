import { Check } from "lucide-react";
import { useEffect, useRef, type ReactNode } from "react";

import { cn } from "@/shared/lib/utils";

import { Button } from "./button";
import { ButtonSpinner } from "./spinner";

export interface WizardStep {
  id: string;
  label: string;
  /** One sentence shown under the step title. */
  description?: string;
}

export interface WizardProps {
  steps: WizardStep[];
  /** 0-based index of the current step. */
  current: number;
  /** Validate the step, then advance (or finish on the last step). Runs on the Continue button and on Enter. */
  onNext: () => void;
  onBack?: () => void;
  /** Leaves the wizard; usually back to the list. */
  onCancel?: () => void;
  nextLabel?: string;
  /** Label of the last step's button, naming the outcome: "Publish request". */
  finishLabel?: string;
  /** Disables the buttons while a step is saved or the AI is working. */
  pending?: boolean;
  /** The fields of the current step. */
  children: ReactNode;
  className?: string;
}

/** A task split into ordered steps, such as describing a need and publishing a request. */
export function Wizard({
  steps,
  current,
  onNext,
  onBack,
  onCancel,
  nextLabel = "Continue",
  finishLabel = "Finish",
  pending = false,
  children,
  className,
}: WizardProps) {
  const step = steps[current];
  const last = current === steps.length - 1;
  const headingRef = useRef<HTMLHeadingElement>(null);
  const shownStep = useRef(current);

  // Move focus to the new step's title so keyboard and screen-reader users start at the top.
  // Compared with the last shown step, so the first render (and StrictMode's re-run) never steals focus.
  useEffect(() => {
    if (shownStep.current === current) return;
    shownStep.current = current;
    headingRef.current?.focus();
  }, [current]);

  return (
    <div className={cn("flex flex-col gap-6", className)}>
      <nav aria-label="Progress">
        <p className="mb-3 text-body-sm text-ink-muted sm:hidden">
          Step {current + 1} of {steps.length}
        </p>
        <ol className="flex items-center gap-2">
          {steps.map((s, i) => {
            const done = i < current;
            const active = i === current;
            return (
              <li
                key={s.id}
                aria-current={active ? "step" : undefined}
                className={cn("flex items-center gap-2", i < steps.length - 1 && "flex-1")}
              >
                <span
                  className={cn(
                    "grid size-7 shrink-0 place-items-center rounded-full border-2 font-mono text-xs font-medium",
                    done && "border-forge bg-forge text-on-forge",
                    active && "border-forge text-forge-ink",
                    !done && !active && "border-line-control text-ink-muted",
                  )}
                >
                  {done ? <Check className="size-4" aria-hidden /> : i + 1}
                </span>
                <span
                  className={cn(
                    "hidden text-label whitespace-nowrap sm:inline",
                    active ? "text-ink" : "text-ink-muted",
                  )}
                >
                  {s.label}
                  {done && <span className="sr-only"> (completed)</span>}
                </span>
                {i < steps.length - 1 && (
                  <span
                    aria-hidden
                    className={cn(
                      "h-0.5 min-w-4 flex-1 rounded-full",
                      done ? "bg-forge" : "bg-line",
                    )}
                  />
                )}
              </li>
            );
          })}
        </ol>
      </nav>

      <form
        noValidate
        onSubmit={(e) => {
          e.preventDefault();
          if (!pending) onNext();
        }}
        className="flex flex-col gap-6 rounded-lg border border-line bg-surface-raised p-4 shadow-raised sm:p-6"
      >
        {step && (
          <div className="flex flex-col gap-1">
            <h2 ref={headingRef} tabIndex={-1} className="text-title text-ink outline-none">
              {step.label}
            </h2>
            {step.description && <p className="text-body text-ink-muted">{step.description}</p>}
          </div>
        )}
        <div className="flex flex-col gap-4">{children}</div>
        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-line pt-4">
          <div>
            {onCancel && (
              <Button variant="ghost" onClick={onCancel} disabled={pending}>
                Cancel
              </Button>
            )}
          </div>
          <div className="flex flex-wrap gap-2">
            {current > 0 && onBack && (
              <Button variant="secondary" onClick={onBack} disabled={pending}>
                Back
              </Button>
            )}
            <Button type="submit" disabled={pending}>
              {pending && <ButtonSpinner />}
              {last ? finishLabel : nextLabel}
            </Button>
          </div>
        </div>
      </form>
    </div>
  );
}
