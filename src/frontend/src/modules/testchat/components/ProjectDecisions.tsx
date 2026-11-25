import { Check } from "lucide-react";
import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { formatCents } from "@/shared/lib/money";
import { ConfirmDialog, TextArea, dollars, shortNameOf, toast } from "@/shared/ui";

import { useApproveProject, useRequestChanges, type TestChatProject } from "../api";
import { FEEDBACK_MAX_LENGTH, requestChangesSchema } from "../schemas";

function calculatePayoutSplit(priceCents: number): { builderShareCents: number; feeCents: number } {
  // 10% platform fee rounded half-up to the nearest cent (UC-008-02).
  const feeCents = Math.floor((priceCents * 10 + 50) / 100);
  return { builderShareCents: priceCents - feeCents, feeCents };
}

function escrowLabelFor(status: TestChatProject["status"]): string {
  if (status === "APPROVED") return "Paid";
  if (status === "CANCELLED") return "Refunded";
  return "On hold";
}

export function useProjectDecisions(project: TestChatProject) {
  const navigate = useNavigate();
  const approve = useApproveProject(project.id);
  const requestChanges = useRequestChanges(project.id);

  const [feedback, setFeedback] = useState("");
  const [feedbackError, setFeedbackError] = useState<string | null>(null);
  const [approveOpen, setApproveOpen] = useState(false);
  const [changesOpen, setChangesOpen] = useState(false);

  const canDecide = project.status === "SUBMITTED";
  const { builderShareCents, feeCents } = calculatePayoutSplit(project.priceCents);
  const builderFirst =
    project.builder.displayName.split(/\s+/)[0] ?? shortNameOf(project.builder.displayName);

  function openApproveDialog() {
    approve.reset();
    setApproveOpen(true);
  }

  function openChangesDialog() {
    requestChanges.reset();
    setFeedbackError(null);
    setChangesOpen(true);
  }

  async function confirmApprove() {
    try {
      await approve.mutateAsync();
      setApproveOpen(false);
      toast.success("Version approved and payment released.");
      navigate(`/projects/${project.id}/delivery`);
    } catch {
      setApproveOpen(false);
    }
  }

  async function submitChanges(event?: FormEvent) {
    event?.preventDefault();
    const parsed = requestChangesSchema.safeParse({ feedback });
    if (!parsed.success) {
      setFeedbackError(parsed.error.issues[0]?.message ?? "Explain what should change.");
      return;
    }
    setFeedbackError(null);
    try {
      await requestChanges.mutateAsync(parsed.data.feedback);
      setChangesOpen(false);
      setFeedback("");
      toast.success("Change request sent to the builder.");
    } catch (error) {
      setFeedbackError(isApiError(error) ? error.message : NETWORK_ERROR_MESSAGE);
    }
  }

  const approveErrorText = approve.error
    ? isApiError(approve.error)
      ? approve.error.message
      : NETWORK_ERROR_MESSAGE
    : null;

  const requestChangesErrorText = requestChanges.error
    ? isApiError(requestChanges.error)
      ? requestChanges.error.message
      : NETWORK_ERROR_MESSAGE
    : null;

  return {
    canDecide,
    builderFirst,
    builderShareCents,
    feeCents,
    feedback,
    setFeedback: (value: string) => {
      setFeedback(value);
      if (feedbackError) setFeedbackError(null);
    },
    feedbackError,
    approveOpen,
    setApproveOpen,
    changesOpen,
    setChangesOpen,
    approvePending: approve.isPending,
    changesPending: requestChanges.isPending,
    decisionErrorText: approveErrorText ?? requestChangesErrorText,
    openApproveDialog,
    openChangesDialog,
    confirmApprove,
    submitChanges,
  };
}

export type ProjectDecisionsController = ReturnType<typeof useProjectDecisions>;

