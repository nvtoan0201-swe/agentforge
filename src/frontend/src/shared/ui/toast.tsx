import { CircleAlert, CircleCheck, Info } from "lucide-react";
import { Toaster as Sonner, toast as sonnerToast } from "sonner";

/** Mount once in App. Bottom-right on desktop; sonner moves it to the top on small screens. */
export function Toaster() {
  return (
    <Sonner
      position="bottom-right"
      gap={8}
      icons={{
        success: <CircleCheck className="size-5 text-status-success-fg" aria-hidden />,
        error: <CircleAlert className="size-5 text-danger" aria-hidden />,
        info: <Info className="size-5 text-status-info-fg" aria-hidden />,
      }}
      toastOptions={{
        unstyled: true,
        classNames: {
          toast:
            "flex w-[360px] max-w-full items-start gap-3 rounded-lg border border-line bg-surface-raised px-4 py-3 shadow-overlay font-sans",
          title: "text-body-sm font-semibold text-ink",
          description: "text-body-sm text-ink-muted",
          icon: "mt-px",
        },
      }}
    />
  );
}

/** Outcome of one action, in past tense: toast.success("Proposal sent"). Never the only copy of important information. */
export const toast = {
  success: (title: string, description?: string) => sonnerToast.success(title, { description }),
  error: (title: string, description?: string) => sonnerToast.error(title, { description }),
  info: (title: string, description?: string) => sonnerToast.info(title, { description }),
};
