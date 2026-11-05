import { useState } from "react";

import { Button, ConfirmDialog, List, Page, PageHeader, Select } from "@/shared/ui";

import { PAGE_SIZE, useMine, useWithdrawProposal, type ProposalStatus } from "../api";
import { ProposalCard } from "../components/ProposalCard";

export function MyProposalsPage() {
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState<ProposalStatus>();
  const [withdrawId, setWithdrawId] = useState<string | null>(null);
  const query = useMine(page, status);
  const withdraw = useWithdrawProposal();
  async function confirm() {
    if (!withdrawId) return;
    try {
      await withdraw.mutateAsync(withdrawId);
      setWithdrawId(null);
    } catch {
      setWithdrawId(null);
    }
  }
  return (
    <Page>
      <PageHeader
        title="My proposals"
        description="Track offers you have sent and withdraw an offer before it is selected."
      />
      <Select
        label="Status"
        value={status ?? "ALL"}
        options={["ALL", "SUBMITTED", "ACCEPTED", "REJECTED", "WITHDRAWN"].map((value) => ({
          value,
          label: value.replaceAll("_", " "),
        }))}
        onValueChange={(value) => {
          setStatus(value === "ALL" ? undefined : (value as ProposalStatus));
          setPage(1);
        }}
      />
      {withdraw.error && <p role="alert">{withdraw.error.message}</p>}
      <List
        label="My proposals"
        items={query.data?.data}
        getKey={(item) => item.id}
        isLoading={query.isFetching}
        error={
          query.isError
            ? { title: "We could not load your proposals", description: query.error.message }
            : null
        }
        onRetry={() => void query.refetch()}
        empty={{
          title: "No proposals found",
          description: "Browse published requests to send your first offer.",
        }}
        renderItem={(item) => (
          <ProposalCard
            proposal={item}
            actions={
              item.status === "SUBMITTED" && (
                <Button
                  variant="secondary"
                  onClick={() => {
                    withdraw.reset();
                    setWithdrawId(item.id);
                  }}
                >
                  Withdraw
                </Button>
              )
            }
          />
        )}
        pagination={
          query.data && {
            page,
            pageSize: PAGE_SIZE,
            total: query.data.meta.totalItems,
            onChange: setPage,
          }
        }
      />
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
    </Page>
  );
}
