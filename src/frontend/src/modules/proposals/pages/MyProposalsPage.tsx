import { ArrowRight, CircleCheck, Search, Send } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";

import { formatShortDate } from "@/shared/lib/dates";
import {
  ConfirmDialog,
  EmptyState,
  ErrorState,
  FactPill,
  FoxStack,
  ScreenHeader,
  ScreenTabs,
  Skeleton,
  StatusPill,
  Tip,
  dollars,
} from "@/shared/ui";

import { useMine, useWithdrawProposal, type ProposalStatus } from "../api";
import "./my-proposals.css";

const TABS: { label: string; status?: ProposalStatus }[] = [
  { label: "All" },
  { label: "Waiting", status: "SUBMITTED" },
  { label: "Accepted", status: "ACCEPTED" },
  { label: "Not chosen", status: "REJECTED" },
  { label: "Withdrawn", status: "WITHDRAWN" },
];

const WORDS: Record<ProposalStatus, string> = {
  SUBMITTED: "Waiting",
  ACCEPTED: "Accepted",
  REJECTED: "Not chosen",
  WITHDRAWN: "Withdrawn",
};

export function MyProposalsPage() {
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState<ProposalStatus>();
  const [withdrawId, setWithdrawId] = useState<string | null>(null);
  const query = useMine(page, status);
  const withdraw = useWithdrawProposal();
  const items = query.data?.data ?? [];
  const meta = query.data?.meta;
  const accepted = items.filter((p) => p.status === "ACCEPTED");

  async function confirm() {
    if (!withdrawId) return;
    try {
      await withdraw.mutateAsync(withdrawId);
    } finally {
      setWithdrawId(null);
    }
  }

  return (
    <main className="pc pg-myproposals">
      <ScreenHeader
        title="My proposals"
        facts={
          <>
            <FactPill icon={Send}>{meta?.totalItems ?? 0} sent</FactPill>
            {accepted.length > 0 && (
              <FactPill icon={CircleCheck}>{accepted.length} accepted</FactPill>
            )}
          </>
        }
        tip={
          accepted[0] ? (
            <Tip mood="happy">
              Your proposal for {accepted[0].requestTitle} was <b>accepted</b>. Start building!
            </Tip>
          ) : undefined
        }
        actions={
          <Link className="btn btn-primary" to="/requests">
            <Search aria-hidden width={15} height={15} />
            Find work
          </Link>
        }
      />

      <ScreenTabs
        label="Filter by status"
        tabs={TABS.map((t) => ({
          label: t.label,
          active: t.status === status,
          onSelect: () => {
            setStatus(t.status);
            setPage(1);
          },
        }))}
      />

      {withdraw.error && (
        <p role="alert" style={{ color: "#b91c1c", margin: 0 }}>
          {withdraw.error.message}
        </p>
      )}

      {query.isError ? (
        <ErrorState
          title="We could not load your proposals"
          description={query.error.message}
          onRetry={() => void query.refetch()}
        />
      ) : query.isPending ? (
        <Skeleton className="h-60 rounded-xl" />
      ) : items.length === 0 ? (
        <EmptyState
          title="No proposals found"
          description="Browse published requests to send your first offer."
          action={
            <Link className="btn btn-primary" to="/requests">
              Find work
            </Link>
          }
        />
      ) : (
        <div className="card tablebox">
          <table aria-label="My proposals">
            <thead>
              <tr>
                <th scope="col">Request</th>
                <th scope="col">Delivery</th>
                <th scope="col" className="r">
                  Price
                </th>
                <th scope="col">Status</th>
                <th scope="col">Sent</th>
                <th scope="col" className="r">
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {items.map((p) => (
                <tr key={p.id}>
                  <td>
                    <Link
                      to={`/requests/${p.requestId}`}
                      style={{ color: "#0c0a09", fontWeight: 600, textDecoration: "none" }}
                    >
                      {p.requestTitle}
                    </Link>
                  </td>
                  <td>{p.estimatedDays} days</td>
                  <td className="r">
                    <span className="money">{dollars(p.priceCents)}</span>
                  </td>
                  <td>
                    <StatusPill status={p.status}>{WORDS[p.status]}</StatusPill>
                  </td>
                  <td>{formatShortDate(p.createdAt)}</td>
                  <td className="r">
                    {p.status === "SUBMITTED" && (
                      <button
                        type="button"
                        className="btn btn-sec"
                        style={{ height: 32 }}
                        onClick={() => {
                          withdraw.reset();
                          setWithdrawId(p.id);
                        }}
                      >
                        Withdraw
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {meta && meta.totalPages > 1 && (
        <div style={{ display: "flex", justifyContent: "flex-end", gap: 6 }}>
          <button
            type="button"
            className="btn btn-sec"
            disabled={page <= 1}
            onClick={() => setPage(page - 1)}
          >
            Previous
          </button>
          <button
            type="button"
            className="btn btn-sec"
            disabled={page >= meta.totalPages}
            onClick={() => setPage(page + 1)}
          >
            Next
          </button>
        </div>
      )}

      {accepted[0] && (
        <div className="nextx rise">
          <FoxStack mood="building" fh={70} />
          <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
            <b style={{ fontSize: 17 }}>Next: build {accepted[0].requestTitle}</b>
            <span style={{ fontSize: 14, color: "#716a64" }}>
              {accepted[0].estimatedDays} days promised · {dollars(accepted[0].priceCents)}
            </span>
          </div>
          <Link className="btn btn-primary" to="/projects" style={{ marginLeft: "auto" }}>
            Open your projects
            <ArrowRight aria-hidden width={15} height={15} />
          </Link>
        </div>
      )}

      <ConfirmDialog
        open={withdrawId !== null}
        onOpenChange={(open) => {
          if (!open) setWithdrawId(null);
        }}
        title="Withdraw this proposal?"
        description="You cannot submit another proposal for this request."
        confirmLabel="Withdraw proposal"
        tone="danger"
        pending={withdraw.isPending}
        onConfirm={() => void confirm()}
      />
    </main>
  );
}
