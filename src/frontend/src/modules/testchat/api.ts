// TanStack Query hooks for the `testchat` endpoints, built on "@/shared/api/client".
// Query keys start with "testchat" (frontend-architecture.md, Section 4).
// Cross-module invalidations:
// - approve: invalidates ["projects"], ["wallet"], ["agents"], ["delivery"], and ["testchat"].
// - requestChanges: invalidates ["projects"], ["agents"], and ["testchat"].
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, unwrap, unwrapPage } from "@/shared/api/client";
import { isApiError } from "@/shared/api/errors";
import type { components } from "@/shared/api/schema";

export type TestChatProject = components["schemas"]["Project"];
export type ChatSession = components["schemas"]["ChatSession"];
export type ChatMessage = components["schemas"]["ChatMessage"];
export type ChatCitation = components["schemas"]["Citation"];
export type ChatActionUse = components["schemas"]["ActionUse"];
export type ProjectNote = components["schemas"]["ProjectNote"];

export const NOTES_PAGE_SIZE = 20;

export const testchatKeys = {
  all: ["testchat"] as const,
  sessions: (projectId: string) => ["testchat", "sessions", projectId] as const,
  messages: (projectId: string, sessionId: string) =>
    ["testchat", "messages", projectId, sessionId] as const,
  notes: (projectId: string, page: number, pageSize = NOTES_PAGE_SIZE) =>
    ["testchat", "notes", projectId, page, pageSize] as const,
};

export function useTestChatProject(projectId: string) {
  return useQuery({
    queryKey: ["projects", "detail", projectId],
    queryFn: () =>
      unwrap<TestChatProject>(
        api.GET("/api/v1/projects/{projectId}", { params: { path: { projectId } } }),
      ),
    enabled: Boolean(projectId),
  });
}

export function useChatSessions(projectId: string, enabled = true) {
  return useQuery({
    queryKey: testchatKeys.sessions(projectId),
    queryFn: () =>
      unwrap<ChatSession[]>(
        api.GET("/api/v1/projects/{projectId}/chat/sessions", {
          params: { path: { projectId } },
        }),
      ),
    enabled: Boolean(projectId) && enabled,
  });
}

export function useChatMessages(projectId: string, sessionId: string | undefined, enabled = true) {
  return useQuery({
    queryKey: testchatKeys.messages(projectId, sessionId ?? ""),
    queryFn: () =>
      unwrap<ChatMessage[]>(
        api.GET("/api/v1/projects/{projectId}/chat/sessions/{sessionId}/messages", {
          params: { path: { projectId, sessionId: sessionId ?? "" } },
        }),
      ),
    enabled: Boolean(projectId && sessionId) && enabled,
  });
}

export function useOpenChatSession(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      unwrap<ChatSession>(
        api.POST("/api/v1/projects/{projectId}/chat/sessions", {
          params: { path: { projectId } },
        }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: testchatKeys.sessions(projectId) });
    },
  });
}

export function useSendChatMessage(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ sessionId, content }: { sessionId: string; content: string }) =>
      unwrap<ChatMessage>(
        api.POST("/api/v1/projects/{projectId}/chat/sessions/{sessionId}/messages", {
          params: { path: { projectId, sessionId } },
          body: { content },
        }),
      ),
    onSuccess: (_data, variables) => {
      void queryClient.invalidateQueries({ queryKey: testchatKeys.sessions(projectId) });
      void queryClient.invalidateQueries({
        queryKey: testchatKeys.messages(projectId, variables.sessionId),
      });
    },
    onError: (error) => {
      if (
        isApiError(error) &&
        (error.code === "CHAT_SESSION_CLOSED" || error.code === "CHAT_MESSAGE_LIMIT")
      ) {
        void queryClient.invalidateQueries({ queryKey: testchatKeys.sessions(projectId) });
        void queryClient.invalidateQueries({ queryKey: ["projects", "detail", projectId] });
      }
    },
  });
}

export function useApproveProject(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      unwrap<TestChatProject>(
        api.POST("/api/v1/projects/{projectId}/approve", {
          params: { path: { projectId } },
        }),
      ),
    onSuccess: () => {
      for (const key of ["projects", "wallet", "agents", "delivery", "testchat"] as const) {
        void queryClient.invalidateQueries({ queryKey: [key] });
      }
    },
  });
}

export function useRequestChanges(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (feedback: string) =>
      unwrap<TestChatProject>(
        api.POST("/api/v1/projects/{projectId}/request-changes", {
          params: { path: { projectId } },
          body: { feedback },
        }),
      ),
    onSuccess: () => {
      for (const key of ["projects", "agents", "testchat"] as const) {
        void queryClient.invalidateQueries({ queryKey: [key] });
      }
    },
  });
}

export function useProjectNotes(projectId: string, page: number, enabled = true) {
  return useQuery({
    queryKey: testchatKeys.notes(projectId, page, NOTES_PAGE_SIZE),
    queryFn: () =>
      unwrapPage<ProjectNote>(
        api.GET("/api/v1/projects/{projectId}/notes", {
          params: { path: { projectId }, query: { page, pageSize: NOTES_PAGE_SIZE } },
        }),
      ),
    enabled: Boolean(projectId) && enabled,
  });
}

export function useAddProjectNote(projectId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (content: string) =>
      unwrap<ProjectNote>(
        api.POST("/api/v1/projects/{projectId}/notes", {
          params: { path: { projectId } },
          body: { content },
        }),
      ),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["testchat", "notes", projectId] });
    },
  });
}
