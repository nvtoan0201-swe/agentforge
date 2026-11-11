// TanStack Query hooks for `/admin/templates`, calling the `agents` `/templates` endpoints.
// Query keys start with "admin" (frontend-architecture.md, Section 4).
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, unwrap } from "@/shared/api/client";
import type { components } from "@/shared/api/schema";

export type AgentTemplate = components["schemas"]["AgentTemplate"];
export type AgentConfig = components["schemas"]["AgentConfig"];
export type TemplateInput = components["schemas"]["TemplateInput"];
export type TemplateUpdate = components["schemas"]["TemplateUpdate"];

export const adminTemplateKeys = {
  list: ["admin", "templates", { includeInactive: true }] as const,
};

function useRefreshTemplates() {
  const queryClient = useQueryClient();
  return () => {
    void queryClient.invalidateQueries({ queryKey: ["admin", "templates"] });
    void queryClient.invalidateQueries({ queryKey: ["agents"] });
  };
}

export function useAdminTemplates() {
  return useQuery({
    queryKey: adminTemplateKeys.list,
    queryFn: () =>
      unwrap<AgentTemplate[]>(
        api.GET("/api/v1/templates", { params: { query: { includeInactive: true } } }),
      ),
  });
}

export function useCreateTemplate() {
  const refresh = useRefreshTemplates();
  return useMutation({
    mutationFn: (body: TemplateInput) =>
      unwrap<AgentTemplate>(api.POST("/api/v1/templates", { body })),
    onSuccess: refresh,
  });
}

export function useUpdateTemplate() {
  const refresh = useRefreshTemplates();
  return useMutation({
    mutationFn: ({ templateId, body }: { templateId: string; body: TemplateUpdate }) =>
      unwrap<AgentTemplate>(
        api.PATCH("/api/v1/templates/{templateId}", {
          params: { path: { templateId } },
          body,
        }),
      ),
    onSuccess: refresh,
  });
}
