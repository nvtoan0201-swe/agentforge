import { Clock, Flag } from "lucide-react";
import { useState } from "react";
import { useSearchParams } from "react-router";

import { errorStateFor } from "@/shared/api/errors";
import { formatShortDate } from "@/shared/lib/dates";
import { cn } from "@/shared/lib/utils";
import {
  Badge,
  Button,
  EmptyState,
  ErrorState,
  FactPill,
  Pagination,
  ScreenHeader,
  ScreenTabs,
  Spinner,
  Tip,
} from "@/shared/ui";

import { REPORT_REASON_LABELS, RESOLUTION_LABELS, ResolvePanel } from "../components/ResolvePanel";
import {
  REPORTS_PAGE_SIZE,
  useAdminReportCount,
  useAdminReports,
  type ReportStatus,
  type ViolationReport,
} from "../reportsApi";
import "./admin-reports.css";

function parseStatus(raw: string | null): ReportStatus | undefined {
  return raw === "OPEN" || raw === "RESOLVED" ? raw : undefined;
}

function parsePage(raw: string | null): number {
  const parsed = Number(raw);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : 1;
}

export function AdminReportsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const statusFilter = parseStatus(searchParams.get("status"));
  const page = parsePage(searchParams.get("page"));

  const query = useAdminReports({ page, pageSize: REPORTS_PAGE_SIZE, status: statusFilter });
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [snapshots, setSnapshots] = useState<Record<string, ViolationReport>>({});

  function updateParams(nextStatus: ReportStatus | undefined, nextPage: number) {
    const next = new URLSearchParams();
    if (nextStatus) next.set("status", nextStatus);
    if (nextPage > 1) next.set("page", String(nextPage));
    setSearchParams(next);
  }

  const items = query.data?.data ?? [];
  const meta = query.data?.meta;
  const totalItems = meta?.totalItems ?? items.length;
  const openTotal = useAdminReportCount("OPEN");
  const openCount = statusFilter === "OPEN" ? totalItems : (openTotal ?? 0);
  const countsLoaded = statusFilter === "OPEN" || openTotal !== undefined;

  const selectedReport =
    selectedId !== null
      ? (items.find((report) => report.id === selectedId) ?? snapshots[selectedId] ?? null)
      : null;

  return (
    <main className="pc pg-adminreports">
      <ScreenHeader
        title="Reports"
        facts={
          query.data && countsLoaded ? (
            <>
              <FactPill icon={Flag}>
                {totalItems} {totalItems === 1 ? "report" : "reports"}
              </FactPill>
              <FactPill icon={Clock}>{openCount} open</FactPill>
            </>
          ) : undefined
        }
        tip={
          query.data && countsLoaded && items.length > 0 ? (
            openCount > 0 ? (
              <Tip mood="oops">
                <b>
                  {openCount} {openCount === 1 ? "report" : "reports"}
                </b>{" "}
                {openCount === 1 ? "needs" : "need"} a decision.
              </Tip>
            ) : (
              <Tip mood="happy">
                <b>All caught up.</b> Every report here is resolved.
              </Tip>
            )
          ) : undefined
        }
      />

      <ScreenTabs
        label="Filter by report status"
        tabs={[
          {
            label: "All",
            active: statusFilter === undefined,
            onSelect: () => updateParams(undefined, 1),
          },
          {
            label: "Open",
            active: statusFilter === "OPEN",
            onSelect: () => updateParams("OPEN", 1),
          },
          {
            label: "Resolved",
            active: statusFilter === "RESOLVED",
            onSelect: () => updateParams("RESOLVED", 1),
          },
        ]}
      />

      {query.isPending ? (
        <Spinner label="Loading reports..." />
      ) : query.isError ? (
        <ErrorState
          {...errorStateFor("We could not load reports", query.error)}
          onRetry={() => void query.refetch()}
        />
      ) : items.length === 0 && !selectedReport ? (
        <EmptyState
          mascot="sleeping"
          title={statusFilter ? "No matching reports" : "No violation reports yet"}
          description={
            statusFilter
              ? "Try switching back to all reports."
              : "Reports filed by project members will appear here."
          }
          action={
            statusFilter ? (
              <Button variant="secondary" onClick={() => updateParams(undefined, 1)}>
                Show all reports
              </Button>
            ) : undefined
          }
        />
      ) : (
        <div className="ar-layout">
          <div className="ar-list">
            {items.length === 0 ? (
              <EmptyState
                mascot="sleeping"
                title="No matching reports"
                description="All reports in this filter have been handled."
                action={
                  statusFilter ? (
                    <Button variant="secondary" onClick={() => updateParams(undefined, 1)}>
                      Show all reports
                    </Button>
                  ) : undefined
                }
              />
            ) : (
              <div className="card tablebox">
                <table>
                  <thead>
                    <tr>
                      <th>Reason</th>
                      <th>Project</th>
                      <th>Reported by</th>
                      <th>Date</th>
                      <th>Status</th>
                      <th className="r"></th>
                    </tr>
                  </thead>
                  <tbody>
                    {items.map((report) => {
                      const active = selectedReport?.id === report.id;
                      return (
                        <tr
                          key={report.id}
                          className={cn(active && "sel")}
                          onClick={() => {
                            setSnapshots((prev) => ({ ...prev, [report.id]: report }));
                            setSelectedId(report.id);
                          }}
                        >
                          <td>
                            <b style={{ color: "#0c0a09" }}>
                              {REPORT_REASON_LABELS[report.reason]}
                            </b>
                          </td>
                          <td>{report.projectTitle}</td>
                          <td>{report.reporter.displayName}</td>
                          <td>{formatShortDate(report.createdAt)}</td>
                          <td>
                            {report.status === "OPEN" ? (
                              <Badge kind="hold">Open</Badge>
                            ) : (
                              <Badge kind="ok">
                                Resolved
                                {report.resolution
                                  ? ` · ${RESOLUTION_LABELS[report.resolution]}`
                                  : ""}
                              </Badge>
                            )}
                          </td>
                          <td className="r">
                            {report.status === "OPEN" ? (
                              <button
                                type="button"
                                className="btn btn-primary"
                                onClick={(event) => {
                                  event.stopPropagation();
                                  setSnapshots((prev) => ({ ...prev, [report.id]: report }));
                                  setSelectedId(report.id);
                                }}
                              >
                                Review
                              </button>
                            ) : (
                              <button
                                type="button"
                                className="btn btn-sec"
                                onClick={(event) => {
                                  event.stopPropagation();
                                  setSnapshots((prev) => ({ ...prev, [report.id]: report }));
                                  setSelectedId(report.id);
                                }}
                              >
                                Open
                              </button>
                            )}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}

            {meta && (
              <Pagination
                page={meta.page}
                pageSize={meta.pageSize}
                total={meta.totalItems}
                onChange={(nextPage) => updateParams(statusFilter, nextPage)}
              />
            )}
          </div>

          {selectedReport && (
            <ResolvePanel
              report={selectedReport}
              onClose={() => setSelectedId(null)}
              onResolved={(updated) => {
                setSnapshots((prev) => ({ ...prev, [updated.id]: updated }));
              }}
            />
          )}
        </div>
      )}
    </main>
  );
}
