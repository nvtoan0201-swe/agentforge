import { CircleCheck, FolderKanban } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";

import { useAuth } from "@/shared/auth/AuthProvider";
import { cn } from "@/shared/lib/utils";
import {
  Avatar,
  EmptyState,
  ErrorState,
  FactPill,
  FoxStack,
  Page,
  ScreenHeader,
  ScreenTabs,
  Skeleton,
  StatusPill,
  Tip,
  dollars,
  shortNameOf,
  type FoxMood,
} from "@/shared/ui";

import { useProjects, type Project, type ProjectStatus } from "../api";
import "./project-list.css";

const TABS: { label: string; status?: ProjectStatus }[] = [
  { label: "All" },
  { label: "In progress", status: "IN_PROGRESS" },
  { label: "To review", status: "SUBMITTED" },
  { label: "Approved", status: "APPROVED" },
  { label: "Cancelled", status: "CANCELLED" },
];

const CARD: Record<ProjectStatus, { label: string; steps: number; mood: FoxMood }> = {
  IN_PROGRESS: { label: "In progress", steps: 2, mood: "building" },
  REVISION_REQUESTED: { label: "Changes requested", steps: 2, mood: "building" },
  SUBMITTED: { label: "Ready for review", steps: 3, mood: "waiting" },
  APPROVED: { label: "Approved", steps: 5, mood: "happy" },
  CANCELLED: { label: "Cancelled", steps: 0, mood: "sleeping" },
  DISPUTED: { label: "Disputed", steps: 3, mood: "oops" },
};

function nextLine(p: Project, isClient: boolean): string {
  switch (p.status) {
    case "SUBMITTED":
      return isClient ? `Version ${p.latestVersionNo} ready to try` : "Waiting for the client";
    case "IN_PROGRESS":
      return isClient ? "Builder is training it" : "Build and send version 1";
    case "REVISION_REQUESTED":
      return isClient ? "Builder is making your changes" : "Make the requested changes";
    case "APPROVED":
      return `Paid · ${dollars(p.priceCents)}`;
    case "DISPUTED":
      return "An admin is reviewing a report";
    case "CANCELLED":
      return "Refunded";
  }
}

export function ProjectListPage() {
  const { user } = useAuth();
  const isClient = user?.role === "CLIENT";
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState<ProjectStatus>();
  const query = useProjects(page, status);
  const items = query.data?.data ?? [];
  const meta = query.data?.meta;
  const review = items.find((p) => p.status === "SUBMITTED");
  const approved = items.filter((p) => p.status === "APPROVED").length;

  return (
    <Page>
      <ScreenHeader
        title="Projects"
        facts={
          <>
            <FactPill icon={FolderKanban}>
              {meta?.totalItems ?? 0} {meta?.totalItems === 1 ? "project" : "projects"}
            </FactPill>
            {approved > 0 && <FactPill icon={CircleCheck}>{approved} approved</FactPill>}
          </>
        }
        tip={
          review && isClient ? (
            <Tip mood="waiting">
              <b>Version {review.latestVersionNo}</b> of {review.title} is ready to try.
            </Tip>
          ) : undefined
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

      {query.isError ? (
        <ErrorState
          title="We could not load projects"
          description={query.error.message}
          onRetry={() => void query.refetch()}
        />
      ) : query.isPending ? (
        <div className="g3">
          {[0, 1, 2].map((i) => (
            <Skeleton key={i} className="h-[190px] rounded-[20px]" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          title="No projects found"
          description="A project starts when a client selects a builder."
          action={
            isClient ? (
              <Link className="btn btn-primary" to="/requests">
                See my requests
              </Link>
            ) : undefined
          }
        />
      ) : (
        <div className="g3">
          {items.map((p, i) => {
            const card = CARD[p.status];
            const other = isClient ? p.builder : p.client;
            return (
              <Link
                key={p.id}
                to={`/projects/${p.id}`}
                className={cn("pjc rise", `d${Math.min(i + 1, 4)}`)}
              >
                <div
                  style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}
                >
                  <StatusPill status={p.status}>{card.label}</StatusPill>
                  <span className="pjf">
                    <FoxStack mood={card.mood} fh={46} />
                  </span>
                </div>
                <b className="pjt">{p.title}</b>
                <div className="pj-who">
                  <Avatar name={other.displayName} id={other.id} size={24} />
                  {shortNameOf(other.displayName)}
                </div>
                <div className="steps5" aria-hidden>
                  {[0, 1, 2, 3, 4].map((s) => (
                    <i key={s} className={cn(s < card.steps && "on")} />
                  ))}
                </div>
                <span style={{ fontSize: 14, fontWeight: 600 }}>{nextLine(p, isClient)}</span>
              </Link>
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
    </Page>
  );
}
