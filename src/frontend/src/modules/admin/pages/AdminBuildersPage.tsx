import { Check, Users } from "lucide-react";
import { useState } from "react";
import { Link, useSearchParams } from "react-router";

import { errorStateFor, toastMessageFor } from "@/shared/api/errors";
import { formatShortDate } from "@/shared/lib/dates";
import {
  Avatar,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  FactPill,
  Page,
  ScreenHeader,
  ScreenTabs,
  Skeleton,
  StatusPill,
  Tip,
  toast,
} from "@/shared/ui";

import {
  useAdminBuilderCount,
  useAdminBuilders,
  useApproveBuilder,
  useRejectBuilder,
  type ApprovalStatus,
  type BuilderProfileRecord,
} from "../api";
import "./admin-builders.css";

const PAGE_SIZE = 20;

const TABS: { label: string; status?: ApprovalStatus }[] = [
  { label: "All" },
  { label: "Pending", status: "PENDING" },
  { label: "Approved", status: "APPROVED" },
  { label: "Rejected", status: "REJECTED" },
];

function pageParam(value: string | null): number {
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : 1;
}

function approvalStatusParam(value: string | null): ApprovalStatus | undefined {
  return value === "PENDING" || value === "APPROVED" || value === "REJECTED" ? value : undefined;
}

interface DecisionTarget {
  builder: BuilderProfileRecord;
  action: "approve" | "reject";
}

