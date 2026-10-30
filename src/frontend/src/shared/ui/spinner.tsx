import { cn } from "@/shared/lib/utils";

const sizes = { sm: "size-4", md: "size-5", lg: "size-8" } as const;

export interface SpinnerProps {
  size?: keyof typeof sizes;
  /** What is happening: "Drafting your brief…". Without it, announces "Loading". */
  label?: string;
  className?: string;
}

export function Spinner({ size = "md", label, className }: SpinnerProps) {
  return (
    <span role="status" className={cn("inline-flex items-center gap-2", className)}>
      <span
        className={cn(
          "inline-block animate-spin rounded-full border-2 border-line border-t-forge motion-reduce:[animation-duration:2.4s]",
          sizes[size],
        )}
      />
      {label ? (
        <span className="text-body-sm text-ink-muted">{label}</span>
      ) : (
        <span className="sr-only">Loading</span>
      )}
    </span>
  );
}

/** Spinner for inside a disabled button: inherits the button's text colour. */
export function ButtonSpinner() {
  return (
    <span
      aria-hidden
      className="inline-block size-4 animate-spin rounded-full border-2 border-current border-t-transparent"
    />
  );
}
