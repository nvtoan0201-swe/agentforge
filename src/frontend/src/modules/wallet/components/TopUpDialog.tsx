import { useState } from "react";

import { isApiError } from "@/shared/api/errors";
import { ConfirmDialog, MoneyInput, toast } from "@/shared/ui";
import { formatCents } from "@/shared/lib/money";

import { useTopUpWallet } from "../api";
import { MAX_TOP_UP_CENTS, topUpSchema } from "../schemas";

export interface TopUpDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

/** Asks for a demo amount and adds it to the client's wallet. */
export function TopUpDialog({ open, onOpenChange }: TopUpDialogProps) {
  const topUp = useTopUpWallet();
  const [amountCents, setAmountCents] = useState<number | null>(null);
  const [error, setError] = useState<string | undefined>();

  function changeOpen(next: boolean) {
    if (!next) {
      setAmountCents(null);
      setError(undefined);
    }
    onOpenChange(next);
  }

  function submit() {
    const parsed = topUpSchema.safeParse({ amountCents });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message);
      return;
    }
    topUp.mutate(parsed.data.amountCents, {
      onSuccess: () => {
        toast.success(`${formatCents(parsed.data.amountCents)} was added to your wallet.`);
        changeOpen(false);
      },
      onError: (failure) => {
        if (isApiError(failure) && failure.code === "VALIDATION_FAILED") {
          setError(failure.details[0]?.issue ?? failure.message);
        }
      },
    });
  }

  return (
    <ConfirmDialog
      open={open}
      onOpenChange={changeOpen}
      title="Add demo money?"
      description={
        <MoneyInput
          label="Amount"
          help={`This is simulated money for testing. Up to ${formatCents(MAX_TOP_UP_CENTS)} per top-up.`}
          error={error}
          valueCents={amountCents}
          onChangeCents={(cents) => {
            setAmountCents(cents);
            setError(undefined);
          }}
          disabled={topUp.isPending}
        />
      }
      confirmLabel="Top up"
      cancelLabel="Cancel"
      tone="money"
      onConfirm={submit}
      pending={topUp.isPending}
    />
  );
}
