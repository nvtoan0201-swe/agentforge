import { zodResolver } from "@hookform/resolvers/zod";
import { X } from "lucide-react";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { Link } from "react-router";

import { isApiError, NETWORK_ERROR_MESSAGE } from "@/shared/api/errors";
import { formatDateTime } from "@/shared/lib/dates";
import { applyServerErrors } from "@/shared/lib/forms";
import { formatCents } from "@/shared/lib/money";
import { Badge, ConfirmDialog, FormError, TextArea, toast } from "@/shared/ui";

import {
  useReportProject,
  useResolveReport,
  type ReportReason,
  type ReportResolution,
  type ViolationReport,
} from "../reportsApi";
import { REPORT_LIMITS, resolveFormSchema, type ResolveFormValues } from "../schemas";

export const REPORT_REASON_LABELS: Record<ReportReason, string> = {
  NON_DELIVERY: "Non-delivery",
  POOR_QUALITY: "Poor quality",
  ABUSE: "Abuse",
  OTHER: "Other",
};

export const RESOLUTION_LABELS: Record<ReportResolution, string> = {
  RELEASE: "Released to builder",
  REFUND: "Refunded to client",
  DISMISS: "Dismissed",
};

export interface ResolvePanelProps {
  report: ViolationReport;
  onClose: () => void;
  onResolved: (updated: ViolationReport) => void;
}

function splitEscrow(priceCents: number): { builderCents: number; feeCents: number } {
  const feeCents = Math.floor((priceCents * 10 + 50) / 100);
  return { builderCents: priceCents - feeCents, feeCents };
}

