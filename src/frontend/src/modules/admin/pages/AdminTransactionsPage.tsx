import { Banknote, List } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { Link, useSearchParams } from "react-router";

import { errorStateFor } from "@/shared/api/errors";
import { formatShortDate } from "@/shared/lib/dates";
import { cn } from "@/shared/lib/utils";
import {
  Badge,
  Cents,
  EmptyState,
  ErrorState,
  FactPill,
  Page,
  ScreenHeader,
  Skeleton,
  Tip,
  dollars,
  type BadgeKind,
} from "@/shared/ui";

import { useAdminTransactions, type TransactionType } from "../api";
import "./admin-transactions.css";

const PAGE_SIZE = 20;

const TRANSACTION_TYPES: TransactionType[] = [
  "TOPUP",
  "ESCROW_HOLD",
  "ESCROW_RELEASE",
  "ESCROW_REFUND",
  "PLATFORM_FEE",
  "USAGE_CHARGE",
  "USAGE_REVENUE",
];

const TYPE_META: Record<TransactionType, { label: string; badge: [BadgeKind, string] }> = {
  TOPUP: { label: "Top-up", badge: ["ok", "Completed"] },
  ESCROW_HOLD: { label: "Escrow hold", badge: ["hold", "On hold"] },
  ESCROW_RELEASE: { label: "Escrow release", badge: ["ok", "Released"] },
  ESCROW_REFUND: { label: "Escrow refund", badge: ["neu", "Refunded"] },
  PLATFORM_FEE: { label: "Service fee", badge: ["ok", "Paid"] },
  USAGE_CHARGE: { label: "Usage charge", badge: ["neu", "Paid"] },
  USAGE_REVENUE: { label: "Usage revenue", badge: ["ok", "Earned"] },
};

function pageParam(value: string | null): number {
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : 1;
}

function typeParam(value: string | null): TransactionType | undefined {
  return TRANSACTION_TYPES.includes(value as TransactionType)
    ? (value as TransactionType)
    : undefined;
}

function SignedAmount({ cents }: { cents: number }) {
  return (
    <span className={cn("money", cents > 0 && "at-plus")}>
      {cents > 0 ? "+" : ""}
      <Cents cents={cents} />
    </span>
  );
}

