import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";

import { isApiError } from "@/shared/api/errors";
import { formatDate } from "@/shared/lib/dates";
import { formatCents } from "@/shared/lib/money";
import { useAuth } from "@/shared/auth/AuthProvider";
import {
  Button,
  Card,
  List,
  MoneyInput,
  Page,
  PageHeader,
  Select,
  StatusBadge,
  TextField,
} from "@/shared/ui";

import { useRequests, type RequestRecord, type RequestStatus } from "../api";

const PAGE_SIZE = 20;
const STATUS_OPTIONS = [
  { value: "ALL", label: "All statuses" },
  { value: "DRAFT", label: "Draft" },
  { value: "PUBLISHED", label: "Published" },
  { value: "ASSIGNED", label: "Assigned" },
  { value: "CANCELLED", label: "Cancelled" },
];

function numberParam(value: string | null): number | null {
  if (!value) return null;
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed >= 0 ? parsed : null;
}

function pageParam(value: string | null): number {
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : 1;
}

export function RequestListPage() {
  const { user } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const isBuilder = user?.role === "BUILDER";

  const statusParam = searchParams.get("status");
  const status: RequestStatus | undefined =
    statusParam === "DRAFT" ||
    statusParam === "PUBLISHED" ||
    statusParam === "ASSIGNED" ||
    statusParam === "CANCELLED"
      ? statusParam
      : undefined;
  const keyword = searchParams.get("q") ?? "";
  const minBudget = numberParam(searchParams.get("minBudgetCents"));
  const maxBudget = numberParam(searchParams.get("maxBudgetCents"));
  const page = pageParam(searchParams.get("page"));

  const [keywordDraft, setKeywordDraft] = useState(keyword);
  const [statusDraft, setStatusDraft] = useState<RequestStatus | undefined>(status);
  const [minBudgetDraft, setMinBudgetDraft] = useState<number | null>(minBudget);
  const [maxBudgetDraft, setMaxBudgetDraft] = useState<number | null>(maxBudget);

  useEffect(() => {
    setKeywordDraft(keyword);
    setStatusDraft(status);
    setMinBudgetDraft(minBudget);
    setMaxBudgetDraft(maxBudget);
  }, [keyword, status, minBudget, maxBudget]);

  const filters = {
    page,
    pageSize: PAGE_SIZE,
    ...(status ? { status } : {}),
    ...(keyword ? { q: keyword } : {}),
    ...(minBudget !== null ? { minBudgetCents: minBudget } : {}),
    ...(maxBudget !== null ? { maxBudgetCents: maxBudget } : {}),
    // Clients see their newest requests first, so a new draft is not pushed below published ones.
    sort: isBuilder ? ("-publishedAt" as const) : ("-createdAt" as const),
  };

  const query = useRequests(filters);
  const items = query.data?.data;

  function updateParams(changes: Record<string, string | undefined>) {
    const next = new URLSearchParams(searchParams);
    for (const [name, value] of Object.entries(changes)) {
      if (value) next.set(name, value);
      else next.delete(name);
    }
    next.delete("page");
    setSearchParams(next);
  }

  function applyFilters() {
    updateParams({
      q: keywordDraft.trim() || undefined,
      status: statusDraft,
      minBudgetCents:
        minBudgetDraft !== null && minBudgetDraft > 0 ? String(minBudgetDraft) : undefined,
      maxBudgetCents:
        maxBudgetDraft !== null && maxBudgetDraft > 0 ? String(maxBudgetDraft) : undefined,
    });
  }

  function clearFilters() {
    setKeywordDraft("");
    setStatusDraft(undefined);
    setMinBudgetDraft(null);
    setMaxBudgetDraft(null);
    updateParams({
      q: undefined,
      status: undefined,
      minBudgetCents: undefined,
      maxBudgetCents: undefined,
    });
  }

  function goToPage(nextPage: number) {
    const next = new URLSearchParams(searchParams);
    if (nextPage <= 1) next.delete("page");
    else next.set("page", String(nextPage));
    setSearchParams(next);
  }

  const error = query.error
    ? {
        title: "We could not load requests",
        description: isApiError(query.error)
          ? query.error.message
          : "Check your connection and try again.",
        traceId: isApiError(query.error) ? (query.error.traceId ?? undefined) : undefined,
      }
    : null;

  return (
    <Page>
      <PageHeader
        title={isBuilder ? "Browse requests" : "My requests"}
        description={
          isBuilder
            ? "Read the brief of each published request and send a proposal when it fits your skills."
            : "Track every request you have drafted or published."
        }
        actions={
          !isBuilder ? (
            <Button asChild>
              <Link to="/requests/new">New request</Link>
            </Button>
          ) : undefined
        }
      />

      <List
        items={items}
        getKey={(request) => request.id}
        label={isBuilder ? "Published requests" : "My requests"}
        isLoading={query.isFetching}
        error={error}
        onRetry={() => void query.refetch()}
        toolbar={
          <form
            className="flex w-full flex-wrap items-end gap-3"
            onSubmit={(event) => {
              event.preventDefault();
              applyFilters();
            }}
          >
            <TextField
              label="Keyword"
              placeholder="Title or brief goal"
              className="min-w-[220px] flex-1"
              value={keywordDraft}
              onChange={(event) => setKeywordDraft(event.target.value)}
            />
            {isBuilder && (
              <>
                <MoneyInput
                  label="Minimum budget"
                  className="w-[180px]"
                  valueCents={minBudgetDraft}
                  onChangeCents={setMinBudgetDraft}
                />
                <MoneyInput
                  label="Maximum budget"
                  className="w-[180px]"
                  valueCents={maxBudgetDraft}
                  onChangeCents={setMaxBudgetDraft}
                />
              </>
            )}
            {!isBuilder && (
              <Select
                label="Status"
                className="w-[180px]"
                options={STATUS_OPTIONS}
                value={statusDraft ?? "ALL"}
                onValueChange={(value) =>
                  setStatusDraft(value === "ALL" ? undefined : (value as RequestStatus))
                }
              />
            )}
            <Button type="submit" variant="secondary">
              Apply filters
            </Button>
            <Button type="button" variant="ghost" onClick={clearFilters}>
              Clear
            </Button>
          </form>
        }
        empty={{
          title: isBuilder ? "No published requests match" : "No requests yet",
          description: isBuilder
            ? "Try a different keyword or budget range."
            : "Describe your need and the AI will turn it into a project brief.",
          action: !isBuilder ? (
            <Button asChild>
              <Link to="/requests/new">New request</Link>
            </Button>
          ) : undefined,
        }}
        pagination={
          query.data
            ? {
                page: query.data.meta.page,
                pageSize: query.data.meta.pageSize,
                total: query.data.meta.totalItems,
                onChange: goToPage,
              }
            : undefined
        }
        renderItem={(request) => <RequestCard request={request} />}
      />
    </Page>
  );
}

function RequestCard({ request }: { request: RequestRecord }) {
  const budget = request.budgetCents !== null ? formatCents(request.budgetCents) : "Budget not set";
  const deadline = request.deadline ? formatDate(request.deadline) : "Deadline not set";

  return (
    <Card
      as="article"
      title={
        <Link to={`/requests/${request.id}`} className="hover:underline">
          {request.title ?? "Untitled draft"}
        </Link>
      }
      action={<StatusBadge status={request.status} />}
      meta={
        <>
          {budget} · Due {deadline} · {request.proposalCount}{" "}
          {request.proposalCount === 1 ? "proposal" : "proposals"}
        </>
      }
    >
      <p className="line-clamp-3 text-body text-ink-muted">
        {request.brief?.goal ?? request.description}
      </p>
    </Card>
  );
}
