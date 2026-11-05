import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import { isApiError } from "@/shared/api/errors";
import { useAuth } from "@/shared/auth/AuthProvider";
import { formatCents } from "@/shared/lib/money";
import { Button, ConfirmDialog, List, Page, PageHeader, Select } from "@/shared/ui";

import { PAGE_SIZE, useCompare, useSelectProposal, type Proposal, type ProposalSort } from "../api";
import { ProposalCard } from "../components/ProposalCard";

export function CompareProposalsPage() {
  const { id = "" } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [page, setPage] = useState(1);
  const [sort, setSort] = useState<ProposalSort>("createdAt");
  const [selected, setSelected] = useState<Proposal | null>(null);
  const query = useCompare(id, page, sort);
  const select = useSelectProposal();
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
      <PageHeader
        title="Compare proposals"
        description="Compare experience, price and delivery time before choosing a builder."
      />
      <Select
        label="Sort proposals"
        value={sort}
        options={[
          { value: "createdAt", label: "Oldest first" },
          { value: "-createdAt", label: "Newest first" },
          { value: "priceCents", label: "Lowest price" },
          { value: "-priceCents", label: "Highest price" },
          { value: "-builderRating", label: "Highest rating" },
        ]}
        onValueChange={(value) => {
          setSort(value as ProposalSort);
          setPage(1);
        }}
      />
      {select.error && (
        <div role="alert">
          <p>{select.error.message}</p>
          {isApiError(select.error) && select.error.code === "WALLET_INSUFFICIENT_BALANCE" && (
            <Link to="/wallet">Top up your wallet</Link>
          )}
        </div>
      )}
      <List
        label="Proposals"
        items={query.data?.data}
        getKey={(item) => item.id}
        isLoading={query.isFetching}
        error={
          query.isError
            ? { title: "We could not load proposals", description: query.error.message }
            : null
        }
        onRetry={() => void query.refetch()}
        empty={{ title: "No proposals yet", description: "Builders' offers will appear here." }}
        renderItem={(item) => (
          <ProposalCard
            proposal={item}
            actions={
              item.status === "SUBMITTED" &&
              user?.role === "CLIENT" && (
                <Button
                  onClick={() => {
                    select.reset();
                    setSelected(item);
                  }}
                >
                  Select builder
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