export function ProjectDecisionActions({
  project,
  controller,
}: {
  project: TestChatProject;
  controller: ProjectDecisionsController;
}) {
  if (!controller.canDecide) return null;

  return (
    <>
      <button
        type="button"
        className="btn btn-sec"
        disabled={project.revisionsLeft === 0 || controller.changesPending}
        onClick={controller.openChangesDialog}
      >
        {project.revisionsLeft === 0 ? "No changes left" : "Request changes"}
      </button>
      <button
        type="button"
        className="btn btn-money"
        disabled={controller.approvePending}
        onClick={controller.openApproveDialog}
      >
        <Check aria-hidden width={15} height={15} />
        Approve and pay {dollars(project.priceCents)}
      </button>
    </>
  );
}

export function ProjectDecisionsCard({
  project,
  controller,
}: {
  project: TestChatProject;
  controller: ProjectDecisionsController;
}) {
  const canEditDraft = controller.canDecide && project.revisionsLeft > 0;

  return (
    <section className="card pad tc-side-card" aria-label="Review summary">
      <h2 className="st-t">Notes for {controller.builderFirst}</h2>

      {canEditDraft && (
        <textarea
          aria-label="Change feedback"
          className="tax tc-tax-field"
          rows={4}
          placeholder="Write what should change…"
          value={controller.feedback}
          onChange={(e) => controller.setFeedback(e.target.value)}
        />
      )}

      {controller.decisionErrorText && (
        <p role="alert" className="tc-alert">
          {controller.decisionErrorText}
        </p>
      )}

      <div>
        <div className="kv">
          <span>Changes left</span>
          <b>{project.revisionsLeft} of 2</b>
        </div>
        <div className="kv">
          <span>{escrowLabelFor(project.status)}</span>
          <b className="num">{formatCents(project.priceCents)}</b>
        </div>
      </div>

      {controller.canDecide && project.revisionsLeft === 0 && (
        <p className="tc-muted">
          Both revision requests have been used. You can approve the latest version or{" "}
          <Link to={`/projects/${project.id}/report`}>report a problem</Link>.
        </p>
      )}

      {project.status === "APPROVED" && (
        <Link className="btn btn-primary" to={`/projects/${project.id}/delivery`}>
          Go to Delivery
        </Link>
      )}
    </section>
  );
}

export function ProjectDecisionDialogs({
  project,
  controller,
}: {
  project: TestChatProject;
  controller: ProjectDecisionsController;
}) {
  return (
    <>
      <ConfirmDialog
        open={controller.approveOpen}
        onOpenChange={controller.setApproveOpen}
        title={`Approve version ${project.latestVersionNo} and pay?`}
        description={`${formatCents(project.priceCents)} held in escrow will be released: ${formatCents(controller.builderShareCents)} (90%) goes to ${project.builder.displayName} and ${formatCents(controller.feeCents)} (10%) is the platform service fee. Your approved agent will become live for delivery. This cannot be undone.`}
        confirmLabel={`Approve and pay ${formatCents(project.priceCents)}`}
        cancelLabel="Keep testing"
        tone="money"
        pending={controller.approvePending}
        onConfirm={() => void controller.confirmApprove()}
      />

      {controller.changesOpen && (
        <ConfirmDialog
          open={controller.changesOpen}
          onOpenChange={controller.setChangesOpen}
          title={`Ask ${controller.builderFirst} for changes?`}
          description={
            <form
              id="request-changes-form"
              aria-label="Request changes"
              onSubmit={(e) => void controller.submitChanges(e)}
              className="flex flex-col gap-2"
            >
              <TextArea
                label="What should change?"
                rows={4}
                maxLength={FEEDBACK_MAX_LENGTH}
                value={controller.feedback}
                onChange={(e) => controller.setFeedback(e.target.value)}
                help={`${project.revisionsLeft} of 2 change requests left. Your feedback is also saved as a project note.`}
                error={controller.feedbackError ?? undefined}
              />
            </form>
          }
          confirmLabel="Send change request"
          cancelLabel="Keep testing"
          tone="primary"
          pending={controller.changesPending}
          onConfirm={() => void controller.submitChanges()}
        />
      )}
    </>
  );
}
