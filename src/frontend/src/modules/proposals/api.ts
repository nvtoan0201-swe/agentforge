import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, unwrap, unwrapPage } from "@/shared/api/client";
import type { components } from "@/shared/api/schema";

export type Proposal = components["schemas"]["Proposal"];
export type Project = components["schemas"]["Project"];
export type ProposalStatus = components["schemas"]["ProposalStatus"];
export type ProjectStatus = components["schemas"]["ProjectStatus"];
export type ProposalInput = components["schemas"]["ProposalCreate"];
export type ProposalSort =
  "createdAt" | "-createdAt" | "priceCents" | "-priceCents" | "builderRating" | "-builderRating";
export const PAGE_SIZE = 20;

function useRefresh() {
  const client = useQueryClient();
  return () => {
    for (const key of ["proposals", "projects", "requests", "wallet"]) {
      void client.invalidateQueries({ queryKey: [key] });
    }
  };
}

export function useRequestForProposal(requestId: string) {
  return useQuery({
    queryKey: ["requests", "detail", requestId],
    queryFn: () =>
      unwrap<components["schemas"]["Request"]>(
        api.GET("/api/v1/requests/{requestId}", { params: { path: { requestId } } }),
      ),
    enabled: Boolean(requestId),
  });
}

export function useCompare(requestId: string, page: number, sort: ProposalSort) {
  return useQuery({
    queryKey: ["proposals", "request", requestId, page, sort],
    queryFn: () =>
      unwrapPage<Proposal>(
        api.GET("/api/v1/requests/{requestId}/proposals", {
          params: { path: { requestId }, query: { page, pageSize: PAGE_SIZE, sort } },
        }),
      ),
    enabled: Boolean(requestId),
  });
}

export function useMine(page: number, status?: ProposalStatus) {
  return useQuery({
    queryKey: ["proposals", "mine", page, status],
    queryFn: () =>
      unwrapPage<Proposal>(
        api.GET("/api/v1/proposals/mine", {
          params: { query: { page, pageSize: PAGE_SIZE, status } },
        }),
      ),
  });
}

export function useProjects(page: number, status?: ProjectStatus) {
  return useQuery({
    queryKey: ["projects", "list", page, status],
    queryFn: () =>
      unwrapPage<Project>(
        api.GET("/api/v1/projects", { params: { query: { page, pageSize: PAGE_SIZE, status } } }),
      ),
  });
}

export function useProject(projectId: string) {
  return useQuery({
    queryKey: ["projects", "detail", projectId],
    queryFn: () =>
      unwrap<Project>(api.GET("/api/v1/projects/{projectId}", { params: { path: { projectId } } })),
    enabled: Boolean(projectId),
  });
}

export function useSubmitProposal(requestId: string) {
  const refresh = useRefresh();
  return useMutation({
    mutationFn: (body: ProposalInput) =>
      unwrap<Proposal>(
        api.POST("/api/v1/requests/{requestId}/proposals", {
          params: { path: { requestId } },
          body,
        }),
      ),
    onSuccess: refresh,
  });
}

export function useWithdrawProposal() {
  const refresh = useRefresh();
  return useMutation({
    mutationFn: (proposalId: string) =>
      unwrap<Proposal>(
        api.POST("/api/v1/proposals/{proposalId}/withdraw", { params: { path: { proposalId } } }),
      ),
    onSuccess: refresh,
  });
}

export function useSelectProposal() {
  const refresh = useRefresh();
  return useMutation({
    mutationFn: (proposalId: string) =>
      unwrap<Project>(
        api.POST("/api/v1/proposals/{proposalId}/select", { params: { path: { proposalId } } }),
      ),
    onSuccess: refresh,
  });
}

export function useCancelProject(projectId: string) {
  const refresh = useRefresh();
  return useMutation({
    mutationFn: () =>
      unwrap<Project>(
        api.POST("/api/v1/projects/{projectId}/cancel", { params: { path: { projectId } } }),
      ),
    onSuccess: refresh,
  });
}

/* ---------- Project overview: review, pay, try ---------- */

export type AgentWorkspace = components["schemas"]["AgentWorkspace"];
export type ProjectDocument = components["schemas"]["Document"];
export type ChatSession = components["schemas"]["ChatSession"];
export type ChatMessage = components["schemas"]["ChatMessage"];

export function useProjectVersions(projectId: string, enabled: boolean) {
  return useQuery({
    queryKey: ["agents", "workspace", projectId],
    queryFn: () =>
      unwrap<AgentWorkspace>(
        api.GET("/api/v1/projects/{projectId}/agent", { params: { path: { projectId } } }),
      ),
    enabled: Boolean(projectId) && enabled,
  });
}

export function useProjectDocumentList(projectId: string) {
  return useQuery({
    queryKey: ["agents", "documents", projectId, "overview"],
    queryFn: () =>
      unwrap<ProjectDocument[]>(
        api.GET("/api/v1/projects/{projectId}/documents", { params: { path: { projectId } } }),
      ),
    enabled: Boolean(projectId),
  });
}

export function useApproveProject(projectId: string) {
  const refresh = useRefresh();
  return useMutation({
    mutationFn: () =>
      unwrap<Project>(
        api.POST("/api/v1/projects/{projectId}/approve", { params: { path: { projectId } } }),
      ),
    onSuccess: refresh,
  });
}

export function useRequestChanges(projectId: string) {
  const refresh = useRefresh();
  return useMutation({
    mutationFn: (feedback: string) =>
      unwrap<Project>(
        api.POST("/api/v1/projects/{projectId}/request-changes", {
          params: { path: { projectId } },
          body: { feedback },
        }),
      ),
    onSuccess: refresh,
  });
}

export function useChatSessions(projectId: string, enabled: boolean) {
  return useQuery({
    queryKey: ["testchat", "sessions", projectId],
    queryFn: () =>
      unwrap<ChatSession[]>(
        api.GET("/api/v1/projects/{projectId}/chat/sessions", { params: { path: { projectId } } }),
      ),
    enabled: Boolean(projectId) && enabled,
  });
}

export function useChatMessages(projectId: string, sessionId: string | undefined) {
  return useQuery({
    queryKey: ["testchat", "messages", projectId, sessionId],
    queryFn: () =>
      unwrap<ChatMessage[]>(
        api.GET("/api/v1/projects/{projectId}/chat/sessions/{sessionId}/messages", {
          params: { path: { projectId, sessionId: sessionId ?? "" } },
        }),
      ),
    enabled: Boolean(projectId && sessionId),
  });
}

/** Sends a test message, opening a session for the latest version first when needed. */
export function useSendTestMessage(projectId: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async ({ sessionId, content }: { sessionId?: string; content: string }) => {
      let id = sessionId;
      if (!id) {
        const session = await unwrap<ChatSession>(
          api.POST("/api/v1/projects/{projectId}/chat/sessions", {
            params: { path: { projectId } },
          }),
        );
        id = session.id;
      }
      const message = await unwrap<ChatMessage>(
        api.POST("/api/v1/projects/{projectId}/chat/sessions/{sessionId}/messages", {
          params: { path: { projectId, sessionId: id } },
          body: { content },
        }),
      );
      return { sessionId: id, message };
    },
    onSuccess: () => {
      void client.invalidateQueries({ queryKey: ["testchat"] });
      void client.invalidateQueries({ queryKey: ["wallet"] });
    },
  });
}
