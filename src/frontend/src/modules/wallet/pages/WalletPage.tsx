import { ReceiptText } from "lucide-react";
import { useState } from "react";
import { useSearchParams } from "react-router";

import { errorStateFor } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatDateTime } from "@/shared/lib/dates";
import { Button, Card, ErrorState, List, MoneyText, Page, PageHeader, Skeleton } from "@/shared/ui";

import { TRANSACTIONS_PAGE_SIZE, useTransactions, useWallet, type Transaction } from "../api";
import { TopUpDialog } from "../components/TopUpDialog";

function pageFromQuery(value: string | null): number {
  const page = Number(value);
  return Number.isInteger(page) && page > 0 ? page : 1;
}

function AmountCard({ title, cents, note }: { title: string; cents?: number; note: string }) {
  return (
    <Card title={title} meta={note}>
      {cents === undefined ? (
        <Skeleton className="h-8 w-40" />
      ) : (
        <MoneyText cents={cents} size="lg" />
      )}
    </Card>
  );
}

function TransactionRow({ transaction }: { transaction: Transaction }) {
  return (
    <Card as="article">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex min-w-0 flex-col gap-1">
          <p className="text-body text-ink">{transaction.description}</p>
          <p className="text-body-sm text-ink-muted">{formatDateTime(transaction.createdAt)}</p>
        </div>
        <div className="flex flex-col items-end gap-1">
          <MoneyText cents={transaction.amountCents} signed />
          <span className="text-body-sm text-ink-muted">
            Balance <MoneyText cents={transaction.balanceAfterCents} />
          </span>
        </div>
      </div>
    </Card>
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

  return (
    <Page>
      <PageHeader
        title="Wallet"
        description={
          isClient
            ? "Your simulated balance pays for projects and for the answers of your hosted agents."
            : "Payments for your approved projects arrive here."
        }
        actions={
          isClient && (
            <Button variant="money" onClick={() => setTopUpOpen(true)}>
              Top up
            </Button>
          )
        }
      />

      {wallet.isError ? (
        <ErrorState
          {...errorStateFor("We could not load your wallet", wallet.error)}
          onRetry={() => void wallet.refetch()}
        />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          <AmountCard
            title="Balance"
            cents={wallet.data?.balanceCents}
            note="Money you can use now."
          />
          {isClient && (
            <AmountCard
              title="Held in escrow"
              cents={wallet.data?.heldCents}
              note="Paid into escrow for projects in progress."
            />
          )}
        </div>
      )}

      <section className="flex flex-col gap-3" aria-labelledby="wallet-history">
        <h2 id="wallet-history" className="text-title text-ink">
          Transaction history
        </h2>
        <List
          label="Transactions"
          items={transactions.data?.data}
          getKey={(item) => item.id}
          renderItem={(item) => <TransactionRow transaction={item} />}
          isLoading={transactions.isFetching}
          error={
            transactions.isError
              ? errorStateFor("We could not load your transactions", transactions.error)
              : null
          }
          onRetry={() => void transactions.refetch()}
          empty={{
            icon: <ReceiptText />,
            title: "No transactions yet",
            description: isClient
              ? "Top up your wallet to start hiring builders."
              : "Payments appear here when a client approves your work.",
          }}
          pagination={
            transactions.data && {
              page,
              pageSize: TRANSACTIONS_PAGE_SIZE,
              total: transactions.data.meta.totalItems,
              onChange: (next) => setSearchParams({ page: String(next) }),
            }
          }
        />
      </section>

      {isClient && <TopUpDialog open={isTopUpOpen} onOpenChange={setTopUpOpen} />}
    </Page>
  );
}