export function AdminBuildersPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const approvalStatus = approvalStatusParam(searchParams.get("approvalStatus"));
  const page = pageParam(searchParams.get("page"));

  const query = useAdminBuilders({
    page,
    pageSize: PAGE_SIZE,
    ...(approvalStatus ? { approvalStatus } : {}),
  });
  const approveMutation = useApproveBuilder();
  const rejectMutation = useRejectBuilder();
  const [decisionTarget, setDecisionTarget] = useState<DecisionTarget | null>(null);

  function setParams(changes: Record<string, string | undefined>, keepPage = false) {
    const next = new URLSearchParams(searchParams);
    for (const [name, value] of Object.entries(changes)) {
      if (value) next.set(name, value);
      else next.delete(name);
    }
    if (!keepPage) next.delete("page");
    setSearchParams(next);
  }

  const items = query.data?.data ?? [];
  const meta = query.data?.meta;
  const total = meta?.totalItems ?? 0;
  const pendingTotal = useAdminBuilderCount("PENDING");
  const approvedTotal = useAdminBuilderCount("APPROVED");
  const waitingCount = approvalStatus === "PENDING" ? total : (pendingTotal ?? 0);
  const countsLoaded =
    !query.isPending && (approvalStatus === "PENDING" || pendingTotal !== undefined);

  function confirmDecision() {
    if (!decisionTarget) return;
    const { builder, action } = decisionTarget;
    const mutation = action === "approve" ? approveMutation : rejectMutation;
    mutation.mutate(builder.user.id, {
      onSuccess: () => {
        setDecisionTarget(null);
        toast.success(
          action === "approve"
            ? `Approved ${builder.user.displayName}.`
            : `Rejected ${builder.user.displayName}.`,
        );
      },
      onError: (err) => {
        setDecisionTarget(null);
        const msg = toastMessageFor(err);
        if (msg) toast.error(msg);
      },
    });
  }

  const pendingDecision = approveMutation.isPending || rejectMutation.isPending;

  return (
    <Page width="wide" className="pg-adminbuilders">
      <ScreenHeader
        title="Builder approvals"
        facts={
          <>
            {approvalStatus === "PENDING" ? (
              <FactPill icon={Users}>{total} waiting</FactPill>
            ) : approvalStatus === "APPROVED" ? (
              <FactPill icon={Check}>{total} approved</FactPill>
            ) : approvalStatus === "REJECTED" ? (
              <FactPill icon={Users}>{total} rejected</FactPill>
            ) : (
              <>
                <FactPill icon={Users}>
                  {total} {total === 1 ? "builder" : "builders"}
                </FactPill>
                {waitingCount > 0 && <FactPill icon={Users}>{waitingCount} waiting</FactPill>}
                {approvedTotal !== undefined && approvedTotal > 0 && (
                  <FactPill icon={Check}>{approvedTotal} approved</FactPill>
                )}
              </>
            )}
          </>
        }
        tip={
          waitingCount > 0 ? (
            <Tip mood="waiting" fh={56}>
              <b>
                {waitingCount} {waitingCount === 1 ? "builder" : "builders"}
              </b>{" "}
              {waitingCount === 1 ? "is" : "are"} waiting for you.
            </Tip>
          ) : countsLoaded ? (
            <Tip mood="idle" fh={56}>
              All caught up. <b>No builders waiting.</b>
            </Tip>
          ) : undefined
        }
      />

      <ScreenTabs
        label="Filter by approval status"
        tabs={TABS.map((t) => ({
          label: t.label,
          active: t.status === approvalStatus,
          onSelect: () => setParams({ approvalStatus: t.status }),
        }))}
      />

      {query.isError ? (
        <ErrorState
          {...errorStateFor("We could not load builder profiles", query.error)}
          onRetry={() => void query.refetch()}
        />
      ) : query.isPending ? (
        <div className="card pad">
          <Skeleton className="h-48" />
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          title={approvalStatus ? "No builder profiles match" : "No builder profiles yet"}
          description={
            approvalStatus
              ? "Switch tabs to review builder profiles in another status."
              : "Builders appear here as soon as they save their profile."
          }
          action={
            approvalStatus ? (
              <button
                type="button"
                className="btn btn-sec"
                onClick={() => setParams({ approvalStatus: undefined })}
              >
                Show all builders
              </button>
            ) : undefined
          }
        />
      ) : (
        <section className="card" style={{ overflow: "hidden" }}>
          <div className="tablebox">
            <table aria-label="Builder profiles">
              <thead>
                <tr>
                  <th scope="col">Builder</th>
                  <th scope="col">Skills</th>
                  <th scope="col">Portfolio</th>
                  <th scope="col">Rating</th>
                  <th scope="col">Updated</th>
                  <th scope="col">Status</th>
                  <th scope="col">
                    <span className="sr-only">Actions</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {items.map((b, i) => (
                  <tr key={b.user.id} style={{ animationDelay: `${i * 0.04}s` }}>
                    <td>
                      <div className="ab-who">
                        <Avatar name={b.user.displayName} id={b.user.id} size={32} />
                        <div className="ab-meta">
                          <Link to={`/builders/${b.user.id}`} className="ab-name">
                            {b.user.displayName}
                          </Link>
                          <span className="ab-sub" title={b.bio ?? b.headline}>
                            {b.headline}
                          </span>
                        </div>
                      </div>
                    </td>
                    <td>
                      {b.skills.length > 0 ? (
                        <div className="ab-skills">
                          {b.skills.slice(0, 2).map((skill) => (
                            <span key={skill} className="opt2">
                              {skill}
                            </span>
                          ))}
                          {b.skills.length > 2 && (
                            <span className="opt2">+{b.skills.length - 2}</span>
                          )}
                        </div>
                      ) : (
                        "—"
                      )}
                    </td>
                    <td className="num">
                      {b.portfolio.length === 0
                        ? "—"
                        : `${b.portfolio.length} ${b.portfolio.length === 1 ? "item" : "items"}`}
                    </td>
                    <td className="ab-rating">
                      {b.ratingCount > 0 ? (
                        <>
                          <span className="stars2" aria-hidden>
                            ★
                          </span>
                          {b.ratingAvg.toFixed(1)} ({b.ratingCount})
                        </>
                      ) : (
                        "—"
                      )}
                    </td>
                    <td className="num">{formatShortDate(b.updatedAt)}</td>
                    <td>
                      <StatusPill status={b.approvalStatus} />
                    </td>
                    <td>
                      <div className="ab-actions">
                        {b.approvalStatus === "PENDING" && (
                          <button
                            type="button"
                            className="btn btn-sec"
                            onClick={() => setDecisionTarget({ builder: b, action: "reject" })}
                          >
                            Reject
                          </button>
                        )}
                        {(b.approvalStatus === "PENDING" || b.approvalStatus === "REJECTED") && (
                          <button
                            type="button"
                            className="btn btn-money"
                            onClick={() => setDecisionTarget({ builder: b, action: "approve" })}
                          >
                            <Check aria-hidden width={15} height={15} />
                            Approve
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {meta && meta.totalPages > 1 && (
            <div className="pager">
              <span>
                Page {meta.page} of {meta.totalPages}
              </span>
              <span style={{ display: "flex", gap: 6 }}>
                <button
                  type="button"
                  className="btn btn-sec"
                  disabled={meta.page <= 1}
                  onClick={() =>
                    setParams({ page: meta.page - 1 > 1 ? String(meta.page - 1) : undefined }, true)
                  }
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn btn-sec"
                  disabled={meta.page >= meta.totalPages}
                  onClick={() => setParams({ page: String(meta.page + 1) }, true)}
                >
                  Next
                </button>
              </span>
            </div>
          )}
        </section>
      )}

      <ConfirmDialog
        open={decisionTarget !== null}
        onOpenChange={(open) => {
          if (!open) setDecisionTarget(null);
        }}
        title={
          decisionTarget
            ? decisionTarget.action === "approve"
              ? `Approve ${decisionTarget.builder.user.displayName}?`
              : `Reject ${decisionTarget.builder.user.displayName}?`
            : ""
        }
        description={
          decisionTarget
            ? decisionTarget.action === "approve"
              ? `${decisionTarget.builder.user.displayName} will be able to browse published requests and submit proposals.`
              : `${decisionTarget.builder.user.displayName} will remain unable to submit proposals until they update their profile and get approved.`
            : undefined
        }
        confirmLabel={decisionTarget?.action === "approve" ? "Approve builder" : "Reject builder"}
        cancelLabel="Cancel"
        tone={decisionTarget?.action === "approve" ? "money" : "danger"}
        pending={pendingDecision}
        onConfirm={confirmDecision}
      />
    </Page>
  );
}
