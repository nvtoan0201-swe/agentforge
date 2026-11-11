// TanStack Query hooks for violation report submission and administration, built on "@/shared/api/client".
// Admin query keys start with "admin" (frontend-architecture.md, Section 4).
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, unwrap, unwrapPage } from "@/shared/api/client";
import type { components } from "@/shared/api/schema";

export type ViolationReport = components["schemas"]["ViolationReport"];
export type ReportInput = components["schemas"]["ReportInput"];
export type ResolveInput = components["schemas"]["ResolveInput"];
export type ReportReason = ReportInput["reason"];
export type ReportStatus = ViolationReport["status"];
export type ReportResolution = ResolveInput["resolution"];
export type ReportProject = components["schemas"]["Project"];

export const REPORTS_PAGE_SIZE = 20;

export interface AdminReportsFilters {
  page?: number;
  pageSize?: number;
  status?: ReportStatus;
}

export const adminReportKeys = {
  all: ["admin"] as const,
  reports: (filters: AdminReportsFilters) => ["admin", "reports", filters] as const,
};

/** Reads the project summary (`title`, `status`, `priceCents`) for `/projects/:id/report` and `ResolvePanel`. */
export function useReportProject(projectId: string, enabled = true) {
  return useQuery({
    queryKey: ["projects", "detail", projectId],
    queryFn: () =>
      unwrap<ReportProject>(
        api.GET("/api/v1/projects/{projectId}", { params: { path: { projectId } } }),
      ),
    enabled: Boolean(projectId) && enabled,
  });
}

export function useReportViolation(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: ReportInput) =>
      unwrap<ViolationReport>(
        api.POST("/api/v1/projects/{projectId}/reports", {
          params: { path: { projectId } },
          body,
        }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
      void queryClient.invalidateQueries({ queryKey: adminReportKeys.all });
    },
  });
}

export function useAdminReports(filters: AdminReportsFilters) {
  const page = filters.page ?? 1;
  const pageSize = filters.pageSize ?? REPORTS_PAGE_SIZE;
  return useQuery({
    queryKey: adminReportKeys.reports({ page, pageSize, status: filters.status }),
    queryFn: () =>
      unwrapPage<ViolationReport>(
        api.GET("/api/v1/admin/reports", {
          params: {
            query: {
              page,
              pageSize,
              status: filters.status,
            },
          },
        }),
      ),
  });
}

/** Total reports in one status across all pages (one-row page, reads `meta.totalItems`). */
export function useAdminReportCount(status: ReportStatus) {
  const query = useAdminReports({ page: 1, pageSize: 1, status });
  return query.data?.meta.totalItems;
}

export function useResolveReport() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ reportId, body }: { reportId: string; body: ResolveInput }) =>
      unwrap<ViolationReport>(
        api.POST("/api/v1/admin/reports/{reportId}/resolve", {
          params: { path: { reportId } },
          body,
        }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["admin"] });
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
      void queryClient.invalidateQueries({ queryKey: ["wallet"] });
    },
  });
}
