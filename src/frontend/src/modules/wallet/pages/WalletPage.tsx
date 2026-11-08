import {
  ArrowDownLeft,
  ArrowUpRight,
  Banknote,
  Lock,
  MessageSquare,
  Plus,
  RotateCcw,
  type LucideIcon,
} from "lucide-react";
import { useState } from "react";
import { useSearchParams } from "react-router";

import { errorStateFor } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatShortDate } from "@/shared/lib/dates";
import { cn } from "@/shared/lib/utils";
import {
  Badge,
  EmptyState,
  ErrorState,
  ScreenHeader,
  Skeleton,
  Tip,
  dollars,
  type BadgeKind,
} from "@/shared/ui";

import { useTransactions, useWallet, type Transaction } from "../api";
import { TopUpDialog } from "../components/TopUpDialog";
import "./wallet.css";

function pageFromQuery(value: string | null): number {
  const page = Number(value);
  return Number.isInteger(page) && page > 0 ? page : 1;
}

function Money({
  cents,
  signed,
  className,
}: {
  cents: number;
  signed?: boolean;
  className?: string;
}) {
  const text = (Math.abs(cents) / 100).toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  const [whole, frac] = text.split(".");
  const sign = signed ? (cents > 0 ? "+" : cents < 0 ? "−" : "") : cents < 0 ? "−" : "";
  return (
    <span className={cn("num", className)}>
      {sign}${whole}
      <span className="cents">.{frac}</span>
    </span>
  );
}

const TYPE: Record<
  Transaction["type"],
  { label: string; icon: LucideIcon; bg: string; fg: string; badge: [BadgeKind, string] }
> = {
  TOPUP: {
    label: "Top-up",
    icon: Plus,
    bg: "var(--teal-tint)",
    fg: "var(--teal)",
    badge: ["ok", "Completed"],
  },
  ESCROW_HOLD: {
    label: "Escrow",
    icon: Lock,
    bg: "#fdeee4",
    fg: "#c2410c",
    badge: ["hold", "On hold"],
  },
  ESCROW_RELEASE: {
    label: "Released",
    icon: ArrowUpRight,
    bg: "#e7f5ec",
    fg: "#166534",
    badge: ["ok", "Released"],
  },
  PLATFORM_FEE: {
    label: "Service fee",
    icon: Banknote,
    bg: "#f5f5f4",
    fg: "#57534e",
    badge: ["neu", "Paid"],
  },
  ESCROW_REFUND: {
    label: "Refund",
    icon: RotateCcw,
    bg: "var(--teal-tint)",
    fg: "var(--teal)",
    badge: ["neu", "Refunded"],
  },
  USAGE_CHARGE: {
    label: "Answers",
    icon: MessageSquare,
    bg: "#fdeee4",
    fg: "#c2410c",
    badge: ["neu", "Paid"],
  },
  USAGE_REVENUE: {
    label: "Answers earned",
    icon: ArrowDownLeft,
    bg: "#e7f5ec",
    fg: "#166534",
    badge: ["ok", "Earned"],
  },
};

type Filter = "all" | "in" | "out";

/** Balance after each transaction, oldest first, ending at today's balance. */
function BalanceChart({ points }: { points: { cents: number; at: string }[] }) {
  if (points.length < 2) return null;
  const W = 640;
  const H = 150;
  const max = Math.max(...points.map((p) => p.cents), 1);
  const min = Math.min(...points.map((p) => p.cents), 0);
  const xy = points.map((p, i) => [
    (i / (points.length - 1)) * W,
    H - 10 - ((p.cents - min) / (max - min || 1)) * (H - 30),
  ]);
  const line = xy.map(([x, y], i) => `${i ? "L" : "M"}${x?.toFixed(1)},${y?.toFixed(1)}`).join(" ");
  const last = points.at(-1);
  return (
    <div
      className="chart"
      role="img"
      aria-label={`Balance over the last ${points.length} transactions`}
    >
      <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none">
        <defs>
          <linearGradient id="lineT" x1="0" x2="1">
            <stop offset="0" stopColor="#5eead4" />
            <stop offset="1" stopColor="#0f766e" />
          </linearGradient>
          <linearGradient id="areaT" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#14b8a6" stopOpacity=".22" />
            <stop offset="1" stopColor="#14b8a6" stopOpacity="0" />
          </linearGradient>
        </defs>
        <path className="area" d={`${line} L${W},${H} L0,${H} Z`} fill="url(#areaT)" />
        <path className="line" d={line} />
      </svg>
      {last && (
        <div className="tip">
          <b>
            <Money cents={last.cents} />
          </b>{" "}
          · {formatShortDate(last.at)}
        </div>
      )}
    </div>
  );
}