export function AdminTransactionsPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  const type = typeParam(searchParams.get("type"));
  const userId = searchParams.get("userId")?.trim() ?? "";
  const projectId = searchParams.get("projectId")?.trim() ?? "";
  const page = pageParam(searchParams.get("page"));

  const [userInput, setUserInput] = useState(userId);
  const [projectInput, setProjectInput] = useState(projectId);

  useEffect(() => {
    setUserInput(userId);
  }, [userId]);

  useEffect(() => {
    setProjectInput(projectId);
  }, [projectId]);

  const query = useAdminTransactions({
    page,
    pageSize: PAGE_SIZE,
    ...(type ? { type } : {}),
    ...(userId ? { userId } : {}),
    ...(projectId ? { projectId } : {}),
  });

  function setParams(changes: Record<string, string | undefined>, keepPage = false) {
    const next = new URLSearchParams(searchParams);
    for (const [name, value] of Object.entries(changes)) {
      if (value) next.set(name, value);
      else next.delete(name);
    }
    if (!keepPage) next.delete("page");
    setSearchParams(next);
  }

  function handleFilterSubmit(e: FormEvent) {
    e.preventDefault();
    setParams({
      userId: userInput.trim() || undefined,
      projectId: projectInput.trim() || undefined,
    });
  }

  function clearFilters() {
    setUserInput("");
    setProjectInput("");
    setParams({ type: undefined, userId: undefined, projectId: undefined });
  }

  const items = query.data?.data ?? [];
  const meta = query.data?.meta;
  const total = meta?.totalItems ?? 0;
  const hasFilters = Boolean(type || userId || projectId);

  const creditsOnPage = items
    .filter((t) => t.amountCents > 0)
    .reduce((sum, t) => sum + t.amountCents, 0);
  const debitsOnPage = items
    .filter((t) => t.amountCents < 0)
    .reduce((sum, t) => sum + Math.abs(t.amountCents), 0);
  const platformOnPage = items
    .filter((t) => t.type === "PLATFORM_FEE" || (!t.user && t.type === "USAGE_REVENUE"))
    .reduce((sum, t) => sum + Math.max(t.amountCents, 0), 0);

  const maxStat = Math.max(creditsOnPage, debitsOnPage, platformOnPage, 1);
  const barWidth = (cents: number) => `${Math.min(100, Math.round((cents / maxStat) * 100))}%`;

  return (
    <Page width="wide" className="pg-admintransactions">
      <ScreenHeader
        title="Transactions"
        facts={
          <>
            <FactPill icon={List}>
              {total.toLocaleString("en-US")} {total === 1 ? "transaction" : "transactions"}
            </FactPill>
            {platformOnPage > 0 && (
              <FactPill icon={Banknote}>{dollars(platformOnPage)} fees on page</FactPill>
            )}
          </>
        }
        tip={
          platformOnPage > 0 ? (
            <Tip mood="happy" fh={52}>
              Fees on this page: <b>{dollars(platformOnPage)}</b>.
            </Tip>
          ) : !query.isPending ? (
            <Tip mood="idle" fh={52}>
              <b>{total.toLocaleString("en-US")}</b> {total === 1 ? "movement" : "movements"}{" "}
              recorded.
            </Tip>
          ) : undefined
        }
      />

      <div className="g3">
        <div className="card pad stat">
          <span>Credits on page</span>
          <b>
            <Cents cents={creditsOnPage} />
          </b>
          <div className="prog t" aria-hidden>
            <i style={{ width: barWidth(creditsOnPage) }} />
          </div>
        </div>
        <div className="card pad stat">
          <span>Debits on page</span>
          <b>
            <Cents cents={debitsOnPage} />
          </b>
          <div className="prog" aria-hidden>
            <i style={{ width: barWidth(debitsOnPage) }} />
          </div>
        </div>
        <div className="card pad stat">
          <span>Service fees on page</span>
          <b>
            <Cents cents={platformOnPage} />
          </b>
          <div className="prog t" aria-hidden>
            <i style={{ width: barWidth(platformOnPage) }} />
          </div>
        </div>
      </div>

      <form aria-label="Filter transactions" className="at-filters" onSubmit={handleFilterSubmit}>
        <div className="at-field">
          <label htmlFor="at-type" className="lbl">
            Type
          </label>
          <select
            id="at-type"
            className="at-select"
            value={type ?? ""}
            onChange={(e) => setParams({ type: typeParam(e.target.value) })}
          >
            <option value="">All types</option>
            {TRANSACTION_TYPES.map((t) => (
              <option key={t} value={t}>
                {TYPE_META[t].label}
              </option>
            ))}
          </select>
        </div>

        <div className="at-field">
          <label htmlFor="at-user" className="lbl">
            User
          </label>
          <input
            id="at-user"
            className="at-input"
            placeholder="User ID"
            value={userInput}
            onChange={(e) => setUserInput(e.target.value)}
          />
        </div>

        <div className="at-field">
          <label htmlFor="at-project" className="lbl">
            Project
          </label>
          <input
            id="at-project"
            className="at-input"
            placeholder="Project ID"
            value={projectInput}
            onChange={(e) => setProjectInput(e.target.value)}
          />
        </div>

        <div className="at-filter-acts">
          <button type="submit" className="btn btn-primary">
            Apply filters
          </button>
          {hasFilters && (
            <button type="button" className="btn btn-sec" onClick={clearFilters}>
              Clear filters
            </button>
          )}
        </div>
      </form>

      {query.isError ? (
        <ErrorState
          {...errorStateFor("We could not load transactions", query.error)}
          onRetry={() => void query.refetch()}
        />
      ) : query.isPending ? (
        <div className="card pad">
          <Skeleton className="h-48" />
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          title={hasFilters ? "No transactions match" : "No transactions yet"}
          description={
            hasFilters
              ? "Try clearing one or more filters to view all wallet movements."
              : "Wallet movements across clients, builders, and the platform appear here."
          }
          action={
            hasFilters ? (
              <button type="button" className="btn btn-sec" onClick={clearFilters}>
                Clear filters
              </button>
            ) : undefined
          }
        />
      ) : (
        <section className="card" style={{ overflow: "hidden" }}>
          <div className="tablebox">
            <table aria-label="Transactions">
              <thead>
                <tr>
                  <th scope="col">Date</th>
                  <th scope="col">What</th>
                  <th scope="col">Who</th>
                  <th scope="col">Project</th>
                  <th scope="col">Status</th>
                  <th scope="col" className="r">
                    Amount
                  </th>
                  <th scope="col" className="r">
                    Balance after
                  </th>
                </tr>
              </thead>
              <tbody>
                {items.map((tx, i) => {
                  const metaInfo = TYPE_META[tx.type];
                  return (
                    <tr key={tx.id} style={{ animationDelay: `${i * 0.04}s` }}>
                      <td className="num">{formatShortDate(tx.createdAt)}</td>
                      <td>
                        <div className="at-what">
                          <span className="at-what-title">{tx.description || metaInfo.label}</span>
                          {tx.description && tx.description !== metaInfo.label && (
                            <span className="at-what-sub">{metaInfo.label}</span>
                          )}
                        </div>
                      </td>
                      <td>
                        {tx.user ? (
                          <button
                            type="button"
                            className="at-user-btn"
                            title={`Filter by ${tx.user.displayName}`}
                            onClick={() => setParams({ userId: tx.user?.id })}
                          >
                            {tx.user.displayName}
                          </button>
                        ) : (
                          <span className="at-platform">Platform</span>
                        )}
                      </td>
                      <td>
                        {tx.projectId ? (
                          <Link
                            to={`/projects/${tx.projectId}`}
                            className="at-project-link"
                            title={tx.projectId}
                          >
                            {tx.projectId.slice(0, 8)}…
                          </Link>
                        ) : (
                          "—"
                        )}
                      </td>
                      <td>
                        <Badge kind={metaInfo.badge[0]}>{metaInfo.badge[1]}</Badge>
                      </td>
                      <td className="r">
                        <SignedAmount cents={tx.amountCents} />
                      </td>
                      <td className="r">
                        <span className="money at-bal">
                          <Cents cents={tx.balanceAfterCents} />
                        </span>
                      </td>
                    </tr>
                  );
                })}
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
    </Page>
  );
}
