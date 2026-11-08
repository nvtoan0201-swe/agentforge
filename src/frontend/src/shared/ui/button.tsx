import { cva, type VariantProps } from "class-variance-authority";
import { Slot } from "radix-ui";
import * as React from "react";
import { cn } from "@/shared/lib/utils";

export const buttonVariants = cva(
  "inline-flex shrink-0 items-center justify-center gap-2 whitespace-nowrap rounded-lg border border-transparent text-sm font-medium transition-[background-color,border-color,transform,filter] duration-150 ease-out active:scale-[.98] disabled:pointer-events-none disabled:opacity-45 [&_svg]:size-4 [&_svg]:shrink-0",
  {
    variants: {
      variant: {
        /** The next step in the flow. One per view. */
        primary: "bg-forge text-on-forge shadow-forge hover:bg-forge-hover",
        /** Actions that move wallet money: top up, approve and release. */
        money:
          "bg-teal text-on-teal shadow-[inset_0_1px_0_rgba(255,255,255,.18),0_1px_2px_rgba(15,118,110,.35),0_4px_12px_-2px_rgba(15,118,110,.28)] hover:brightness-95",
        secondary: "border-line-strong bg-surface-raised text-ink shadow-control hover:bg-surface",
        ghost: "bg-transparent text-ink-2 hover:bg-surface-sunken hover:text-ink",
        /** Destructive. Always behind ConfirmDialog. */
        danger: "bg-danger text-on-danger hover:brightness-95",
      },
      size: {
        md: "h-[38px] px-3.5",
        sm: "h-8 rounded-md px-2.5 text-[13px]",
        icon: "size-[34px] rounded-md p-0",
      },
    },
    defaultVariants: { variant: "primary", size: "md" },
  },
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>, VariantProps<typeof buttonVariants> {
  /** Render the child element (e.g. a router Link) with button styles. */
  asChild?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, type, ...props }, ref) => {
    const Comp = asChild ? Slot.Root : "button";
    return (
      <Comp
        ref={ref}
        type={asChild ? undefined : (type ?? "button")}
        className={cn(buttonVariants({ variant, size }), className)}
        {...props}
      />
    );
  },
);
Button.displayName = "Button";
