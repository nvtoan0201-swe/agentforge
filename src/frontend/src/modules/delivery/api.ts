import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, unwrap, unwrapPage } from "@/shared/api/client";
import type { components } from "@/shared/api/schema";

type Schema = components["schemas"];
export type Deployment = Schema["Deployment"];
const deploymentPath = "/api/v1/projects/{projectId}/deployment";
const reviewPath = "/api/v1/projects/{projectId}/reviews";
const projectKey = (id: string) => ["delivery", id] as const;

export function useDeliveryProject(projectId: string) {
  return useQuery({
    queryKey: ["projects", "detail", projectId],
    enabled: Boolean(projectId),
    queryFn: () =>
      unwrap<Schema["Project"]>(
        api.GET("/api/v1/projects/{projectId}", { params: { path: { projectId } } }),
      ),
  });
}

export function useDeployment(projectId: string, enabled = true) {
  return useQuery({
    queryKey: [...projectKey(projectId), "deployment"],
    enabled: Boolean(projectId) && enabled,
    queryFn: () => unwrap<Deployment>(api.GET(deploymentPath, { params: { path: { projectId } } })),
  });
}

export function useUpdateDeployment(projectId: string) {
  const cache = useQueryClient();
  return useMutation({
    mutationFn: (body: Schema["DeploymentUpdate"]) =>
      unwrap<Deployment>(api.PATCH(deploymentPath, { params: { path: { projectId } }, body })),
    onSuccess: (data) => cache.setQueryData([...projectKey(projectId), "deployment"], data),
  });
}

export function useRotateKey(projectId: string) {
  const cache = useQueryClient();
  return useMutation({
    mutationFn: () =>
      unwrap<Deployment>(
        api.POST("/api/v1/projects/{projectId}/deployment/rotate-key", {
          params: { path: { projectId } },
        }),
      ),
    onSuccess: (data) => cache.setQueryData([...projectKey(projectId), "deployment"], data),
  });
}

export function useConversations(projectId: string, page: number, handoffRequested?: boolean) {
  return useQuery({
    queryKey: [...projectKey(projectId), "conversations", page, handoffRequested],
    queryFn: () =>
      unwrapPage<Schema["VisitorConversation"]>(
        api.GET("/api/v1/projects/{projectId}/deployment/conversations", {
          params: { path: { projectId }, query: { page, handoffRequested } },
        }),
      ),
  });
}

export function useConversationMessages(projectId: string, conversationId: string) {
  return useQuery({
    queryKey: [...projectKey(projectId), "messages", conversationId],
    enabled: Boolean(conversationId),
    queryFn: () =>
      unwrap<Schema["VisitorMessage"][]>(
        api.GET("/api/v1/projects/{projectId}/deployment/conversations/{conversationId}/messages", {
          params: { path: { projectId, conversationId } },
        }),
      ),
  });
}

export function useProjectReviews(projectId: string) {
  return useQuery({
    queryKey: [...projectKey(projectId), "reviews"],
    queryFn: () =>
      unwrap<Schema["Review"][]>(api.GET(reviewPath, { params: { path: { projectId } } })),
  });
}

export function useWriteReview(projectId: string) {
  const cache = useQueryClient();
  return useMutation({
    mutationFn: (body: Schema["ReviewInput"]) =>
      unwrap<Schema["Review"]>(api.POST(reviewPath, { params: { path: { projectId } }, body })),
    onSuccess: async (review) => {
      await Promise.all([
        cache.invalidateQueries({ queryKey: [...projectKey(projectId), "reviews"] }),
        cache.invalidateQueries({ queryKey: ["accounts", "builder-reviews", review.reviewee.id] }),
        cache.invalidateQueries({ queryKey: ["accounts", "builder", review.reviewee.id] }),
      ]);
    },
  });
}

export async function downloadPackage(projectId: string) {
  const { data, response } = await api.GET("/api/v1/projects/{projectId}/package", {
    params: { path: { projectId } },
    parseAs: "blob",
  });
  if (!data) throw new Error("The package is empty.");
  const disposition = response.headers.get("Content-Disposition") ?? "";
  const name = /filename="([^"]+)"/i.exec(disposition)?.[1] ?? "agent-package.zip";
  const url = URL.createObjectURL(data);
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 0);
}
