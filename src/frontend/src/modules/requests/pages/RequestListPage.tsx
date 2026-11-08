import {
  Check,
  FileText,
  Inbox,
  Layers,
  MessageSquare,
  Plus,
  Send,
  Users,
  Wallet,
  type LucideIcon,
} from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";

import { errorStateFor } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatShortDate } from "@/shared/lib/dates";
import { cn } from "@/shared/lib/utils";
import {
  Badge,
  EmptyState,
  ErrorState,
  FactPill,
  Page,
  ScreenHeader,
  ScreenTabs,
  Skeleton,
  Tip,
  dollars,
  type BadgeKind,
} from "@/shared/ui";

import { useRequests, type RequestRecord, type RequestStatus } from "../api";
import "./request-list.css";

const PAGE_SIZE = 20;

function pageParam(value: string | null): number {
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : 1;
}

function numberParam(value: string | null): number | null {
  if (!value) return null;
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed >= 0 ? parsed : null;
}

function statusParam(value: string | null): RequestStatus | undefined {
  return value === "DRAFT" || value === "PUBLISHED" || value === "ASSIGNED" || value === "CANCELLED"
    ? value
    : undefined;
}

/** One list for both roles: clients see their own requests, builders browse published ones. */
export function RequestListPage() {
  const { user } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const isBuilder = user?.role === "BUILDER";

  const status = statusParam(searchParams.get("status"));
  const keyword = searchParams.get("q") ?? "";
  const minBudget = numberParam(searchParams.get("minBudgetCents"));
  const maxBudget = numberParam(searchParams.get("maxBudgetCents"));
  const page = pageParam(searchParams.get("page"));

  const query = useRequests({
    page,
    pageSize: PAGE_SIZE,
    ...(status ? { status } : {}),
    ...(keyword ? { q: keyword } : {}),
    ...(minBudget !== null ? { minBudgetCents: minBudget } : {}),
    ...(maxBudget !== null ? { maxBudgetCents: maxBudget } : {}),
    // Clients see their newest requests first, so a new draft is not pushed below published ones.
    sort: isBuilder ? "-publishedAt" : "-createdAt",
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

  const shared = {
    items: query.data?.data,
    meta: query.data?.meta,
    loading: query.isPending,
    error: query.error ? errorStateFor("We could not load requests", query.error) : null,
    retry: () => void query.refetch(),
    keyword,
    clearKeyword: () => setParams({ q: undefined }),
    goToPage: (p: number) => setParams({ page: p > 1 ? String(p) : undefined }, true),
  };

  return isBuilder ? (
    <FindWork
      {...shared}
      minBudget={minBudget}
      maxBudget={maxBudget}
      setBudget={(min, max) =>
        setParams({
          minBudgetCents: min !== null ? String(min) : undefined,
          maxBudgetCents: max !== null ? String(max) : undefined,
        })
      }
    />
  ) : (
    <MyRequests {...shared} status={status} setStatus={(s) => setParams({ status: s })} />
  );
}

interface ListProps {
  items: RequestRecord[] | undefined;
  meta: { page: number; pageSize: number; totalItems: number; totalPages: number } | undefined;
  loading: boolean;
  error: ReturnType<typeof errorStateFor> | null;
  retry: () => void;
  keyword: string;
  clearKeyword: () => void;
  goToPage: (page: number) => void;
}

function Pager({ meta, goToPage }: Pick<ListProps, "meta" | "goToPage">) {
  if (!meta || meta.totalPages <= 1) return null;
  const from = (meta.page - 1) * meta.pageSize + 1;
  const to = Math.min(meta.totalItems, meta.page * meta.pageSize);
  return (
    <div className="pager">
      <span>
        {from}–{to} of {meta.totalItems}
      </span>
      {meta.totalPages > 1 && (
        <span style={{ display: "flex", gap: 6 }}>
          <button
            type="button"
            className="btn btn-sec"
            disabled={meta.page <= 1}
            onClick={() => goToPage(meta.page - 1)}
          >
            Previous
          </button>
          <button
            type="button"
            className="btn btn-sec"
            disabled={meta.page >= meta.totalPages}
            onClick={() => goToPage(meta.page + 1)}
          >
            Next
          </button>
        </span>
      )}
    </div>
  );
}

function KeywordFact({ keyword, clear }: { keyword: string; clear: () => void }) {
  if (!keyword) return null;
  return (
    <button type="button" className="fact" onClick={clear} aria-label={`Clear search ${keyword}`}>
      “{keyword}” ×
    </button>
  );
}

/* ---------------- Client: My requests ---------------- */

const CLIENT_TABS: { label: string; status?: RequestStatus }[] = [
  { label: "All" },
  { label: "Open", status: "PUBLISHED" },
  { label: "Drafts", status: "DRAFT" },
  { label: "Hired", status: "ASSIGNED" },
  { label: "Cancelled", status: "CANCELLED" },
];

const ROW: Record<
  RequestStatus,
  { icon: LucideIcon; kind: BadgeKind; label: (r: RequestRecord) => string }
> = {
  PUBLISHED: {
    icon: MessageSquare,
    kind: "wait",
    label: (r) => (r.proposalCount > 0 ? "Choosing a builder" : "Waiting for proposals"),
  },
  DRAFT: { icon: Layers, kind: "neu", label: () => "Draft" },
  ASSIGNED: { icon: Users, kind: "ok", label: () => "Builder hired" },
  CANCELLED: { icon: FileText, kind: "neu", label: () => "Cancelled" },
};

function rowMeta(r: RequestRecord): string {
  const due = r.deadline ? ` · due ${formatShortDate(r.deadline)}` : "";
  if (r.status === "DRAFT")
    return (r.brief ? "Draft · brief ready" : "Draft · answer the questions") + due;
  if (r.status === "CANCELLED") return "Cancelled";
  const n = r.proposalCount;
  return `${n} ${n === 1 ? "proposal" : "proposals"}${due}`;
}

function rowAction(r: RequestRecord): { label: string; to: string } {
  if (r.status === "PUBLISHED" && r.proposalCount > 0)
    return { label: "Compare", to: `/requests/${r.id}/proposals` };
  if (r.status === "DRAFT")
    return { label: r.brief ? "Publish" : "Continue", to: `/requests/${r.id}` };
  return { label: "Open", to: `/requests/${r.id}` };
}

function MyRequests({
  items,
  meta,
  loading,
  error,
  retry,
  keyword,
  clearKeyword,
  goToPage,
  status,
  setStatus,
}: ListProps & { status?: RequestStatus; setStatus: (s?: RequestStatus) => void }) {
  const total = meta?.totalItems ?? 0;
  const waiting = (items ?? []).filter((r) => r.status === "PUBLISHED" && r.proposalCount > 0);
  const proposals = waiting.reduce((n, r) => n + r.proposalCount, 0);
  const top = waiting[0];
  const stage = (items ?? []).some((r) => r.status === "ASSIGNED")
    ? 2
    : (items ?? []).some((r) => r.status === "PUBLISHED")
      ? 1
      : 0;

  return (
    <Page>
      <ScreenHeader
        title="My requests"
        facts={
          <>
            <FactPill icon={Inbox}>
              {total} {total === 1 ? "request" : "requests"}
            </FactPill>
            {proposals > 0 && (
              <FactPill icon={Send}>
                {proposals} {proposals === 1 ? "proposal" : "proposals"} to review
              </FactPill>
            )}
            <KeywordFact keyword={keyword} clear={clearKeyword} />
          </>
        }
        tip={
          top ? (
            <Tip mood="happy">
              <b>
                {top.proposalCount} {top.proposalCount === 1 ? "builder" : "builders"}
              </b>{" "}
              replied to {top.title ?? "your request"}.
            </Tip>
          ) : undefined
        }
        actions={
          <Link className="btn btn-primary" to="/requests/new">
            <Plus aria-hidden width={15} height={15} />
            New request
          </Link>
        }
      />

      <ScreenTabs
        label="Filter by status"
        tabs={CLIENT_TABS.map((t) => ({
          label: t.label,
          active: t.status === status,
          onSelect: () => setStatus(t.status),
        }))}
      />

      {error ? (
        <ErrorState {...error} onRetry={retry} />
      ) : loading ? (
        <div className="card" style={{ overflow: "hidden" }}>
          {[0, 1, 2].map((i) => (
            <div key={i} className="li">
              <Skeleton className="size-10 rounded-xl" />
              <Skeleton className="h-10 flex-1" />
            </div>
          ))}
        </div>
      ) : !items || items.length === 0 ? (
        <EmptyState
          title={keyword || status ? "No requests match" : "No requests yet"}
          description="Describe your need and the AI will turn it into a project brief."
          action={
            <Link className="btn btn-primary" to="/requests/new">
              New request
            </Link>
          }
        />
      ) : (
        <section className="card" style={{ overflow: "hidden" }} aria-label="My requests">
          {items.map((r, i) => {
            const row = ROW[r.status];
            const action = rowAction(r);
            return (
              <article key={r.id} className={cn("li rise", `d${Math.min(i + 1, 4)}`)}>
                <span className="rqi">
                  <row.icon aria-hidden width={18} height={18} />
                </span>
                <div className="t">
                  <b>
                    <Link to={`/requests/${r.id}`} className="rq-link">
                      {r.title ?? "Untitled draft"}
                    </Link>
                  </b>
                  <span>{rowMeta(r)}</span>
                </div>
                <Badge kind={row.kind}>{row.label(r)}</Badge>
                <span className="money" style={{ width: 90, textAlign: "right" }}>
                  {r.budgetCents !== null ? dollars(r.budgetCents) : "—"}
                </span>
                <Link className="btn btn-sec" to={action.to} style={{ width: 104 }}>
                  {action.label}
                </Link>
              </article>
            );
          })}
          <Pager meta={meta} goToPage={goToPage} />
        </section>
      )}

      <div className="flowrow rise d4" aria-label="How a request moves">
        {[
          { label: "Describe", icon: Check },
          { label: "Choose a builder", icon: Users },
          { label: "Try it", icon: MessageSquare },
          { label: "Approve", icon: Wallet },
        ].map((s, i) => (
          <span key={s.label} style={{ display: "contents" }}>
            {i > 0 && <i />}
            <div className={cn("fr-i", i < stage && "done", i === stage && "cur")}>
              {i < stage ? (
                <Check aria-hidden width={14} height={14} />
              ) : (
                <s.icon aria-hidden width={14} height={14} />
              )}
              {s.label}
            </div>
          </span>
        ))}
      </div>
    </Page>
  );
}

/* ---------------- Builder: Find work ---------------- */

const BUDGETS: { label: string; min: number | null; max: number | null }[] = [
  { label: "Any budget", min: null, max: null },
  { label: "Under $1,000", min: null, max: 100000 },
  { label: "$1,000+", min: 100000, max: null },
  { label: "$2,000+", min: 200000, max: null },
];

const LOGO_COLORS = [
  ["#fdeee4", "#a3370a"],
  ["#e6eefb", "#1e4f9c"],
  ["#e7f5ec", "#166534"],
  ["#f3e8fb", "#6b2fa0"],
  ["#fdf3d7", "#854d0e"],
  ["#e3f3f0", "#0b6159"],
] as const;

function logoFor(name: string) {
  const ini = name
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase())
    .join("");
  let h = 0;
  for (const ch of name) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  const [bg, fg] = LOGO_COLORS[h % LOGO_COLORS.length] ?? LOGO_COLORS[0];
  return { ini, bg, fg };
}

function FindWork({
  items,
  meta,
  loading,
  error,
  retry,
  keyword,
  clearKeyword,
  goToPage,
  minBudget,
  maxBudget,
  setBudget,
}: ListProps & {
  minBudget: number | null;
  maxBudget: number | null;
  setBudget: (min: number | null, max: number | null) => void;
}) {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const selected = items?.find((r) => r.id === selectedId) ?? items?.[0];
  useEffect(() => setSelectedId(null), [items]);
  const best = items?.reduce<RequestRecord | undefined>(
    (b, r) => ((r.budgetCents ?? 0) > (b?.budgetCents ?? 0) ? r : b),
    undefined,
  );
  const total = meta?.totalItems ?? 0;

  return (
    <Page>
      <div className="content-fw">
        <div className="listcol">
          <ScreenHeader
            title="Find work"
            facts={
              <>
                <FactPill>
                  <i className="live-dot" />
                  {total} open {total === 1 ? "request" : "requests"}
                </FactPill>
                <KeywordFact keyword={keyword} clear={clearKeyword} />
              </>
            }
            tip={
              best && best.budgetCents ? (
                <Tip mood="idle">
                  <b>
                    {total} open {total === 1 ? "job" : "jobs"}
                  </b>
                  . {best.title ?? "One request"} pays best.
                </Tip>
              ) : undefined
            }
          />

          <div
            style={{ display: "flex", flexWrap: "wrap", gap: 8 }}
            role="group"
            aria-label="Budget"
          >
            {BUDGETS.map((b) => {
              const on = b.min === minBudget && b.max === maxBudget;
              return (
                <button
                  key={b.label}
                  type="button"
                  className={cn("chip", on && "on")}
                  aria-pressed={on}
                  onClick={() => setBudget(b.min, b.max)}
                >
                  {b.label}
                </button>
              );
            })}
          </div>

          {error ? (
            <ErrorState {...error} onRetry={retry} />
          ) : loading ? (
            <Skeleton className="h-[420px] rounded-xl" />
          ) : !items || items.length === 0 ? (
            <EmptyState
              title="No published requests match"
              description="Try a different keyword or budget."
            />
          ) : (
            <section
              className="card"
              style={{ overflow: "hidden" }}
              aria-label="Published requests"
            >
              <div className="tablebox">
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Request</th>
                      <th scope="col">Client</th>
                      <th scope="col" className="r">
                        Budget
                      </th>
                      <th scope="col" className="r">
                        Due
                      </th>
                      <th scope="col" className="r">
                        Proposals
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {items.map((r, i) => {
                      const logo = logoFor(r.client.displayName);
                      return (
                        <tr
                          key={r.id}
                          className={cn(r.id === selected?.id && "sel")}
                          style={{ animationDelay: `${i * 0.04}s` }}
                          onClick={() => setSelectedId(r.id)}
                        >
                          <td>
                            <div className="co">
                              <span
                                className="logo"
                                style={{ background: logo.bg, color: logo.fg }}
                              >
                                {logo.ini}
                              </span>
                              <Link
                                className="t"
                                to={`/requests/${r.id}`}
                                onClick={(e) => e.stopPropagation()}
                              >
                                {r.title ?? "Untitled request"}
                              </Link>
                            </div>
                          </td>
                          <td className="cli">{r.client.displayName}</td>
                          <td className="r">
                            <span className="amt num">
                              {r.budgetCents !== null ? dollars(r.budgetCents) : "—"}
                            </span>
                          </td>
                          <td className="r num">
                            {r.deadline ? formatShortDate(r.deadline) : "—"}
                          </td>
                          <td className="r num">{r.proposalCount}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              <Pager meta={meta} goToPage={goToPage} />
            </section>
          )}
        </div>

        {selected && <QuickView request={selected} />}
      </div>
    </Page>
  );
}

function QuickView({ request: r }: { request: RequestRecord }) {
  const logo = logoFor(r.client.displayName);
  return (
    <aside className="card quick" aria-label="Request details">
      <div className="q-head">
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <span
            className="logo"
            style={{
              width: 44,
              height: 44,
              borderRadius: 12,
              fontSize: 15,
              background: logo.bg,
              color: logo.fg,
            }}
          >
            {logo.ini}
          </span>
          <div>
            <div
              style={{ fontSize: 18, lineHeight: "24px", fontWeight: 600, letterSpacing: "-.02em" }}
            >
              {r.title ?? "Untitled request"}
            </div>
            <div className="facts-row" style={{ marginTop: 6 }}>
              <span className="fact">{r.client.displayName}</span>
            </div>
          </div>
        </div>
      </div>
      <div className="q-body">
        <div className="facts">
          <div>
            <span>Budget</span>
            <b className="num">{r.budgetCents !== null ? dollars(r.budgetCents) : "—"}</b>
          </div>
          <div>
            <span>Due</span>
            <b className="num">{r.deadline ? formatShortDate(r.deadline) : "—"}</b>
          </div>
          <div>
            <span>Proposals</span>
            <b className="num">{r.proposalCount}</b>
          </div>
          <div>
            <span>Published</span>
            <b className="num">{r.publishedAt ? formatShortDate(r.publishedAt) : "—"}</b>
          </div>
        </div>
        <div>
          <p className="h3">What they need</p>
          <p>{r.brief?.goal ?? r.description}</p>
        </div>
        {r.brief?.scope && (
          <div>
            <p className="h3">Scope</p>
            <ul className="check">
              {r.brief.scope
                .split(/(?<=\.)\s+/)
                .filter(Boolean)
                .map((line) => (
                  <li key={line}>
                    <Check aria-hidden width={14} height={14} />
                    {line}
                  </li>
                ))}
            </ul>
          </div>
        )}
        {r.brief && r.brief.sampleQuestions.length > 0 && (
          <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
            <p className="h3">Customers ask</p>
            {r.brief.sampleQuestions.slice(0, 3).map((q) => (
              <div key={q} className="q">
                “{q}”
              </div>
            ))}
          </div>
        )}
      </div>
      <div className="q-foot">
        <Link className="btn btn-primary" to={`/requests/${r.id}/propose`} style={{ flex: 1 }}>
          Send a proposal
        </Link>
        <Link className="btn btn-sec" to={`/requests/${r.id}`}>
          Details
        </Link>
      </div>
    </aside>
  );
}