export function WalletPage() {
  const { user } = useAuth();
  const isClient = user?.role === "CLIENT";
  const [searchParams, setSearchParams] = useSearchParams();
  const page = pageFromQuery(searchParams.get("page"));
  const wallet = useWallet();
  const transactions = useTransactions(page);
  const [isTopUpOpen, setTopUpOpen] = useState(false);
  const [filter, setFilter] = useState<Filter>("all");

  const list = transactions.data?.data ?? [];
  const moneyIn = list.filter((t) => t.amountCents > 0).reduce((n, t) => n + t.amountCents, 0);
  const moneyOut = -list.filter((t) => t.amountCents < 0).reduce((n, t) => n + t.amountCents, 0);
  const byType = (types: Transaction["type"][]) =>
    list.filter((t) => types.includes(t.type)).reduce((n, t) => n + Math.abs(t.amountCents), 0);
  const answers = byType(isClient ? ["USAGE_CHARGE"] : ["USAGE_REVENUE"]);
  const projects = byType(isClient ? ["ESCROW_HOLD"] : ["ESCROW_RELEASE"]);
  const chart = [...list].reverse().map((t) => ({ cents: t.balanceAfterCents, at: t.createdAt }));
  const shown = list.filter((t) =>
    filter === "in" ? t.amountCents > 0 : filter === "out" ? t.amountCents < 0 : true,
  );
  const inShare = moneyIn + moneyOut > 0 ? (moneyIn / (moneyIn + moneyOut)) * 100 : 50;
  const meta = transactions.data?.meta;

  return (
    <main className="pg-wallet">
      <div className="body">
        <ScreenHeader
          title={isClient ? "Wallet" : "Earnings"}
          tip={
            moneyIn > 0 ? (
              <Tip mood="happy" fh={44}>
                Recently <b>+{dollars(moneyIn)}</b> came in.
              </Tip>
            ) : undefined
          }
          actions={
            isClient && (
              <button type="button" className="btn btn-money" onClick={() => setTopUpOpen(true)}>
                <Plus aria-hidden width={15} height={15} />
                Top up
              </button>
            )
          }
        />

        {wallet.isError ? (
          <ErrorState
            {...errorStateFor("We could not load your wallet", wallet.error)}
            onRetry={() => void wallet.refetch()}
          />
        ) : (
          <section className="card hero" aria-labelledby="balance-h">
            <div className="hero-l">
              <h2 id="balance-h" className="label">
                {isClient ? "Available balance" : "Balance"}
              </h2>
              {wallet.data ? (
                <div className="big">
                  <Money cents={wallet.data.balanceCents} />
                </div>
              ) : (
                <Skeleton className="mt-2 h-14 w-64" />
              )}
              <BalanceChart points={chart} />
            </div>
            <div className="hero-r">
              <span className="label">Recent activity</span>
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                <div className="kv">
                  <span>
                    <i className="dot" style={{ background: "var(--teal)" }} />
                    Money in
                  </span>
                  <Money className="amt plus" cents={moneyIn} signed />
                </div>
                <div className="kv">
                  <span>
                    <i className="dot" style={{ background: "#c8bfb0" }} />
                    Money out
                  </span>
                  <Money className="amt" cents={-moneyOut} signed />
                </div>
              </div>
              <div className="bar" aria-hidden>
                <i style={{ width: `${inShare}%`, background: "var(--teal)" }} />
                <i style={{ width: `${100 - inShare}%`, background: "#c8bfb0" }} />
              </div>
              <div style={{ height: 1, background: "var(--border)", margin: "4px 0" }} />
              <span className="label">{isClient ? "Where it went" : "Where it came from"}</span>
              {(isClient
                ? ([
                    ["Escrow for projects", byType(["ESCROW_HOLD"])],
                    ["Answers from live agents", byType(["USAGE_CHARGE"])],
                    ["Top-ups", byType(["TOPUP"])],
                    ["Refunds", byType(["ESCROW_REFUND"])],
                  ] as const)
                : ([
                    ["Approved projects", byType(["ESCROW_RELEASE"])],
                    ["Answers from live agents", byType(["USAGE_REVENUE"])],
                  ] as const)
              ).map(([label, cents]) => (
                <div key={label} className="kv">
                  <span>{label}</span>
                  <Money className="t1" cents={cents} />
                </div>
              ))}
            </div>
          </section>
        )}

        <div className="tiles">
          {isClient && (
            <section className="card stat" aria-labelledby="held-h">
              <h2 id="held-h" className="label">
                Held in escrow
              </h2>
              <div className="v">
                {wallet.data ? (
                  <Money cents={wallet.data.heldCents} />
                ) : (
                  <Skeleton className="h-8 w-32" />
                )}
              </div>
              <div className="facts-row">
                <span className="fact">
                  <Lock aria-hidden width={14} height={14} />
                  Paid when you approve
                </span>
              </div>
            </section>
          )}
          <section className="card stat" aria-labelledby="answers-h">
            <h2 id="answers-h" className="label">
              {isClient ? "Paid for answers" : "Earned from answers"}
            </h2>
            <div className="v">
              <Money cents={answers} />
            </div>
            <div className="facts-row">
              <span className="fact">
                <MessageSquare aria-hidden width={14} height={14} />
                Recent transactions
              </span>
            </div>
          </section>
          <section className="card stat" aria-labelledby="projects-h">
            <h2 id="projects-h" className="label">
              {isClient ? "Put into projects" : "Paid for projects"}
            </h2>
            <div className="v">
              <Money cents={projects} />
            </div>
            <div style={{ display: "flex", gap: 4, marginTop: 6 }} aria-hidden>
              <i
                style={{
                  flex: 6,
                  height: 10,
                  borderRadius: 999,
                  background: "linear-gradient(90deg,#f0803f,#c2410c)",
                }}
              />
              <i style={{ flex: 8, height: 10, borderRadius: 999, background: "#f0eeeb" }} />
            </div>
          </section>
        </div>

        <section className="card" aria-labelledby="tx-h" style={{ overflow: "hidden" }}>
          <div className="sec-h">
            <h2 id="tx-h">Transactions</h2>
            <div className="seg" role="group" aria-label="Filter">
              {(
                [
                  ["all", "All"],
                  ["in", "Money in"],
                  ["out", "Money out"],
                ] as const
              ).map(([value, label]) => (
                <a
                  key={value}
                  href="#"
                  className={cn(filter === value && "on")}
                  aria-pressed={filter === value}
                  onClick={(e) => {
                    e.preventDefault();
                    setFilter(value);
                  }}
                >
                  {label}
                </a>
              ))}
            </div>
          </div>
          {transactions.isError ? (
            <div className="pad">
              <ErrorState
                {...errorStateFor("We could not load your transactions", transactions.error)}
                onRetry={() => void transactions.refetch()}
              />
            </div>
          ) : transactions.isPending ? (
            <div className="pad">
              <Skeleton className="h-40" />
            </div>
          ) : list.length === 0 ? (
            <div className="pad tx-empty">
              <EmptyState
                title="No transactions yet"
                description={
                  isClient
                    ? "Top up your wallet to start hiring builders."
                    : "Payments appear here when a client approves your work."
                }
              />
            </div>
          ) : (
            <div className="tablebox">
              <table aria-labelledby="tx-h">
                <thead>
                  <tr>
                    <th scope="col">Transaction</th>
                    <th scope="col">Date</th>
                    <th scope="col">Status</th>
                    <th scope="col" className="r">
                      Amount
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {shown.map((t, i) => {
                    const type = TYPE[t.type];
                    return (
                      <tr key={t.id} style={{ animationDelay: `${i * 0.04}s` }}>
                        <td>
                          <div className="who">
                            <span className="ico" style={{ background: type.bg, color: type.fg }}>
                              <type.icon aria-hidden />
                            </span>
                            <div>
                              <div className="t1">{t.description || type.label}</div>
                            </div>
                          </div>
                        </td>
                        <td className="num">{formatShortDate(t.createdAt)}</td>
                        <td>
                          <Badge kind={type.badge[0]}>{type.badge[1]}</Badge>
                        </td>
                        <td className="r">
                          <Money
                            className={cn("amt", t.amountCents > 0 && "plus")}
                            cents={t.amountCents}
                            signed
                          />
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
          {meta && meta.totalPages > 1 && (
            <div className="pager">
              <span>
                Page {meta.page} of {meta.totalPages}
              </span>
              <span style={{ display: "flex", gap: 6 }}>
                <button
                  type="button"
                  className="btn btn-sec"
                  disabled={page <= 1}
                  onClick={() => setSearchParams({ page: String(page - 1) })}
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn btn-sec"
                  disabled={page >= meta.totalPages}
                  onClick={() => setSearchParams({ page: String(page + 1) })}
                >
                  Next
                </button>
              </span>
            </div>
          )}
        </section>

        {isClient && <TopUpDialog open={isTopUpOpen} onOpenChange={setTopUpOpen} />}
      </div>
    </main>
  );
}
