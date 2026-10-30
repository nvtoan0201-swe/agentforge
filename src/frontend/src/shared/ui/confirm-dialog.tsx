import { AlertDialog } from "radix-ui";
import type { ReactNode } from "react";
import { Button } from "./button";

export interface ConfirmDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  /** A question naming the action: "Cancel this request?" */
  title: string;
  /** Consequences, with real amounts. */
  description?: ReactNode;
  /** Repeats the action verb: "Cancel request". */
  confirmLabel: string;
  /** Names what stays: "Keep request". */
  cancelLabel?: string;
  tone?: "danger" | "money" | "primary";
  onConfirm: () => void;
  /** Disables the buttons while the mutation runs. */
  pending?: boolean;
}

export function ConfirmDialog({
  open,
  onOpenChange,
  title,
  description,
  confirmLabel,
  cancelLabel = "Keep it",
  tone = "danger",
  onConfirm,
  pending,
}: ConfirmDialogProps) {
  return (
    <AlertDialog.Root open={open} onOpenChange={onOpenChange}>
      <AlertDialog.Portal>
        <AlertDialog.Overlay className="fixed inset-0 z-50 bg-scrim" />
        <AlertDialog.Content className="fixed left-1/2 top-1/2 z-50 flex w-[calc(100%-32px)] max-w-[440px] -translate-x-1/2 -translate-y-1/2 flex-col gap-3 rounded-lg border border-line bg-surface-raised p-6 shadow-overlay">
          <AlertDialog.Title className="text-title text-ink">{title}</AlertDialog.Title>
          {description && (
            <AlertDialog.Description asChild>
              <div className="text-body text-ink-muted [&_p]:mb-2">{description}</div>
            </AlertDialog.Description>
          )}
          <div className="mt-2 flex flex-wrap justify-end gap-2">
            <AlertDialog.Cancel asChild>
              <Button variant="secondary" disabled={pending}>
                {cancelLabel}
              </Button>
            </AlertDialog.Cancel>
            <Button
              variant={tone}
              disabled={pending}
              onClick={() => {
                onConfirm();
              }}
            >
              {confirmLabel}
            </Button>
          </div>
        </AlertDialog.Content>
      </AlertDialog.Portal>
    </AlertDialog.Root>
  );
}
