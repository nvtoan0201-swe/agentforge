import { useState } from "react";
import { Link } from "react-router";

import { Card, List, MoneyText, Page, PageHeader, Select, StatusBadge } from "@/shared/ui";

import { PAGE_SIZE, useProjects, type ProjectStatus } from "../api";

export function ProjectListPage() {
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState<ProjectStatus>();
  const query = useProjects(page, status);
  return (
    <Page>
      <PageHeader
        title="Projects"
        description="Follow your projects from builder selection to approval."
      />
      <Select
        label="Status"
        value={status ?? "ALL"}
        options={[
          "ALL",
          "IN_PROGRESS",
          "SUBMITTED",
          "REVISION_REQUESTED",
          "APPROVED",
          "CANCELLED",
          "DISPUTED",
        ].map((value) => ({ value, label: value.replaceAll("_", " ") }))}
        onValueChange={(value) => {
          setStatus(value === "ALL" ? undefined : (value as ProjectStatus));
          setPage(1);
        }}
      />
      <List
        label="Projects"
        items={query.data?.data}
        getKey={(item) => item.id}
        isLoading={query.isFetching}
        error={
          query.isError
            ? { title: "We could not load projects", description: query.error.message }
            : null
        }
        onRetry={() => void query.refetch()}
        empty={{
          title: "No projects found",
          description: "A project starts when a client selects a builder.",
        }}
        renderItem={(item) => (
          <Card
            title={<Link to={`/projects/${item.id}`}>{item.title}</Link>}
            meta={<StatusBadge status={item.status} />}
          >
            <p>
              {item.client.displayName} · {item.builder.displayName}
            </p>
            <MoneyText cents={item.priceCents} />
          </Card>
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
    </Page>
  );
}