export function ResolvePanel({ report, onClose, onResolved }: ResolvePanelProps) {
  const projectQuery = useReportProject(report.projectId);
  const resolveMutation = useResolveReport();
  const [confirming, setConfirming] = useState<ReportResolution | null>(null);
  const [serverErrors, setServerErrors] = useState<string[]>([]);

  const form = useForm<ResolveFormValues>({
    resolver: zodResolver(resolveFormSchema),
    defaultValues: {
      resolution: "REFUND",
      note: "",
    },
  });

  useEffect(() => {
    form.reset({ resolution: "REFUND", note: "" });
    setConfirming(null);
    setServerErrors([]);
  }, [report.id, form]);

  const priceCents = projectQuery.data?.priceCents ?? null;
  const amountText = priceCents !== null ? formatCents(priceCents) : "the held escrow";
  const split = priceCents !== null ? splitEscrow(priceCents) : null;

  function requestDecision(decision: ReportResolution) {
    setServerErrors([]);
    form.setValue("resolution", decision);
    void form.handleSubmit((values) => {
      setConfirming(values.resolution);
    })();
  }

  function confirmDecision() {
    if (!confirming) return;
    const note = form.getValues("note").trim();
    resolveMutation.mutate(
      {
        reportId: report.id,
        body: { resolution: confirming, note },
      },
      {
        onSuccess: (updated) => {
          setConfirming(null);
          setServerErrors([]);
          onResolved(updated);
          toast.success(`Report resolved: ${RESOLUTION_LABELS[confirming].toLowerCase()}.`);
        },
        onError: (error) => {
          setConfirming(null);
          if (applyServerErrors(form, error)) return;
          setServerErrors([isApiError(error) ? error.message : NETWORK_ERROR_MESSAGE]);
        },
      },
    );
  }

  const dialogMeta =
    confirming === "RELEASE"
      ? {
          title: `Release payment for “${report.projectTitle}”?`,
          description: (
            <p>
              Release {amountText} held in escrow for <strong>{report.projectTitle}</strong>
              {split
                ? ` (${formatCents(split.builderCents)} to the builder, ${formatCents(split.feeCents)} platform fee)`
                : ""}{" "}
              and mark the project approved.
            </p>
          ),
          confirmLabel: "Confirm release",
          tone: "money" as const,
        }
      : confirming === "REFUND"
        ? {
            title: `Refund client for “${report.projectTitle}”?`,
            description: (
              <p>
                Refund the full {amountText} held in escrow for{" "}
                <strong>{report.projectTitle}</strong> back to the client and cancel the project.
              </p>
            ),
            confirmLabel: "Confirm refund",
            tone: "danger" as const,
          }
        : {
            title: `Dismiss report on “${report.projectTitle}”?`,
            description: (
              <p>
                Dismiss this report on <strong>{report.projectTitle}</strong>. {amountText} stays
                held in escrow and the project returns to its previous status.
              </p>
            ),
            confirmLabel: "Confirm dismiss",
            tone: "primary" as const,
          };

  const disabled = resolveMutation.isPending || projectQuery.isPending;

  return (
    <section aria-label="Report details" className="card quick ar-panel">
      <div className="q-head">
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-start",
            gap: 10,
          }}
        >
          <div style={{ display: "flex", flexDirection: "column", gap: 6, minWidth: 0 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              {report.status === "OPEN" ? (
                <Badge kind="hold">Open</Badge>
              ) : (
                <Badge kind="ok">
                  Resolved
                  {report.resolution ? ` · ${RESOLUTION_LABELS[report.resolution]}` : ""}
                </Badge>
              )}
              <span style={{ fontSize: 12, color: "var(--muted)" }}>
                {formatDateTime(report.createdAt)}
              </span>
            </div>
            <h2 className="st-t" style={{ margin: 0 }}>
              {REPORT_REASON_LABELS[report.reason]}
            </h2>
            <span style={{ fontSize: 13, color: "var(--muted)" }}>
              Project:{" "}
              <Link to={`/projects/${report.projectId}`} style={{ fontWeight: 600 }}>
                {report.projectTitle}
              </Link>
            </span>
          </div>
          <button
            type="button"
            className="icon-btn"
            aria-label="Close report details"
            onClick={onClose}
          >
            <X aria-hidden width={16} height={16} />
          </button>
        </div>
      </div>

      <div className="q-body">
        <div className="facts">
          <div>
            <span>Reported by</span>
            <b style={{ fontSize: 15 }}>{report.reporter.displayName}</b>
          </div>
          <div>
            <span>Held in escrow</span>
            <b>{projectQuery.isPending ? "Loading..." : amountText}</b>
          </div>
        </div>

        <div>
          <h3 className="h3">What was reported</h3>
          <div className="q" style={{ whiteSpace: "pre-wrap" }}>
            {report.description}
          </div>
        </div>

        {report.status === "OPEN" ? (
          <form
            aria-label="Resolve report"
            noValidate
            onSubmit={(event) => event.preventDefault()}
            style={{ display: "flex", flexDirection: "column", gap: 14 }}
          >
            <FormError errors={serverErrors} />

            <TextArea
              label="Decision note"
              rows={3}
              maxLength={REPORT_LIMITS.noteMax}
              placeholder="Explain why you are releasing, refunding, or dismissing this report."
              disabled={resolveMutation.isPending}
              error={form.formState.errors.note?.message}
              {...form.register("note")}
            />

            <div className="ar-actions">
              <button
                type="button"
                className="btn btn-money"
                disabled={disabled}
                onClick={() => requestDecision("RELEASE")}
              >
                Release
              </button>
              <button
                type="button"
                className="btn btn-danger"
                disabled={disabled}
                onClick={() => requestDecision("REFUND")}
              >
                Refund
              </button>
              <button
                type="button"
                className="btn btn-sec"
                disabled={disabled}
                onClick={() => requestDecision("DISMISS")}
              >
                Dismiss
              </button>
            </div>
          </form>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <h3 className="h3">Administrator decision</h3>
            <div className="kv">
              <span>Outcome</span>
              <b>{report.resolution ? RESOLUTION_LABELS[report.resolution] : "Resolved"}</b>
            </div>
            {report.resolvedAt && (
              <div className="kv">
                <span>Resolved at</span>
                <b>{formatDateTime(report.resolvedAt)}</b>
              </div>
            )}
            {report.resolutionNote && (
              <div>
                <h4 className="h3">Decision note</h4>
                <div className="q" style={{ whiteSpace: "pre-wrap" }}>
                  {report.resolutionNote}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      <ConfirmDialog
        open={confirming !== null}
        onOpenChange={(open) => !open && setConfirming(null)}
        title={dialogMeta.title}
        description={dialogMeta.description}
        confirmLabel={dialogMeta.confirmLabel}
        cancelLabel="Cancel"
        tone={dialogMeta.tone}
        pending={resolveMutation.isPending}
        onConfirm={confirmDecision}
      />
    </section>
  );
}
