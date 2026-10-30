import { Star } from "lucide-react";
import * as React from "react";
import { cn } from "@/shared/lib/utils";

function Stars({ filled, size }: { filled: number; size: number }) {
  return (
    <span className="inline-flex gap-0.5" aria-hidden>
      {[1, 2, 3, 4, 5].map((n) => (
        <Star
          key={n}
          style={{ width: size, height: size }}
          strokeWidth={1.5}
          className={
            n <= filled ? "fill-forge stroke-forge" : "fill-transparent stroke-line-control"
          }
        />
      ))}
    </span>
  );
}

export interface RatingProps {
  /** Average 0–5. */
  value: number;
  count?: number;
  size?: "md" | "lg";
  className?: string;
}

/** Read-only average. A builder with no reviews should show "No reviews yet" instead. */
export function Rating({ value, count, size = "md", className }: RatingProps) {
  const label = `${value.toFixed(1)} out of 5${count != null ? `, ${count} ${count === 1 ? "review" : "reviews"}` : ""}`;
  return (
    <span
      role="img"
      aria-label={label}
      className={cn("inline-flex items-center gap-1.5 text-body-sm", className)}
    >
      <Stars filled={Math.round(value)} size={size === "lg" ? 24 : 16} />
      <span aria-hidden className="font-semibold tabular-nums text-ink">
        {value.toFixed(1)}
      </span>
      {count != null && (
        <span aria-hidden className="text-ink-muted">
          ({count} {count === 1 ? "review" : "reviews"})
        </span>
      )}
    </span>
  );
}

export interface RatingInputProps {
  label: string;
  value: number;
  onChange: (value: number) => void;
  name?: string;
}

/** Five-star radio group for writing a review. */
export function RatingInput({ label, value, onChange, name }: RatingInputProps) {
  const auto = React.useId();
  return (
    <fieldset className="flex flex-col items-start gap-1.5">
      <legend className="mb-1.5 text-label text-ink">{label}</legend>
      <div className="flex">
        {[1, 2, 3, 4, 5].map((n) => (
          <label
            key={n}
            className="group cursor-pointer rounded-sm p-0.5 focus-within:outline focus-within:outline-2 focus-within:outline-offset-1 focus-within:outline-focus-ring"
          >
            <input
              type="radio"
              name={name ?? auto}
              value={n}
              checked={value === n}
              onChange={() => onChange(n)}
              className="sr-only"
            />
            <span className="sr-only">
              {n} {n === 1 ? "star" : "stars"}
            </span>
            <Star
              strokeWidth={1.5}
              className={cn(
                "size-6",
                n <= value
                  ? "fill-forge stroke-forge"
                  : "fill-transparent stroke-line-control group-hover:stroke-forge",
              )}
              aria-hidden
            />
          </label>
        ))}
      </div>
      <span className="text-body-sm text-ink-muted">
        {value ? `${value} of 5` : "Select 1 to 5 stars"}
      </span>
    </fieldset>
  );
}
