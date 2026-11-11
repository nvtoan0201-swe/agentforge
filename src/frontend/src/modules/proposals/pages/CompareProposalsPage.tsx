import { Award, Lock, Send } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import { isApiError } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatShortDate } from "@/shared/lib/dates";
import { formatCents } from "@/shared/lib/money";
import { cn } from "@/shared/lib/utils";
import {
  Avatar,
  Cents,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  FactPill,
  Page,
  ScreenHeader,
  Skeleton,
  StatusPill,
  Tip,
  shortNameOf,
} from "@/shared/ui";

import { useCompare, useSelectProposal, type Proposal, type ProposalSort } from "../api";
import "./compare.css";

const SORTS: { value: ProposalSort; label: string }[] = [
  { value: "-builderRating", label: "Best rated" },
  { value: "priceCents", label: "Lowest price" },
  { value: "createdAt", label: "First sent" },
];

function stars(avg: number): string {
  const full = Math.round(avg);
  return "★".repeat(full) + "☆".repeat(Math.max(0, 5 - full));
}

export function CompareProposalsPage() {
  const { id = "" } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [page, setPage] = useState(1);
  const [sort, setSort] = useState<ProposalSort>("-builderRating");
  const [selected, setSelected] = useState<Proposal | null>(null);
  const query = useCompare(id, page, sort);
  const select = useSelectProposal();
  const items = query.data?.data ?? [];
  const meta = query.data?.meta;
  const best = items.reduce<Proposal | undefined>(
    (b, p) =>
      p.status === "SUBMITTED" && (!b || p.builder.ratingAvg > b.builder.ratingAvg) ? p : b,
    undefined,
  );

  async function confirm() {
    if (!selected) return;
    try {
      const project = await select.mutateAsync(selected.id);
      setSelected(null);
      void navigate(`/projects/${project.id}`);
    } catch {
      setSelected(null);
    }
  }

  return (
    <Page>
      <ScreenHeader
        above={
          <nav aria-label="Breadcrumb" className="crumb2">
            <Link to="/requests">My requests</Link>
            <span aria-hidden>/</span>
            <Link to={`/requests/${id}`}>{items[0]?.requestTitle ?? "Request"}</Link>
            <span aria-hidden>/</span>
            <b aria-current="page">Proposals</b>
          </nav>
        }
        title="Compare proposals"
        facts={
          <>
            <FactPill icon={Send}>
              {meta?.totalItems ?? 0} {meta?.totalItems === 1 ? "proposal" : "proposals"}
            </FactPill>
            <FactPill icon={Lock}>Money stays on hold until you approve</FactPill>
          </>
        }
        tip={
          best ? (
            <Tip mood="idle">
              {shortNameOf(best.builder.user.displayName)} has the best rating:{" "}
              <b>
                {best.builder.ratingAvg.toFixed(1)} from {best.builder.ratingCount}
              </b>{" "}
              reviews.
            </Tip>
          ) : undefined
        }
        actions={
          <div className="seg" role="group" aria-label="Sort proposals">
            {SORTS.map((s) => (
              <a
                key={s.value}
                href="#"
                className={cn(sort === s.value && "on")}
                aria-pressed={sort === s.value}
                onClick={(e) => {
                  e.preventDefault();
                  setSort(s.value);
                  setPage(1);
                }}
              >
                {s.label}
              </a>
            ))}
          </div>
        }
      />

      {select.error && (
        <div className="cp-alert" role="alert">
          <p>{select.error.message}</p>
          {isApiError(select.error) && select.error.code === "WALLET_INSUFFICIENT_BALANCE" && (
            <Link className="btn btn-sec" to="/wallet">
              Top up your wallet
            </Link>
          )}
        </div>
      )}

      {query.isError ? (
        <ErrorState
          title="We could not load proposals"
          description={query.error.message}
          onRetry={() => void query.refetch()}
        />
      ) : query.isPending ? (
        <div className="g3">
          {[0, 1, 2].map((i) => (
            <Skeleton key={i} className="h-[420px] rounded-[20px]" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          mascot="waiting"
          title="No proposals yet"
          description="Builders' offers will appear here."
        />
      ) : (
        <div className="g3" style={{ alignItems: "stretch" }}>
          {items.map((p) => {
            const isBest = p.id === best?.id;
            const name = shortNameOf(p.builder.user.displayName);
            const first = p.builder.user.displayName.split(/\s+/)[0];
            const canSelect = p.status === "SUBMITTED" && user?.role === "CLIENT";
            return (
              <article key={p.id} className={cn("cp rise", isBest && "sel")} aria-label={name}>
                {isBest && (
                  <span className="cp-best">
                    <Award aria-hidden width={13} height={13} />
                    Top rated
                  </span>
                )}
                {p.status !== "SUBMITTED" && (
                  <span className="cp-status">
                    <StatusPill status={p.status} />
                  </span>
                )}
                <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                  <Avatar name={p.builder.user.displayName} id={p.builder.user.id} size={44} />
                  <div>
                    <Link
                      to={`/builders/${p.builder.user.id}`}
                      style={{
                        fontSize: 17,
                        fontWeight: 650,
                        color: "var(--ink)",
                        textDecoration: "none",
                      }}
                    >
                      {name}
                    </Link>
                    <div className="stars2">
                      {stars(p.builder.ratingAvg)}{" "}
                      <span style={{ color: "#716a64", fontSize: 13 }}>
                        {p.builder.ratingAvg.toFixed(1)} · {p.builder.ratingCount}
                      </span>
                    </div>
                  </div>
                </div>
                <Cents className="bigm" cents={p.priceCents} />
                <div className="kv">
                  <span>Delivery</span>
                  <b>{p.estimatedDays} days</b>
                </div>
                <div className="kv">
                  <span>Focus</span>
                  <b>{p.builder.headline}</b>
                </div>
                <div className="kv">
                  <span>Sent</span>
                  <b>{formatShortDate(p.createdAt)}</b>
                </div>
                <div className="cp-q">“{p.coverLetter}”</div>
                {canSelect && (
                  <button
                    type="button"
                    className={cn("btn", isBest ? "btn-primary" : "btn-sec")}
                    style={{ height: 46 }}
                    onClick={() => {
                      select.reset();
                      setSelected(p);
                    }}
                  >
                    Hire {first}
                    {isBest ? ` · hold ${formatCents(p.priceCents).replace(/\.00$/, "")}` : ""}
                  </button>
                )}
              </article>
            );
          })}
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

      <ConfirmDialog
        open={selected !== null}
        onOpenChange={(open) => {
          if (!open) setSelected(null);
        }}
        title="Select this builder?"
        description={
          selected
            ? `${formatCents(selected.priceCents)} will be held in escrow for ${selected.builder.user.displayName}. Other open proposals will be rejected.`
            : ""
        }
        confirmLabel="Select and hold payment"
        cancelLabel="Keep comparing"
        tone="money"
        pending={select.isPending}
        onConfirm={() => void confirm()}
      />
    </Page>
  );
}
